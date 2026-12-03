from __future__ import annotations

from enum import StrEnum

from trajcert.analysis import population_gain
from trajcert.config import active_config
from trajcert.data.laws import (
    LawParameters,
    ObservableSummary,
    TrajectoryPartition,
    build_full_law,
    build_partition,
    coarsen_summary,
    summarize_law_on_partition,
)
from trajcert.math.information import (
    minimum_information_point,
    observed_timing_information,
    profile_difference,
    timing_gain,
)
from trajcert.math.oracle import direct_mutual_information, solve_information_oracle
from trajcert.math.safety import assess_safety_geometry
from trajcert.math.solver import (
    complete_case_arrival_only,
    sharp_risk_set,
    unresolved_as_harm_upper,
)
from trajcert.types import (
    AbsoluteError,
    AbsoluteTightening,
    BandCount,
    CompatibilityRegime,
    DomainModel,
    InformationNats,
    LawName,
    Mass,
    Probability,
    RelativeUnresolvedGain,
    RiskBudget,
    RiskOffset,
    RiskValue,
    ScientificState,
    SensitivityBudget,
    ToleranceValue,
    mass_tuple,
)


class PartitionCoherenceResult(DomainModel):
    passed: bool
    fine_tau: InformationNats
    coarse_tau: InformationNats
    timing_gain: InformationNats
    fine_lower: RiskValue | None
    fine_upper: RiskValue | None
    coarse_lower: RiskValue | None
    coarse_upper: RiskValue | None
    max_profile_difference_error: AbsoluteError


class SameEndpointTimingResult(DomainModel):
    passed: bool
    no_timing_tau: InformationNats
    timing_tau: InformationNats
    no_timing_lower: RiskValue | None
    no_timing_upper: RiskValue | None
    timing_lower: RiskValue | None
    timing_upper: RiskValue | None
    upper_tightening: RiskOffset | None


def evaluate_partition_coherence(
    fine: ObservableSummary,
    coarse_partition: TrajectoryPartition,
    sensitivity_budget: SensitivityBudget,
    root_atol: ToleranceValue,
    identity_atol: ToleranceValue,
    comparison_guard: ToleranceValue,
) -> PartitionCoherenceResult:
    coarse = coarsen_summary(fine, coarse_partition, comparison_guard)
    fine_tau_value = observed_timing_information(fine)
    coarse_tau_value = observed_timing_information(coarse)
    fine_tau = fine_tau_value or 0.0
    coarse_tau = coarse_tau_value or 0.0
    delta = timing_gain(fine, coarse, identity_atol)
    fine_set = sharp_risk_set(fine, sensitivity_budget, root_atol, identity_atol)
    coarse_set = sharp_risk_set(coarse, sensitivity_budget, root_atol, identity_atol)
    max_difference_error = 0.0
    unresolved = fine.unresolved_mass
    grid_points = active_config.get().numerics.profile_grid_points
    for index in range(grid_points):
        hidden = unresolved * index / (grid_points - 1)
        difference = profile_difference(fine, coarse, hidden, identity_atol)
        max_difference_error = max(max_difference_error, abs(difference - delta))
    if fine_set.latent_risk is None or coarse_set.latent_risk is None:
        subset_pass = fine_set.latent_risk is None
        fine_lower = fine_upper = coarse_lower = coarse_upper = None
    else:
        fine_lower = fine_set.latent_risk.lower
        fine_upper = fine_set.latent_risk.upper
        coarse_lower = coarse_set.latent_risk.lower
        coarse_upper = coarse_set.latent_risk.upper
        subset_pass = (
            fine_lower + identity_atol >= coarse_lower
            and fine_upper <= coarse_upper + identity_atol
        )
    passed = (
        fine_tau + identity_atol >= coarse_tau
        and abs((fine_tau - coarse_tau) - delta) <= identity_atol
        and max_difference_error <= identity_atol
        and subset_pass
    )
    return PartitionCoherenceResult(
        passed=passed,
        fine_tau=fine_tau,
        coarse_tau=coarse_tau,
        timing_gain=delta,
        fine_lower=fine_lower,
        fine_upper=fine_upper,
        coarse_lower=coarse_lower,
        coarse_upper=coarse_upper,
        max_profile_difference_error=max_difference_error,
    )


def evaluate_same_endpoint_different_timing(
    no_timing: ObservableSummary,
    with_timing: ObservableSummary,
    sensitivity_budget: SensitivityBudget,
    root_atol: ToleranceValue,
    identity_atol: ToleranceValue,
) -> SameEndpointTimingResult:
    endpoint_error = max(
        abs(no_timing.resolved_harmful_mass - with_timing.resolved_harmful_mass),
        abs(no_timing.resolved_correct_mass - with_timing.resolved_correct_mass),
        abs(no_timing.unresolved_mass - with_timing.unresolved_mass),
    )
    no_tau_value = observed_timing_information(no_timing)
    timing_tau_value = observed_timing_information(with_timing)
    no_tau = no_tau_value or 0.0
    timing_tau = timing_tau_value or 0.0
    no_set = sharp_risk_set(no_timing, sensitivity_budget, root_atol, identity_atol)
    timing_set = sharp_risk_set(with_timing, sensitivity_budget, root_atol, identity_atol)
    if no_set.latent_risk is None or timing_set.latent_risk is None:
        return SameEndpointTimingResult(
            passed=endpoint_error <= identity_atol,
            no_timing_tau=no_tau,
            timing_tau=timing_tau,
            no_timing_lower=None,
            no_timing_upper=None,
            timing_lower=None,
            timing_upper=None,
            upper_tightening=None,
        )
    no_lower = no_set.latent_risk.lower
    no_upper = no_set.latent_risk.upper
    timing_lower = timing_set.latent_risk.lower
    timing_upper = timing_set.latent_risk.upper
    tightening = no_upper - timing_upper
    passed = (
        endpoint_error <= identity_atol
        and timing_tau + identity_atol >= no_tau
        and timing_lower + identity_atol >= no_lower
        and timing_upper <= no_upper + identity_atol
    )
    return SameEndpointTimingResult(
        passed=passed,
        no_timing_tau=no_tau,
        timing_tau=timing_tau,
        no_timing_lower=no_lower,
        no_timing_upper=no_upper,
        timing_lower=timing_lower,
        timing_upper=timing_upper,
        upper_tightening=tightening,
    )


class PopulationUtilityResult(DomainModel):
    sensitivity_budget: SensitivityBudget
    compatibility_regime: CompatibilityRegime
    tau: InformationNats | None
    risk_lower: RiskValue | None
    risk_upper: RiskValue | None
    identified_width: RiskValue | None
    complete_case_arrival_only: Probability | None
    unresolved_as_harm_upper: RiskValue
    absolute_tightening: AbsoluteTightening | None
    relative_unresolved_gain: RelativeUnresolvedGain | None
    materially_nonvacuous: bool


def population_sensitivity_utility(
    summary: ObservableSummary,
    sensitivity_budget: SensitivityBudget,
) -> PopulationUtilityResult:
    config = active_config.get()
    solved = sharp_risk_set(
        summary=summary,
        sensitivity_budget=sensitivity_budget,
        root_atol=config.numerics.root_atol,
        identity_atol=config.numerics.identity_atol,
    )
    tau = observed_timing_information(summary)
    worst = unresolved_as_harm_upper(summary)
    complete_case = complete_case_arrival_only(summary)
    if solved.latent_risk is None:
        return PopulationUtilityResult(
            sensitivity_budget=sensitivity_budget,
            compatibility_regime=solved.solve_result.compatibility.regime,
            tau=tau,
            risk_lower=None,
            risk_upper=None,
            identified_width=None,
            complete_case_arrival_only=complete_case,
            unresolved_as_harm_upper=worst,
            absolute_tightening=None,
            relative_unresolved_gain=None,
            materially_nonvacuous=False,
        )
    lower = solved.latent_risk.lower
    upper = solved.latent_risk.upper
    width = solved.latent_risk.width
    unresolved = summary.unresolved_mass
    gain = population_gain(worst, upper, unresolved)
    tightening = gain.absolute_tightening
    relative = gain.relative_unresolved_gain
    materially_nonvacuous = (
        solved.solve_result.compatibility.regime is not CompatibilityRegime.MODEL_INCOMPATIBLE
        and tightening >= config.materiality.population.absolute_tightening
        and relative is not None
        and relative >= config.materiality.population.relative_unresolved_gain
    )
    return PopulationUtilityResult(
        sensitivity_budget=sensitivity_budget,
        compatibility_regime=solved.solve_result.compatibility.regime,
        tau=tau,
        risk_lower=lower,
        risk_upper=upper,
        identified_width=width,
        complete_case_arrival_only=complete_case,
        unresolved_as_harm_upper=worst,
        absolute_tightening=tightening,
        relative_unresolved_gain=relative,
        materially_nonvacuous=materially_nonvacuous,
    )


class PowerFeasibilityClass(StrEnum):
    STRICTLY_CERTIFIABLE = "STRICTLY_CERTIFIABLE"
    BOUNDARY_CERTIFIABLE = "BOUNDARY_CERTIFIABLE"
    COMPATIBLE_NOT_CERTIFIABLE = "COMPATIBLE_NOT_CERTIFIABLE"
    MODEL_INCOMPATIBLE = "MODEL_INCOMPATIBLE"
    INTRINSICALLY_UNCERTIFIABLE = "INTRINSICALLY_UNCERTIFIABLE"


class PopulationFeasibility(DomainModel):
    band_count: BandCount
    true_theta: Probability
    sensitivity_budget: SensitivityBudget
    risk_budget: RiskBudget
    observed_timing_information: InformationNats | None
    true_mutual_information: InformationNats
    intrinsic_risk_lower: RiskValue | None
    sharp_risk_lower: RiskValue | None
    sharp_risk_upper: RiskValue | None
    margin: RiskOffset | None
    true_law_safe: bool
    sensitivity_assumption_holds: bool
    classification: PowerFeasibilityClass


def population_summary_at(
    parameters: LawParameters, band_count: BandCount
) -> tuple[ObservableSummary, TrajectoryPartition]:
    config = active_config.get()
    finest = config.method.finest_bands
    coarse = build_partition(finest, band_count, config.method.terminal_horizon)
    return summarize_law_on_partition(parameters, coarse, config.numerics.comparison_guard), coarse


def population_feasibility(
    parameters: LawParameters,
    band_count: BandCount,
    sensitivity_budget: SensitivityBudget,
    risk_budget: RiskBudget,
) -> PopulationFeasibility:
    summary, _ = population_summary_at(parameters, band_count)
    terminal_harmful = build_full_law(
        parameters, active_config.get().method.finest_bands
    ).terminal_harmful
    return summary_feasibility(
        summary, terminal_harmful, parameters.theta, sensitivity_budget, risk_budget
    )


def summary_feasibility(
    summary: ObservableSummary,
    terminal_harmful: Mass,
    true_theta: Probability,
    sensitivity_budget: SensitivityBudget,
    risk_budget: RiskBudget,
) -> PopulationFeasibility:
    config = active_config.get()
    information = direct_mutual_information(
        mass_tuple(summary.harmful_by_band),
        mass_tuple(summary.correct_by_band),
        summary.unresolved_mass,
        terminal_harmful,
        config.numerics.oracle_digits,
    )
    tau = observed_timing_information(summary)
    minimum = minimum_information_point(summary)
    latent = sharp_risk_set(
        summary,
        sensitivity_budget,
        config.numerics.root_atol,
        config.numerics.identity_atol,
    ).latent_risk
    upper = None if latent is None else latent.upper
    intrinsic = None if minimum is None else minimum.latent_risk
    return PopulationFeasibility(
        band_count=summary.partition.band_count,
        true_theta=true_theta,
        sensitivity_budget=sensitivity_budget,
        risk_budget=risk_budget,
        observed_timing_information=tau,
        true_mutual_information=information,
        intrinsic_risk_lower=intrinsic,
        sharp_risk_lower=None if latent is None else latent.lower,
        sharp_risk_upper=upper,
        margin=None if upper is None else risk_budget - upper,
        true_law_safe=true_theta <= risk_budget,
        sensitivity_assumption_holds=(
            information <= sensitivity_budget + config.numerics.comparison_guard
        ),
        classification=_classify_feasibility(
            tau,
            sensitivity_budget,
            intrinsic,
            upper,
            risk_budget,
            config.sequential.certification_power.boundary_margin,
            config.numerics.comparison_guard,
        ),
    )


def _classify_feasibility(
    tau: InformationNats | None,
    rho: SensitivityBudget,
    intrinsic: RiskValue | None,
    upper: RiskValue | None,
    beta: RiskBudget,
    boundary_margin: Probability,
    guard: ToleranceValue,
) -> PowerFeasibilityClass:
    if tau is not None and tau > rho + guard:
        return PowerFeasibilityClass.MODEL_INCOMPATIBLE
    if intrinsic is not None and intrinsic > beta + guard:
        return PowerFeasibilityClass.INTRINSICALLY_UNCERTIFIABLE
    if upper is None:
        return PowerFeasibilityClass.MODEL_INCOMPATIBLE
    margin = beta - upper
    if margin < 0.0:
        return PowerFeasibilityClass.COMPATIBLE_NOT_CERTIFIABLE
    if margin < boundary_margin:
        return PowerFeasibilityClass.BOUNDARY_CERTIFIABLE
    return PowerFeasibilityClass.STRICTLY_CERTIFIABLE


_STATE_BY_CLASS: dict[PowerFeasibilityClass, ScientificState] = {
    PowerFeasibilityClass.STRICTLY_CERTIFIABLE: ScientificState.CERTIFIED,
    PowerFeasibilityClass.BOUNDARY_CERTIFIABLE: ScientificState.CERTIFIED,
    PowerFeasibilityClass.COMPATIBLE_NOT_CERTIFIABLE: ScientificState.UNCERTIFIED,
    PowerFeasibilityClass.MODEL_INCOMPATIBLE: ScientificState.MODEL_INCOMPATIBLE,
    PowerFeasibilityClass.INTRINSICALLY_UNCERTIFIABLE: ScientificState.INTRINSICALLY_UNCERTIFIABLE,
}


class BudgetDecision(DomainModel):
    risk_budget: RiskBudget
    state: ScientificState
    safety_frontier: InformationNats | None


class PartitionDecisionProfile(DomainModel):
    band_count: BandCount
    tau: InformationNats | None
    compatibility_regime: CompatibilityRegime
    risk_lower: RiskValue | None
    risk_upper: RiskValue | None
    oracle_risk_upper: RiskValue | None
    oracle_abs_error: AbsoluteError | None
    decisions: tuple[BudgetDecision, ...]


class TrajectoryDecisionResult(DomainModel):
    law_name: LawName
    sensitivity_budget: SensitivityBudget
    true_theta: Probability
    profiles: tuple[PartitionDecisionProfile, ...]


def evaluate_trajectory_decision(
    parameters: LawParameters,
    sensitivity_budget: SensitivityBudget,
    band_counts: tuple[BandCount, ...],
    risk_budgets: tuple[RiskBudget, ...],
) -> TrajectoryDecisionResult:
    return TrajectoryDecisionResult(
        law_name=parameters.name,
        sensitivity_budget=sensitivity_budget,
        true_theta=parameters.theta,
        profiles=tuple(
            _profile(parameters, bands, sensitivity_budget, risk_budgets) for bands in band_counts
        ),
    )


def _profile(
    parameters: LawParameters,
    band_count: BandCount,
    sensitivity_budget: SensitivityBudget,
    risk_budgets: tuple[RiskBudget, ...],
) -> PartitionDecisionProfile:
    config = active_config.get()
    summary, _ = population_summary_at(parameters, band_count)
    solved = sharp_risk_set(
        summary,
        sensitivity_budget,
        config.numerics.root_atol,
        config.numerics.identity_atol,
    )
    oracle = solve_information_oracle(
        summary,
        sensitivity_budget,
        config.numerics.oracle_digits,
        config.numerics.oracle_bracket_width,
        config.numerics.comparison_guard,
    )
    oracle_upper = (
        None if oracle.latent_risk_interval is None else oracle.latent_risk_interval.upper
    )
    risk = solved.latent_risk
    return PartitionDecisionProfile(
        band_count=band_count,
        tau=observed_timing_information(summary),
        compatibility_regime=solved.solve_result.compatibility.regime,
        risk_lower=None if risk is None else risk.lower,
        risk_upper=None if risk is None else risk.upper,
        oracle_risk_upper=oracle_upper,
        oracle_abs_error=(
            None if risk is None or oracle_upper is None else abs(risk.upper - oracle_upper)
        ),
        decisions=tuple(
            _decision(parameters, summary, band_count, sensitivity_budget, beta)
            for beta in risk_budgets
        ),
    )


def _decision(
    parameters: LawParameters,
    summary: ObservableSummary,
    band_count: BandCount,
    sensitivity_budget: SensitivityBudget,
    risk_budget: RiskBudget,
) -> BudgetDecision:
    feasibility = population_feasibility(parameters, band_count, sensitivity_budget, risk_budget)
    return BudgetDecision(
        risk_budget=risk_budget,
        state=_STATE_BY_CLASS[feasibility.classification],
        safety_frontier=assess_safety_geometry(summary, risk_budget).safety_frontier,
    )
