from __future__ import annotations

from enum import StrEnum
from math import isfinite, log

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import minimize
from scipy.special import expit

from trajcert.config import active_config
from trajcert.data.laws import (
    ObservableSummary,
    TrajectoryPartition,
    build_partition,
    coarsen_summary,
)
from trajcert.exceptions import InvalidScientificDataError
from trajcert.math.solver import SharpRiskSet, sharp_risk_set
from trajcert.types import (
    ComparatorAssumption,
    ComparatorObservationAccess,
    Count,
    DomainModel,
    GammaSensitivity,
    GradientNorm,
    HiddenMassInterval,
    InterceptValue,
    ObjectiveValue,
    RiskInterval,
    RiskValue,
    SensitivityBudget,
    SlopeValue,
    ToleranceValue,
    Vector,
    mass_tuple,
)


def endpoint_partition(summary: ObservableSummary) -> TrajectoryPartition:
    return build_partition(
        finest_band_count=summary.partition.finest_band_count,
        band_count=active_config.get().method.endpoint_band_count,
        terminal_horizon=summary.partition.terminal_horizon,
    )


def endpoint_summary(
    summary: ObservableSummary,
    comparison_guard: ToleranceValue,
) -> ObservableSummary:
    return coarsen_summary(summary, endpoint_partition(summary), comparison_guard)


def endpoint_path_information_bound(
    summary: ObservableSummary,
    sensitivity_budget: SensitivityBudget,
    root_atol: ToleranceValue,
    identity_atol: ToleranceValue,
    comparison_guard: ToleranceValue,
) -> SharpRiskSet:
    reduced = endpoint_summary(summary, comparison_guard)
    return sharp_risk_set(reduced, sensitivity_budget, root_atol, identity_atol)


class LegacyApplicability(StrEnum):
    APPLICABLE = "APPLICABLE"
    MODEL_INCOMPATIBLE = "MODEL_INCOMPATIBLE"


class LegacySensitivityResult(DomainModel):
    gamma: GammaSensitivity
    applicability: LegacyApplicability
    hidden_mass_interval: HiddenMassInterval | None
    latent_risk_interval: RiskInterval | None
    informative_bands: Count
    observation_access: ComparatorObservationAccess
    assumptions: ComparatorAssumption
    exact_equality_to_trajcert: bool | None = None


def legacy_bandwise_odds_ratio(
    summary: ObservableSummary,
    gamma: GammaSensitivity,
    comparison_guard: ToleranceValue,
) -> LegacySensitivityResult:
    if not isfinite(gamma) or gamma < 1.0:
        raise InvalidScientificDataError("legacy Gamma must be finite and at least one")
    harmful = mass_tuple(summary.harmful_by_band)
    correct = mass_tuple(summary.correct_by_band)
    unresolved = summary.unresolved_mass
    lower = 0.0
    upper = unresolved
    informative = 0
    for index, (harmful_band, correct_band) in enumerate(zip(harmful, correct, strict=True)):
        if harmful_band <= 0.0 and correct_band <= 0.0:
            continue
        informative += 1
        harmful_future = sum(harmful[index + 1 :])
        correct_future = sum(correct[index + 1 :])
        if harmful_band <= 0.0 or correct_band <= 0.0:
            return _incompatible(gamma, informative)
        lower_bound = (
            harmful_band * (correct_future + unresolved) - gamma * correct_band * harmful_future
        ) / (harmful_band + gamma * correct_band)
        upper_bound = (
            gamma * harmful_band * (correct_future + unresolved) - correct_band * harmful_future
        ) / (gamma * harmful_band + correct_band)
        lower = max(lower, lower_bound)
        upper = min(upper, upper_bound)
        if lower > upper + comparison_guard:
            return _incompatible(gamma, informative)
    lower = max(0.0, lower)
    upper = min(unresolved, upper)
    if lower > upper + comparison_guard:
        return _incompatible(gamma, informative)
    if lower > upper:
        lower = upper = (lower + upper) / 2.0
    harmful_total = summary.resolved_harmful_mass
    return LegacySensitivityResult(
        gamma=gamma,
        applicability=LegacyApplicability.APPLICABLE,
        hidden_mass_interval=HiddenMassInterval(lower=lower, upper=upper),
        latent_risk_interval=RiskInterval(
            lower=harmful_total + lower,
            upper=harmful_total + upper,
        ),
        informative_bands=informative,
        observation_access=ComparatorObservationAccess.BANDWISE_ODDS_RATIO,
        assumptions=ComparatorAssumption.LEGACY_BANDWISE_ODDS_RATIO,
    )


def _incompatible(gamma: GammaSensitivity, informative: Count) -> LegacySensitivityResult:
    return LegacySensitivityResult(
        gamma=gamma,
        applicability=LegacyApplicability.MODEL_INCOMPATIBLE,
        hidden_mass_interval=None,
        latent_risk_interval=None,
        informative_bands=informative,
        observation_access=ComparatorObservationAccess.BANDWISE_ODDS_RATIO,
        assumptions=ComparatorAssumption.LEGACY_BANDWISE_ODDS_RATIO,
    )


class PatternMixtureStatus(StrEnum):
    APPLICABLE = "APPLICABLE"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    BASELINE_NUMERICALLY_UNSTABLE = "BASELINE_NUMERICALLY_UNSTABLE"


class PatternMixturePoint(DomainModel):
    sensitivity_c: Count
    terminal_harmful_probability: RiskValue
    latent_risk: RiskValue


class PatternMixtureResult(DomainModel):
    status: PatternMixtureStatus
    intercept: InterceptValue | None
    slope: SlopeValue | None
    gradient_infinity_norm: GradientNorm | None
    objective: ObjectiveValue | None
    points: tuple[PatternMixturePoint, ...]
    observation_access: ComparatorObservationAccess
    assumptions: ComparatorAssumption
    exact_equality_to_trajcert: bool | None = None


def fit_pattern_mixture(summary: ObservableSummary) -> PatternMixtureResult:
    config = active_config.get().comparators.pattern_mixture
    harmful = np.asarray(summary.harmful_by_band, dtype=np.float64)
    correct = np.asarray(summary.correct_by_band, dtype=np.float64)
    masses = harmful + correct
    nonempty = np.flatnonzero(masses > 0.0)
    if nonempty.size < config.minimum_nonempty_bands:
        return PatternMixtureResult(
            status=PatternMixtureStatus.NOT_APPLICABLE,
            intercept=None,
            slope=None,
            gradient_infinity_norm=None,
            objective=None,
            points=(),
            observation_access=ComparatorObservationAccess.REPEATED_ATTEMPT_SEQUENCE,
            assumptions=ComparatorAssumption.REPEATED_ATTEMPT_PATTERN_MIXTURE,
        )
    indices = nonempty.astype(np.float64) + 1.0
    weights = masses[nonempty]
    rates = harmful[nonempty] / weights
    resolved_rate = summary.resolved_harmful_mass / summary.resolved_mass
    clipped = min(1.0 - config.initial_clip, max(config.initial_clip, resolved_rate))
    initial = np.asarray((log(clipped / (1.0 - clipped)), config.initial_slope), dtype=np.float64)
    lower, upper = config.coefficient_bounds
    bounds = ((lower, upper), (lower, upper))

    def objective(coefficients: Vector) -> ObjectiveValue:
        intercept, slope = coefficients
        eta = intercept + slope * indices
        value = np.sum(weights * (np.logaddexp(0.0, eta) - rates * eta))
        return float(value)

    def gradient(coefficients: Vector) -> NDArray[np.float64]:
        intercept, slope = coefficients
        eta = intercept + slope * indices
        residual = weights * (expit(eta) - rates)
        return np.asarray((np.sum(residual), np.sum(residual * indices)), dtype=np.float64)

    result = minimize(
        objective,
        initial,
        jac=gradient,
        method="L-BFGS-B",
        bounds=bounds,
        options={
            "ftol": config.ftol,
            "gtol": config.gtol,
            "maxiter": config.max_iterations,
        },
    )
    coefficients = result.x
    final_gradient = gradient(coefficients)
    gradient_norm = max(abs(final_gradient.item(0)), abs(final_gradient.item(1)))
    final_objective = result.fun
    intercept = coefficients.item(0)
    slope = coefficients.item(1)
    stable = (
        bool(result.success)
        and np.all(np.isfinite(coefficients))
        and np.all(np.isfinite(final_gradient))
        and isfinite(final_objective)
        and gradient_norm <= config.gradient_acceptance
        and all(
            min(coefficient - lower, upper - coefficient) > config.boundary_distance
            for coefficient in coefficients
        )
    )
    if not stable:
        return PatternMixtureResult(
            status=PatternMixtureStatus.BASELINE_NUMERICALLY_UNSTABLE,
            intercept=intercept if isfinite(intercept) else None,
            slope=slope if isfinite(slope) else None,
            gradient_infinity_norm=gradient_norm if isfinite(gradient_norm) else None,
            objective=final_objective if isfinite(final_objective) else None,
            points=(),
            observation_access=ComparatorObservationAccess.REPEATED_ATTEMPT_SEQUENCE,
            assumptions=ComparatorAssumption.REPEATED_ATTEMPT_PATTERN_MIXTURE,
        )
    harmful_mass = summary.resolved_harmful_mass
    unresolved = summary.unresolved_mass
    band_count = summary.partition.band_count
    points = tuple(
        PatternMixturePoint(
            sensitivity_c=sensitivity_c,
            terminal_harmful_probability=float(
                expit(intercept + slope * (band_count + sensitivity_c))
            ),
            latent_risk=min(
                1.0,
                harmful_mass + unresolved * expit(intercept + slope * (band_count + sensitivity_c)),
            ),
        )
        for sensitivity_c in config.c
    )
    return PatternMixtureResult(
        status=PatternMixtureStatus.APPLICABLE,
        intercept=intercept,
        slope=slope,
        gradient_infinity_norm=gradient_norm,
        objective=final_objective,
        points=points,
        observation_access=ComparatorObservationAccess.REPEATED_ATTEMPT_SEQUENCE,
        assumptions=ComparatorAssumption.REPEATED_ATTEMPT_PATTERN_MIXTURE,
    )
