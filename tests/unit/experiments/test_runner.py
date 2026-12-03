from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from tests.unit.conftest import write_artifact_executor
from trajcert.experiments import runner
from trajcert.experiments.artifacts import (
    CellExecutionResult,
    DependencyReadiness,
    ExecutionContext,
    FailureDiagnostic,
    FailureRecord,
    cell_artifact_index_path,
    cell_completion_path,
    cell_failure_path,
    cell_running_path,
    completion_is_compatible,
    scientific_result_artifact_key,
)
from trajcert.experiments.plan import PlannedCell
from trajcert.experiments.runner import (
    CellStatus,
    ExperimentStatus,
    aggregate_experiment_status,
    inspect_cell_status,
)
from trajcert.provenance import SemanticCellIdentity, SemanticCoordinates, VariantCoordinate
from trajcert.storage import (
    CellArtifactIndex,
    CompletionRecord,
    atomic_write_model,
    model_digest,
    read_model,
)
from trajcert.types import (
    ArtifactKey,
    DependencyFingerprint,
    EvidenceClass,
    ExceptionClassName,
    ExperimentName,
    FailureMessage,
    PartitionName,
    PlanDigest,
    PublicExecutionState,
    ReasonCode,
    SemanticCellKey,
    SpecificationDigest,
    TracebackText,
)

_HAND_CASE_EXPERIMENT = ExperimentName.ANYTIME_IMPLEMENTATION_HAND_CASES
_HAND_CASE_VARIANT = VariantCoordinate(hand_case_index=1)
_HAND_CASE_PARTITION = PartitionName("8-band partition")
_MISSING_CONFIGURATION_REASON = ReasonCode.DATA_VALIDATION_FAILURE
_DEPENDENCY = DependencyFingerprint("dependency-fingerprint")
_PLAN_DIGEST = PlanDigest("plan")
_SPECIFICATION = SpecificationDigest("specification")


def _cell(*, required: tuple[ExperimentName, ...] = ()) -> PlannedCell:
    return PlannedCell(
        experiment_order=1,
        cell_ordinal=1,
        identity=SemanticCellIdentity(
            experiment_name=_HAND_CASE_EXPERIMENT,
            coordinates=SemanticCoordinates(
                variant_name=_HAND_CASE_VARIANT,
                partition_name=_HAND_CASE_PARTITION,
            ),
        ),
        evidence_class=EvidenceClass.VALIDATION,
        executable=True,
        invalid_reason=None,
        required_experiments=required,
    )


def _invalid_cell() -> PlannedCell:
    return PlannedCell(
        experiment_order=1,
        cell_ordinal=1,
        identity=SemanticCellIdentity(
            experiment_name=_HAND_CASE_EXPERIMENT,
            coordinates=SemanticCoordinates(
                variant_name=_HAND_CASE_VARIANT,
                partition_name=_HAND_CASE_PARTITION,
            ),
        ),
        evidence_class=EvidenceClass.VALIDATION,
        executable=False,
        invalid_reason=_MISSING_CONFIGURATION_REASON,
        required_experiments=(),
    )


def _context(workspace_root: Path, cell: PlannedCell) -> ExecutionContext:
    return ExecutionContext(
        workspace_root=workspace_root,
        plan_digest=_PLAN_DIGEST,
        scientific_specification_digest=_SPECIFICATION,
        dependency_fingerprint=_DEPENDENCY,
        required_artifact_keys=(scientific_result_artifact_key(cell),),
        expected_seed_count=0,
    )


def _cell_context(workspace_root: Path) -> tuple[PlannedCell, ExecutionContext]:
    cell = _cell()
    return cell, _context(workspace_root, cell)


def _failing_executor(_cell: PlannedCell, _context: ExecutionContext) -> CellExecutionResult:
    raise RuntimeError("synthetic technical failure")


def test_run_cell_executes_and_writes_completion(tmp_path: Path) -> None:
    cell, context = _cell_context(tmp_path)
    outcome = runner.run_cell(cell, context, (), write_artifact_executor, overwrite=False)
    assert outcome.state is PublicExecutionState.COMPLETED
    assert outcome.reused is False
    completion = read_model(cell_completion_path(cell, tmp_path), CompletionRecord)
    assert completion.semantic_cell_key == cell.identity.semantic_cell_key
    assert completion.produced_artifact_keys == (scientific_result_artifact_key(cell),)
    assert completion.expected_seed_count == context.expected_seed_count
    assert completion.completed_seed_count == context.expected_seed_count
    assert len(completion.artifact_sha256_map) == 1


def test_run_cell_reuses_compatible_completion(tmp_path: Path) -> None:
    cell, context = _cell_context(tmp_path)
    _ = runner.run_cell(cell, context, (), write_artifact_executor, overwrite=False)
    outcome = runner.run_cell(cell, context, (), write_artifact_executor, overwrite=False)
    assert outcome.state is PublicExecutionState.COMPLETED
    assert outcome.reused is True


def test_run_cell_overwrite_recomputes(tmp_path: Path) -> None:
    cell, context = _cell_context(tmp_path)
    _ = runner.run_cell(cell, context, (), write_artifact_executor, overwrite=False)
    outcome = runner.run_cell(cell, context, (), write_artifact_executor, overwrite=True)
    assert outcome.state is PublicExecutionState.COMPLETED
    assert outcome.reused is False


def test_run_cell_reports_invalid_cell(tmp_path: Path) -> None:
    cell = _invalid_cell()
    context = _context(tmp_path, cell)
    outcome = runner.run_cell(cell, context, (), write_artifact_executor, overwrite=False)
    assert outcome.state is PublicExecutionState.INVALID
    assert outcome.reason == _MISSING_CONFIGURATION_REASON
    assert not cell_completion_path(cell, tmp_path).exists()


def test_run_cell_blocks_on_unready_dependency(tmp_path: Path) -> None:
    required = (ExperimentName.LEGACY_PARTITION_INCOHERENCE_CHECK,)
    cell = _cell(required=required)
    context = _context(tmp_path, cell)
    dependencies = (
        DependencyReadiness(experiment_name=required[0], state=PublicExecutionState.BLOCKED),
    )
    outcome = runner.run_cell(cell, context, dependencies, write_artifact_executor, overwrite=False)
    assert outcome.state is PublicExecutionState.BLOCKED
    assert outcome.reason == ReasonCode.UPSTREAM_EXPERIMENT_NOT_COMPLETED
    assert not cell_completion_path(cell, tmp_path).exists()


def test_run_cell_writes_failure_record_not_completion(tmp_path: Path) -> None:
    cell, context = _cell_context(tmp_path)
    outcome = runner.run_cell(cell, context, (), _failing_executor, overwrite=False)
    assert outcome.state is PublicExecutionState.FAILED
    assert outcome.reason == ReasonCode.TECHNICAL_EXECUTION_FAILURE
    assert not cell_completion_path(cell, tmp_path).exists()
    assert cell_failure_path(cell, tmp_path).exists()


def test_completion_is_incompatible_when_specification_changes(tmp_path: Path) -> None:
    cell, context = _cell_context(tmp_path)
    _ = runner.run_cell(cell, context, (), write_artifact_executor, overwrite=False)
    changed = context.model_copy(
        update={"scientific_specification_digest": SpecificationDigest("other")}
    )
    assert completion_is_compatible(cell, changed, cell_completion_path(cell, tmp_path)) is False


_EXPERIMENT_NAME = ExperimentName.LEGACY_PARTITION_INCOHERENCE_CHECK
_MIXED_STATUS_CELL_COUNT = 4


def _status_cell(executable: bool = True, required: tuple[ExperimentName, ...] = ()) -> PlannedCell:
    return PlannedCell(
        experiment_order=2,
        cell_ordinal=1,
        identity=SemanticCellIdentity(
            experiment_name=_EXPERIMENT_NAME,
            coordinates=SemanticCoordinates(gamma=1.5, variant_name=VariantCoordinate(q=0.1)),
        ),
        evidence_class=EvidenceClass.VALIDATION,
        executable=executable,
        invalid_reason=(None if executable else ReasonCode.DATA_VALIDATION_FAILURE),
        required_experiments=required,
    )


def _status_context(workspace_root: Path) -> ExecutionContext:
    return ExecutionContext(
        workspace_root=workspace_root,
        plan_digest=PlanDigest("plan-digest"),
        scientific_specification_digest=SpecificationDigest("spec-digest"),
        dependency_fingerprint=DependencyFingerprint("fingerprint"),
        required_artifact_keys=(ArtifactKey("scientific-result|legacy-cell"),),
        expected_seed_count=0,
    )


def _completed_record(cell: PlannedCell, context: ExecutionContext) -> CompletionRecord:
    return CompletionRecord(
        semantic_cell_key=cell.identity.semantic_cell_key,
        cell_plan_digest=PlanDigest(str(model_digest(cell))),
        scientific_specification_digest=context.scientific_specification_digest,
        dependency_fingerprint=context.dependency_fingerprint,
        required_artifact_keys=context.required_artifact_keys,
        produced_artifact_keys=(),
        artifact_sha256_map=(),
        completed_seed_count=context.expected_seed_count,
        expected_seed_count=context.expected_seed_count,
    )


def _write_raw(path: Path, payload: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    _ = path.write_text(payload, encoding="utf-8")


def test_inspect_cell_status_reports_invalid_cell() -> None:
    cell = _status_cell(executable=False)
    result = inspect_cell_status(cell, _status_context(Path("/nonexistent")), ())
    assert result.state is PublicExecutionState.INVALID
    assert result.reason == ReasonCode.DATA_VALIDATION_FAILURE


def test_inspect_cell_status_ready_without_artifacts(tmp_path: Path) -> None:
    cell = _status_cell()
    result = inspect_cell_status(cell, _status_context(tmp_path), ())
    assert result.state is PublicExecutionState.READY
    assert result.reason is None


def test_inspect_cell_status_blocked_missing_dependency_status() -> None:
    cell = _status_cell(required=(ExperimentName.LEGACY_PARTITION_INCOHERENCE_CHECK,))
    result = inspect_cell_status(cell, _status_context(Path("/nonexistent")), ())
    assert result.state is PublicExecutionState.BLOCKED
    assert result.reason == ReasonCode.MISSING_DEPENDENCY_STATUS


def test_inspect_cell_status_blocked_uncompleted_dependency() -> None:
    cell = _status_cell(required=(ExperimentName.LEGACY_PARTITION_INCOHERENCE_CHECK,))
    dependencies = (
        DependencyReadiness(
            experiment_name=ExperimentName.LEGACY_PARTITION_INCOHERENCE_CHECK,
            state=PublicExecutionState.READY,
        ),
    )
    result = inspect_cell_status(cell, _status_context(Path("/nonexistent")), dependencies)
    assert result.state is PublicExecutionState.BLOCKED
    assert result.reason == ReasonCode.UPSTREAM_EXPERIMENT_NOT_COMPLETED


def test_inspect_cell_status_completed_with_compatible_completion(tmp_path: Path) -> None:
    cell = _status_cell()
    context = _status_context(tmp_path)
    _ = atomic_write_model(cell_completion_path(cell, tmp_path), _completed_record(cell, context))
    _ = atomic_write_model(
        cell_artifact_index_path(cell, tmp_path), CellArtifactIndex(artifacts=())
    )
    result = inspect_cell_status(cell, context, ())
    assert result.state is PublicExecutionState.COMPLETED
    assert result.reason is None


def test_inspect_cell_status_blocked_by_stale_completion(tmp_path: Path) -> None:
    cell = _status_cell()
    _write_raw(cell_completion_path(cell, tmp_path), "{not valid completion json")
    result = inspect_cell_status(cell, _status_context(tmp_path), ())
    assert result.state is PublicExecutionState.BLOCKED
    assert result.reason == ReasonCode.STALE_OR_INCOMPATIBLE_COMPLETION


def test_inspect_cell_status_running_when_running_file_present(tmp_path: Path) -> None:
    cell = _status_cell()
    _write_raw(cell_running_path(cell, tmp_path), "running marker")
    result = inspect_cell_status(cell, _status_context(tmp_path), ())
    assert result.state is PublicExecutionState.RUNNING
    assert result.reason is None


def test_inspect_cell_status_failed_with_matching_failure(tmp_path: Path) -> None:
    cell = _status_cell()
    context = _status_context(tmp_path)
    record = FailureRecord(
        semantic_cell_key=cell.identity.semantic_cell_key,
        plan_digest=context.plan_digest,
        dependency_fingerprint=context.dependency_fingerprint,
        diagnostic=FailureDiagnostic(
            exception_class=ExceptionClassName("RuntimeError"),
            message=FailureMessage("boom"),
            traceback=TracebackText("boom"),
        ),
        execution_state=PublicExecutionState.FAILED,
    )
    _ = atomic_write_model(cell_failure_path(cell, tmp_path), record)
    result = inspect_cell_status(cell, context, ())
    assert result.state is PublicExecutionState.FAILED
    assert result.reason == ReasonCode.TECHNICAL_EXECUTION_FAILURE


def test_inspect_cell_status_invalid_with_data_validation_failure(tmp_path: Path) -> None:
    cell = _status_cell()
    context = _status_context(tmp_path)
    record = FailureRecord(
        semantic_cell_key=cell.identity.semantic_cell_key,
        plan_digest=context.plan_digest,
        dependency_fingerprint=context.dependency_fingerprint,
        diagnostic=FailureDiagnostic(
            exception_class=ExceptionClassName("InvalidProbabilityError"),
            message=FailureMessage("bad probability"),
            traceback=TracebackText("bad probability"),
        ),
        execution_state=PublicExecutionState.INVALID,
    )
    _ = atomic_write_model(cell_failure_path(cell, tmp_path), record)
    result = inspect_cell_status(cell, context, ())
    assert result.state is PublicExecutionState.INVALID
    assert result.reason == ReasonCode.DATA_VALIDATION_FAILURE


def test_inspect_cell_status_failed_with_invalid_failure_record(tmp_path: Path) -> None:
    cell = _status_cell()
    _write_raw(cell_failure_path(cell, tmp_path), "{invalid failure json")
    result = inspect_cell_status(cell, _status_context(tmp_path), ())
    assert result.state is PublicExecutionState.FAILED
    assert result.reason == ReasonCode.INVALID_FAILURE_RECORD


def test_inspect_cell_status_ready_when_failure_digest_mismatches(tmp_path: Path) -> None:
    cell = _status_cell()
    context = _status_context(tmp_path)
    stale = context.model_copy(update={"plan_digest": PlanDigest("different-plan")})
    record = FailureRecord(
        semantic_cell_key=cell.identity.semantic_cell_key,
        plan_digest=stale.plan_digest,
        dependency_fingerprint=context.dependency_fingerprint,
        diagnostic=FailureDiagnostic(
            exception_class=ExceptionClassName("RuntimeError"),
            message=FailureMessage("boom"),
            traceback=TracebackText("boom"),
        ),
        execution_state=PublicExecutionState.FAILED,
    )
    _ = atomic_write_model(cell_failure_path(cell, tmp_path), record)
    result = inspect_cell_status(cell, context, ())
    assert result.state is PublicExecutionState.READY
    assert result.reason is None


def test_aggregate_experiment_status_rejects_mismatched_count() -> None:
    statuses = (_cell_status(PublicExecutionState.READY),)
    with pytest.raises(ValueError, match="cell-status count does not match"):
        _ = aggregate_experiment_status(_EXPERIMENT_NAME, statuses, declared_cells=2)


def test_aggregate_experiment_status_invalid_when_zero_declared_cells() -> None:
    result = aggregate_experiment_status(_EXPERIMENT_NAME, (), declared_cells=0)
    assert result.state is PublicExecutionState.INVALID
    assert result.total_cells == 0


def test_aggregate_experiment_status_invalid_when_all_invalid() -> None:
    statuses = (_cell_status(PublicExecutionState.INVALID),)
    result = aggregate_experiment_status(_EXPERIMENT_NAME, statuses, declared_cells=1)
    assert result.state is PublicExecutionState.INVALID
    assert result.invalid_cells == 1


def test_aggregate_experiment_status_failed_takes_precedence() -> None:
    statuses = (
        _cell_status(PublicExecutionState.FAILED),
        _cell_status(PublicExecutionState.RUNNING),
    )
    result = aggregate_experiment_status(_EXPERIMENT_NAME, statuses, declared_cells=2)
    assert result.state is PublicExecutionState.FAILED


def test_aggregate_experiment_status_running_when_any_running() -> None:
    statuses = (
        _cell_status(PublicExecutionState.RUNNING),
        _cell_status(PublicExecutionState.READY),
    )
    result = aggregate_experiment_status(_EXPERIMENT_NAME, statuses, declared_cells=2)
    assert result.state is PublicExecutionState.RUNNING


def test_aggregate_experiment_status_blocked_when_any_blocked() -> None:
    statuses = (
        _cell_status(PublicExecutionState.BLOCKED),
        _cell_status(PublicExecutionState.READY),
    )
    result = aggregate_experiment_status(_EXPERIMENT_NAME, statuses, declared_cells=2)
    assert result.state is PublicExecutionState.BLOCKED


def test_aggregate_experiment_status_completed_when_all_terminal() -> None:
    statuses = (
        _cell_status(PublicExecutionState.COMPLETED),
        _cell_status(PublicExecutionState.INVALID),
    )
    result = aggregate_experiment_status(_EXPERIMENT_NAME, statuses, declared_cells=2)
    assert result.state is PublicExecutionState.COMPLETED
    assert result.completed_cells == 1
    assert result.invalid_cells == 1


def test_aggregate_experiment_status_ready_when_any_ready() -> None:
    statuses = (
        _cell_status(PublicExecutionState.READY),
        _cell_status(PublicExecutionState.NOT_STARTED),
    )
    result = aggregate_experiment_status(_EXPERIMENT_NAME, statuses, declared_cells=2)
    assert result.state is PublicExecutionState.READY


def test_aggregate_experiment_status_not_started_without_ready_cells() -> None:
    statuses = (_cell_status(PublicExecutionState.NOT_STARTED),)
    result = aggregate_experiment_status(_EXPERIMENT_NAME, statuses, declared_cells=1)
    assert result.state is PublicExecutionState.NOT_STARTED
    assert result.ready_cells == 0


def _cell_status(state: PublicExecutionState) -> CellStatus:
    return CellStatus(
        semantic_cell_key=SemanticCellKey("key"),
        state=state,
        reason=None,
    )


def test_aggregate_experiment_status_round_trips_counts() -> None:
    statuses = (
        _cell_status(PublicExecutionState.COMPLETED),
        _cell_status(PublicExecutionState.FAILED),
        _cell_status(PublicExecutionState.BLOCKED),
        _cell_status(PublicExecutionState.READY),
    )
    result = aggregate_experiment_status(
        _EXPERIMENT_NAME, statuses, declared_cells=_MIXED_STATUS_CELL_COUNT
    )
    assert isinstance(result, ExperimentStatus)
    assert result.experiment_name == _EXPERIMENT_NAME
    assert result.total_cells == _MIXED_STATUS_CELL_COUNT
    assert result.completed_cells == 1
    assert result.failed_cells == 1
    assert result.blocked_cells == 1
    assert result.ready_cells == 1


def test_experiment_status_validates_nonnegative_cell_counts() -> None:
    with pytest.raises(ValidationError, match="greater than or equal to 0"):
        _ = ExperimentStatus(
            experiment_name=_EXPERIMENT_NAME,
            state=PublicExecutionState.READY,
            total_cells=-1,
            completed_cells=0,
            invalid_cells=0,
            failed_cells=0,
            blocked_cells=0,
            running_cells=0,
            ready_cells=0,
        )
