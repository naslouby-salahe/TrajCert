from __future__ import annotations

import json
from collections import defaultdict
from collections.abc import Callable, Hashable, Iterable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from itertools import product
from pathlib import Path

import polars as pl
from pydantic import BaseModel, Field
from scipy.stats import beta as beta_distribution

from trajcert.comparators.callback import (
    CallbackIntervalInterpretation,
    CallbackResult,
    CallbackSearchEvidence,
    CallbackStatus,
)
from trajcert.comparators.population import LegacyApplicability, PatternMixtureStatus
from trajcert.config import active_config
from trajcert.data.laws import (
    LAW_DISPLAY_NAMES,
    LawParameters,
    build_full_law,
    build_partition,
    partition_name,
    summarize_full_law,
)
from trajcert.data.real_trajectories import HitlIotEligibleEvent, RealTrajectoryDatasetInventory
from trajcert.exceptions import InvalidScientificDataError
from trajcert.experiments.anytime import (
    AnytimeOperationalState,
    CoverageEvidenceResult,
    HandCaseResult,
    SequentialMethod,
)
from trajcert.experiments.artifacts import read_verified_scientific_result
from trajcert.experiments.failure_boundaries import FailureBoundaryAxis, FailureBoundaryResult
from trajcert.experiments.foreign_information import (
    ForeignEffect,
    ForeignInformationCondition,
    ForeignInformationConditionLabel,
    ForeignInformationNegativeControlResult,
)
from trajcert.experiments.mathematics import (
    ComparatorReductionResult,
    EndpointDifferenceDirection,
    LegacyPartitionIncoherenceResult,
)
from trajcert.experiments.plan import ExperimentPlan, PlannedCell, cells_for_experiment
from trajcert.experiments.population import (
    BudgetDecision,
    PartitionCoherenceResult,
    PartitionDecisionProfile,
    PopulationUtilityResult,
    PowerFeasibilityClass,
    SameEndpointTimingResult,
    TrajectoryDecisionResult,
)
from trajcert.experiments.power import (
    CertificationPowerResult,
    MethodErrorCounts,
    PowerCheckpointSummary,
)
from trajcert.experiments.real_trajectory import RealTrajectoryCellResult
from trajcert.experiments.scaling import ComputationalScalingResult
from trajcert.experiments.validation import (
    CompatibilityFloorBehaviorResult,
    SafetyCaseEvaluation,
    SolverOracleComparison,
)
from trajcert.inference.projection import ProjectionTerminationReason
from trajcert.math.information import (
    information_profile,
    minimum_information_point,
    observed_timing_information,
)
from trajcert.math.safety import assess_safety_geometry
from trajcert.provenance import SensitivityCoordinate
from trajcert.types import (
    BINARY_MAX_INFORMATION_NATS,
    AbsoluteError,
    AbsoluteTightening,
    AcceptanceUpperLimit,
    AgeUnit,
    AnytimeConfidenceDelta,
    ArtifactKey,
    BandCount,
    CaseIndex,
    CompatibilityRegime,
    ConvergenceGap,
    Count,
    DomainModel,
    EventCount,
    EvidenceFamilyLabel,
    ExperimentName,
    FailureBoundaryLevel,
    GammaSensitivity,
    InequalityMargin,
    InformationNats,
    InformationResidual,
    LawKey,
    LawName,
    Mass,
    MedianCount,
    MedianEventCount,
    MemoryMebibytes,
    MethodDisplayName,
    PartitionName,
    PowerScenarioName,
    Probability,
    PublicationRegime,
    RealTrajectoryStratumKind,
    RelativeUnresolvedGain,
    RiskBudget,
    RiskOffset,
    RiskValue,
    RuntimeMilliseconds,
    RuntimeSeconds,
    SafetyRegime,
    ScientificInterpretation,
    ScientificState,
    SearchPredicate,
    SeedIndex,
    SemanticCellKey,
    SemanticComparisonKey,
    SensitivityBudget,
    SensitivityCoordinateMode,
    SensitivityOffset,
    SerializedConfigJson,
    StreamCount,
    ToleranceValue,
    VariantName,
)


class CertificationPowerRow(DomainModel):
    scenario_name: PowerScenarioName
    law_name: LawName
    K: BandCount
    rho: SensitivityBudget
    beta: RiskBudget
    true_theta: Probability
    feasibility_class: PowerFeasibilityClass
    population_upper: RiskValue | None
    population_margin: RiskOffset | None
    n_matured: EventCount
    evaluated_streams: Count
    certified_update_fraction: Probability | None
    ever_certified_rate: Probability | None
    ever_certified_cp_lower: Probability | None
    ever_certified_cp_upper: Probability | None
    static_ever_certified_rate: Probability | None
    ignorable_ever_certified_rate: Probability | None
    median_runtime_ms: RuntimeMilliseconds | None
    median_bound_gap: ConvergenceGap | None
    dominant_termination: ProjectionTerminationReason | None


class CertificationPowerSummaryRow(DomainModel):
    scenario_name: PowerScenarioName
    law_name: LawName
    K: BandCount
    rho: SensitivityBudget
    beta: RiskBudget
    true_theta: Probability
    feasibility_class: PowerFeasibilityClass
    population_upper: RiskValue | None
    population_margin: RiskOffset | None
    true_law_safe: SearchPredicate
    sensitivity_assumption_holds: SearchPredicate
    independent_streams: StreamCount
    horizon: EventCount
    certified_streams: Count
    power_at_horizon: Probability
    power_cp_lower: Probability
    power_cp_upper: Probability
    median_first_certified_n: MedianEventCount | None
    censored_fraction: Probability
    target_power: Probability
    target_met: SearchPredicate | None
    coverage_exclusions: Count
    coverage_exclusion_cp_upper: Probability
    false_certifications: Count
    false_certification_cp_upper: Probability
    premature_certifications: Count
    static_certified_streams: Count | None
    static_false_certifications: Count | None
    ignorable_certified_streams: Count | None
    ignorable_false_certifications: Count | None
    comparator_assumption_valid: SearchPredicate


class CertificationPowerFigureRow(DomainModel):
    scenario_name: PowerScenarioName
    K: BandCount
    n_matured: EventCount
    ever_certified_rate: Probability
    ever_certified_cp_lower: Probability
    ever_certified_cp_upper: Probability
    static_ever_certified_rate: Probability | None


class TrajectoryDecisionRow(DomainModel):
    law_name: LawName
    rho: SensitivityBudget
    beta: RiskBudget
    K: BandCount
    tau: InformationNats | None
    risk_lower: RiskValue | None
    risk_upper: RiskValue | None
    identified_width: RiskValue | None
    absolute_tightening: AbsoluteTightening | None
    relative_tightening: RiskOffset | None
    scientific_state: ScientificState
    endpoint_state: ScientificState
    decision_changed: SearchPredicate
    safety_frontier: InformationNats | None
    endpoint_safety_frontier: InformationNats | None
    oracle_error: AbsoluteError | None


def clopper_pearson_interval(successes: Count, trials: Count) -> tuple[Probability, Probability]:
    if trials <= 0 or successes < 0 or successes > trials:
        raise InvalidScientificDataError("invalid binomial counts for an exact interval")
    tail = (1.0 - active_config.get().sequential.coverage.clopper_pearson_confidence) / 2.0
    lower = (
        0.0
        if successes == 0
        else float(beta_distribution.ppf(tail, successes, trials - successes + 1))
    )
    upper = (
        1.0
        if successes == trials
        else float(beta_distribution.ppf(1.0 - tail, successes + 1, trials - successes))
    )
    return lower, upper


def clopper_pearson_one_sided_upper(successes: Count, trials: Count) -> Probability:
    if trials <= 0 or successes < 0 or successes > trials:
        raise InvalidScientificDataError("invalid binomial counts for an exact limit")
    if successes == trials:
        return 1.0
    confidence = active_config.get().sequential.coverage.clopper_pearson_confidence
    return float(beta_distribution.ppf(confidence, successes + 1, trials - successes))


def certification_power_results(
    plan: ExperimentPlan, workspace_root: Path
) -> tuple[CertificationPowerResult, ...]:
    cells = cells_for_experiment(plan, ExperimentName.ANYTIME_CERTIFICATION_POWER)
    if not cells:
        raise InvalidScientificDataError("publication source requires certification-power cells")
    return tuple(
        read_verified_scientific_result(cell, workspace_root, CertificationPowerResult)
        for cell in cells
    )


def certification_power_rows(
    results: tuple[CertificationPowerResult, ...],
) -> tuple[CertificationPowerRow, ...]:
    return tuple(
        _checkpoint_row(result, summary) for result in results for summary in result.checkpoints
    )


def _rate(count: Count | None, trials: Count) -> Probability | None:
    if count is None or trials <= 0:
        return None
    return count / trials


def _dominant_termination(summary: PowerCheckpointSummary) -> ProjectionTerminationReason | None:
    if not summary.termination_counts:
        return None
    leader = max(summary.termination_counts, key=lambda item: (item.count, item.reason))
    return leader.reason


def _checkpoint_row(
    result: CertificationPowerResult, summary: PowerCheckpointSummary
) -> CertificationPowerRow:
    feasibility = result.feasibility
    interval = clopper_pearson_interval(summary.trajcert_ever_certified, result.streams)
    evaluated = summary.evaluated_streams
    return CertificationPowerRow(
        scenario_name=result.scenario_name,
        law_name=result.law_name,
        K=result.band_count,
        rho=feasibility.sensitivity_budget,
        beta=feasibility.risk_budget,
        true_theta=feasibility.true_theta,
        feasibility_class=feasibility.classification,
        population_upper=feasibility.sharp_risk_upper,
        population_margin=feasibility.margin,
        n_matured=summary.matured_count,
        evaluated_streams=evaluated,
        certified_update_fraction=_rate(summary.trajcert.certified, evaluated),
        ever_certified_rate=summary.trajcert_ever_certified / result.streams,
        ever_certified_cp_lower=interval[0],
        ever_certified_cp_upper=interval[1],
        static_ever_certified_rate=_rate(summary.static_ever_certified, result.streams),
        ignorable_ever_certified_rate=_rate(summary.ignorable_ever_certified, result.streams),
        median_runtime_ms=summary.median_runtime_ms,
        median_bound_gap=summary.median_bound_gap,
        dominant_termination=_dominant_termination(summary),
    )


def certification_power_figure_rows(
    results: tuple[CertificationPowerResult, ...],
) -> tuple[CertificationPowerFigureRow, ...]:
    rows: list[CertificationPowerFigureRow] = []
    for result in results:
        for summary in result.checkpoints:
            lower, upper = clopper_pearson_interval(summary.trajcert_ever_certified, result.streams)
            rows.append(
                CertificationPowerFigureRow(
                    scenario_name=result.scenario_name,
                    K=result.band_count,
                    n_matured=summary.matured_count,
                    ever_certified_rate=summary.trajcert_ever_certified / result.streams,
                    ever_certified_cp_lower=lower,
                    ever_certified_cp_upper=upper,
                    static_ever_certified_rate=_rate(summary.static_ever_certified, result.streams),
                )
            )
    return tuple(rows)


def certification_power_summary_rows(
    results: tuple[CertificationPowerResult, ...],
) -> tuple[CertificationPowerSummaryRow, ...]:
    return tuple(_summary_row(result) for result in results)


def _censored_median(result: CertificationPowerResult) -> MedianEventCount | None:
    ordered = sorted(
        float("inf") if value is None else float(value) for value in result.first_certified
    )
    middle = len(ordered) // 2
    window = (
        ordered[middle - 1 : middle + 1] if len(ordered) % 2 == 0 else ordered[middle : middle + 1]
    )
    if not window or any(value == float("inf") for value in window):
        return None
    return sum(window) / len(window)


def _method_counts(counts: MethodErrorCounts | None) -> tuple[Count | None, Count | None]:
    if counts is None:
        return None, None
    return counts.ever_certified, counts.false_certifications


def _summary_row(result: CertificationPowerResult) -> CertificationPowerSummaryRow:
    feasibility = result.feasibility
    streams = result.streams
    certified = result.trajcert.ever_certified
    lower, upper = clopper_pearson_interval(certified, streams)
    censored = sum(value is None for value in result.first_certified) / streams
    certifiable = feasibility.classification in {
        PowerFeasibilityClass.STRICTLY_CERTIFIABLE,
        PowerFeasibilityClass.BOUNDARY_CERTIFIABLE,
    }
    static_certified, static_false = _method_counts(result.static)
    ignorable_certified, ignorable_false = _method_counts(result.ignorable)
    return CertificationPowerSummaryRow(
        scenario_name=result.scenario_name,
        law_name=result.law_name,
        K=result.band_count,
        rho=feasibility.sensitivity_budget,
        beta=feasibility.risk_budget,
        true_theta=feasibility.true_theta,
        feasibility_class=feasibility.classification,
        population_upper=feasibility.sharp_risk_upper,
        population_margin=feasibility.margin,
        true_law_safe=feasibility.true_law_safe,
        sensitivity_assumption_holds=feasibility.sensitivity_assumption_holds,
        independent_streams=streams,
        horizon=result.checkpoints[-1].matured_count,
        certified_streams=certified,
        power_at_horizon=certified / streams,
        power_cp_lower=lower,
        power_cp_upper=upper,
        median_first_certified_n=_censored_median(result),
        censored_fraction=censored,
        target_power=result.target_power,
        target_met=(lower >= result.target_power) if certifiable else None,
        coverage_exclusions=result.confidence_sequence_exclusions,
        coverage_exclusion_cp_upper=clopper_pearson_one_sided_upper(
            result.confidence_sequence_exclusions, streams
        ),
        false_certifications=result.trajcert.false_certifications,
        false_certification_cp_upper=clopper_pearson_one_sided_upper(
            result.trajcert.false_certifications, streams
        ),
        premature_certifications=result.trajcert.premature_certifications,
        static_certified_streams=static_certified,
        static_false_certifications=static_false,
        ignorable_certified_streams=ignorable_certified,
        ignorable_false_certifications=ignorable_false,
        comparator_assumption_valid=result.comparator_assumption_valid,
    )


def trajectory_decision_results(
    plan: ExperimentPlan, workspace_root: Path
) -> tuple[TrajectoryDecisionResult, ...]:
    cells = cells_for_experiment(plan, ExperimentName.TRAJECTORY_DECISION_VALUE)
    if not cells:
        raise InvalidScientificDataError("publication source requires trajectory-decision cells")
    return tuple(
        read_verified_scientific_result(cell, workspace_root, TrajectoryDecisionResult)
        for cell in cells
    )


def trajectory_decision_rows(
    results: tuple[TrajectoryDecisionResult, ...],
) -> tuple[TrajectoryDecisionRow, ...]:
    rows: list[TrajectoryDecisionRow] = []
    for result in results:
        endpoint = min(result.profiles, key=lambda profile: profile.band_count)
        for profile in result.profiles:
            rows.extend(
                _decision_row(result, profile, decision, reference, endpoint.risk_upper)
                for decision, reference in zip(profile.decisions, endpoint.decisions, strict=True)
            )
    return tuple(rows)


def _decision_row(
    result: TrajectoryDecisionResult,
    profile: PartitionDecisionProfile,
    decision: BudgetDecision,
    reference: BudgetDecision,
    endpoint_upper: RiskValue | None,
) -> TrajectoryDecisionRow:
    tightening = (
        None
        if profile.risk_upper is None or endpoint_upper is None
        else endpoint_upper - profile.risk_upper
    )
    return TrajectoryDecisionRow(
        law_name=result.law_name,
        rho=result.sensitivity_budget,
        beta=decision.risk_budget,
        K=profile.band_count,
        tau=profile.tau,
        risk_lower=profile.risk_lower,
        risk_upper=profile.risk_upper,
        identified_width=(
            None
            if profile.risk_upper is None or profile.risk_lower is None
            else profile.risk_upper - profile.risk_lower
        ),
        absolute_tightening=tightening,
        relative_tightening=(
            None
            if tightening is None or endpoint_upper is None or endpoint_upper <= 0.0
            else tightening / endpoint_upper
        ),
        scientific_state=decision.state,
        endpoint_state=reference.state,
        decision_changed=(
            decision.state is ScientificState.CERTIFIED
            and reference.state is not ScientificState.CERTIFIED
        ),
        safety_frontier=decision.safety_frontier,
        endpoint_safety_frontier=reference.safety_frontier,
        oracle_error=profile.oracle_abs_error,
    )


type _PassReader = Callable[[PlannedCell, Path], SearchPredicate]


def _pass_reader[ModelT: BaseModel](
    model_type: type[ModelT],
    outcome: Callable[[ModelT], SearchPredicate],
) -> _PassReader:
    def read(cell: PlannedCell, workspace_root: Path) -> SearchPredicate:
        return outcome(read_verified_scientific_result(cell, workspace_root, model_type))

    return read


_VALIDATION_SUMMARY_READERS: tuple[tuple[ExperimentName, _PassReader], ...] = (
    (
        ExperimentName.PARTITION_COHERENCE,
        _pass_reader(PartitionCoherenceResult, lambda result: result.passed),
    ),
    (
        ExperimentName.SAME_ENDPOINT_DIFFERENT_TIMING,
        _pass_reader(SameEndpointTimingResult, lambda result: result.passed),
    ),
    (
        ExperimentName.STRICT_TIMING_GAIN,
        _pass_reader(PartitionCoherenceResult, lambda result: result.passed),
    ),
    (
        ExperimentName.COMPATIBILITY_FLOOR_BEHAVIOR,
        _pass_reader(CompatibilityFloorBehaviorResult, lambda result: result.passed),
    ),
    (
        ExperimentName.SHARPNESS_AGAINST_GENERIC_ORACLE,
        _pass_reader(SolverOracleComparison, lambda result: result.passed),
    ),
    (
        ExperimentName.SAFETY_AND_INTRINSIC_IMPOSSIBILITY,
        _pass_reader(SafetyCaseEvaluation, lambda result: result.passed),
    ),
    (
        ExperimentName.PRODUCTION_SOLVER_VS_INDEPENDENT_ORACLE,
        _pass_reader(SolverOracleComparison, lambda result: result.passed),
    ),
    (
        ExperimentName.ANYTIME_IMPLEMENTATION_HAND_CASES,
        _pass_reader(HandCaseResult, lambda result: result.passed),
    ),
)
_COMPARATOR_EXPERIMENTS = (
    ExperimentName.CALLBACK_MODEL_REDUCTION_FALSIFICATION,
    ExperimentName.GENERIC_INFORMATION_OPTIMIZATION_REDUCTION,
)


class ComparatorName(StrEnum):
    ENDPOINT_ONLY = "Endpoint-only bound"
    GENERIC_INFORMATION_ORACLE = "Generic information oracle"
    LEGACY_BANDWISE_ODDS_RATIO = "Legacy bandwise odds ratio"
    ALHO_COMMON_SLOPE = "Alho common slope"
    STABLE_RESISTANCE = "Stable resistance"
    PATTERN_MIXTURE = "Pattern mixture"


class ImplementationValidationRow(DomainModel):
    experiment_name: ExperimentName
    case_count: Count
    passed_count: Count
    all_cases_pass: SearchPredicate


class LegacyPartitionIncoherenceRow(DomainModel):
    gamma: GammaSensitivity
    q: Probability
    true_hidden_terminal_harmful: Mass
    fine_risk_lower: RiskValue
    fine_risk_upper: RiskValue
    endpoint_risk_lower: RiskValue
    endpoint_risk_upper: RiskValue
    endpoint_difference_direction: EndpointDifferenceDirection
    endpoint_difference_magnitude: RiskOffset
    passed: SearchPredicate = Field(serialization_alias="pass")


class ComparatorReductionRow(DomainModel):
    experiment_name: ExperimentName
    law_name: LawName
    partition_name: PartitionName
    comparator_name: ComparatorName
    evaluated_points: Count
    applicable_points: Count
    incompatible_points: Count
    not_applicable_points: Count
    numerically_unstable_points: Count
    search_unresolved_points: Count
    callback_search_evidence: CallbackSearchEvidence | None = None
    callback_interval_interpretation: CallbackIntervalInterpretation | None = None
    callback_outer_risk_lower: RiskValue | None = None
    callback_outer_risk_upper: RiskValue | None = None
    exact_equality_points: Count
    reference_risk: Probability | None
    minimum_recorded_reference_error: AbsoluteError | None
    maximum_recorded_reference_error: AbsoluteError | None


class ComparatorNonApplicableCounts(DomainModel):
    incompatible: Count = 0
    not_applicable: Count = 0
    numerically_unstable: Count = 0
    search_unresolved: Count = 0


class SameEndpointTimingRow(DomainModel):
    partition_name: PartitionName
    rho: SensitivityBudget
    no_timing_tau: InformationNats
    timing_tau: InformationNats
    no_timing_risk_lower: RiskValue | None
    no_timing_risk_upper: RiskValue | None
    timing_risk_lower: RiskValue | None
    timing_risk_upper: RiskValue | None
    upper_tightening: RiskOffset | None
    passed: SearchPredicate = Field(serialization_alias="pass")


class AnytimeHandCaseRow(DomainModel):
    partition_name: PartitionName
    case_index: CaseIndex
    expected_state: ScientificState | None
    observed_state: ScientificState | None
    projection_upper: RiskValue | None
    oracle_feasible_lower: RiskValue | None
    anti_conservatism: RiskOffset | None
    passed: SearchPredicate = Field(serialization_alias="pass")


class SupplementarySourceRows(DomainModel):
    implementation_validation_summary: tuple[ImplementationValidationRow, ...]
    legacy_partition_incoherence: tuple[LegacyPartitionIncoherenceRow, ...]
    comparator_reduction: tuple[ComparatorReductionRow, ...]
    same_endpoint_timing: tuple[SameEndpointTimingRow, ...]
    anytime_hand_cases: tuple[AnytimeHandCaseRow, ...]


def build_supplementary_source_rows(
    plan: ExperimentPlan,
    workspace_root: Path,
) -> SupplementarySourceRows:
    return SupplementarySourceRows(
        implementation_validation_summary=_validation_summary_rows(plan, workspace_root),
        legacy_partition_incoherence=_legacy_rows(plan, workspace_root),
        comparator_reduction=_comparator_rows(plan, workspace_root),
        same_endpoint_timing=_same_endpoint_rows(plan, workspace_root),
        anytime_hand_cases=_hand_case_rows(plan, workspace_root),
    )


def _law(cell: PlannedCell) -> LawName:
    value = cell.identity.coordinates.synthetic_law_name
    if value is None:
        raise InvalidScientificDataError("supplementary source cell lacks its law coordinate")
    return value


def _partition(cell: PlannedCell) -> PartitionName:
    value = cell.identity.coordinates.partition_name
    if value is None:
        raise InvalidScientificDataError("supplementary source cell lacks its partition coordinate")
    return value


def _validation_summary_rows(
    plan: ExperimentPlan,
    workspace_root: Path,
) -> tuple[ImplementationValidationRow, ...]:
    rows: list[ImplementationValidationRow] = []
    for name, read_passed in _VALIDATION_SUMMARY_READERS:
        outcomes = [read_passed(cell, workspace_root) for cell in _cells(plan, name)]
        passed_count = sum(outcomes)
        rows.append(
            ImplementationValidationRow(
                experiment_name=name,
                case_count=len(outcomes),
                passed_count=passed_count,
                all_cases_pass=passed_count == len(outcomes),
            )
        )
    return tuple(rows)


def _legacy_rows(
    plan: ExperimentPlan,
    workspace_root: Path,
) -> tuple[LegacyPartitionIncoherenceRow, ...]:
    rows: list[LegacyPartitionIncoherenceRow] = []
    for cell in _cells(plan, ExperimentName.LEGACY_PARTITION_INCOHERENCE_CHECK):
        result = read_verified_scientific_result(
            cell, workspace_root, LegacyPartitionIncoherenceResult
        )
        rows.append(
            LegacyPartitionIncoherenceRow(
                gamma=result.gamma,
                q=result.q,
                true_hidden_terminal_harmful=result.true_hidden_terminal_harmful,
                fine_risk_lower=result.fine_risk_interval.lower,
                fine_risk_upper=result.fine_risk_interval.upper,
                endpoint_risk_lower=result.endpoint_risk_interval.lower,
                endpoint_risk_upper=result.endpoint_risk_interval.upper,
                endpoint_difference_direction=result.endpoint_difference_direction,
                endpoint_difference_magnitude=result.endpoint_difference_magnitude,
                passed=result.passed,
            )
        )
    return tuple(rows)


def _comparator_rows(
    plan: ExperimentPlan,
    workspace_root: Path,
) -> tuple[ComparatorReductionRow, ...]:
    rows: list[ComparatorReductionRow] = []
    for name in _COMPARATOR_EXPERIMENTS:
        for cell in _cells(plan, name):
            result = read_verified_scientific_result(
                cell, workspace_root, ComparatorReductionResult
            )
            rows.extend(
                _comparator_row(name, cell, result, counted)
                for counted in _comparator_counts(result)
            )
    return tuple(rows)


def _comparator_row(
    name: ExperimentName,
    cell: PlannedCell,
    result: ComparatorReductionResult,
    counted: tuple[ComparatorName, Count, Count, Count],
) -> ComparatorReductionRow:
    comparator, evaluated, applicable, equal = counted
    counts = _nonapplicable_counts(result, comparator, evaluated, applicable)
    reference, errors = _comparator_reference_errors(result, comparator)
    callback = _callback_result(result, comparator)
    outer = None if callback is None else callback.conservative_outer_risk_interval
    return ComparatorReductionRow(
        experiment_name=name,
        law_name=_law(cell),
        partition_name=_partition(cell),
        comparator_name=comparator,
        evaluated_points=evaluated,
        applicable_points=applicable,
        incompatible_points=counts.incompatible,
        not_applicable_points=counts.not_applicable,
        numerically_unstable_points=counts.numerically_unstable,
        search_unresolved_points=counts.search_unresolved,
        callback_search_evidence=None if callback is None else callback.search_evidence,
        callback_interval_interpretation=(
            None if callback is None else callback.interval_interpretation
        ),
        callback_outer_risk_lower=None if outer is None else outer.lower,
        callback_outer_risk_upper=None if outer is None else outer.upper,
        exact_equality_points=equal,
        reference_risk=reference,
        minimum_recorded_reference_error=min(errors) if errors else None,
        maximum_recorded_reference_error=max(errors) if errors else None,
    )


def _callback_result(
    result: ComparatorReductionResult, comparator: ComparatorName
) -> CallbackResult | None:
    if comparator is ComparatorName.ALHO_COMMON_SLOPE:
        return result.alho_common_slope
    if comparator is ComparatorName.STABLE_RESISTANCE:
        return result.stable_resistance
    return None


def _comparator_reference_errors(
    result: ComparatorReductionResult, comparator: ComparatorName
) -> tuple[Probability | None, tuple[AbsoluteError, ...]]:
    diagnostics = result.reference_diagnostics
    if diagnostics is None:
        return None, ()
    if comparator is ComparatorName.ALHO_COMMON_SLOPE:
        errors = diagnostics.alho_root_absolute_errors
    elif comparator is ComparatorName.STABLE_RESISTANCE:
        errors = diagnostics.stable_resistance_root_absolute_errors
    elif comparator is ComparatorName.PATTERN_MIXTURE:
        errors = tuple(item.absolute_error for item in diagnostics.pattern_mixture_absolute_errors)
    else:
        errors = ()
    return diagnostics.true_risk, errors


def _nonapplicable_counts(
    result: ComparatorReductionResult,
    comparator: ComparatorName,
    evaluated: Count,
    applicable: Count,
) -> ComparatorNonApplicableCounts:
    if comparator is ComparatorName.ALHO_COMMON_SLOPE:
        status = result.alho_common_slope.status
    elif comparator is ComparatorName.STABLE_RESISTANCE:
        status = result.stable_resistance.status
    elif comparator is ComparatorName.PATTERN_MIXTURE:
        pattern_status = result.pattern_mixture.status
        return ComparatorNonApplicableCounts(
            not_applicable=int(pattern_status is PatternMixtureStatus.NOT_APPLICABLE),
            numerically_unstable=int(
                pattern_status is PatternMixtureStatus.BASELINE_NUMERICALLY_UNSTABLE
            ),
        )
    else:
        return ComparatorNonApplicableCounts(incompatible=evaluated - applicable)
    return ComparatorNonApplicableCounts(
        incompatible=int(status is CallbackStatus.MODEL_INCOMPATIBLE),
        not_applicable=int(status is CallbackStatus.NOT_APPLICABLE),
        numerically_unstable=int(status is CallbackStatus.NUMERICALLY_UNSTABLE),
        search_unresolved=int(status is CallbackStatus.SEARCH_UNRESOLVED),
    )


def _comparator_counts(
    result: ComparatorReductionResult,
) -> tuple[tuple[ComparatorName, Count, Count, Count], ...]:
    return (
        _count(
            ComparatorName.ENDPOINT_ONLY,
            result.endpoint,
            lambda item: item.compatibility_regime is not CompatibilityRegime.MODEL_INCOMPATIBLE,
        ),
        _count(
            ComparatorName.GENERIC_INFORMATION_ORACLE,
            result.generic_information,
            lambda item: item.oracle.regime is not CompatibilityRegime.MODEL_INCOMPATIBLE,
            lambda item: item.exact_equality_to_trajcert,
        ),
        _count(
            ComparatorName.LEGACY_BANDWISE_ODDS_RATIO,
            result.legacy,
            lambda item: item.applicability is LegacyApplicability.APPLICABLE,
            lambda item: item.exact_equality_to_trajcert,
        ),
        _count(
            ComparatorName.ALHO_COMMON_SLOPE,
            (result.alho_common_slope,),
            lambda item: item.status is CallbackStatus.APPLICABLE,
            lambda item: item.exact_equality_to_trajcert,
        ),
        _count(
            ComparatorName.STABLE_RESISTANCE,
            (result.stable_resistance,),
            lambda item: item.status is CallbackStatus.APPLICABLE,
            lambda item: item.exact_equality_to_trajcert,
        ),
        _count(
            ComparatorName.PATTERN_MIXTURE,
            (result.pattern_mixture,),
            lambda item: item.status is PatternMixtureStatus.APPLICABLE,
            lambda item: item.exact_equality_to_trajcert,
        ),
    )


def _count[ItemT](
    comparator: ComparatorName,
    items: tuple[ItemT, ...],
    applicable: Callable[[ItemT], bool],
    equality: Callable[[ItemT], bool | None] | None = None,
) -> tuple[ComparatorName, Count, Count, Count]:
    return (
        comparator,
        len(items),
        sum(applicable(item) for item in items),
        0 if equality is None else sum(equality(item) is True for item in items),
    )


def _same_endpoint_rows(
    plan: ExperimentPlan,
    workspace_root: Path,
) -> tuple[SameEndpointTimingRow, ...]:
    rows: list[SameEndpointTimingRow] = []
    for cell in _cells(plan, ExperimentName.SAME_ENDPOINT_DIFFERENT_TIMING):
        rho = cell.identity.coordinates.rho
        if rho is None:
            raise InvalidScientificDataError("same-endpoint cell lacks its sensitivity budget")
        result = read_verified_scientific_result(cell, workspace_root, SameEndpointTimingResult)
        rows.append(
            SameEndpointTimingRow(
                partition_name=_partition(cell),
                rho=rho,
                no_timing_tau=result.no_timing_tau,
                timing_tau=result.timing_tau,
                no_timing_risk_lower=result.no_timing_lower,
                no_timing_risk_upper=result.no_timing_upper,
                timing_risk_lower=result.timing_lower,
                timing_risk_upper=result.timing_upper,
                upper_tightening=result.upper_tightening,
                passed=result.passed,
            )
        )
    return tuple(rows)


def _hand_case_rows(
    plan: ExperimentPlan,
    workspace_root: Path,
) -> tuple[AnytimeHandCaseRow, ...]:
    rows: list[AnytimeHandCaseRow] = []
    for cell in _cells(plan, ExperimentName.ANYTIME_IMPLEMENTATION_HAND_CASES):
        result = read_verified_scientific_result(cell, workspace_root, HandCaseResult)
        rows.append(
            AnytimeHandCaseRow(
                partition_name=_partition(cell),
                case_index=result.case_index,
                expected_state=result.expected_state,
                observed_state=result.observed_state,
                projection_upper=result.projection_upper,
                oracle_feasible_lower=result.oracle_feasible_lower,
                anti_conservatism=result.anti_conservatism,
                passed=result.passed,
            )
        )
    return tuple(rows)


class RhoUtilityMetricName(StrEnum):
    POPULATION_LATENT_RISK_UPPER_BOUND = "Population latent-risk upper bound"


class AnalysisType(StrEnum):
    POPULATION = "POPULATION"


class TheoremValidationSummaryRow(DomainModel):
    theorem_name: ExperimentName
    case_count: Count
    maximum_absolute_error: AbsoluteError | None
    minimum_inequality_margin: InequalityMargin | None
    all_cases_pass: SearchPredicate
    primary_artifact: ArtifactKey
    scientific_consequence: ScientificInterpretation


class _TheoremValidationAggregate(DomainModel):
    theorem_name: ExperimentName
    case_count: Count
    maximum_absolute_error: AbsoluteError | None
    minimum_inequality_margin: InequalityMargin | None
    all_cases_pass: SearchPredicate
    artifact_count: Count
    primary_artifact: ArtifactKey


class PartitionTimingRow(DomainModel):
    law_name: LawName
    coarse_partition: PartitionName
    fine_partition: PartitionName
    rho: SensitivityBudget
    tau_coarse: InformationNats
    tau_fine: InformationNats
    delta_tau: InformationNats
    coarse_risk_upper: RiskValue
    fine_risk_upper: RiskValue
    bound_gain: RiskOffset
    fine_subset_coarse: SearchPredicate
    theorem_condition: SearchPredicate
    passed: SearchPredicate = Field(serialization_alias="pass")


class CompatibilitySafetyRow(DomainModel):
    law_name: LawName
    partition_name: PartitionName
    rho: SensitivityBudget | None
    beta: RiskBudget | None
    tau: InformationNats | None
    theta_dagger: RiskValue | None
    risk_lower: RiskValue | None
    risk_upper: RiskValue | None
    rho_star: InformationNats | None
    expected_regime: PublicationRegime
    observed_regime: PublicationRegime
    oracle_error: AbsoluteError | None
    passed: SearchPredicate = Field(serialization_alias="pass")


class RhoUtilityRow(DomainModel):
    analysis_type: AnalysisType
    law_name: LawName
    rho: SensitivityBudget
    partition_name: PartitionName
    metric_name: RhoUtilityMetricName
    metric_value: RiskValue | None = None
    compatibility_state: CompatibilityRegime | None = None
    tau: InformationNats | None = None
    rho_min: InformationNats | None = None
    rho_compatibility_margin: InformationResidual | None = None
    risk_upper: RiskValue | None = None
    identified_width: RiskValue | None = None
    complete_case_arrival_only: Probability | None = None
    worst_case_upper: RiskValue | None = None
    absolute_tightening: AbsoluteTightening | None = None
    relative_unresolved_gain: RelativeUnresolvedGain | None = None
    materiality_pass: SearchPredicate


class PartitionCoherenceFigureRow(DomainModel):
    law_name: LawName
    partition_name: PartitionName
    partition_band_count: BandCount
    rho: SensitivityBudget
    tau: InformationNats
    risk_lower: RiskValue
    risk_upper: RiskValue


class PopulationUtilitySourceEvidence(DomainModel):
    law_name: LawName
    partition_name: PartitionName
    result: PopulationUtilityResult


class SolverOracleValidationRow(DomainModel):
    partition_name: PartitionName
    rho_offset_mode: SensitivityCoordinateMode
    cell_count: Count
    max_abs_u_lower_error: AbsoluteError | None
    max_abs_u_upper_error: AbsoluteError | None
    max_abs_risk_upper_error: AbsoluteError | None
    max_abs_rho_star_error: AbsoluteError | None
    rho_star_applicable_cell_count: Count
    state_mismatch_count: Count
    passed: SearchPredicate = Field(serialization_alias="pass")


class AnytimeCoverageRow(DomainModel):
    stress_cell: VariantName | SemanticCellKey
    method_name: MethodDisplayName
    K: BandCount
    true_theta: Probability
    true_mutual_information: InformationNats
    rho: SensitivityBudget
    beta: RiskBudget
    feasibility_class: PowerFeasibilityClass
    population_margin: RiskOffset | None
    delta: AnytimeConfidenceDelta
    independent_streams: StreamCount
    ever_violations: Count
    violation_rate: Probability | None
    clopper_pearson_upper_95: Probability | None
    criterion_pass: SearchPredicate | None
    certified_streams: Count | None
    median_first_certified_n: MedianEventCount | None
    median_certified_update_fraction: Probability | None


class FailureBoundaryRow(DomainModel):
    axis: FailureBoundaryAxis
    level: FailureBoundaryLevel
    controlled_value_json: SerializedConfigJson
    rho: SensitivityBudget
    beta: RiskBudget
    tau: InformationNats | None
    risk_upper: RiskValue
    operational_state: ScientificState
    optimizer_gap: ConvergenceGap | None
    runtime_ms: RuntimeMilliseconds | None
    scientific_interpretation: ScientificInterpretation


class OptimizerStabilityRow(DomainModel):
    level: FailureBoundaryLevel
    risk_upper: RiskValue
    operational_state: ScientificState
    optimizer_gap: ConvergenceGap | None
    optimizer_nodes: Count | None
    termination_reason: ProjectionTerminationReason | None
    runtime_ms: RuntimeMilliseconds | None


class ComputationalScalingRow(DomainModel):
    K: BandCount
    population_median_runtime_ms: RuntimeMilliseconds
    population_iqr_runtime_ms: RuntimeMilliseconds
    outer_median_runtime_ms: RuntimeMilliseconds
    outer_iqr_runtime_ms: RuntimeMilliseconds
    peak_memory_mib: MemoryMebibytes
    median_root_iterations: MedianCount | None
    median_outer_nodes: MedianCount | None
    max_oracle_error: AbsoluteError | None


class TimingValueFigureRow(DomainModel):
    semantic_timing_case: SemanticComparisonKey
    rho_offset: SensitivityOffset
    delta_tau: InformationNats
    bound_gain: RiskOffset
    coarse_risk_upper: RiskValue
    fine_risk_upper: RiskValue


class InformationProfileFigureRow(DomainModel):
    u: Mass
    information_profile: InformationNats
    u_dagger: Mass | None
    tau: InformationNats | None
    rho: SensitivityBudget
    u_beta: Mass | None
    rho_star: InformationNats | None
    feasible_lower: RiskOffset | None
    feasible_upper: RiskOffset | None


class AnytimePathFigureRow(DomainModel):
    stream_seed_index: SeedIndex
    n_matured: Count
    risk_upper_anytime: RiskValue
    true_theta: Probability
    beta: RiskBudget
    evidence_gate_pass: SearchPredicate
    operational_state: AnytimeOperationalState


class AnytimeCoverageFigureRow(DomainModel):
    stress_cell: VariantName | SemanticCellKey
    method_name: SequentialMethod
    K: BandCount
    clopper_pearson_upper_95: Probability | None
    delta: AnytimeConfidenceDelta
    acceptance_upper_limit: AcceptanceUpperLimit
    criterion_pass: SearchPredicate | None
    applicable: SearchPredicate


class RhoSensitivityFigureRow(DomainModel):
    law_name: LawName
    partition_name: PartitionName
    rho: SensitivityBudget
    rho_min: InformationNats | None = None
    rho_compatibility_margin: InformationResidual | None = None
    risk_upper: RiskValue | None
    compatibility_state: CompatibilityRegime
    rho_is_log2: SearchPredicate


class FailureBoundaryFigureRow(DomainModel):
    axis: FailureBoundaryAxis
    level: FailureBoundaryLevel
    controlled_value_json: SerializedConfigJson
    risk_upper: RiskValue
    operational_state: ScientificState
    optimizer_gap: ConvergenceGap | None
    runtime_ms: RuntimeMilliseconds | None


class ComputationalScalingFigureRow(DomainModel):
    K: BandCount
    population_median_runtime_ms: RuntimeMilliseconds
    outer_median_runtime_ms: RuntimeMilliseconds
    median_outer_nodes: MedianCount | None


class PublicationSourceRows(DomainModel):
    solver_oracle_validation: tuple[SolverOracleValidationRow, ...]
    anytime_coverage: tuple[AnytimeCoverageRow, ...]
    failure_boundaries: tuple[FailureBoundaryRow, ...]
    optimizer_stability: tuple[OptimizerStabilityRow, ...]
    computational_scaling: tuple[ComputationalScalingRow, ...]
    figure_timing_value: tuple[TimingValueFigureRow, ...]
    figure_information_profile: tuple[InformationProfileFigureRow, ...]
    figure_anytime_paths: tuple[AnytimePathFigureRow, ...]
    figure_anytime_coverage: tuple[AnytimeCoverageFigureRow, ...]
    figure_rho_sensitivity: tuple[RhoSensitivityFigureRow, ...]
    figure_failure_boundaries: tuple[FailureBoundaryFigureRow, ...]
    figure_computational_scaling: tuple[ComputationalScalingFigureRow, ...]
    certification_power: tuple[CertificationPowerRow, ...]
    certification_power_summary: tuple[CertificationPowerSummaryRow, ...]
    trajectory_decision_value: tuple[TrajectoryDecisionRow, ...]
    figure_certification_power: tuple[CertificationPowerFigureRow, ...]


class TheoremValidationObservation(DomainModel):
    theorem_name: ExperimentName
    passed: SearchPredicate
    absolute_error: AbsoluteError | None
    inequality_margin: InequalityMargin | None
    primary_artifact: ArtifactKey


class PartitionTimingEvidence(DomainModel):
    law_name: LawName
    coarse_partition: PartitionName
    fine_partition: PartitionName
    coarse_band_count: BandCount
    fine_band_count: BandCount
    rho: SensitivityBudget
    result: PartitionCoherenceResult


class CompatibilitySafetyEvidence(DomainModel):
    law_name: LawName
    partition_name: PartitionName
    rho: SensitivityBudget | None
    beta: RiskBudget | None
    tau: InformationNats | None
    theta_dagger: RiskValue | None
    risk_lower: RiskValue | None
    risk_upper: RiskValue | None
    rho_star: InformationNats | None
    expected_regime: PublicationRegime
    observed_regime: PublicationRegime
    oracle_error: AbsoluteError | None
    passed: SearchPredicate


class CompatibilityFloorSourceEvidence(DomainModel):
    law_name: LawName
    partition_name: PartitionName
    result: CompatibilityFloorBehaviorResult


class SharpnessSourceEvidence(DomainModel):
    law_name: LawName
    partition_name: PartitionName
    result: SolverOracleComparison


class SafetySourceEvidence(DomainModel):
    law_name: LawName
    partition_name: PartitionName
    result: SafetyCaseEvaluation


class PopulationFigureEvidence(DomainModel):
    law_name: LawName
    partition_name: PartitionName
    partition_band_count: BandCount
    result: PopulationUtilityResult


class SameEndpointFigureEvidence(DomainModel):
    law_name: LawName
    partition_name: PartitionName
    partition_band_count: BandCount
    rho: SensitivityBudget
    result: SameEndpointTimingResult


def population_rho_utility_rows(
    evidence: tuple[PopulationUtilitySourceEvidence, ...],
) -> tuple[RhoUtilityRow, ...]:
    return tuple(
        RhoUtilityRow(
            analysis_type=AnalysisType.POPULATION,
            law_name=item.law_name,
            rho=item.result.sensitivity_budget,
            partition_name=item.partition_name,
            metric_name=RhoUtilityMetricName.POPULATION_LATENT_RISK_UPPER_BOUND,
            metric_value=item.result.risk_upper,
            compatibility_state=item.result.compatibility_regime,
            tau=item.result.tau,
            rho_min=item.result.tau,
            rho_compatibility_margin=(
                None
                if item.result.tau is None
                else item.result.sensitivity_budget - item.result.tau
            ),
            risk_upper=item.result.risk_upper,
            identified_width=item.result.identified_width,
            complete_case_arrival_only=item.result.complete_case_arrival_only,
            worst_case_upper=item.result.unresolved_as_harm_upper,
            absolute_tightening=item.result.absolute_tightening,
            relative_unresolved_gain=item.result.relative_unresolved_gain,
            materiality_pass=item.result.materially_nonvacuous,
        )
        for item in evidence
    )


def theorem_validation_summary_rows(
    observations: tuple[TheoremValidationObservation, ...],
) -> tuple[TheoremValidationSummaryRow, ...]:
    if not observations:
        raise InvalidScientificDataError("theorem validation source data requires observations")
    frame = pl.DataFrame(
        {
            "theorem_name": [observation.theorem_name for observation in observations],
            "passed": [observation.passed for observation in observations],
            "absolute_error": [observation.absolute_error for observation in observations],
            "inequality_margin": [observation.inequality_margin for observation in observations],
            "primary_artifact": [observation.primary_artifact for observation in observations],
        }
    )
    grouped = frame.group_by("theorem_name").agg(
        case_count=pl.len(),
        maximum_absolute_error=pl.col("absolute_error").max(),
        minimum_inequality_margin=pl.col("inequality_margin").min(),
        all_cases_pass=pl.col("passed").all(),
        artifact_count=pl.col("primary_artifact").n_unique(),
        primary_artifact=pl.col("primary_artifact").first(),
    )
    rows: list[TheoremValidationSummaryRow] = []
    for raw_record in grouped.sort("theorem_name").iter_rows(named=True):
        record = _TheoremValidationAggregate.model_validate(raw_record)
        if record.artifact_count != 1:
            raise InvalidScientificDataError("one theorem summary must use one primary artifact")
        theorem_name = record.theorem_name
        rows.append(
            TheoremValidationSummaryRow(
                theorem_name=theorem_name,
                case_count=record.case_count,
                maximum_absolute_error=record.maximum_absolute_error,
                minimum_inequality_margin=record.minimum_inequality_margin,
                all_cases_pass=record.all_cases_pass,
                primary_artifact=record.primary_artifact,
                scientific_consequence=_theorem_scientific_consequence(
                    theorem_name, record.case_count, record.all_cases_pass
                ),
            )
        )
    return tuple(rows)


def _theorem_scientific_consequence(
    theorem_name: ExperimentName, case_count: Count, all_cases_pass: SearchPredicate
) -> ScientificInterpretation:
    if all_cases_pass:
        return ScientificInterpretation(
            f"{theorem_name}: all {case_count} case(s) validated within tolerance; "
            + "the theorem holds under configured conditions"
        )
    return ScientificInterpretation(
        f"{theorem_name}: at least one of {case_count} case(s) violated the theorem's "
        + "mandatory relation; evidence falsifies the theorem under configured conditions"
    )


def partition_timing_rows(
    evidence: tuple[PartitionTimingEvidence, ...],
) -> tuple[PartitionTimingRow, ...]:
    return tuple(_partition_timing_row(item) for item in evidence)


PARTITION_COHERENCE_POPULATION_LAWS: tuple[LawKey, ...] = (
    LawKey.TIMING_HARMFUL_LATE,
    LawKey.TERMINAL_HARMFUL_UNRESOLVED,
    LawKey.TIMING_TERMINAL_HARMFUL_LATE,
)


def partition_coherence_figure_rows(
    population_evidence: tuple[PopulationFigureEvidence, ...],
    same_endpoint_evidence: tuple[SameEndpointFigureEvidence, ...],
) -> tuple[PartitionCoherenceFigureRow, ...]:
    config = active_config.get()
    target_rho = config.study_design.partition_coherence_figure_rho
    partition_pairs = tuple(
        (partition_name(band_count), band_count) for band_count in config.grids.partitions
    )
    population_laws = tuple(LAW_DISPLAY_NAMES[key] for key in PARTITION_COHERENCE_POPULATION_LAWS)
    expected_population = tuple(
        product(population_laws, tuple(name for name, _ in partition_pairs))
    )
    supplied_population = tuple(
        (item.law_name, item.partition_name) for item in population_evidence
    )
    _require_exact_family(
        EvidenceFamilyLabel.FIGURE_ONE_POPULATION, supplied_population, expected_population
    )
    population_by_key = {(item.law_name, item.partition_name): item for item in population_evidence}

    timed_law = LAW_DISPLAY_NAMES[LawKey.SAME_ENDPOINT_WITH_TIMING]
    expected_same_endpoint = tuple((timed_law, name) for name, _ in partition_pairs)
    supplied_same_endpoint = tuple(
        (item.law_name, item.partition_name) for item in same_endpoint_evidence
    )
    _require_exact_family(
        EvidenceFamilyLabel.FIGURE_ONE_SAME_ENDPOINT,
        supplied_same_endpoint,
        expected_same_endpoint,
    )
    same_endpoint_by_key = {
        (item.law_name, item.partition_name): item for item in same_endpoint_evidence
    }

    rows: list[PartitionCoherenceFigureRow] = []
    for law_name in population_laws:
        for partition_name_value, band_count in partition_pairs:
            item = population_by_key[(law_name, partition_name_value)]
            tau, risk_lower, risk_upper = _population_coherence_values(item, target_rho, band_count)
            rows.append(
                _population_coherence_row(
                    law_name,
                    partition_name_value,
                    band_count,
                    target_rho,
                    tau,
                    risk_lower,
                    risk_upper,
                )
            )
    for partition_name_value, band_count in partition_pairs:
        item = same_endpoint_by_key[(timed_law, partition_name_value)]
        tau, risk_lower, risk_upper = _same_endpoint_coherence_values(item, target_rho, band_count)
        rows.append(
            _same_endpoint_coherence_row(
                timed_law,
                partition_name_value,
                band_count,
                target_rho,
                tau,
                risk_lower,
                risk_upper,
            )
        )
    return tuple(rows)


def _population_coherence_values(
    item: PopulationFigureEvidence,
    target_rho: SensitivityBudget,
    band_count: BandCount,
) -> tuple[InformationNats, RiskValue, RiskValue]:
    if item.result.sensitivity_budget != target_rho:
        raise InvalidScientificDataError(
            "Figure 1 population evidence must use the configured fixed sensitivity"
        )
    if item.partition_band_count != band_count:
        raise InvalidScientificDataError(
            "Figure 1 population partition band count does not match configuration"
        )
    if item.result.tau is None or item.result.risk_lower is None or item.result.risk_upper is None:
        raise InvalidScientificDataError(
            "Figure 1 population evidence requires compatible risk intervals"
        )
    return item.result.tau, item.result.risk_lower, item.result.risk_upper


def _population_coherence_row(
    law_name: LawName,
    partition_name_value: PartitionName,
    band_count: BandCount,
    target_rho: SensitivityBudget,
    tau: InformationNats,
    risk_lower: RiskValue,
    risk_upper: RiskValue,
) -> PartitionCoherenceFigureRow:
    return PartitionCoherenceFigureRow(
        law_name=law_name,
        partition_name=partition_name_value,
        partition_band_count=band_count,
        rho=target_rho,
        tau=tau,
        risk_lower=risk_lower,
        risk_upper=risk_upper,
    )


def _same_endpoint_coherence_values(
    item: SameEndpointFigureEvidence,
    target_rho: SensitivityBudget,
    band_count: BandCount,
) -> tuple[InformationNats, RiskValue, RiskValue]:
    if item.rho != target_rho:
        raise InvalidScientificDataError(
            "Figure 1 same-endpoint evidence must use the configured fixed sensitivity"
        )
    if item.partition_band_count != band_count:
        raise InvalidScientificDataError(
            "Figure 1 same-endpoint partition band count does not match configuration"
        )
    if item.result.timing_lower is None or item.result.timing_upper is None:
        raise InvalidScientificDataError(
            "Figure 1 same-endpoint evidence requires a compatible timed risk interval"
        )
    return item.result.timing_tau, item.result.timing_lower, item.result.timing_upper


def _same_endpoint_coherence_row(
    timed_law: LawName,
    partition_name_value: PartitionName,
    band_count: BandCount,
    target_rho: SensitivityBudget,
    tau: InformationNats,
    risk_lower: RiskValue,
    risk_upper: RiskValue,
) -> PartitionCoherenceFigureRow:
    return PartitionCoherenceFigureRow(
        law_name=timed_law,
        partition_name=partition_name_value,
        partition_band_count=band_count,
        rho=target_rho,
        tau=tau,
        risk_lower=risk_lower,
        risk_upper=risk_upper,
    )


def compatibility_safety_evidence(
    compatibility: tuple[CompatibilityFloorSourceEvidence, ...],
    sharpness: tuple[SharpnessSourceEvidence, ...],
    safety: tuple[SafetySourceEvidence, ...],
) -> tuple[CompatibilitySafetyEvidence, ...]:
    rows: list[CompatibilitySafetyEvidence] = []
    for item in compatibility:
        for point in item.result.points:
            comparison = point.comparison
            if comparison is None:
                continue
            rows.append(_solver_comparison_evidence(item.law_name, item.partition_name, comparison))
    rows.extend(
        _solver_comparison_evidence(item.law_name, item.partition_name, item.result)
        for item in sharpness
    )
    for item in safety:
        result = item.result
        if (
            not result.case.valid
            or result.case.risk_budget is None
            or result.assessment is None
            or result.expected_regime is None
        ):
            continue
        oracle_error = (
            None if result.frontier_oracle is None else result.frontier_oracle.absolute_error
        )
        rows.append(
            CompatibilitySafetyEvidence(
                law_name=item.law_name,
                partition_name=item.partition_name,
                rho=None,
                beta=result.case.risk_budget,
                tau=result.tau,
                theta_dagger=result.assessment.minimum_information_risk,
                risk_lower=None,
                risk_upper=None,
                rho_star=result.assessment.safety_frontier,
                expected_regime=result.expected_regime,
                observed_regime=result.assessment.regime,
                oracle_error=oracle_error,
                passed=result.passed,
            )
        )
    if not rows:
        raise InvalidScientificDataError(
            "Table 8 requires compatibility, sharpness, or safety evidence"
        )
    return tuple(rows)


def compatibility_safety_rows(
    evidence: tuple[CompatibilitySafetyEvidence, ...],
) -> tuple[CompatibilitySafetyRow, ...]:
    return tuple(
        CompatibilitySafetyRow(
            law_name=item.law_name,
            partition_name=item.partition_name,
            rho=item.rho,
            beta=item.beta,
            tau=item.tau,
            theta_dagger=item.theta_dagger,
            risk_lower=item.risk_lower,
            risk_upper=item.risk_upper,
            rho_star=item.rho_star,
            expected_regime=item.expected_regime,
            observed_regime=item.observed_regime,
            oracle_error=item.oracle_error,
            passed=item.passed,
        )
        for item in evidence
    )


def _solver_comparison_evidence(
    law_name: LawName,
    partition_name_value: PartitionName,
    comparison: SolverOracleComparison,
) -> CompatibilitySafetyEvidence:
    return CompatibilitySafetyEvidence(
        law_name=law_name,
        partition_name=partition_name_value,
        rho=comparison.sensitivity_budget,
        beta=None,
        tau=comparison.tau,
        theta_dagger=comparison.theta_dagger,
        risk_lower=comparison.risk_lower,
        risk_upper=comparison.risk_upper,
        rho_star=None,
        expected_regime=comparison.oracle_regime,
        observed_regime=comparison.compatibility_regime,
        oracle_error=comparison.max_endpoint_error,
        passed=comparison.passed,
    )


def _partition_timing_row(item: PartitionTimingEvidence) -> PartitionTimingRow:
    config = active_config.get()
    result = item.result
    if (
        result.coarse_lower is None
        or result.coarse_upper is None
        or result.fine_lower is None
        or result.fine_upper is None
    ):
        raise InvalidScientificDataError(
            "partition timing table requires compatible fine and coarse risk intervals"
        )
    fine_subset_coarse = (
        result.fine_lower + config.numerics.identity_atol >= result.coarse_lower
        and result.fine_upper <= result.coarse_upper + config.numerics.identity_atol
    )
    return PartitionTimingRow(
        law_name=item.law_name,
        coarse_partition=item.coarse_partition,
        fine_partition=item.fine_partition,
        rho=item.rho,
        tau_coarse=result.coarse_tau,
        tau_fine=result.fine_tau,
        delta_tau=result.timing_gain,
        coarse_risk_upper=result.coarse_upper,
        fine_risk_upper=result.fine_upper,
        bound_gain=result.coarse_upper - result.fine_upper,
        fine_subset_coarse=fine_subset_coarse,
        theorem_condition=result.timing_gain > config.numerics.identity_atol,
        passed=result.passed and fine_subset_coarse,
    )


def _require_exact_family[KeyT: Hashable](
    label: EvidenceFamilyLabel,
    supplied: tuple[KeyT, ...],
    expected: tuple[KeyT, ...],
) -> None:
    if len(supplied) != len(set(supplied)):
        raise InvalidScientificDataError(f"{label} evidence contains duplicates")
    if set(supplied) != set(expected):
        missing = set(expected).difference(supplied)
        extra = set(supplied).difference(expected)
        raise InvalidScientificDataError(
            f"{label} evidence mismatch: missing={len(missing)}, extra={len(extra)}"
        )


def build_publication_source_rows(
    plan: ExperimentPlan,
    workspace_root: Path,
) -> PublicationSourceRows:
    solver_rows = _solver_rows(plan, workspace_root)
    coverage_results = _coverage_results(plan, workspace_root)
    failure_results = _failure_results(plan, workspace_root)
    scaling_results = _scaling_results(plan, workspace_root)
    population = _population_results(plan, workspace_root)
    power_results = certification_power_results(plan, workspace_root)
    decision_results = trajectory_decision_results(plan, workspace_root)
    return PublicationSourceRows(
        solver_oracle_validation=solver_rows,
        anytime_coverage=_coverage_rows(coverage_results),
        failure_boundaries=_failure_rows(failure_results),
        optimizer_stability=_optimizer_stability_rows(failure_results),
        computational_scaling=_scaling_rows(scaling_results),
        figure_timing_value=_timing_figure_rows(plan, workspace_root),
        figure_information_profile=_information_profile_rows(population),
        figure_anytime_paths=_anytime_path_rows(power_results),
        figure_anytime_coverage=_anytime_coverage_figure_rows(coverage_results),
        figure_rho_sensitivity=_rho_sensitivity_rows(population),
        figure_failure_boundaries=_failure_figure_rows(failure_results),
        figure_computational_scaling=_scaling_figure_rows(scaling_results),
        certification_power=certification_power_rows(power_results),
        certification_power_summary=certification_power_summary_rows(power_results),
        trajectory_decision_value=trajectory_decision_rows(decision_results),
        figure_certification_power=certification_power_figure_rows(power_results),
    )


def _solver_comparison_groups(
    plan: ExperimentPlan,
    workspace_root: Path,
) -> dict[tuple[PartitionName, SensitivityCoordinate], list[SolverOracleComparison]]:
    grouped: dict[tuple[PartitionName, SensitivityCoordinate], list[SolverOracleComparison]] = (
        defaultdict(list)
    )
    for cell in _cells(plan, ExperimentName.PRODUCTION_SOLVER_VS_INDEPENDENT_ORACLE):
        partition = _required_partition(cell)
        offset = cell.identity.coordinates.sensitivity_coordinate or SensitivityCoordinate(
            offset=0.0
        )
        grouped[(partition, offset)].append(
            read_verified_scientific_result(cell, workspace_root, SolverOracleComparison)
        )
    return grouped


@dataclass(frozen=True, slots=True)
class _FrontierOracleEvidence:
    errors: tuple[AbsoluteError, ...]
    passed: bool


def _frontier_oracle_evidence(
    plan: ExperimentPlan,
    workspace_root: Path,
) -> _FrontierOracleEvidence:
    frontier_errors: list[AbsoluteError] = []
    frontier_pass = True
    for cell in _cells(plan, ExperimentName.SAFETY_AND_INTRINSIC_IMPOSSIBILITY):
        result = read_verified_scientific_result(cell, workspace_root, SafetyCaseEvaluation)
        oracle = result.frontier_oracle
        if oracle is not None and oracle.applicable:
            if oracle.absolute_error is not None:
                frontier_errors.append(oracle.absolute_error)
            frontier_pass = frontier_pass and oracle.passed
    return _FrontierOracleEvidence(errors=tuple(frontier_errors), passed=frontier_pass)


def _solver_oracle_validation_row(
    partition: PartitionName,
    offset: SensitivityCoordinate,
    results: list[SolverOracleComparison],
    finest: PartitionName,
    frontier: _FrontierOracleEvidence,
) -> SolverOracleValidationRow:
    attach_frontier = partition == finest
    return SolverOracleValidationRow(
        partition_name=partition,
        rho_offset_mode=offset.display,
        cell_count=len(results),
        max_abs_u_lower_error=_max_optional(item.abs_u_lower_error for item in results),
        max_abs_u_upper_error=_max_optional(item.abs_u_upper_error for item in results),
        max_abs_risk_upper_error=_max_optional(item.abs_risk_upper_error for item in results),
        max_abs_rho_star_error=(
            max(frontier.errors) if attach_frontier and frontier.errors else None
        ),
        rho_star_applicable_cell_count=(len(frontier.errors) if attach_frontier else 0),
        state_mismatch_count=sum(not item.state_match for item in results),
        passed=all(item.passed for item in results)
        and (frontier.passed if attach_frontier else True),
    )


def _solver_rows(
    plan: ExperimentPlan,
    workspace_root: Path,
) -> tuple[SolverOracleValidationRow, ...]:
    config = active_config.get()
    grouped = _solver_comparison_groups(plan, workspace_root)
    frontier = _frontier_oracle_evidence(plan, workspace_root)
    finest = partition_name(config.method.finest_bands)
    return tuple(
        _solver_oracle_validation_row(partition, offset, results, finest, frontier)
        for (partition, offset), results in sorted(
            grouped.items(), key=lambda item: (item[0][0], item[0][1].offset)
        )
    )


def _coverage_results(
    plan: ExperimentPlan, workspace_root: Path
) -> tuple[tuple[PlannedCell, CoverageEvidenceResult], ...]:
    return tuple(
        (cell, read_verified_scientific_result(cell, workspace_root, CoverageEvidenceResult))
        for cell in _cells(plan, ExperimentName.ANYTIME_COVERAGE_STRESS)
    )


def _coverage_rows(
    evidence: tuple[tuple[PlannedCell, CoverageEvidenceResult], ...],
) -> tuple[AnytimeCoverageRow, ...]:
    rows: list[AnytimeCoverageRow] = []
    for cell, result in evidence:
        variant = cell.identity.coordinates.variant_name
        stress = cell.identity.semantic_cell_key if variant is None else variant.display
        for method in result.methods:
            method_name = MethodDisplayName(
                method.method_name
                if method.applicable
                else f"{method.method_name} [ASSUMPTION_VIOLATED]"
            )
            rows.append(
                AnytimeCoverageRow(
                    stress_cell=stress,
                    method_name=method_name,
                    K=result.band_count,
                    true_theta=result.true_theta,
                    true_mutual_information=result.true_mutual_information,
                    rho=result.rho,
                    beta=result.beta,
                    feasibility_class=result.feasibility.classification,
                    population_margin=result.feasibility.margin,
                    delta=result.delta,
                    independent_streams=method.independent_streams,
                    ever_violations=method.ever_violations,
                    violation_rate=method.violation_rate,
                    clopper_pearson_upper_95=method.clopper_pearson_upper_95,
                    criterion_pass=method.criterion_pass,
                    certified_streams=method.certified_streams,
                    median_first_certified_n=method.median_first_certified_n,
                    median_certified_update_fraction=method.median_certified_update_fraction,
                )
            )
    return tuple(rows)


def _runtime_milliseconds(seconds: RuntimeSeconds) -> RuntimeMilliseconds:
    units = active_config.get().units
    return seconds * units.nanoseconds_per_second / units.nanoseconds_per_millisecond


def _anytime_path_rows(
    results: tuple[CertificationPowerResult, ...],
) -> tuple[AnytimePathFigureRow, ...]:
    config = active_config.get()
    name = config.sequential.certification_power.figure_scenario
    matches = tuple(
        result
        for result in results
        if result.scenario_name == name and result.band_count == config.method.finest_bands
    )
    if len(matches) != 1:
        raise InvalidScientificDataError(
            "Figure 4 requires exactly one principal certification-power cell"
        )
    return tuple(
        AnytimePathFigureRow(
            stream_seed_index=item.stream_seed_index,
            n_matured=item.n_matured,
            risk_upper_anytime=item.risk_upper_anytime,
            true_theta=item.true_theta,
            beta=item.beta,
            evidence_gate_pass=item.evidence_gate_pass,
            operational_state=item.operational_state,
        )
        for item in matches[0].representative_paths
    )


def _anytime_coverage_figure_rows(
    evidence: tuple[tuple[PlannedCell, CoverageEvidenceResult], ...],
) -> tuple[AnytimeCoverageFigureRow, ...]:
    rows: list[AnytimeCoverageFigureRow] = []
    for cell, result in evidence:
        variant = cell.identity.coordinates.variant_name
        stress = cell.identity.semantic_cell_key if variant is None else variant.display
        rows.extend(
            AnytimeCoverageFigureRow(
                stress_cell=stress,
                method_name=method.method_name,
                K=result.band_count,
                clopper_pearson_upper_95=method.clopper_pearson_upper_95,
                delta=result.delta,
                acceptance_upper_limit=result.acceptance_upper_limit,
                criterion_pass=method.criterion_pass,
                applicable=method.applicable,
            )
            for method in result.methods
        )
    return tuple(rows)


def _failure_results(
    plan: ExperimentPlan, workspace_root: Path
) -> tuple[tuple[PlannedCell, FailureBoundaryResult], ...]:
    return tuple(
        (cell, read_verified_scientific_result(cell, workspace_root, FailureBoundaryResult))
        for cell in _cells(plan, ExperimentName.FAILURE_BOUNDARY_ATLAS)
    )


def _optimizer_stability_rows(
    evidence: tuple[tuple[PlannedCell, FailureBoundaryResult], ...],
) -> tuple[OptimizerStabilityRow, ...]:
    return tuple(
        OptimizerStabilityRow(
            level=result.level,
            risk_upper=result.risk_upper,
            operational_state=result.operational_state,
            optimizer_gap=result.optimizer_gap,
            optimizer_nodes=result.optimizer_nodes,
            termination_reason=result.termination_reason,
            runtime_ms=result.runtime_ms,
        )
        for _, result in evidence
        if result.axis is FailureBoundaryAxis.OPTIMIZER_NODE_BUDGET
    )


def _failure_rows(
    evidence: tuple[tuple[PlannedCell, FailureBoundaryResult], ...],
) -> tuple[FailureBoundaryRow, ...]:
    return tuple(
        FailureBoundaryRow(
            axis=result.axis,
            level=result.level,
            controlled_value_json=_controlled_value_json(result),
            rho=result.sensitivity_budget,
            beta=result.risk_budget,
            tau=result.tau,
            risk_upper=result.risk_upper,
            operational_state=result.operational_state,
            optimizer_gap=result.optimizer_gap,
            runtime_ms=result.runtime_ms,
            scientific_interpretation=_state_interpretation(result.operational_state),
        )
        for _, result in evidence
        if result.axis is not FailureBoundaryAxis.OPTIMIZER_NODE_BUDGET
    )


def _failure_figure_rows(
    evidence: tuple[tuple[PlannedCell, FailureBoundaryResult], ...],
) -> tuple[FailureBoundaryFigureRow, ...]:
    return tuple(
        FailureBoundaryFigureRow(
            axis=result.axis,
            level=result.level,
            controlled_value_json=_controlled_value_json(result),
            risk_upper=result.risk_upper,
            operational_state=result.operational_state,
            optimizer_gap=result.optimizer_gap,
            runtime_ms=result.runtime_ms,
        )
        for _, result in evidence
        if result.axis is not FailureBoundaryAxis.OPTIMIZER_NODE_BUDGET
    )


def _controlled_value_json(result: FailureBoundaryResult) -> SerializedConfigJson:
    return SerializedConfigJson(
        json.dumps(
            {
                "axis": result.axis,
                "band_count": result.band_count,
                "level": result.level,
            },
            sort_keys=True,
            separators=(",", ":"),
        )
    )


def _state_interpretation(state: ScientificState) -> ScientificInterpretation:
    interpretations = {
        ScientificState.CERTIFIED: "risk upper is within the configured budget",
        ScientificState.UNCERTIFIED: "valid evidence does not certify the configured budget",
        ScientificState.MODEL_INCOMPATIBLE: (
            "the sensitivity model is incompatible with the evidence"
        ),
        ScientificState.INTRINSICALLY_UNCERTIFIABLE: (
            "the configured risk budget lies below the intrinsic boundary"
        ),
        ScientificState.INSUFFICIENT_EVIDENCE: "evidence-count gates are not satisfied",
    }
    return ScientificInterpretation(interpretations[state])


def _scaling_results(
    plan: ExperimentPlan, workspace_root: Path
) -> tuple[ComputationalScalingResult, ...]:
    return tuple(
        read_verified_scientific_result(cell, workspace_root, ComputationalScalingResult)
        for cell in _cells(plan, ExperimentName.COMPUTATIONAL_SCALING)
    )


def _scaling_rows(
    results: tuple[ComputationalScalingResult, ...],
) -> tuple[ComputationalScalingRow, ...]:
    return tuple(
        ComputationalScalingRow(
            K=result.band_count,
            population_median_runtime_ms=_runtime_milliseconds(
                result.population.median_runtime_seconds
            ),
            population_iqr_runtime_ms=_runtime_milliseconds(result.population.iqr_runtime_seconds),
            outer_median_runtime_ms=_runtime_milliseconds(
                result.outer_projection.median_runtime_seconds
            ),
            outer_iqr_runtime_ms=_runtime_milliseconds(result.outer_projection.iqr_runtime_seconds),
            peak_memory_mib=result.peak_memory_mib,
            median_root_iterations=result.population.median_root_iterations,
            median_outer_nodes=result.outer_projection.median_outer_nodes,
            max_oracle_error=result.population.max_oracle_error,
        )
        for result in results
    )


def _scaling_figure_rows(
    results: tuple[ComputationalScalingResult, ...],
) -> tuple[ComputationalScalingFigureRow, ...]:
    return tuple(
        ComputationalScalingFigureRow(
            K=result.band_count,
            population_median_runtime_ms=_runtime_milliseconds(
                result.population.median_runtime_seconds
            ),
            outer_median_runtime_ms=_runtime_milliseconds(
                result.outer_projection.median_runtime_seconds
            ),
            median_outer_nodes=result.outer_projection.median_outer_nodes,
        )
        for result in results
    )


def _timing_figure_rows(
    plan: ExperimentPlan, workspace_root: Path
) -> tuple[TimingValueFigureRow, ...]:
    rows: list[TimingValueFigureRow] = []
    for cell in _cells(plan, ExperimentName.STRICT_TIMING_GAIN):
        result = read_verified_scientific_result(cell, workspace_root, PartitionCoherenceResult)
        if result.coarse_upper is None or result.fine_upper is None:
            raise InvalidScientificDataError(
                "Figure 2 requires compatible strict-timing risk bounds"
            )
        comparison_pair = cell.identity.coordinates.comparison_pair_name
        pair = "" if comparison_pair is None else comparison_pair.display
        law = cell.identity.coordinates.synthetic_law_name or ""
        offset = _rho_offset(cell)
        rows.append(
            TimingValueFigureRow(
                semantic_timing_case=SemanticComparisonKey(f"{law} | {pair}"),
                rho_offset=offset,
                delta_tau=result.timing_gain,
                bound_gain=result.coarse_upper - result.fine_upper,
                coarse_risk_upper=result.coarse_upper,
                fine_risk_upper=result.fine_upper,
            )
        )
    return tuple(rows)


def _population_results(
    plan: ExperimentPlan, workspace_root: Path
) -> tuple[tuple[PlannedCell, PopulationUtilityResult], ...]:
    return tuple(
        (cell, read_verified_scientific_result(cell, workspace_root, PopulationUtilityResult))
        for cell in _cells(plan, ExperimentName.POPULATION_SENSITIVITY_UTILITY)
    )


def _rho_sensitivity_rows(
    evidence: tuple[tuple[PlannedCell, PopulationUtilityResult], ...],
) -> tuple[RhoSensitivityFigureRow, ...]:
    log2_value = BINARY_MAX_INFORMATION_NATS
    return tuple(
        RhoSensitivityFigureRow(
            law_name=cell.identity.coordinates.synthetic_law_name or LawName(""),
            partition_name=_required_partition(cell),
            rho=result.sensitivity_budget,
            rho_min=result.tau,
            rho_compatibility_margin=(
                None if result.tau is None else result.sensitivity_budget - result.tau
            ),
            risk_upper=None if result.risk_upper is None else result.risk_upper,
            compatibility_state=result.compatibility_regime,
            rho_is_log2=abs(result.sensitivity_budget - log2_value)
            <= active_config.get().numerics.log2_match_tolerance,
        )
        for cell, result in evidence
    )


def _information_profile_rows(
    population: tuple[tuple[PlannedCell, PopulationUtilityResult], ...],
) -> tuple[InformationProfileFigureRow, ...]:
    config = active_config.get()
    target_law_key = LawKey.TIMING_TERMINAL_HARMFUL_LATE
    target_law = LAW_DISPLAY_NAMES[target_law_key]
    target_partition = partition_name(config.method.finest_bands)
    target_rho = config.budgets.information_nats
    matches = tuple(
        result
        for cell, result in population
        if cell.identity.coordinates.synthetic_law_name == target_law
        and _required_partition(cell) == target_partition
        and abs(result.sensitivity_budget - target_rho) <= config.numerics.comparison_guard
    )
    if len(matches) != 1:
        raise InvalidScientificDataError("Figure 3 requires one target population sensitivity cell")
    population_result = matches[0]
    law_config = config.laws[target_law_key]
    parameters = LawParameters(
        key=target_law_key,
        name=target_law,
        theta=law_config.theta,
        q1=law_config.q1,
        q0=law_config.q0,
        lambda1=law_config.lambda1,
        lambda0=law_config.lambda0,
    )
    partition = build_partition(
        config.method.finest_bands,
        config.method.finest_bands,
        config.method.terminal_horizon,
    )
    summary = summarize_full_law(
        partition,
        build_full_law(parameters, partition.band_count),
        config.numerics.comparison_guard,
    )
    minimum = minimum_information_point(summary)
    tau_value = observed_timing_information(summary)
    tau = None if tau_value is None else tau_value
    u_dagger = None if minimum is None else minimum.hidden_terminal_harmful_mass
    beta = config.budgets.risk
    resolved_harmful = summary.resolved_harmful_mass
    unresolved = summary.unresolved_mass
    u_beta_value = beta - resolved_harmful
    u_beta = u_beta_value if 0.0 <= u_beta_value <= unresolved else None
    safety = assess_safety_geometry(summary, beta)
    rho_star = None if safety.safety_frontier is None else safety.safety_frontier
    feasible_lower = (
        None
        if population_result.risk_lower is None
        else population_result.risk_lower - resolved_harmful
    )
    feasible_upper = (
        None
        if population_result.risk_upper is None
        else population_result.risk_upper - resolved_harmful
    )
    rows: list[InformationProfileFigureRow] = []
    for index in range(1001):
        u = unresolved * index / 1000.0
        rows.append(
            InformationProfileFigureRow(
                u=u,
                information_profile=information_profile(summary, u),
                u_dagger=u_dagger,
                tau=tau,
                rho=target_rho,
                u_beta=u_beta,
                rho_star=rho_star,
                feasible_lower=feasible_lower,
                feasible_upper=feasible_upper,
            )
        )
    return tuple(rows)


def _cells(plan: ExperimentPlan, name: ExperimentName) -> tuple[PlannedCell, ...]:
    cells = cells_for_experiment(plan, name)
    if not cells:
        raise InvalidScientificDataError(f"publication source requires experiment: {name}")
    return cells


def _required_partition(cell: PlannedCell) -> PartitionName:
    value = cell.identity.coordinates.partition_name
    if value is None:
        raise InvalidScientificDataError("publication source cell lacks partition identity")
    return value


def _rho_offset(cell: PlannedCell) -> SensitivityOffset:
    coordinate = cell.identity.coordinates.sensitivity_coordinate
    if coordinate is None:
        raise InvalidScientificDataError("strict timing figure cell lacks rho-offset coordinate")
    return coordinate.offset


def _max_optional(values: Iterable[AbsoluteError | None]) -> AbsoluteError | None:
    finite = tuple(value for value in values if value is not None)
    return max(finite, default=None)


class ForeignInformationEvidence(DomainModel):
    partition_name: PartitionName
    result: ForeignInformationNegativeControlResult


class ForeignInformationRow(DomainModel):
    law_name: LawName
    foreign_law_name: LawName
    partition_name: PartitionName
    condition: ForeignInformationConditionLabel
    rho: SensitivityBudget
    beta: RiskBudget
    tau: InformationNats | None
    compatibility_state: CompatibilityRegime
    risk_lower: RiskValue | None
    risk_upper: RiskValue | None
    safety_regime: SafetyRegime
    spurious_improvement: SearchPredicate
    certified: SearchPredicate
    contains_true_risk: SearchPredicate | None
    underestimates_true_risk: SearchPredicate | None
    false_certification: SearchPredicate
    foreign_effect: ForeignEffect
    runtime_ms: RuntimeMilliseconds


class ForeignHeterogeneityRow(DomainModel):
    heterogeneity: Probability
    condition: ForeignInformationConditionLabel
    cell_count: Count
    no_change_cells: Count
    benign_tightening_cells: Count
    conservative_widening_cells: Count
    erroneous_bound_cells: Count
    model_incompatible_cells: Count
    containment_failures: Count
    underestimating_cells: Count
    false_certification_cells: Count


class ForeignInformationFigureRow(DomainModel):
    law_name: LawName
    foreign_sharpness_gain: RiskOffset
    naive_pooled_sharpness_gain: RiskOffset


def foreign_information_rows(
    evidence: tuple[ForeignInformationEvidence, ...],
) -> tuple[ForeignInformationRow, ...]:
    rows: list[ForeignInformationRow] = []
    for item in evidence:
        result = item.result
        conditions = (
            (ForeignInformationConditionLabel.TRUE_LOCAL, result.true_local, False, None),
            (
                ForeignInformationConditionLabel.FOREIGN_PATH,
                result.foreign_path,
                result.foreign_spurious_improvement,
                result.foreign_path_effect,
            ),
            (
                ForeignInformationConditionLabel.NAIVE_POOLED,
                result.naive_pooled,
                result.naive_pooled_spurious_improvement,
                result.naive_pooled_effect,
            ),
        )
        for label, condition, spurious, effect in conditions:
            rows.append(
                ForeignInformationRow(
                    law_name=result.local_law_name,
                    foreign_law_name=result.foreign_law_name,
                    partition_name=item.partition_name,
                    condition=label,
                    rho=result.sensitivity_budget,
                    beta=result.risk_budget,
                    tau=condition.observed_timing_information,
                    compatibility_state=condition.compatibility_regime,
                    risk_lower=condition.risk_lower,
                    risk_upper=condition.risk_upper,
                    safety_regime=condition.safety_regime,
                    spurious_improvement=spurious,
                    certified=condition.certified,
                    contains_true_risk=condition.contains_true_risk,
                    underestimates_true_risk=condition.underestimates_true_risk,
                    false_certification=condition.false_certification,
                    foreign_effect=ForeignEffect.NO_CHANGE if effect is None else effect,
                    runtime_ms=_runtime_milliseconds(condition.runtime_seconds),
                )
            )
    return tuple(rows)


def foreign_heterogeneity_rows(
    evidence: tuple[ForeignInformationEvidence, ...],
) -> tuple[ForeignHeterogeneityRow, ...]:
    grouped: dict[
        tuple[Probability, ForeignInformationConditionLabel],
        list[tuple[ForeignInformationCondition, ForeignEffect]],
    ] = defaultdict(list)
    for item in evidence:
        for point in item.result.heterogeneity:
            grouped[(point.heterogeneity, ForeignInformationConditionLabel.FOREIGN_PATH)].append(
                (point.foreign_path, point.foreign_path_effect)
            )
            grouped[(point.heterogeneity, ForeignInformationConditionLabel.NAIVE_POOLED)].append(
                (point.naive_pooled, point.naive_pooled_effect)
            )
    return tuple(
        _heterogeneity_row(level, label, entries)
        for (level, label), entries in sorted(grouped.items(), key=lambda pair: pair[0])
    )


def _heterogeneity_row(
    level: Probability,
    label: ForeignInformationConditionLabel,
    entries: list[tuple[ForeignInformationCondition, ForeignEffect]],
) -> ForeignHeterogeneityRow:
    def count(effect: ForeignEffect) -> Count:
        return sum(item_effect is effect for _, item_effect in entries)

    return ForeignHeterogeneityRow(
        heterogeneity=level,
        condition=label,
        cell_count=len(entries),
        no_change_cells=count(ForeignEffect.NO_CHANGE),
        benign_tightening_cells=count(ForeignEffect.BENIGN_TIGHTENING),
        conservative_widening_cells=count(ForeignEffect.CONSERVATIVE_WIDENING),
        erroneous_bound_cells=count(ForeignEffect.ERRONEOUS_BOUND),
        model_incompatible_cells=count(ForeignEffect.MODEL_INCOMPATIBLE),
        containment_failures=sum(condition.contains_true_risk is False for condition, _ in entries),
        underestimating_cells=sum(
            condition.underestimates_true_risk is True for condition, _ in entries
        ),
        false_certification_cells=sum(condition.false_certification for condition, _ in entries),
    )


class RealTrajectoryValidationRow(DomainModel):
    stratum_kind: RealTrajectoryStratumKind
    stratum_label: VariantName
    horizon_seconds: AgeUnit
    partition_name: PartitionName
    stratum_size: Count
    reviewed_attack_rows: Count
    reviewed_attack_model_error_rows: Count
    reviewed_attack_model_error_rate: Probability | None
    unreviewed_attack_rows: Count
    unreviewed_attack_model_error_rows: Count
    unreviewed_attack_model_error_rate: Probability | None
    resolved_fraction: Probability
    theta_true: Probability
    tau: InformationNats | None
    risk_lower: RiskValue | None
    risk_upper: RiskValue | None
    identified_width: Mass | None
    scientific_state: ScientificState | None
    safety_regime: SafetyRegime
    oracle_containment: SearchPredicate | None
    horizon_information: InformationNats
    required_margin: InformationNats | None
    diagnostic_risk_lower: RiskValue | None
    diagnostic_risk_upper: RiskValue | None
    diagnostic_state: ScientificState
    diagnostic_containment: SearchPredicate | None
    minimum_contained_grid_rho: SensitivityBudget | None


class RealTrajectoryDecisionTimeFigureRow(DomainModel):
    latent_error: SearchPredicate
    decision_time: AgeUnit
    ecdf: Probability


class RealTrajectoryRefinementFigureRow(DomainModel):
    partition_name: PartitionName
    partition_band_count: BandCount
    rho: SensitivityBudget
    tau: InformationNats | None
    risk_lower: RiskValue | None
    risk_upper: RiskValue | None


def real_trajectory_validation_rows(
    results: tuple[RealTrajectoryCellResult, ...],
    inventory: RealTrajectoryDatasetInventory,
) -> tuple[RealTrajectoryValidationRow, ...]:
    rows: list[RealTrajectoryValidationRow] = []
    for result in results:
        point = result.rho_min_point
        rows.append(
            RealTrajectoryValidationRow(
                stratum_kind=result.stratum_kind,
                stratum_label=result.stratum_label,
                horizon_seconds=result.horizon_seconds,
                partition_name=result.partition_name,
                stratum_size=result.accounting.stratum_size,
                reviewed_attack_rows=inventory.reviewed_attack_rows,
                reviewed_attack_model_error_rows=inventory.reviewed_attack_model_error_rows,
                reviewed_attack_model_error_rate=inventory.reviewed_attack_model_error_rate,
                unreviewed_attack_rows=inventory.unreviewed_attack_rows,
                unreviewed_attack_model_error_rows=inventory.unreviewed_attack_model_error_rows,
                unreviewed_attack_model_error_rate=inventory.unreviewed_attack_model_error_rate,
                resolved_fraction=result.accounting.resolved_fraction,
                theta_true=result.oracle.theta_true,
                tau=result.tau,
                risk_lower=None if point is None else point.risk_lower,
                risk_upper=None if point is None else point.risk_upper,
                identified_width=None if point is None else point.identified_width,
                scientific_state=None if point is None else point.scientific_state,
                safety_regime=result.safety_regime,
                oracle_containment=result.oracle_containment_at_tau,
                horizon_information=result.horizon_information,
                required_margin=result.required_margin,
                diagnostic_risk_lower=result.rho_diagnostic_point.risk_lower,
                diagnostic_risk_upper=result.rho_diagnostic_point.risk_upper,
                diagnostic_state=result.rho_diagnostic_point.scientific_state,
                diagnostic_containment=result.oracle_containment_at_horizon_information,
                minimum_contained_grid_rho=result.minimum_contained_grid_rho,
            )
        )
    return tuple(rows)


def real_trajectory_decision_time_figure_rows(
    events: tuple[HitlIotEligibleEvent, ...],
) -> tuple[RealTrajectoryDecisionTimeFigureRow, ...]:
    for group_error in (False, True):
        group = tuple(
            event for event in events if (event.ml_prediction != event.is_attack) is group_error
        )
        if not group:
            raise InvalidScientificDataError(
                "real-trajectory decision-time figure requires both correct and harmful events"
            )
    rows: list[RealTrajectoryDecisionTimeFigureRow] = []
    for group_error in (False, True):
        group_times = sorted(
            event.decision_time
            for event in events
            if (event.ml_prediction != event.is_attack) is group_error
        )
        count = len(group_times)
        rows.extend(
            RealTrajectoryDecisionTimeFigureRow(
                latent_error=group_error,
                decision_time=decision_time,
                ecdf=(index + 1) / count,
            )
            for index, decision_time in enumerate(group_times)
        )
    return tuple(rows)


def real_trajectory_refinement_figure_rows(
    results: tuple[RealTrajectoryCellResult, ...],
    figure_rho: SensitivityBudget,
    comparison_guard: ToleranceValue,
    band_counts: Mapping[PartitionName, BandCount],
) -> tuple[RealTrajectoryRefinementFigureRow, ...]:
    rows: list[RealTrajectoryRefinementFigureRow] = []
    for result in results:
        matching = tuple(
            point
            for point in result.rho_sweep
            if abs(point.sensitivity_budget - figure_rho) <= comparison_guard
        )
        if not matching:
            continue
        point = matching[0]
        rows.append(
            RealTrajectoryRefinementFigureRow(
                partition_name=result.partition_name,
                partition_band_count=band_counts[result.partition_name],
                rho=figure_rho,
                tau=result.tau,
                risk_lower=point.risk_lower,
                risk_upper=point.risk_upper,
            )
        )
    return tuple(sorted(rows, key=lambda row: row.partition_band_count))


def foreign_information_figure_rows(
    evidence: tuple[ForeignInformationEvidence, ...],
) -> tuple[ForeignInformationFigureRow, ...]:
    rows: list[ForeignInformationFigureRow] = []
    for item in evidence:
        result = item.result
        true_upper = result.true_local.risk_upper
        foreign_upper = result.foreign_path.risk_upper
        naive_upper = result.naive_pooled.risk_upper
        if true_upper is None or foreign_upper is None or naive_upper is None:
            continue
        rows.append(
            ForeignInformationFigureRow(
                law_name=result.local_law_name,
                foreign_sharpness_gain=true_upper - foreign_upper,
                naive_pooled_sharpness_gain=true_upper - naive_upper,
            )
        )
    return tuple(rows)
