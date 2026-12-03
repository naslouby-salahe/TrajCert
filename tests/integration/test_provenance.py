from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from tests import requires_external_dataset
from trajcert.config import PRODUCTION_CONFIG_PATH, TrajCertConfig, active_config
from trajcert.data.real_trajectories import PreparedRealTrajectoryCohort
from trajcert.exceptions import InvalidScientificDataError
from trajcert.experiments.artifacts import (
    cell_artifact_index_path,
    cell_dependency_fingerprint,
    cell_dependency_material,
    real_trajectory_preprocessing_inventory_path,
    scientific_result_artifact_key,
    scientific_specification_digest,
)
from trajcert.experiments.plan import build_plan, cells_for_experiment
from trajcert.experiments.workflows import doctor, run_experiment
from trajcert.paths import (
    PreprocessingLeaf,
    RealTrajectoryArtifactFile,
    real_trajectory_preprocessing_path,
)
from trajcert.provenance import (
    current_execution_environment,
    environment_fingerprint,
    persist_execution_provenance,
)
from trajcert.schemas import RealTrajectoryPreprocessingInventory
from trajcert.storage import (
    ArtifactIndexEntry,
    CellArtifactIndex,
    atomic_write_model,
    file_digest,
)
from trajcert.types import (
    DigestHex,
    EnvironmentDigest,
    ExperimentName,
    PublicExecutionState,
    RealTrajectoryDatasetName,
)

_REPO_ROOT = Path.cwd()
_INVENTORY_NAME = ExperimentName.LEGACY_PARTITION_INCOHERENCE_CHECK
_CHILD_NAME = ExperimentName.PATH_INFORMATION_DECOMPOSITION
_ALTERNATE_ROOT_ATOL = 5.0e-11


def _symlink_or_skip(link: Path, target: Path) -> None:
    try:
        link.symlink_to(target)
    except OSError as exc:
        pytest.skip(f"symlink creation unavailable in this environment: {exc}")


def _link_source_and_config(workspace_root: Path) -> None:
    _symlink_or_skip(workspace_root / "src", (_REPO_ROOT / "src").resolve())
    (workspace_root / "configs").mkdir(parents=True, exist_ok=True)
    _ = shutil.copyfile(
        _REPO_ROOT / "configs" / "trajcert.yaml",
        workspace_root / "configs" / "trajcert.yaml",
    )


def _link_requirements_lock(workspace_root: Path) -> None:
    _ = shutil.copyfile(_REPO_ROOT / "requirements.lock", workspace_root / "requirements.lock")


def _valid_workspace(tmp_path: Path) -> Path:
    _link_source_and_config(tmp_path)
    _link_requirements_lock(tmp_path)
    return tmp_path


@requires_external_dataset
def test_doctor_passes_on_a_provisioned_workspace(tmp_path: Path) -> None:
    workspace_root = _valid_workspace(tmp_path)
    result = doctor(workspace_root=workspace_root)
    assert result.passed is True
    assert result.configuration_valid is True
    assert result.plan_valid is True
    assert result.dependency_lock_valid is True
    assert result.imports_valid is True
    assert result.workspace_writable is True
    assert result.publication_contract_valid is True
    assert result.results_layout_valid is True


def test_experiment_records_provenance_and_reuses_verified_results(tmp_path: Path) -> None:
    workspace_root = _valid_workspace(tmp_path)
    first = run_experiment(_INVENTORY_NAME, workspace_root=workspace_root, max_workers=1)
    assert first.state is PublicExecutionState.COMPLETED
    assert first.reused_cells == 0
    assert list((workspace_root / "outputs" / "provenance").glob("source-*.zip"))
    second = run_experiment(_INVENTORY_NAME, workspace_root=workspace_root, max_workers=1)
    assert second.state is PublicExecutionState.COMPLETED
    assert second.reused_cells == second.completed_cells


def test_real_trajectory_dependency_rejects_modified_preprocessed_data(tmp_path: Path) -> None:
    workspace_root = _valid_workspace(tmp_path)
    config = TrajCertConfig.from_yaml(workspace_root / PRODUCTION_CONFIG_PATH)
    plan = build_plan(config)
    cell = cells_for_experiment(plan, ExperimentName.REAL_TRAJECTORY_VALIDATION)[0]
    environment, source = current_execution_environment(workspace_root)
    environment_digest = environment_fingerprint(environment)
    provenance = persist_execution_provenance(workspace_root, environment, source)
    cohort_path = workspace_root / real_trajectory_preprocessing_path(
        PreprocessingLeaf.PREPARED_REAL_TRAJECTORIES, RealTrajectoryArtifactFile.PREPARED_COHORT
    )
    cohort_digest = atomic_write_model(cohort_path, PreparedRealTrajectoryCohort(events=()))
    inventory_path = workspace_root / real_trajectory_preprocessing_inventory_path(
        RealTrajectoryDatasetName.HITL_IOT
    )
    atomic_write_model(
        inventory_path,
        RealTrajectoryPreprocessingInventory(
            scientific_specification_digest=scientific_specification_digest(),
            dataset_sha256=config.real_trajectory.dataset.sha256,
            prepared_cohort_sha256=cohort_digest,
            environment_dependency_digest=environment_digest,
            execution_provenance_digest=provenance,
        ),
    )
    material = cell_dependency_material(
        workspace_root, plan, cell, scientific_specification_digest(), environment_digest
    )
    assert material.parents[-1].scientific_content_digest == cohort_digest
    cohort_path.write_text('{"events": [1]}', encoding="utf-8")
    with pytest.raises(InvalidScientificDataError, match="stale or incomplete"):
        cell_dependency_material(
            workspace_root, plan, cell, scientific_specification_digest(), environment_digest
        )


def test_doctor_rejects_missing_requirements_lock(tmp_path: Path) -> None:
    _link_source_and_config(tmp_path)
    with pytest.raises(InvalidScientificDataError):
        _ = doctor(workspace_root=tmp_path)


def test_doctor_rejects_empty_requirements_lock(tmp_path: Path) -> None:
    _link_source_and_config(tmp_path)
    _ = (tmp_path / "requirements.lock").write_text("", encoding="utf-8")
    with pytest.raises(InvalidScientificDataError):
        _ = doctor(workspace_root=tmp_path)


def test_scientific_specification_digest_is_config_content_sensitive() -> None:
    config = TrajCertConfig.from_yaml(PRODUCTION_CONFIG_PATH)
    _ = active_config.set(config)
    first = scientific_specification_digest()
    repeated = scientific_specification_digest()
    assert first == repeated
    mutated = config.model_copy(
        update={"numerics": config.numerics.model_copy(update={"root_atol": _ALTERNATE_ROOT_ATOL})}
    )
    _ = active_config.set(mutated)
    mutated_digest = scientific_specification_digest()
    assert mutated_digest != first


def test_cell_dependency_fingerprint_changes_after_parent_completion(tmp_path: Path) -> None:
    workspace_root = _valid_workspace(tmp_path)
    config = TrajCertConfig.from_yaml(workspace_root / PRODUCTION_CONFIG_PATH)
    _ = active_config.set(config)
    plan = build_plan(config)
    child_cell = next(
        cell
        for cell in cells_for_experiment(plan, _CHILD_NAME)
        if cell.required_experiments == (_INVENTORY_NAME,)
    )
    parent_cell = next(
        cell for cell in cells_for_experiment(plan, _INVENTORY_NAME) if cell.executable
    )
    specification = scientific_specification_digest()
    environment_digest = EnvironmentDigest(file_digest(workspace_root / "requirements.lock"))
    before = cell_dependency_fingerprint(
        workspace_root, plan, child_cell, specification, environment_digest
    )

    parent_key = scientific_result_artifact_key(parent_cell)
    payload_digest = DigestHex("a" * 64)
    index = CellArtifactIndex(
        artifacts=(
            ArtifactIndexEntry(
                artifact_key=parent_key,
                relative_path=Path("outputs/experiments/legacy-partition-incoherence-check")
                / "test",
                sha256=payload_digest,
            ),
        )
    )
    _ = atomic_write_model(cell_artifact_index_path(parent_cell, workspace_root), index)

    after = cell_dependency_fingerprint(
        workspace_root, plan, child_cell, specification, environment_digest
    )
    assert after != before


def test_cell_dependency_material_embeds_parent_content_digest(tmp_path: Path) -> None:
    workspace_root = _valid_workspace(tmp_path)
    config = TrajCertConfig.from_yaml(workspace_root / PRODUCTION_CONFIG_PATH)
    _ = active_config.set(config)
    plan = build_plan(config)
    child_cell = next(
        cell
        for cell in cells_for_experiment(plan, _CHILD_NAME)
        if cell.required_experiments == (_INVENTORY_NAME,)
    )
    parent_cell = next(
        cell for cell in cells_for_experiment(plan, _INVENTORY_NAME) if cell.executable
    )
    parent_key = scientific_result_artifact_key(parent_cell)
    payload_digest = DigestHex("b" * 64)
    index = CellArtifactIndex(
        artifacts=(
            ArtifactIndexEntry(
                artifact_key=parent_key,
                relative_path=Path("parent-result.json"),
                sha256=payload_digest,
            ),
        )
    )
    _ = atomic_write_model(cell_artifact_index_path(parent_cell, workspace_root), index)
    material = cell_dependency_material(
        workspace_root,
        plan,
        child_cell,
        scientific_specification_digest(),
        EnvironmentDigest(file_digest(workspace_root / "requirements.lock")),
    )
    assert material.parents
    assert material.parents[0].scientific_content_digest == payload_digest
