from __future__ import annotations

import io
import os
import platform
import subprocess
import sys
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from pydantic import field_serializer, field_validator
from threadpoolctl import threadpool_info

from trajcert.config import PRODUCTION_CONFIG_PATH
from trajcert.exceptions import InvalidScientificDataError
from trajcert.experiments.failure_boundaries import FailureBoundaryAxis
from trajcert.paths import canonical_number_token, semantic_slug
from trajcert.storage import (
    atomic_write_bytes,
    atomic_write_model,
    canonical_model_bytes,
    file_digest,
    model_digest,
    read_model,
)
from trajcert.telemetry import log_detail, log_recovered
from trajcert.types import (
    AgeUnit,
    AnytimeConfidenceDelta,
    ArtifactKey,
    ArtifactType,
    BandCount,
    CaseIndex,
    ComparisonPairDisplay,
    CoordinateGrammar,
    CoordinateName,
    CoordinateToken,
    Count,
    DependencyAuthority,
    DependencyFingerprint,
    DigestHex,
    DomainModel,
    EnvironmentDigest,
    ExperimentName,
    ExperimentSlug,
    FailureBoundaryCoordinateDisplay,
    FailureBoundaryProbe,
    GammaCoordinate,
    GitArgument,
    GitCommit,
    GitOutput,
    GitWorkingTreeStatus,
    LawName,
    NamedComparison,
    PartitionName,
    Probability,
    RiskBudget,
    RiskOffset,
    RuntimePackage,
    RuntimePlatform,
    RuntimeProcessor,
    RuntimeThreadLibrary,
    RuntimeVersion,
    SeedIndex,
    SemanticCellKey,
    SensitivityBudget,
    SensitivityCoordinateMode,
    SensitivityOffset,
    SpecificationDigest,
    TelemetryEvent,
    VariantName,
)


class ComparisonPair(DomainModel):
    fine: PartitionName | None = None
    coarse: PartitionName | None = None
    named: NamedComparison | None = None

    @property
    def display(self) -> ComparisonPairDisplay:
        if self.named is not None:
            return ComparisonPairDisplay(self.named)
        return ComparisonPairDisplay(f"{self.fine}{CoordinateGrammar.COMPARISON_PAIR}{self.coarse}")


class SensitivityCoordinate(DomainModel):
    offset: SensitivityOffset

    @property
    def display(self) -> SensitivityCoordinateMode:
        return SensitivityCoordinateMode(f"{CoordinateGrammar.RHO_OFFSET_PREFIX}{self.offset}")


class FailureBoundaryCoordinate(DomainModel):
    axis: FailureBoundaryAxis
    level: FailureBoundaryProbe
    q1: Probability | None = None
    q0: Probability | None = None

    @property
    def display(self) -> FailureBoundaryCoordinateDisplay:
        axis = self.axis
        if axis is FailureBoundaryAxis.TERMINAL_SELECTION_ASYMMETRY:
            return FailureBoundaryCoordinateDisplay(
                f"{axis}{CoordinateGrammar.ASSIGNMENT}{CoordinateGrammar.TERMINAL_Q1_PREFIX}{self.q1}{CoordinateGrammar.TERMINAL_Q0_SEPARATOR}{self.q0}"
            )
        if axis is FailureBoundaryAxis.RISK_OFFSET:
            numeric = float(self.level)
            prefix = (
                CoordinateGrammar.NEGATIVE_PREFIX
                if numeric < 0.0
                else CoordinateGrammar.NONNEGATIVE_PREFIX
            )
            return FailureBoundaryCoordinateDisplay(
                f"{axis}{CoordinateGrammar.ASSIGNMENT}{prefix}{abs(numeric)}"
            )
        return FailureBoundaryCoordinateDisplay(f"{axis}{CoordinateGrammar.ASSIGNMENT}{self.level}")


class VariantCoordinate(DomainModel):
    q: RiskOffset | None = None
    hand_case_index: CaseIndex | None = None
    name: VariantName | None = None

    @property
    def display(self) -> VariantName:
        if self.q is not None:
            return VariantName(f"{CoordinateGrammar.LEGACY_Q_PREFIX}{self.q}")
        if self.hand_case_index is not None:
            return VariantName(f"{CoordinateGrammar.HAND_CASE_PREFIX}{self.hand_case_index:02d}")
        if self.name is None:
            raise ValueError("variant coordinate is missing its payload")
        return VariantName(self.name)


class SemanticCoordinates(DomainModel):
    synthetic_law_name: LawName | None = None
    partition_name: PartitionName | None = None
    comparison_pair_name: ComparisonPair | None = None
    rho: SensitivityBudget | None = None
    beta: RiskBudget | None = None
    delta: AnytimeConfidenceDelta | None = None
    gamma: GammaCoordinate | None = None
    pattern_mixture_c: Count | None = None
    failure_boundary_axis_and_level: FailureBoundaryCoordinate | None = None
    scaling_band_count: BandCount | None = None
    seed_index: SeedIndex | None = None
    sensitivity_coordinate: SensitivityCoordinate | None = None
    variant_name: VariantCoordinate | None = None
    censoring_horizon_seconds: AgeUnit | None = None

    @field_serializer("comparison_pair_name")
    def _serialize_comparison_pair(
        self, value: ComparisonPair | None
    ) -> ComparisonPairDisplay | None:
        return None if value is None else value.display

    @field_validator("comparison_pair_name", mode="before")
    @classmethod
    def _parse_comparison_pair(
        cls, value: ComparisonPair | ComparisonPairDisplay | None
    ) -> ComparisonPair | None:
        if value is None or isinstance(value, ComparisonPair):
            return value
        if CoordinateGrammar.COMPARISON_PAIR in value:
            fine, _, coarse = value.partition(CoordinateGrammar.COMPARISON_PAIR)
            return ComparisonPair(fine=PartitionName(fine), coarse=PartitionName(coarse))
        return ComparisonPair(named=NamedComparison(value))

    @field_serializer("sensitivity_coordinate")
    def _serialize_sensitivity_coordinate(
        self, value: SensitivityCoordinate | None
    ) -> SensitivityCoordinateMode | None:
        return None if value is None else value.display

    @field_validator("sensitivity_coordinate", mode="before")
    @classmethod
    def _parse_sensitivity_coordinate(
        cls, value: SensitivityCoordinate | SensitivityCoordinateMode | None
    ) -> SensitivityCoordinate | None:
        if value is None or isinstance(value, SensitivityCoordinate):
            return value
        prefix = CoordinateGrammar.RHO_OFFSET_PREFIX
        return SensitivityCoordinate(offset=float(value[len(prefix) :]))

    @field_serializer("failure_boundary_axis_and_level")
    def _serialize_failure_boundary(
        self, value: FailureBoundaryCoordinate | None
    ) -> FailureBoundaryCoordinateDisplay | None:
        return None if value is None else value.display

    @field_validator("failure_boundary_axis_and_level", mode="before")
    @classmethod
    def _parse_failure_boundary(
        cls, value: FailureBoundaryCoordinate | FailureBoundaryCoordinateDisplay | None
    ) -> FailureBoundaryCoordinate | None:
        if value is None or isinstance(value, FailureBoundaryCoordinate):
            return value
        text = value
        axis_text, separator, value_text = text.partition(CoordinateGrammar.ASSIGNMENT)
        if not separator:
            raise ValueError("invalid failure-boundary coordinate")
        return _failure_boundary_from_parts(
            FailureBoundaryAxis(axis_text), FailureBoundaryCoordinateDisplay(value_text)
        )

    @field_serializer("variant_name")
    def _serialize_variant(self, value: VariantCoordinate | None) -> VariantName | None:
        return None if value is None else value.display

    @field_validator("variant_name", mode="before")
    @classmethod
    def _parse_variant(
        cls, value: VariantCoordinate | VariantName | None
    ) -> VariantCoordinate | None:
        if value is None or isinstance(value, VariantCoordinate):
            return value
        text = value
        if text.startswith(CoordinateGrammar.LEGACY_Q_PREFIX):
            return VariantCoordinate(q=float(text.removeprefix(CoordinateGrammar.LEGACY_Q_PREFIX)))
        if text.startswith(CoordinateGrammar.HAND_CASE_PREFIX):
            return VariantCoordinate(
                hand_case_index=int(text[len(CoordinateGrammar.HAND_CASE_PREFIX) :])
            )
        return VariantCoordinate(name=VariantName(text))


class SemanticCellIdentity(DomainModel):
    experiment_name: ExperimentName
    coordinates: SemanticCoordinates

    @property
    def semantic_cell_key(self) -> SemanticCellKey:
        return SemanticCellKey(
            f"{self.experiment_name}::{canonical_model_bytes(self.coordinates).decode('utf-8')}"
        )

    @property
    def experiment_slug(self) -> ExperimentSlug:
        return ExperimentSlug(semantic_slug(self.experiment_name))

    @property
    def path_coordinates(self) -> tuple[tuple[CoordinateName, CoordinateToken], ...]:
        values: list[tuple[CoordinateName, CoordinateToken]] = []
        coordinates = self.coordinates
        for name, value in (
            (CoordinateName.LAW, coordinates.synthetic_law_name),
            (CoordinateName.PARTITION, coordinates.partition_name),
            (
                CoordinateName.COMPARISON,
                None
                if coordinates.comparison_pair_name is None
                else coordinates.comparison_pair_name.display,
            ),
            (
                CoordinateName.VARIANT,
                None if coordinates.variant_name is None else coordinates.variant_name.display,
            ),
        ):
            if value is not None:
                values.append((name, semantic_slug(value)))
        for name, value in (
            (CoordinateName.RHO, coordinates.rho),
            (CoordinateName.BETA, coordinates.beta),
            (CoordinateName.DELTA, coordinates.delta),
            (CoordinateName.GAMMA, coordinates.gamma),
            (CoordinateName.HORIZON, coordinates.censoring_horizon_seconds),
        ):
            if value is not None:
                values.append((name, canonical_number_token(value)))
        if coordinates.pattern_mixture_c is not None:
            values.append(
                (
                    CoordinateName.PATTERN_MIXTURE_C,
                    CoordinateToken(str(coordinates.pattern_mixture_c)),
                )
            )
        if coordinates.failure_boundary_axis_and_level is not None:
            values.append(
                (
                    CoordinateName.FAILURE_BOUNDARY,
                    semantic_slug(coordinates.failure_boundary_axis_and_level.display),
                )
            )
        if coordinates.scaling_band_count is not None:
            values.append(
                (
                    CoordinateName.BAND_COUNT,
                    CoordinateToken(str(coordinates.scaling_band_count)),
                )
            )
        if coordinates.seed_index is not None:
            values.append((CoordinateName.SEED_INDEX, CoordinateToken(str(coordinates.seed_index))))
        if coordinates.sensitivity_coordinate is not None:
            values.append(
                (
                    CoordinateName.SENSITIVITY,
                    semantic_slug(coordinates.sensitivity_coordinate.display),
                )
            )
        return tuple(values)


def _failure_boundary_from_parts(
    axis: FailureBoundaryAxis, value_text: FailureBoundaryCoordinateDisplay
) -> FailureBoundaryCoordinate:
    if axis is FailureBoundaryAxis.TERMINAL_SELECTION_ASYMMETRY:
        q1_text, sep, q0_text = value_text.partition(CoordinateGrammar.TERMINAL_Q0_SEPARATOR)
        if not sep or not q1_text.startswith(CoordinateGrammar.TERMINAL_Q1_PREFIX):
            raise ValueError("invalid terminal-selection coordinate")
        q1 = float(q1_text.removeprefix(CoordinateGrammar.TERMINAL_Q1_PREFIX))
        return FailureBoundaryCoordinate(axis=axis, level=q1, q1=q1, q0=float(q0_text))
    if axis is FailureBoundaryAxis.OPTIMIZER_NODE_BUDGET:
        return FailureBoundaryCoordinate(axis=axis, level=int(value_text))
    if axis in {
        FailureBoundaryAxis.MATURED_SAMPLE_SIZE,
        FailureBoundaryAxis.CERTIFICATION_SAMPLE_SIZE,
        FailureBoundaryAxis.COMPATIBLE_PATH_RESOLUTION,
    }:
        return FailureBoundaryCoordinate(axis=axis, level=int(value_text))
    if axis is FailureBoundaryAxis.PATH_RESOLUTION:
        return FailureBoundaryCoordinate(axis=axis, level=int(value_text))
    if axis is FailureBoundaryAxis.RISK_OFFSET:
        negative = value_text.startswith(CoordinateGrammar.NEGATIVE_PREFIX)
        prefix = (
            CoordinateGrammar.NEGATIVE_PREFIX if negative else CoordinateGrammar.NONNEGATIVE_PREFIX
        )
        numeric = float(value_text.removeprefix(prefix))
        return FailureBoundaryCoordinate(axis=axis, level=-numeric if negative else numeric)
    return FailureBoundaryCoordinate(axis=axis, level=float(value_text))


class ParentArtifactIdentity(DomainModel):
    artifact_key: ArtifactKey
    scientific_content_digest: DigestHex


class DependencyMaterial(DomainModel):
    artifact_type: ArtifactType
    semantic_cell: SemanticCellIdentity
    scientific_specification_digest: SpecificationDigest
    environment_dependency_digest: EnvironmentDigest
    parents: tuple[ParentArtifactIdentity, ...]


def dependency_fingerprint(material: DependencyMaterial) -> DependencyFingerprint:
    return DependencyFingerprint(sha256(canonical_model_bytes(material)).hexdigest())


LOCK_PATH = Path(DependencyAuthority.REQUIREMENTS_LOCK)


class RuntimeDependency(DomainModel):
    name: RuntimePackage
    version: RuntimeVersion


class ExecutionEnvironment(DomainModel):
    source_sha256: DigestHex
    scientific_source_sha256: DigestHex
    lock_sha256: DigestHex
    python_version: RuntimeVersion
    platform: RuntimePlatform
    dependencies: tuple[RuntimeDependency, ...]


class ExecutionProvenance(DomainModel):
    environment: ExecutionEnvironment
    configuration_sha256: DigestHex
    git_head: GitCommit | None
    git_status: GitWorkingTreeStatus | None
    processor: RuntimeProcessor
    logical_cpus: Count
    memory_bytes: Count | None
    thread_pools: tuple[ThreadPool, ...]
    worker_limit: Count | None


class ThreadPool(DomainModel):
    library: RuntimeThreadLibrary
    threads: Count | None
    version: RuntimeVersion | None
    library_path: Path


def source_archive(source_root: Path, *, include_reporting: bool = True) -> bytes:
    paths = tuple(
        path
        for path in sorted(source_root.rglob("*.py"))
        if include_reporting or path.relative_to(source_root).parts[0] != "reporting"
    )
    if not paths:
        raise InvalidScientificDataError("scientific source tree is missing")
    output = io.BytesIO()
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        for path in paths:
            info = ZipInfo(str(Path("trajcert") / path.relative_to(source_root)))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes())
    return output.getvalue()


def scientific_archive(source_bytes: bytes) -> bytes:
    output = io.BytesIO()
    with (
        ZipFile(io.BytesIO(source_bytes)) as source,
        ZipFile(output, "w", compression=ZIP_DEFLATED) as archive,
    ):
        for item in source.infolist():
            if not item.filename.startswith("trajcert/reporting/"):
                archive.writestr(item, source.read(item))
    return output.getvalue()


def execution_environment(
    workspace_root: Path, source_bytes: bytes, scientific_source_bytes: bytes | None = None
) -> ExecutionEnvironment:
    lock = workspace_root / LOCK_PATH
    if not lock.is_file():
        raise InvalidScientificDataError("requirements.lock is required for execution provenance")
    return ExecutionEnvironment(
        source_sha256=DigestHex(sha256(source_bytes).hexdigest()),
        scientific_source_sha256=DigestHex(
            sha256(
                source_bytes if scientific_source_bytes is None else scientific_source_bytes
            ).hexdigest()
        ),
        lock_sha256=file_digest(lock),
        python_version=RuntimeVersion(sys.version),
        platform=RuntimePlatform(platform.platform()),
        dependencies=tuple(
            RuntimeDependency(name=name, version=RuntimeVersion(version(name)))
            for name in RuntimePackage
        ),
    )


def environment_fingerprint(
    environment: ExecutionEnvironment, *, include_reporting: bool = False
) -> EnvironmentDigest:
    material = environment
    if not include_reporting:
        material = environment.model_copy(
            update={"source_sha256": environment.scientific_source_sha256}
        )
    return EnvironmentDigest(model_digest(material))


def current_execution_environment(workspace_root: Path) -> tuple[ExecutionEnvironment, bytes]:
    source_root = Path(__file__).resolve().parent
    source_bytes = source_archive(source_root)
    scientific_source_bytes = scientific_archive(source_bytes)
    return execution_environment(
        workspace_root, source_bytes, scientific_source_bytes
    ), source_bytes


def _git_output(workspace_root: Path, *arguments: GitArgument) -> GitOutput | None:
    log_detail(TelemetryEvent.EXTERNAL_COMMAND_STARTED, workspace_root)
    result = subprocess.run(
        ["git", "-C", str(workspace_root), *arguments],
        capture_output=True,
        text=True,
        check=False,
    )
    return GitOutput(result.stdout.strip()) if result.returncode == 0 else None


def persist_execution_provenance(
    workspace_root: Path,
    environment: ExecutionEnvironment,
    source_bytes: bytes,
    worker_limit: Count | None = None,
) -> DigestHex:
    if sha256(source_bytes).hexdigest() != environment.source_sha256:
        raise InvalidScientificDataError("source snapshot does not match execution environment")
    if sha256(scientific_archive(source_bytes)).hexdigest() != environment.scientific_source_sha256:
        raise InvalidScientificDataError("scientific source digest does not match source snapshot")
    config_path = workspace_root / PRODUCTION_CONFIG_PATH
    if not config_path.is_file():
        raise InvalidScientificDataError("configuration is required for execution provenance")
    source_root = Path(__file__).resolve().parent
    head = _git_output(source_root, GitArgument.REV_PARSE, GitArgument.HEAD)
    status = _git_output(
        source_root,
        GitArgument.STATUS,
        GitArgument.PORCELAIN,
        GitArgument.ALL_UNTRACKED,
    )
    record = ExecutionProvenance(
        environment=environment,
        configuration_sha256=file_digest(config_path),
        git_head=None if head is None else GitCommit(head),
        git_status=None if status is None else GitWorkingTreeStatus(status),
        processor=_processor_name(),
        logical_cpus=os.cpu_count() or 1,
        memory_bytes=_physical_memory_bytes(),
        thread_pools=tuple(
            ThreadPool(
                library=RuntimeThreadLibrary(item["prefix"]),
                threads=item["num_threads"],
                version=(None if item["version"] is None else RuntimeVersion(item["version"])),
                library_path=Path(item["filepath"]),
            )
            for item in threadpool_info()
        ),
        worker_limit=worker_limit,
    )
    root = workspace_root / "outputs" / "provenance"
    source_digest = atomic_write_bytes(
        root / f"source-{environment.source_sha256}.zip", source_bytes
    )
    config_digest = atomic_write_bytes(
        root / f"config-{record.configuration_sha256}.yaml", config_path.read_bytes()
    )
    lock_digest = atomic_write_bytes(
        root / f"lock-{environment.lock_sha256}.txt", (workspace_root / LOCK_PATH).read_bytes()
    )
    if (
        source_digest != environment.source_sha256
        or config_digest != record.configuration_sha256
        or lock_digest != environment.lock_sha256
    ):
        raise InvalidScientificDataError("execution inputs changed while being snapshotted")
    digest = model_digest(record)
    _ = atomic_write_model(root / f"execution-{digest}.json", record)
    return digest


def _processor_name() -> RuntimeProcessor:
    cpuinfo = Path("/proc/cpuinfo")
    try:
        if cpuinfo.is_file():
            for line in cpuinfo.read_text(encoding="utf-8").splitlines():
                key, separator, value = line.partition(":")
                if separator and key.strip() == "model name":
                    return RuntimeProcessor(value.strip())
    except OSError as exc:
        log_recovered(TelemetryEvent.HOST_PROPERTY_UNAVAILABLE, exc)
    return RuntimeProcessor(platform.processor() or platform.machine())


def _physical_memory_bytes() -> Count | None:
    try:
        page_size = os.sysconf("SC_PAGE_SIZE")
        page_count = os.sysconf("SC_PHYS_PAGES")
    except (AttributeError, OSError, ValueError) as exc:
        log_recovered(TelemetryEvent.HOST_PROPERTY_UNAVAILABLE, exc)
        return None
    total = page_size * page_count
    return total if total > 0 else None


def verify_execution_provenance(
    workspace_root: Path, digest: DigestHex, environment_digest: EnvironmentDigest | None = None
) -> bool:
    root = workspace_root / "outputs" / "provenance"
    record_path = root / f"execution-{digest}.json"
    record = read_model(record_path, ExecutionProvenance)
    return (
        file_digest(record_path) == digest
        and (
            environment_digest is None
            or environment_digest
            in (
                environment_fingerprint(record.environment),
                environment_fingerprint(record.environment, include_reporting=True),
            )
        )
        and file_digest(workspace_root / PRODUCTION_CONFIG_PATH) == record.configuration_sha256
        and file_digest(workspace_root / LOCK_PATH) == record.environment.lock_sha256
        and file_digest(root / f"source-{record.environment.source_sha256}.zip")
        == record.environment.source_sha256
        and file_digest(root / f"config-{record.configuration_sha256}.yaml")
        == record.configuration_sha256
        and file_digest(root / f"lock-{record.environment.lock_sha256}.txt")
        == record.environment.lock_sha256
    )
