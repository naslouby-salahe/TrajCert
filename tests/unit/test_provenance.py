from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

import trajcert.provenance as provenance_module
from trajcert.exceptions import InvalidScientificDataError
from trajcert.provenance import (
    DependencyMaterial,
    ExecutionProvenance,
    ParentArtifactIdentity,
    SemanticCellIdentity,
    SemanticCoordinates,
    dependency_fingerprint,
    environment_fingerprint,
    execution_environment,
    persist_execution_provenance,
    scientific_archive,
    source_archive,
    verify_execution_provenance,
)
from trajcert.storage import read_model
from trajcert.types import (
    ArtifactKey,
    ArtifactType,
    DigestHex,
    EnvironmentDigest,
    ExperimentName,
    GitArgument,
    LawName,
    PartitionName,
    SpecificationDigest,
)

_HEX_LENGTH = 64
_HEX_C = "c" * _HEX_LENGTH
_HEX_D = "d" * _HEX_LENGTH
_RHO = 0.5
_BETA = 0.1
_DELTA = 0.3
_GAMMA = -1.5
_PATTERN_MIXTURE_C = 2
_BAND_COUNT = 3


def _coordinates() -> SemanticCoordinates:
    return SemanticCoordinates(
        synthetic_law_name=LawName("Safe Trajectory"),
        partition_name=PartitionName("A-partition"),
        rho=_RHO,
        beta=_BETA,
        delta=_DELTA,
        gamma=_GAMMA,
        pattern_mixture_c=_PATTERN_MIXTURE_C,
        scaling_band_count=_BAND_COUNT,
        seed_index=0,
    )


def _identity() -> SemanticCellIdentity:
    return SemanticCellIdentity(
        experiment_name=ExperimentName.PARTITION_COHERENCE, coordinates=_coordinates()
    )


def _parent_identity() -> ParentArtifactIdentity:
    return ParentArtifactIdentity(
        artifact_key=ArtifactKey("a"), scientific_content_digest=DigestHex(_HEX_C)
    )


def _dependency_material() -> DependencyMaterial:
    return DependencyMaterial(
        artifact_type=ArtifactType.SCIENTIFIC_RESULT,
        semantic_cell=_identity(),
        scientific_specification_digest=SpecificationDigest(_HEX_D),
        environment_dependency_digest=EnvironmentDigest("env"),
        parents=(_parent_identity(),),
    )


def test_semantic_coordinates_all_fields_default_to_none() -> None:
    coordinates = SemanticCoordinates()
    assert coordinates.synthetic_law_name is None
    assert coordinates.partition_name is None
    assert coordinates.comparison_pair_name is None
    assert coordinates.rho is None
    assert coordinates.beta is None
    assert coordinates.delta is None
    assert coordinates.gamma is None
    assert coordinates.pattern_mixture_c is None
    assert coordinates.failure_boundary_axis_and_level is None
    assert coordinates.scaling_band_count is None
    assert coordinates.seed_index is None
    assert coordinates.sensitivity_coordinate is None
    assert coordinates.variant_name is None


def test_semantic_coordinates_accepts_all_fields() -> None:
    coordinates = _coordinates()
    assert coordinates.synthetic_law_name == LawName("Safe Trajectory")
    assert coordinates.partition_name == PartitionName("A-partition")
    assert coordinates.rho == _RHO
    assert coordinates.beta == _BETA
    assert coordinates.delta == _DELTA
    assert coordinates.gamma == _GAMMA
    assert coordinates.pattern_mixture_c == _PATTERN_MIXTURE_C
    assert coordinates.scaling_band_count == _BAND_COUNT
    assert coordinates.seed_index == 0


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("rho", 1.5),
        ("beta", -0.1),
        ("delta", 1.5),
        ("gamma", float("inf")),
        ("pattern_mixture_c", -1),
        ("scaling_band_count", 0),
        ("seed_index", -1),
    ],
)
def test_semantic_coordinates_rejects_invalid_values(field: str, value: object) -> None:
    with pytest.raises(ValidationError):
        _ = SemanticCoordinates.model_validate({field: value})


def test_semantic_cell_identity_experiment_slug_is_semantic() -> None:
    identity = _identity()
    assert identity.experiment_slug == "partition-coherence"


def test_semantic_cell_key_embeds_experiment_and_canonical_coordinates() -> None:
    identity = _identity()
    assert identity.semantic_cell_key.startswith("Partition Coherence::")
    assert "partition_name" in str(identity.semantic_cell_key)


def test_semantic_cell_identity_path_coordinates() -> None:
    assert _identity().path_coordinates == (
        ("law", "safe-trajectory"),
        ("partition", "a-partition"),
        ("rho", "0.5"),
        ("beta", "0.1"),
        ("delta", "0.3"),
        ("gamma", "-1.5"),
        ("pattern-mixture-c", "2"),
        ("k", "3"),
        ("seed-index", "0"),
    )


def test_semantic_cell_identity_empty_coordinates_path_is_empty() -> None:
    identity = SemanticCellIdentity(
        experiment_name=ExperimentName.PARTITION_COHERENCE, coordinates=SemanticCoordinates()
    )
    assert identity.path_coordinates == ()
    assert identity.experiment_slug == "partition-coherence"


def test_semantic_cell_key_is_deterministic() -> None:
    first = _identity().semantic_cell_key
    second = _identity().semantic_cell_key
    assert first == second


def test_dependency_material_constructs() -> None:
    material = _dependency_material()
    assert material.artifact_type is ArtifactType.SCIENTIFIC_RESULT
    assert material.scientific_specification_digest == SpecificationDigest(_HEX_D)
    assert material.environment_dependency_digest == EnvironmentDigest("env")
    assert len(material.parents) == 1


def test_dependency_material_requires_specification_digest() -> None:
    payload = _dependency_material().model_dump()
    del payload["scientific_specification_digest"]
    with pytest.raises(ValidationError):
        _ = DependencyMaterial.model_validate(payload)


def test_dependency_fingerprint_is_deterministic_hex() -> None:
    material = _dependency_material()
    first = dependency_fingerprint(material)
    second = dependency_fingerprint(material)
    assert first == second
    assert len(first) == _HEX_LENGTH


def test_dependency_fingerprint_is_content_sensitive() -> None:
    base = _dependency_material()
    changed = base.model_copy(update={"environment_dependency_digest": EnvironmentDigest("other")})
    assert dependency_fingerprint(base) != dependency_fingerprint(changed)


def test_source_snapshot_is_reconstructible_and_invalidates_changed_code(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    git_roots: list[Path] = []

    def capture_git_root(root: Path, *_args: GitArgument) -> None:
        git_roots.append(root)

    monkeypatch.setattr(provenance_module, "_git_output", capture_git_root)
    source = tmp_path / "source"
    source.mkdir()
    module = source / "example.py"
    module.write_text("value = 1\n", encoding="utf-8")
    (tmp_path / "requirements.lock").write_text("locked dependencies\n", encoding="utf-8")
    config = tmp_path / "configs" / "trajcert.yaml"
    config.parent.mkdir()
    config.write_text("scientific: configuration\n", encoding="utf-8")

    original = source_archive(source)
    assert original == source_archive(source)
    assert scientific_archive(original) == source_archive(source, include_reporting=False)
    environment = execution_environment(tmp_path, original)
    worker_limit = 2
    record = persist_execution_provenance(tmp_path, environment, original, worker_limit)
    assert git_roots == [Path(provenance_module.__file__).resolve().parent] * 2
    assert verify_execution_provenance(tmp_path, record)
    metadata = read_model(
        tmp_path / "outputs" / "provenance" / f"execution-{record}.json", ExecutionProvenance
    )
    assert metadata.worker_limit == worker_limit
    assert metadata.logical_cpus > 0
    assert metadata.memory_bytes is None or metadata.memory_bytes > 0
    assert metadata.processor
    assert all(item.threads is None or item.threads > 0 for item in metadata.thread_pools)

    module.write_text("value = 2\n", encoding="utf-8")
    changed = execution_environment(tmp_path, source_archive(source))
    assert environment_fingerprint(changed) != environment_fingerprint(environment)
    assert verify_execution_provenance(tmp_path, record)
    mismatched = environment.model_copy(
        update={"scientific_source_sha256": changed.scientific_source_sha256}
    )
    with pytest.raises(InvalidScientificDataError, match="scientific source digest"):
        persist_execution_provenance(tmp_path, mismatched, original)

    snapshot = tmp_path / "outputs" / "provenance" / f"source-{environment.source_sha256}.zip"
    snapshot.write_bytes(b"corrupt")
    assert not verify_execution_provenance(tmp_path, record)


def test_reporting_changes_only_invalidate_reporting_fingerprint(tmp_path: Path) -> None:
    source = tmp_path / "source"
    reporting = source / "reporting"
    reporting.mkdir(parents=True)
    (source / "model.py").write_text("value = 1\n", encoding="utf-8")
    report = reporting / "render.py"
    report.write_text("value = 1\n", encoding="utf-8")
    (tmp_path / "requirements.lock").write_text("locked\n", encoding="utf-8")
    assert scientific_archive(source_archive(source)) == source_archive(
        source, include_reporting=False
    )
    before = execution_environment(
        tmp_path, source_archive(source), source_archive(source, include_reporting=False)
    )
    report.write_text("value = 2\n", encoding="utf-8")
    after = execution_environment(
        tmp_path, source_archive(source), source_archive(source, include_reporting=False)
    )
    assert environment_fingerprint(before) == environment_fingerprint(after)
    assert environment_fingerprint(before, include_reporting=True) != environment_fingerprint(
        after, include_reporting=True
    )
