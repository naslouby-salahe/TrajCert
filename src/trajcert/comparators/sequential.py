from __future__ import annotations

from enum import StrEnum
from math import sqrt

from scipy.stats import norm

from trajcert.config import NumericsConfig
from trajcert.exceptions import ConfidenceSequenceViolationError
from trajcert.inference.confidence import (
    CategoricalConfidenceRegion,
    CategoricalState,
    ClosedProbabilityInterval,
    bernoulli_confidence_interval,
)
from trajcert.inference.envelope import summary_envelope_from_confidence
from trajcert.inference.projection import DecisionBudgets, ProjectionResult, project_upper_risk
from trajcert.types import (
    AnytimeConfidenceDelta,
    Count,
    CriticalZScore,
    DomainModel,
    SensitivityBudget,
    ToleranceValue,
)


class IgnorableDelayStatus(StrEnum):
    APPLICABLE = "APPLICABLE"
    ASSUMPTION_VIOLATED = "ASSUMPTION_VIOLATED"


class IgnorableDelayResult(DomainModel):
    status: IgnorableDelayStatus
    resolved_count: Count
    interval: ClosedProbabilityInterval | None


def ignorable_delay_update(
    state: CategoricalState,
    anytime_delta: AnytimeConfidenceDelta,
    root_tolerance: ToleranceValue,
    previous_running: ClosedProbabilityInterval | None,
    assumption_valid: bool,
) -> IgnorableDelayResult:
    if not assumption_valid:
        return IgnorableDelayResult(
            status=IgnorableDelayStatus.ASSUMPTION_VIOLATED,
            resolved_count=state.resolved_count,
            interval=None,
        )
    harmful = sum(state.counts.harmful_by_band)
    correct = sum(state.counts.correct_by_band)
    total = harmful + correct
    raw = bernoulli_confidence_interval(harmful, total, anytime_delta, root_tolerance)
    if previous_running is None:
        running = raw
    else:
        lower = max(previous_running.lower, raw.lower)
        upper = min(previous_running.upper, raw.upper)
        if lower > upper:
            raise ConfidenceSequenceViolationError(
                "running ignorable-delay interval intersection is empty at this prefix"
            )
        running = ClosedProbabilityInterval(lower=lower, upper=upper)
    return IgnorableDelayResult(
        status=IgnorableDelayStatus.APPLICABLE,
        resolved_count=total,
        interval=running,
    )


def repeated_static_region(
    state: CategoricalState,
    anytime_delta: AnytimeConfidenceDelta,
) -> CategoricalConfidenceRegion:
    total = state.matured_count
    dimension = len(state.canonical_count_vector)
    if total == 0:
        intervals = tuple(ClosedProbabilityInterval(lower=0.0, upper=1.0) for _ in range(dimension))
        return CategoricalConfidenceRegion(matured_count=0, intervals=intervals)
    delta = anytime_delta
    z = float(norm.ppf(1.0 - delta / (2.0 * dimension)))
    intervals = tuple(_wilson_interval(count, total, z) for count in state.canonical_count_vector)
    return CategoricalConfidenceRegion(matured_count=state.matured_count, intervals=intervals)


def repeated_static_projection(
    state: CategoricalState,
    anytime_delta: AnytimeConfidenceDelta,
    sensitivity_budget: SensitivityBudget,
    numerics: NumericsConfig,
    budgets: DecisionBudgets | None = None,
) -> ProjectionResult:
    region = repeated_static_region(state, anytime_delta)
    envelope = summary_envelope_from_confidence(state.partition, region)
    return project_upper_risk(
        envelope=envelope,
        sensitivity_budget=sensitivity_budget,
        root_atol=numerics.root_atol,
        identity_atol=numerics.identity_atol,
        comparison_guard=numerics.comparison_guard,
        arbitrary_precision_bits=numerics.arbitrary_precision_bits,
        outer_gap=numerics.outer_gap,
        outer_max_nodes=numerics.outer_max_nodes,
        budgets=DecisionBudgets() if budgets is None else budgets,
    )


def _wilson_interval(
    successes: Count, total: Count, z: CriticalZScore
) -> ClosedProbabilityInterval:
    proportion = successes / total
    z_squared = z * z
    denominator = 1.0 + z_squared / total
    center = (proportion + z_squared / (2.0 * total)) / denominator
    half = (
        z
        / denominator
        * sqrt(proportion * (1.0 - proportion) / total + z_squared / (4.0 * total * total))
    )
    return ClosedProbabilityInterval(
        lower=max(0.0, center - half),
        upper=min(1.0, center + half),
    )
