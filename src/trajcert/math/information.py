from __future__ import annotations

from math import inf, isfinite, log, ulp
from typing import overload

import numpy as np
from scipy.special import entr

from trajcert.config import active_config
from trajcert.data.laws import ObservableSummary
from trajcert.exceptions import InvalidProbabilityError, InvalidScientificDataError
from trajcert.types import (
    EntropyValue,
    InformationCurvature,
    InformationNats,
    InformationResidual,
    Mass,
    MinimumInformationPoint,
    Probability,
    RiskValue,
    SensitivityBudget,
    ToleranceValue,
    Vector,
)


@overload
def xlogx(value: Probability) -> EntropyValue: ...
@overload
def xlogx(value: Vector) -> Vector: ...
def xlogx(value: Probability | Vector) -> EntropyValue | Vector:
    if isinstance(value, np.ndarray):
        return -entr(value)
    return _scalar_xlogx(value)


def _scalar_xlogx(value: Probability) -> EntropyValue:
    if value < 0.0:
        return inf
    if value <= 0.0:
        return 0.0
    return value * log(value)


def _scalar_binary_entropy(probability: Probability) -> EntropyValue:
    return -(_scalar_xlogx(probability) + _scalar_xlogx(1.0 - probability))


@overload
def binary_entropy(probability: Probability) -> EntropyValue: ...
@overload
def binary_entropy(probability: Vector) -> Vector: ...
def binary_entropy(probability: Probability | Vector) -> EntropyValue | Vector:
    if isinstance(probability, np.ndarray):
        return -(xlogx(probability) + xlogx(1.0 - probability))
    return _scalar_binary_entropy(probability)


@overload
def binary_entropy_from_masses(harmful: Mass, correct: Mass) -> EntropyValue: ...
@overload
def binary_entropy_from_masses(harmful: Vector, correct: Vector) -> Vector: ...
def binary_entropy_from_masses(
    harmful: Mass | Vector, correct: Mass | Vector
) -> EntropyValue | Vector:
    if not isinstance(harmful, np.ndarray) and not isinstance(correct, np.ndarray):
        total = harmful + correct
        if total > 0.0:
            return _scalar_binary_entropy(harmful / total) * total
        return 0.0
    harmful_array = np.asarray(harmful, dtype=np.float64)
    total_array = harmful_array + np.asarray(correct, dtype=np.float64)
    with np.errstate(divide="ignore", invalid="ignore"):
        probability = harmful_array / total_array
    entropy = np.where(
        total_array > 0, -(xlogx(probability) + xlogx(1.0 - probability)) * total_array, 0.0
    )
    return entropy


@overload
def weighted_binary_entropy(total_mass: Mass, harmful_rate: Probability | None) -> EntropyValue: ...
@overload
def weighted_binary_entropy(total_mass: Vector, harmful_rate: Vector | None) -> Vector: ...
def weighted_binary_entropy(
    total_mass: Mass | Vector, harmful_rate: Probability | Vector | None
) -> EntropyValue | Vector:
    if harmful_rate is None:
        if np.any(total_mass > 0):
            raise InvalidProbabilityError("a positive mass requires a defined harmful rate")
        if isinstance(total_mass, np.ndarray):
            return total_mass * 0.0
        return 0.0
    return total_mass * binary_entropy(harmful_rate)


def resolved_timing_entropy(summary: ObservableSummary) -> EntropyValue:
    entropy_vector = binary_entropy_from_masses(summary.harmful_by_band, summary.correct_by_band)
    return float(entropy_vector.sum())


def observed_timing_information(
    summary: ObservableSummary, timing_entropy: EntropyValue | None = None
) -> InformationNats | None:
    resolved_mass = summary.resolved_mass
    if resolved_mass <= 0.0:
        return None
    marginal_entropy = binary_entropy_from_masses(
        summary.resolved_harmful_mass, summary.resolved_correct_mass
    )
    if timing_entropy is None:
        timing_entropy = resolved_timing_entropy(summary)
    value = marginal_entropy - timing_entropy
    return _nonnegative_roundoff_guard(value)


def minimum_information_point(
    summary: ObservableSummary, timing_entropy: EntropyValue | None = None
) -> MinimumInformationPoint | None:
    resolved_mass = summary.resolved_mass
    if resolved_mass <= 0.0:
        return None
    harmful = summary.resolved_harmful_mass
    unresolved = summary.unresolved_mass
    hidden_mass = harmful * unresolved / resolved_mass
    latent_risk = harmful / resolved_mass
    information_floor = observed_timing_information(summary, timing_entropy)
    if information_floor is None:
        raise InvalidScientificDataError("resolved timing information is undefined")
    return MinimumInformationPoint(
        hidden_terminal_harmful_mass=hidden_mass,
        latent_risk=latent_risk,
        information_floor=information_floor,
    )


def latent_risk(summary: ObservableSummary, hidden_terminal_harmful_mass: Mass) -> RiskValue:
    hidden = _hidden_mass(summary, hidden_terminal_harmful_mass)
    return summary.resolved_harmful_mass + hidden


def information_profile(
    summary: ObservableSummary, hidden_terminal_harmful_mass: Mass
) -> InformationNats:
    return information_profile_with_resolved_entropy(
        summary,
        hidden_terminal_harmful_mass,
        resolved_timing_entropy(summary),
    )


def information_profile_with_resolved_entropy(
    summary: ObservableSummary,
    hidden_terminal_harmful_mass: Mass,
    resolved_entropy: EntropyValue,
) -> InformationNats:
    hidden = _hidden_mass(summary, hidden_terminal_harmful_mass)
    harmful = summary.resolved_harmful_mass
    unresolved = summary.unresolved_mass
    theta = harmful + hidden
    total_entropy = binary_entropy(theta)
    harmful_rate = (hidden / unresolved) if unresolved > 0.0 else None
    terminal_entropy = weighted_binary_entropy(unresolved, harmful_rate)
    value = total_entropy - resolved_entropy - terminal_entropy
    return _nonnegative_roundoff_guard(value)


def information_profile_residual(
    summary: ObservableSummary,
    hidden_terminal_harmful_mass: Mass,
    resolved_entropy: EntropyValue,
    sensitivity_budget: SensitivityBudget,
) -> InformationResidual:
    hidden = _hidden_mass(summary, hidden_terminal_harmful_mass)
    unresolved = summary.unresolved_mass
    theta = summary.resolved_harmful_mass + hidden
    total_entropy = -(_plogp(theta) + _plogp(1.0 - theta))
    terminal_entropy = 0.0
    if unresolved > 0.0:
        rate = hidden / unresolved
        terminal_entropy = unresolved * -(_plogp(rate) + _plogp(1.0 - rate))
    value = total_entropy - resolved_entropy - terminal_entropy
    if value < 0.0:
        value = _nonnegative_roundoff_guard(value)
    return value - sensitivity_budget


def _plogp(value: Probability) -> EntropyValue:
    if value < 0.0:
        return inf
    if value <= 0.0:
        return 0.0
    return value * log(value)


def information_profile_second_derivative(
    summary: ObservableSummary, hidden_terminal_harmful_mass: Mass
) -> InformationCurvature:
    hidden = _strictly_interior_hidden_mass(summary, hidden_terminal_harmful_mass)
    harmful = summary.resolved_harmful_mass
    correct = summary.resolved_correct_mass
    unresolved = summary.unresolved_mass
    left = harmful / (hidden * (harmful + hidden))
    right = correct / ((unresolved - hidden) * (correct + unresolved - hidden))
    return left + right


def timing_gain(
    fine: ObservableSummary, coarse: ObservableSummary, identity_tolerance: ToleranceValue
) -> InformationNats:
    tolerance = identity_tolerance
    if not isfinite(tolerance) or tolerance <= 0.0:
        raise InvalidScientificDataError("identity tolerance must be finite and positive")
    for fine_value, coarse_value, field_name in (
        (fine.resolved_harmful_mass, coarse.resolved_harmful_mass, "resolved harmful mass"),
        (fine.resolved_correct_mass, coarse.resolved_correct_mass, "resolved correct mass"),
        (fine.unresolved_mass, coarse.unresolved_mass, "unresolved mass"),
    ):
        if abs(fine_value - coarse_value) > tolerance:
            raise InvalidScientificDataError(f"fine and coarse summaries disagree on {field_name}")
    fine_tau = observed_timing_information(fine)
    coarse_tau = observed_timing_information(coarse)
    if fine_tau is None or coarse_tau is None:
        raise InvalidScientificDataError("timing gain is undefined when resolved mass is zero")
    return _nonnegative_roundoff_guard(fine_tau - coarse_tau)


def profile_difference(
    fine: ObservableSummary,
    coarse: ObservableSummary,
    hidden_terminal_harmful_mass: Mass,
    identity_tolerance: ToleranceValue,
) -> InformationNats:
    _ = timing_gain(fine, coarse, identity_tolerance)
    return information_profile(fine, hidden_terminal_harmful_mass) - information_profile(
        coarse, hidden_terminal_harmful_mass
    )


def _hidden_mass(summary: ObservableSummary, value: Mass) -> Mass:
    hidden = value
    unresolved = summary.unresolved_mass
    if not isfinite(hidden) or hidden < 0.0 or hidden > unresolved:
        raise InvalidScientificDataError("hidden terminal harmful mass must lie in [0, c]")
    return hidden


def _strictly_interior_hidden_mass(summary: ObservableSummary, value: Mass) -> Mass:
    hidden = _hidden_mass(summary, value)
    unresolved = summary.unresolved_mass
    if unresolved <= 0.0 or hidden <= 0.0 or hidden >= unresolved:
        raise InvalidScientificDataError("profile derivatives require 0 < u < c")
    return hidden


def _nonnegative_roundoff_guard(value: InformationNats) -> InformationNats:
    if value >= 0.0:
        return value
    if value >= -active_config.get().numerics.information_roundoff_ulps * ulp(1.0):
        return 0.0
    raise InvalidScientificDataError("information quantity is negative")
