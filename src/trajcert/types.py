from __future__ import annotations

import sys
from collections.abc import Mapping
from datetime import datetime
from enum import IntEnum, StrEnum
from math import log
from typing import Annotated, ClassVar, Final, NewType

import numpy as np
from numpy.typing import NDArray
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    GetCoreSchemaHandler,
    JsonValue,
    StrictFloat,
    StrictInt,
)
from pydantic_core import core_schema

"""Semantic aliases for open-ended identifiers and external text boundaries.

These values are intentionally distinct ``NewType`` contracts rather than enums:
their values are generated from data, user input, or serialized artifacts and are
therefore not a closed vocabulary.
"""

ArtifactFileName = NewType("ArtifactFileName", str)
ArtifactKey = NewType("ArtifactKey", str)
ComparisonPairDisplay = NewType("ComparisonPairDisplay", str)
ConfigAgreementTolerance = NewType("ConfigAgreementTolerance", float)


class ActionChannel(StrEnum):
    AUTOMATIC = "automatic-action"
    HAND_CASE = "hand-case-action"


class CoordinateName(StrEnum):
    LAW = "law"
    PARTITION = "partition"
    COMPARISON = "comparison"
    VARIANT = "variant"
    RHO = "rho"
    BETA = "beta"
    DELTA = "delta"
    GAMMA = "gamma"
    HORIZON = "horizon"
    PATTERN_MIXTURE_C = "pattern-mixture-c"
    FAILURE_BOUNDARY = "failure-boundary"
    BAND_COUNT = "k"
    SEED_INDEX = "seed-index"
    SENSITIVITY = "sensitivity"


class ArtifactType(StrEnum):
    SCIENTIFIC_RESULT = "scientific-result"


CoordinateToken = NewType("CoordinateToken", str)
ClientId = NewType("ClientId", str)
CliArgumentValue = NewType("CliArgumentValue", str)
CliOutputLine = NewType("CliOutputLine", str)
CliUsageMessage = NewType("CliUsageMessage", str)
ColumnName = NewType("ColumnName", str)
CanonicalJson = NewType("CanonicalJson", str)
RenderedCell = NewType("RenderedCell", str)


class LogFormat(StrEnum):
    TIMESTAMP = "%Y-%m-%dT%H:%M:%S"
    RECORD = "%(asctime)s %(levelname)s pid=%(process)d %(message)s"


ConfigFieldPath = NewType("ConfigFieldPath", str)
FacetLabel = NewType("FacetLabel", str)
DependencyFingerprint = NewType("DependencyFingerprint", str)
DecimalCoefficient = NewType("DecimalCoefficient", str)
DecimalDigits = NewType("DecimalDigits", str)
DigestHex = NewType("DigestHex", str)
EnvironmentDigest = NewType("EnvironmentDigest", str)
EpochId = NewType("EpochId", str)
ExperimentSlug = NewType("ExperimentSlug", str)
EventId = NewType("EventId", str)
FailureBoundaryCoordinateDisplay = NewType("FailureBoundaryCoordinateDisplay", str)
FailureBoundaryLevel = NewType("FailureBoundaryLevel", str)
FailureMessage = NewType("FailureMessage", str)
FigureTitle = NewType("FigureTitle", str)
ExceptionClassName = NewType("ExceptionClassName", str)
TracebackText = NewType("TracebackText", str)
LawName = NewType("LawName", str)


MethodDisplayName = NewType("MethodDisplayName", str)


class NamedComparison(StrEnum):
    SAME_ENDPOINT_TIMING = (
        "Same endpoint without timing information|Same endpoint with timing information"
    )


PartitionName = NewType("PartitionName", str)
PlanDigest = NewType("PlanDigest", str)
SemanticCellKey = NewType("SemanticCellKey", str)
SensitivityCoordinateMode = NewType("SensitivityCoordinateMode", str)
SerializedConfigJson = NewType("SerializedConfigJson", str)
TelemetryLabel = NewType("TelemetryLabel", str)
TimestampSeconds = NewType("TimestampSeconds", float)
LogIntervalSeconds = NewType("LogIntervalSeconds", float)
SeedNamespace = NewType("SeedNamespace", str)
SemanticComparisonKey = NewType("SemanticComparisonKey", str)
ScientificInterpretation = NewType("ScientificInterpretation", str)
GitCommit = NewType("GitCommit", str)


class GitArgument(StrEnum):
    REV_PARSE = "rev-parse"
    HEAD = "HEAD"
    STATUS = "status"
    PORCELAIN = "--porcelain=v1"
    ALL_UNTRACKED = "--untracked-files=all"


GitOutput = NewType("GitOutput", str)
GitWorkingTreeStatus = NewType("GitWorkingTreeStatus", str)
RuntimeVersion = NewType("RuntimeVersion", str)
RuntimePlatform = NewType("RuntimePlatform", str)
RuntimeProcessor = NewType("RuntimeProcessor", str)
RuntimeThreadLibrary = NewType("RuntimeThreadLibrary", str)


class RuntimePackage(StrEnum):
    NUMPY = "numpy"
    SCIPY = "scipy"
    MPMATH = "mpmath"
    PYTHON_FLINT = "python-flint"
    PYDANTIC = "pydantic"
    PYDANTIC_CORE = "pydantic-core"
    PYARROW = "pyarrow"
    PYYAML = "PyYAML"
    MATPLOTLIB = "matplotlib"
    PILLOW = "pillow"
    POLARS = "polars"
    THREADPOOLCTL = "threadpoolctl"
    PSUTIL = "psutil"


class ManuscriptName(StrEnum):
    THEOREM_VALIDATION_SUMMARY = "theorem_validation"
    SOLVER_ORACLE_VALIDATION = "solver_oracle_validation"
    PARTITION_TIMING_RESULTS = "partition_timing_results"
    COMPATIBILITY_SAFETY = "compatibility_safety"
    ANYTIME_COVERAGE = "anytime_coverage"
    RHO_UTILITY = "rho_utility"
    FAILURE_BOUNDARIES = "failure_boundaries"
    COMPUTATIONAL_SCALING = "computational_scaling"
    FIGURE_PARTITION_COHERENCE = "figure_01_partition_coherence"
    FIGURE_TIMING_VALUE = "figure_02_exact_timing_value"
    FIGURE_INFORMATION_PROFILE = "figure_03_information_profile_safety_corridor"
    FIGURE_ANYTIME_PATHS = "figure_04_anytime_certificates"
    FIGURE_ANYTIME_COVERAGE = "figure_05_anytime_stress_validity"
    FIGURE_RHO_SENSITIVITY = "figure_06_rho_sensitivity"
    FIGURE_FAILURE_BOUNDARIES = "figure_07_failure_boundary_atlas"
    FIGURE_COMPUTATIONAL_SCALING = "figure_08_computational_scaling"
    CERTIFICATION_POWER = "certification_power"
    CERTIFICATION_POWER_SUMMARY = "certification_power_summary"
    TRAJECTORY_DECISION_VALUE = "trajectory_decision_value"
    FIGURE_CERTIFICATION_POWER = "figure_09_certification_power"


SpecificationDigest = NewType("SpecificationDigest", str)
VariantName = NewType("VariantName", str)
UnitFloat = Annotated[StrictFloat, Field(ge=0.0, le=1.0, allow_inf_nan=False)]
OpenUnitFloat = Annotated[StrictFloat, Field(gt=0.0, lt=1.0, allow_inf_nan=False)]
PositiveFloat = Annotated[StrictFloat, Field(gt=0.0, allow_inf_nan=False)]
NonNegativeFloat = Annotated[StrictFloat, Field(ge=0.0, allow_inf_nan=False)]
FiniteFloat = Annotated[StrictFloat, Field(allow_inf_nan=False)]
GammaSensitivity = Annotated[StrictFloat, Field(ge=1.0, allow_inf_nan=False)]
PositiveInt = Annotated[StrictInt, Field(gt=0)]
NonNegativeInt = Annotated[StrictInt, Field(ge=0)]
BandCount = PositiveInt
BandIndex = PositiveInt
BatchIndex = NonNegativeInt
BatchSize = PositiveInt
CaseIndex = NonNegativeInt
CategoryIndex = NonNegativeInt
Count = NonNegativeInt
IterationCount = NonNegativeInt
SeedCount = NonNegativeInt
SeedIndex = NonNegativeInt
SeedValue = NonNegativeInt
EntropyValue = NonNegativeFloat
InformationCurvature = FiniteFloat
InformationDerivative = Annotated[StrictFloat, Field()]
InformationNats = NonNegativeFloat
InformationResidual = FiniteFloat
Mass = UnitFloat
Probability = UnitFloat
RiskBudget = UnitFloat
RiskValue = UnitFloat
SensitivityBudget = UnitFloat
SlopeValue = FiniteFloat
TerminalHorizon = PositiveFloat
ToleranceValue = PositiveFloat

AbsoluteError = NonNegativeFloat
AbsoluteTightening = FiniteFloat
AcceptanceUpperLimit = UnitFloat
AgeUnit = NonNegativeFloat
AnytimeConfidenceDelta = OpenUnitFloat
ArbEndpointValue = FiniteFloat
ArbitraryPrecisionBits = NonNegativeInt
CoefficientValue = FiniteFloat
ConfidenceLevel = OpenUnitFloat
ConvergenceGap = NonNegativeFloat
CriticalZScore = FiniteFloat
EventCount = PositiveInt
EventIndex = NonNegativeInt
EventIndexWidth = PositiveInt
FixedNotationExponent = Annotated[StrictInt, Field()]
GammaCoordinate = FiniteFloat
GradientNorm = NonNegativeFloat
GridPointCount = PositiveInt
HeapSequenceNumber = NonNegativeInt
SearchPredicate = bool
HazardProbability = OpenUnitFloat
InequalityMargin = FiniteFloat
InterceptValue = FiniteFloat
IterationBudget = PositiveInt
LawCount = PositiveInt
MedianCount = NonNegativeFloat
MedianEventCount = NonNegativeFloat
MemoryMebibytes = NonNegativeFloat
NanosecondsPerMillisecond = PositiveFloat
NanosecondsPerSecond = PositiveFloat
ObjectiveValue = FiniteFloat
OracleDigits = PositiveInt
OrderedConfigValue = FiniteFloat | PositiveInt
Ordinal = PositiveInt
OuterMaxNodes = NonNegativeInt
PathCoordinateValue = FiniteFloat
PlotValue = FiniteFloat
PixelCount = PositiveInt
FigureMargin = PositiveFloat
PanelCount = PositiveInt
PanelGap = PositiveFloat
PanelGapExtra = NonNegativeFloat
SeriesPosition = NonNegativeInt
AxisPaddingFraction = OpenUnitFloat
GridColumnCount = PositiveInt
ProvenSearchBound = FiniteFloat
RefinementCandidateCount = PositiveInt
RefinementStepCount = PositiveInt
RelativeUnresolvedGain = FiniteFloat
RepetitionCount = PositiveInt
RhoValueCount = PositiveInt
RoundoffUlpCount = PositiveFloat
RiskOffset = FiniteFloat
RuntimeMilliseconds = NonNegativeFloat
RuntimeNanoseconds = NonNegativeInt
RuntimeSeconds = NonNegativeFloat
SensitivityOffset = NonNegativeFloat
SensitivityProbeBudget = FiniteFloat
SignificanceLevel = OpenUnitFloat
SurvivingBoxCount = NonNegativeInt
TimingContrast = NonNegativeFloat
VisitedNodeCount = NonNegativeInt
StreamCount = PositiveInt
WarmupRepetitionCount = NonNegativeInt

CoverageStressCaseName = NewType("CoverageStressCaseName", str)
PowerScenarioName = NewType("PowerScenarioName", str)

BINARY_MAX_INFORMATION_NATS: Final[InformationNats] = log(2.0)
ENTROPY_MAXIMIZING_PROBABILITY: Final[Probability] = 0.5

FailureBoundaryProbe = (
    Probability
    | TimingContrast
    | InformationNats
    | RiskOffset
    | BandCount
    | EventCount
    | OuterMaxNodes
)

# CSV and TeX serialization accept JSON-like scalar cells at the rendering boundary.
type TabularCellValue = None | bool | int | float | str
TableRow = Mapping[ColumnName, TabularCellValue]
type JsonObject = Mapping[str, JsonValue]


class NDArrayFloat64Annotation:
    @classmethod
    def __get_pydantic_core_schema__(
        cls, source_type: type[object], handler: GetCoreSchemaHandler
    ) -> core_schema.CoreSchema:
        _ = source_type
        _ = handler
        return core_schema.no_info_after_validator_function(
            cls.validate,
            core_schema.any_schema(),
            serialization=core_schema.plain_serializer_function_ser_schema(
                cls.serialize,
                return_schema=core_schema.list_schema(core_schema.float_schema()),
            ),
        )

    @classmethod
    def validate(cls, value: object) -> NDArray[np.float64]:
        if not isinstance(value, np.ndarray):
            raise ValueError("scientific vectors must be NumPy arrays")
        return value.astype(np.float64)

    @classmethod
    def serialize(cls, value: Vector) -> list[float]:
        return value.tolist()


Vector = Annotated[np.ndarray[tuple[int], np.dtype[np.float64]], NDArrayFloat64Annotation]


def mass_tuple(values: Vector) -> tuple[Mass, ...]:
    return tuple(values.tolist())


class DomainModel(BaseModel):
    model_config: ClassVar[ConfigDict] = ConfigDict(
        extra="forbid", frozen=True, validate_default=True, allow_inf_nan=False
    )


class ScientificState(StrEnum):
    CERTIFIED = "CERTIFIED"
    UNCERTIFIED = "UNCERTIFIED"
    MODEL_INCOMPATIBLE = "MODEL_INCOMPATIBLE"
    INTRINSICALLY_UNCERTIFIABLE = "INTRINSICALLY_UNCERTIFIABLE"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"


class PublicExecutionState(StrEnum):
    NOT_STARTED = "NOT_STARTED"
    BLOCKED = "BLOCKED"
    READY = "READY"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    INVALID = "INVALID"


class ReasonCode(StrEnum):
    DEGENERATE_SAFETY_INTERVAL = "DEGENERATE_SAFETY_INTERVAL"
    NO_RESOLVED_MASS = "NO_RESOLVED_MASS"
    DATA_VALIDATION_FAILURE = "DATA_VALIDATION_FAILURE"
    TECHNICAL_EXECUTION_FAILURE = "TECHNICAL_EXECUTION_FAILURE"
    MISSING_DEPENDENCY_STATUS = "MISSING_DEPENDENCY_STATUS"
    UPSTREAM_EXPERIMENT_NOT_COMPLETED = "UPSTREAM_EXPERIMENT_NOT_COMPLETED"
    STALE_OR_INCOMPATIBLE_COMPLETION = "STALE_OR_INCOMPATIBLE_COMPLETION"
    INVALID_FAILURE_RECORD = "INVALID_FAILURE_RECORD"
    CURRENT_EXECUTION_CONTEXT_UNAVAILABLE = "CURRENT_EXECUTION_CONTEXT_UNAVAILABLE"


class PlatformName(StrEnum):
    WIN32 = "win32"
    LINUX = "linux"
    DARWIN = "darwin"


UnknownPlatformName = NewType("UnknownPlatformName", str)


class NumericSign(StrEnum):
    NEGATIVE = "-"
    NON_NEGATIVE = ""


class ToleranceName(StrEnum):
    ROOT_ABSOLUTE = "root_atol"
    IDENTITY_ABSOLUTE = "identity_atol"


class SearchPhase(StrEnum):
    PROJECTION = "projection_search"
    COMPATIBILITY = "compatibility_search"
    INTRINSIC = "intrinsic_search"


class BatchPhasePrefix(StrEnum):
    COVERAGE_STRESS = "coverage_stress_batch"
    CERTIFICATION_POWER = "certification_power_batch"


TelemetryPhase = SearchPhase | TelemetryLabel


def batch_phase(prefix: BatchPhasePrefix, batch_index: BatchIndex) -> TelemetryPhase:
    return TelemetryLabel(f"{prefix}_{batch_index}")


Platform = PlatformName | UnknownPlatformName


def current_platform() -> Platform:
    if sys.platform in set(PlatformName):
        return PlatformName(sys.platform)
    return UnknownPlatformName(sys.platform)


class ConfigFile(StrEnum):
    PRODUCTION = "configs/trajcert.yaml"
    SMOKE_OVERRIDES = "configs/smoke.yaml"


class ConfigurationSchemaVersion(IntEnum):
    V1 = 1


class SeedMaterialGrammar(StrEnum):
    PREFIX = "TrajCert"
    FIELD_SEPARATOR = "|"


class DependencyAuthority(StrEnum):
    REQUIREMENTS_LOCK = "requirements.lock"


class CoordinateGrammar(StrEnum):
    ASSIGNMENT = "="
    COMPARISON_PAIR = " -> "
    HAND_CASE_PREFIX = "hand-case-"
    LEGACY_Q_PREFIX = "q="
    RHO_OFFSET_PREFIX = "rho-offset="
    TERMINAL_Q1_PREFIX = "q1:"
    TERMINAL_Q0_SEPARATOR = ",q0:"
    NEGATIVE_PREFIX = "negative-"
    NONNEGATIVE_PREFIX = "nonnegative-"


class EvidenceFamilyLabel(StrEnum):
    FIGURE_ONE_POPULATION = "Figure 1 population"
    FIGURE_ONE_SAME_ENDPOINT = "Figure 1 same-endpoint"


class PartitionLabel(StrEnum):
    ENDPOINT_ONLY = "Endpoint-only partition"


class TelemetryLoggerName(StrEnum):
    TRAJCERT = "trajcert"


class WorkflowName(StrEnum):
    DOCTOR = "doctor"
    PREPROCESS = "preprocess"
    PLAN = "plan"
    SMOKE = "smoke"
    RUN_EXPERIMENT = "run_experiment"
    EXPERIMENT_STATUS = "experiment_status"
    REPORT = "report"


class TelemetryEvent(StrEnum):
    CONFIGURATION_LOADED = "configuration_loaded"
    CONFIGURATION_OVERRIDES_APPLIED = "configuration_overrides_applied"
    ARTIFACT_SAVED = "artifact_saved"
    ARTIFACT_LOADED = "artifact_loaded"
    EXTERNAL_COMMAND_STARTED = "external_command_started"
    PLAN_BUILT = "plan_built"
    DATASET_INTEGRITY_VERIFIED = "dataset_integrity_verified"
    PREPROCESSING_REUSED = "preprocessing_reused"
    PREPROCESSING_STALE = "preprocessing_stale"
    SMOKE_COMPLETED = "smoke_completed"
    CELL_REUSED = "cell_reused"
    CELL_BLOCKED = "cell_blocked"
    CELL_NOT_EXECUTABLE = "cell_not_executable"
    CELL_COMPLETED = "cell_completed"
    CELL_INVALID = "cell_invalid"
    CELL_FAILED = "cell_failed"
    CELL_CONTEXT_UNAVAILABLE = "cell_context_unavailable"
    COMPLETION_INCOMPATIBLE = "completion_incompatible"
    FAILURE_RECORD_UNREADABLE = "failure_record_unreadable"
    CHECKPOINT_UNREADABLE = "checkpoint_unreadable"
    PARALLEL_POOL_STARTED = "parallel_pool_started"
    SOURCE_DATA_WRITTEN = "source_data_written"
    TABLE_RENDERED = "table_rendered"
    FIGURE_RENDERED = "figure_rendered"
    REPORT_REUSED = "report_reused"
    REPORT_EXPORTED = "report_exported"
    COMPARATOR_NUMERICALLY_UNSTABLE = "comparator_numerically_unstable"
    CONFIDENCE_SEQUENCE_VIOLATED = "confidence_sequence_violated"
    PROJECTION_SEARCH_FALLBACK = "projection_search_fallback"
    SCALING_WORKER_FAILED = "scaling_worker_failed"
    HOST_PROPERTY_UNAVAILABLE = "host_property_unavailable"
    NAME_NOT_REGISTERED = "name_not_registered"
    PRESENTATION_FALLBACK = "presentation_fallback"
    COMMAND_ERROR = "command_error"


class TelemetryFallbackLabel(StrEnum):
    UNKNOWN_CELL = "unknown"


class EvidenceClass(StrEnum):
    VALIDATION = "VALIDATION"
    CONFIRMATORY = "CONFIRMATORY"
    ABLATION = "ABLATION"
    ROBUSTNESS = "ROBUSTNESS"
    FAILURE_BOUNDARY = "FAILURE_BOUNDARY"
    DIAGNOSTIC = "DIAGNOSTIC"


class ExperimentName(StrEnum):
    LEGACY_PARTITION_INCOHERENCE_CHECK = "Legacy Partition Incoherence Check"
    PATH_INFORMATION_DECOMPOSITION = "Path Information Decomposition"
    INFORMATION_PROFILE_CONVEXITY = "Information Profile Convexity"
    MINIMUM_COMPATIBILITY_IDENTITY = "Minimum Compatibility Identity"
    SHARP_SET_CONSTRUCTIVE_IDENTITY = "Sharp-Set Constructive Identity"
    REFINEMENT_DOMINANCE_IDENTITY = "Refinement Dominance Identity"
    STRICT_TIMING_GAIN_IDENTITY = "Strict Timing-Gain Identity"
    SAFETY_BOUNDARY_IDENTITY = "Safety-Boundary Identity"
    ENDPOINT_SPECIAL_CASE_IDENTITY = "Endpoint Special-Case Identity"
    ANYTIME_PROJECTION_PROOF_CHECK = "Anytime Projection Proof Check"
    POPULATION_COMPLEXITY_PROOF_CHECK = "Population Complexity Proof Check"
    PRODUCTION_SOLVER_VS_INDEPENDENT_ORACLE = "Production Solver vs Independent Oracle"
    CALLBACK_MODEL_REDUCTION_FALSIFICATION = "Callback-Model Reduction Falsification"
    GENERIC_INFORMATION_OPTIMIZATION_REDUCTION = "Generic Information-Optimization Reduction"
    PARTITION_COHERENCE = "Partition Coherence"
    SAME_ENDPOINT_DIFFERENT_TIMING = "Same Endpoint, Different Timing"
    STRICT_TIMING_GAIN = "Strict Timing Gain"
    COMPATIBILITY_FLOOR_BEHAVIOR = "Compatibility Floor Behavior"
    SHARPNESS_AGAINST_GENERIC_ORACLE = "Sharpness Against Generic Oracle"
    SAFETY_AND_INTRINSIC_IMPOSSIBILITY = "Safety and Intrinsic Impossibility"
    ANYTIME_IMPLEMENTATION_HAND_CASES = "Anytime Implementation Hand Cases"
    ANYTIME_COVERAGE_STRESS = "Anytime Coverage Stress"
    ANYTIME_CERTIFICATION_POWER = "Anytime Certification Power"
    POPULATION_SENSITIVITY_UTILITY = "Population Sensitivity Utility"
    TRAJECTORY_DECISION_VALUE = "Trajectory Decision Value"
    FAILURE_BOUNDARY_ATLAS = "Failure Boundary Atlas"
    REAL_TRAJECTORY_VALIDATION = "Real-Trajectory Validation"
    FOREIGN_INFORMATION_NEGATIVE_CONTROL = "Foreign-Information Negative Control"
    COMPUTATIONAL_SCALING = "Computational Scaling"
    STATISTICAL_SYNTHESIS = "Statistical Synthesis"


class NumericStatus(StrEnum):
    FINITE = "FINITE"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    TECHNICAL_FAIL = "TECHNICAL_FAIL"


class CompatibilityRegime(StrEnum):
    NO_RESOLVED_MASS = "NO_RESOLVED_MASS"
    NO_UNRESOLVED_MASS = "NO_UNRESOLVED_MASS"
    MODEL_INCOMPATIBLE = "MODEL_INCOMPATIBLE"
    MINIMUM_INFORMATION_SINGLETON = "MINIMUM_INFORMATION_SINGLETON"
    COMPATIBLE_INTERVAL = "COMPATIBLE_INTERVAL"


class ComparatorObservationAccess(StrEnum):
    BANDWISE_LOG_ODDS = "BANDWISE_LOG_ODDS"
    BANDWISE_ODDS_RATIO = "BANDWISE_ODDS_RATIO"
    REPEATED_ATTEMPT_SEQUENCE = "REPEATED_ATTEMPT_SEQUENCE"
    FULL_OBSERVABLE_LAW = "FULL_OBSERVABLE_LAW"


class ComparatorAssumption(StrEnum):
    COMMON_LOG_ODDS_SLOPE = "COMMON_LOG_ODDS_SLOPE"
    TWO_BAND_STABLE_RESISTANCE = "TWO_BAND_STABLE_RESISTANCE"
    LEGACY_BANDWISE_ODDS_RATIO = "LEGACY_BANDWISE_ODDS_RATIO"
    REPEATED_ATTEMPT_PATTERN_MIXTURE = "REPEATED_ATTEMPT_PATTERN_MIXTURE"
    MUTUAL_INFORMATION_BUDGET_ONLY = "MUTUAL_INFORMATION_BUDGET_ONLY"


class RootBranch(StrEnum):
    LOWER = "LOWER"
    UPPER = "UPPER"


class RootStatus(StrEnum):
    BISECTION = "BISECTION"
    EXACT_BOUNDARY = "EXACT_BOUNDARY"
    MINIMUM_SINGLETON = "MINIMUM_SINGLETON"


class SafetyRegime(StrEnum):
    NO_RESOLVED_MASS = "NO_RESOLVED_MASS"
    RESOLVED_HARM_EXCEEDS_BUDGET = "RESOLVED_HARM_EXCEEDS_BUDGET"
    INTRINSICALLY_UNCERTIFIABLE = "INTRINSICALLY_UNCERTIFIABLE"
    INTERIOR_SAFETY_FRONTIER = "INTERIOR_SAFETY_FRONTIER"
    ASSUMPTION_FREE_SAFE = "ASSUMPTION_FREE_SAFE"


type PublicationRegime = CompatibilityRegime | SafetyRegime


class SafetyCaseName(StrEnum):
    BELOW_RESOLVED_HARMFUL_MASS = "Below resolved harmful mass"
    BETWEEN_RESOLVED_MASS_AND_INTRINSIC_BOUNDARY = "Between resolved mass and intrinsic boundary"
    AT_INTRINSIC_BOUNDARY = "At intrinsic boundary"
    INTERIOR_SAFETY_FRONTIER = "Interior safety frontier"
    ASSUMPTION_FREE_BOUNDARY = "Assumption-free boundary"


class SeedNamespaceRole(StrEnum):
    EVENT_STREAM = "Event stream"


class RealTrajectoryDatasetName(StrEnum):
    HITL_IOT = "hitl-iot"


class DatasetComparisonStatus(StrEnum):
    MATCHED = "MATCHED"
    OBSERVED_DEVIATION = "OBSERVED_DEVIATION"


class DatasetFieldMappingStatus(StrEnum):
    IDENTICAL = "IDENTICAL"
    REQUIRES_REVIEW = "REQUIRES_REVIEW"


class HitlIotDeviceType(StrEnum):
    TV = "tv"
    THERMOSTAT = "thermostat"
    DOORBELL = "doorbell"
    SPEAKER = "speaker"
    CAMERA = "camera"


class AnnotatorExpertise(StrEnum):
    EXPERT = "expert"
    INTERMEDIATE = "intermediate"
    NOVICE = "novice"


class RealTrajectoryStratumKind(StrEnum):
    POOLED = "pooled"
    DEVICE = "device"
    EXPERTISE = "expertise"


class RealTrajectoryExclusionReason(StrEnum):
    NOT_HUMAN_ANNOTATED = "NOT_HUMAN_ANNOTATED"
    INVALID_DECISION_LATENCY = "INVALID_DECISION_LATENCY"
    MISSING_GROUND_TRUTH = "MISSING_GROUND_TRUTH"
    MISSING_AUTOMATIC_PREDICTION = "MISSING_AUTOMATIC_PREDICTION"
    INVALID_DEVICE_IDENTITY = "INVALID_DEVICE_IDENTITY"
    DUPLICATE_ANNOTATION = "DUPLICATE_ANNOTATION"


RawDatasetRoot = NewType("RawDatasetRoot", str)
# Dataset release tags are optional because some external sources expose no verifiable release.
DatasetVersionTag = NewType("DatasetVersionTag", str)
DatasetSourceReference = NewType("DatasetSourceReference", str)
DatasetTimestamp = NewType("DatasetTimestamp", datetime)
DatasetChecksumHex = NewType("DatasetChecksumHex", str)
DatasetFilename = NewType("DatasetFilename", str)
DatasetColumnName = NewType("DatasetColumnName", str)
type RealTrajectoryStratumValue = ClientId | AnnotatorExpertise


class CliCommand(StrEnum):
    DOCTOR = "doctor"
    PREPROCESS = "preprocess"
    PLAN = "plan"
    SMOKE = "smoke"
    RUN = "run"
    STATUS = "status"
    REPORT = "report"


class OutcomeLabel(IntEnum):
    CORRECT = 0
    HARMFUL = 1


class LawKey(StrEnum):
    NO_PATH_DEPENDENCE = "no_path_dependence"
    TIMING_HARMFUL_LATE = "timing_harmful_late"
    TERMINAL_HARMFUL_UNRESOLVED = "terminal_harmful_unresolved"
    TIMING_TERMINAL_HARMFUL_LATE = "timing_terminal_harmful_late"
    TIMING_TERMINAL_HARMFUL_EARLY = "timing_terminal_harmful_early"
    HIGH_UNRESOLVEDNESS = "high_unresolvedness"
    LOW_PREVALENCE = "low_prevalence"
    HIGH_PREVALENCE = "high_prevalence"
    INTRINSIC_IMPOSSIBILITY = "intrinsic_impossibility"
    NEAR_DEGENERACY = "near_degeneracy"
    SAME_ENDPOINT_NO_TIMING = "same_endpoint_no_timing"
    SAME_ENDPOINT_WITH_TIMING = "same_endpoint_with_timing"
    STRONG_TIMING_LATE = "strong_timing_late"
    STRONG_TIMING_NULL = "strong_timing_null"


class MinimumInformationPoint(DomainModel):
    hidden_terminal_harmful_mass: Mass
    latent_risk: RiskValue
    information_floor: InformationNats


class RootBracket(DomainModel):
    branch: RootBranch
    status: RootStatus
    lower: Mass
    upper: Mass
    width: Mass
    root: Mass
    residual: InformationNats
    iterations: IterationCount


class HiddenMassInterval(DomainModel):
    lower: Mass
    upper: Mass

    @property
    def width(self) -> Mass:
        return self.upper - self.lower


class RiskInterval(DomainModel):
    lower: RiskValue
    upper: RiskValue

    @property
    def width(self) -> RiskValue:
        return self.upper - self.lower
