from __future__ import annotations

from enum import StrEnum

from trajcert.data.laws import LawParameters, ObservableSummary, TrajectoryPartition
from trajcert.math.information import observed_timing_information
from trajcert.math.oracle import (
    direct_mutual_information,
    solve_information_oracle,
    solve_information_oracle_from_law,
)
from trajcert.math.safety import (
    SafetyAssessment,
    SafetyBudgetCase,
    assess_safety_geometry,
    safety_budget_cases,
)
from trajcert.math.solver import solve_hidden_mass_interval
from trajcert.types import (
    AbsoluteError,
    CompatibilityRegime,
    DomainModel,
    InformationNats,
    Mass,
    OracleDigits,
    RiskBudget,
    RiskValue,
    RootStatus,
    SafetyCaseName,
    SafetyRegime,
    SensitivityBudget,
    SensitivityProbeBudget,
    ToleranceValue,
    mass_tuple,
)


class SolverOracleComparison(DomainModel):
    sensitivity_budget: SensitivityBudget
    compatibility_regime: CompatibilityRegime
    oracle_regime: CompatibilityRegime
    tau: InformationNats | None
    theta_dagger: RiskValue | None
    risk_lower: RiskValue | None
    risk_upper: RiskValue | None
    passed: bool
    state_match: bool
    abs_u_lower_error: AbsoluteError | None
    abs_u_upper_error: AbsoluteError | None
    abs_risk_upper_error: AbsoluteError | None
    max_endpoint_error: AbsoluteError | None
    max_root_bracket_width: Mass | None
    max_root_residual: InformationNats | None


class SafetyFrontierOracleComparison(DomainModel):
    applicable: bool
    production_rho_star: InformationNats | None
    oracle_rho_star: InformationNats | None
    absolute_error: AbsoluteError | None
    passed: bool


def compare_production_solver_to_oracle(
    summary: ObservableSummary,
    sensitivity_budget: SensitivityBudget,
    root_atol: ToleranceValue,
    identity_atol: ToleranceValue,
    oracle_digits: OracleDigits,
    oracle_bracket_width: ToleranceValue,
    comparison_guard: ToleranceValue,
    population_law: LawParameters | None = None,
    population_partition: TrajectoryPartition | None = None,
) -> SolverOracleComparison:
    production = solve_hidden_mass_interval(
        summary,
        sensitivity_budget,
        root_atol,
        identity_atol,
    )
    if population_law is not None and population_partition is not None:
        oracle = solve_information_oracle_from_law(
            population_law,
            population_partition,
            sensitivity_budget,
            oracle_digits,
            oracle_bracket_width,
            comparison_guard,
        )
    else:
        oracle = solve_information_oracle(
            summary, sensitivity_budget, oracle_digits, oracle_bracket_width, comparison_guard
        )
    state_match = production.compatibility.regime == oracle.regime
    lower_error: AbsoluteError | None = None
    upper_error: AbsoluteError | None = None
    risk_upper_error: AbsoluteError | None = None
    endpoint_error: AbsoluteError | None = None
    if production.interval is not None and oracle.hidden_mass_interval is not None:
        lower_error = abs(production.interval.lower - oracle.hidden_mass_interval.lower)
        upper_error = abs(production.interval.upper - oracle.hidden_mass_interval.upper)
        risk_upper_error = upper_error
        endpoint_error = max(lower_error, upper_error)
    elif production.interval is not None or oracle.hidden_mass_interval is not None:
        state_match = False
    brackets = tuple(
        bracket for bracket in (production.lower_root, production.upper_root) if bracket is not None
    )
    max_width = max((bracket.width for bracket in brackets), default=None)
    max_residual = max((bracket.residual for bracket in brackets), default=None)
    passed = state_match
    if endpoint_error is not None:
        passed = passed and endpoint_error <= identity_atol
    if max_width is not None:
        passed = passed and max_width <= root_atol
    if any(
        bracket.residual > identity_atol
        for bracket in brackets
        if bracket.status is not RootStatus.EXACT_BOUNDARY
    ):
        passed = False
    risk_lower: RiskValue | None = None
    risk_upper: RiskValue | None = None
    if production.interval is not None:
        resolved_harmful = summary.resolved_harmful_mass
        risk_lower = resolved_harmful + production.interval.lower
        risk_upper = resolved_harmful + production.interval.upper
    minimum = production.compatibility.minimum_information_point
    tau_value = observed_timing_information(summary)
    return SolverOracleComparison(
        sensitivity_budget=sensitivity_budget,
        compatibility_regime=production.compatibility.regime,
        oracle_regime=oracle.regime,
        tau=tau_value,
        theta_dagger=None if minimum is None else minimum.latent_risk,
        risk_lower=risk_lower,
        risk_upper=risk_upper,
        passed=passed,
        state_match=state_match,
        abs_u_lower_error=lower_error,
        abs_u_upper_error=upper_error,
        abs_risk_upper_error=risk_upper_error,
        max_endpoint_error=endpoint_error,
        max_root_bracket_width=max_width,
        max_root_residual=max_residual,
    )


def compare_safety_frontier_to_oracle(
    summary: ObservableSummary,
    risk_budget: RiskBudget,
    oracle_digits: OracleDigits,
    identity_atol: ToleranceValue,
) -> SafetyFrontierOracleComparison:
    safety = assess_safety_geometry(summary, risk_budget)
    if safety.regime is not SafetyRegime.INTERIOR_SAFETY_FRONTIER:
        return SafetyFrontierOracleComparison(
            applicable=False,
            production_rho_star=None,
            oracle_rho_star=None,
            absolute_error=None,
            passed=True,
        )
    if safety.safety_frontier is None:
        return SafetyFrontierOracleComparison(
            applicable=True,
            production_rho_star=None,
            oracle_rho_star=None,
            absolute_error=None,
            passed=False,
        )
    hidden = risk_budget - summary.resolved_harmful_mass
    oracle_value = direct_mutual_information(
        harmful=mass_tuple(summary.harmful_by_band),
        correct=mass_tuple(summary.correct_by_band),
        unresolved=summary.unresolved_mass,
        hidden_terminal_harmful=hidden,
        oracle_digits=oracle_digits,
    )
    production_value = safety.safety_frontier
    oracle_rho_star = oracle_value
    error = abs(production_value - oracle_rho_star)
    return SafetyFrontierOracleComparison(
        applicable=True,
        production_rho_star=production_value,
        oracle_rho_star=oracle_rho_star,
        absolute_error=error,
        passed=error <= identity_atol,
    )


class CompatibilitySweepStatus(StrEnum):
    APPLICABLE = "APPLICABLE"
    NOT_APPLICABLE_BELOW_ZERO_INFORMATION_BUDGET = "NOT_APPLICABLE_BELOW_ZERO_INFORMATION_BUDGET"


class CompatibilitySweepLabel(StrEnum):
    BELOW = "below"
    AT = "at"
    ABOVE = "above"


class CompatibilitySweepPoint(DomainModel):
    label: CompatibilitySweepLabel
    rho: SensitivityBudget | None
    status: CompatibilitySweepStatus
    comparison: SolverOracleComparison | None


class CompatibilityFloorBehaviorResult(DomainModel):
    tau: InformationNats
    points: tuple[CompatibilitySweepPoint, ...]
    passed: bool


class SafetyCaseEvaluation(DomainModel):
    case: SafetyBudgetCase
    tau: InformationNats | None
    expected_regime: SafetyRegime | None
    assessment: SafetyAssessment | None
    frontier_oracle: SafetyFrontierOracleComparison | None
    passed: bool


class SafetyIntrinsicResult(DomainModel):
    cases: tuple[SafetyCaseEvaluation, ...]
    passed: bool


def compatibility_floor_behavior(
    summary: ObservableSummary,
    root_atol: ToleranceValue,
    identity_atol: ToleranceValue,
    oracle_digits: OracleDigits,
    oracle_bracket_width: ToleranceValue,
    compatibility_floor_offset: ToleranceValue,
    comparison_guard: ToleranceValue,
    population_law: LawParameters | None = None,
    population_partition: TrajectoryPartition | None = None,
) -> CompatibilityFloorBehaviorResult:
    tau_value = observed_timing_information(summary)
    tau = 0.0 if tau_value is None else tau_value
    definitions: tuple[tuple[CompatibilitySweepLabel, SensitivityProbeBudget], ...] = (
        (CompatibilitySweepLabel.BELOW, tau - compatibility_floor_offset),
        (CompatibilitySweepLabel.AT, tau),
        (CompatibilitySweepLabel.ABOVE, tau + compatibility_floor_offset),
    )
    points: list[CompatibilitySweepPoint] = []
    for label, rho in definitions:
        if rho < 0.0:
            points.append(
                CompatibilitySweepPoint(
                    label=label,
                    rho=None,
                    status=CompatibilitySweepStatus.NOT_APPLICABLE_BELOW_ZERO_INFORMATION_BUDGET,
                    comparison=None,
                )
            )
            continue
        comparison = compare_production_solver_to_oracle(
            summary=summary,
            sensitivity_budget=rho,
            root_atol=root_atol,
            identity_atol=identity_atol,
            oracle_digits=oracle_digits,
            oracle_bracket_width=oracle_bracket_width,
            comparison_guard=comparison_guard,
            population_law=population_law,
            population_partition=population_partition,
        )
        points.append(
            CompatibilitySweepPoint(
                label=label,
                rho=rho,
                status=CompatibilitySweepStatus.APPLICABLE,
                comparison=comparison,
            )
        )
    passed = all(point.comparison is None or point.comparison.passed for point in points)
    return CompatibilityFloorBehaviorResult(tau=tau, points=tuple(points), passed=passed)


def sharpness_against_generic_oracle(
    summary: ObservableSummary,
    root_atol: ToleranceValue,
    identity_atol: ToleranceValue,
    oracle_digits: OracleDigits,
    oracle_bracket_width: ToleranceValue,
    sharpness_diagnostic_offset: ToleranceValue,
    comparison_guard: ToleranceValue,
    population_law: LawParameters | None = None,
    population_partition: TrajectoryPartition | None = None,
) -> SolverOracleComparison:
    tau_value = observed_timing_information(summary)
    tau = 0.0 if tau_value is None else tau_value
    return compare_production_solver_to_oracle(
        summary=summary,
        sensitivity_budget=tau + sharpness_diagnostic_offset,
        root_atol=root_atol,
        identity_atol=identity_atol,
        oracle_digits=oracle_digits,
        oracle_bracket_width=oracle_bracket_width,
        comparison_guard=comparison_guard,
        population_law=population_law,
        population_partition=population_partition,
    )


def safety_and_intrinsic_impossibility(
    summary: ObservableSummary,
    oracle_digits: OracleDigits,
    identity_atol: ToleranceValue,
) -> SafetyIntrinsicResult:
    tau_value = observed_timing_information(summary)
    tau = None if tau_value is None else tau_value
    evaluations: list[SafetyCaseEvaluation] = []
    for case in safety_budget_cases(summary):
        expected_regime = _expected_safety_regime(case)
        if not case.valid or case.risk_budget is None:
            evaluations.append(
                SafetyCaseEvaluation(
                    case=case,
                    tau=tau,
                    expected_regime=expected_regime,
                    assessment=None,
                    frontier_oracle=None,
                    passed=True,
                )
            )
            continue
        assessment = assess_safety_geometry(summary, case.risk_budget)
        frontier = compare_safety_frontier_to_oracle(
            summary=summary,
            risk_budget=case.risk_budget,
            oracle_digits=oracle_digits,
            identity_atol=identity_atol,
        )
        evaluations.append(
            SafetyCaseEvaluation(
                case=case,
                tau=tau,
                expected_regime=expected_regime,
                assessment=assessment,
                frontier_oracle=frontier,
                passed=frontier.passed and assessment.regime is expected_regime,
            )
        )
    return SafetyIntrinsicResult(
        cases=tuple(evaluations),
        passed=all(item.passed for item in evaluations),
    )


def _expected_safety_regime(case: SafetyBudgetCase) -> SafetyRegime | None:
    if not case.valid:
        return None
    by_name = {
        SafetyCaseName.BELOW_RESOLVED_HARMFUL_MASS: SafetyRegime.RESOLVED_HARM_EXCEEDS_BUDGET,
        SafetyCaseName.BETWEEN_RESOLVED_MASS_AND_INTRINSIC_BOUNDARY: (
            SafetyRegime.INTRINSICALLY_UNCERTIFIABLE
        ),
        SafetyCaseName.AT_INTRINSIC_BOUNDARY: SafetyRegime.INTERIOR_SAFETY_FRONTIER,
        SafetyCaseName.INTERIOR_SAFETY_FRONTIER: SafetyRegime.INTERIOR_SAFETY_FRONTIER,
        SafetyCaseName.ASSUMPTION_FREE_BOUNDARY: SafetyRegime.ASSUMPTION_FREE_SAFE,
    }
    return by_name[case.name]
