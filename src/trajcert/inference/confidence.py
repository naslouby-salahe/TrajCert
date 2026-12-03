from __future__ import annotations

from dataclasses import dataclass
from functools import cache
from math import isfinite, ldexp, log, log1p, sqrt
from typing import Self

from flint import arb, ctx
from pydantic import model_validator

from trajcert.config import active_config
from trajcert.data.laws import ObservableCounts, TrajectoryPartition
from trajcert.data.ledger import LedgerIdentity, MaturedCategoryKind, MaturedEvent
from trajcert.exceptions import (
    ConfidenceSequenceViolationError,
    DataIntegrityError,
    InvalidScientificDataError,
    NumericalError,
)
from trajcert.math.enclosure import ball_lower, ball_upper, sum_lower, sum_upper
from trajcert.types import (
    AnytimeConfidenceDelta,
    ArbEndpointValue,
    ArbitraryPrecisionBits,
    Count,
    DomainModel,
    InformationResidual,
    OutcomeLabel,
    Probability,
    SearchPredicate,
    ToleranceValue,
)


class CategoricalState(DomainModel):
    identity: LedgerIdentity
    partition: TrajectoryPartition
    counts: ObservableCounts

    @property
    def matured_count(self) -> Count:
        return self.counts.total

    @property
    def resolved_count(self) -> Count:
        return sum(self.counts.harmful_by_band) + sum(self.counts.correct_by_band)

    @property
    def unresolved_count(self) -> Count:
        return self.counts.unresolved

    @property
    def canonical_count_vector(self) -> tuple[Count, ...]:
        values: list[Count] = []
        for harmful, correct in zip(
            self.counts.harmful_by_band,
            self.counts.correct_by_band,
            strict=True,
        ):
            values.extend((harmful, correct))
        values.append(self.counts.unresolved)
        return tuple(values)


def initialize_categorical_state(
    identity: LedgerIdentity, partition: TrajectoryPartition
) -> CategoricalState:
    zeros = tuple(0 for _ in range(partition.band_count))
    return CategoricalState(
        identity=identity,
        partition=partition,
        counts=ObservableCounts(harmful_by_band=zeros, correct_by_band=zeros, unresolved=0),
    )


def append_matured_event(state: CategoricalState, event: MaturedEvent) -> CategoricalState:
    if event.identity != state.identity:
        raise DataIntegrityError("foreign client/channel/epoch event cannot enter a local stream")
    harmful = list(state.counts.harmful_by_band)
    correct = list(state.counts.correct_by_band)
    unresolved = state.counts.unresolved
    category = event.category
    if category.kind is MaturedCategoryKind.TERMINAL_UNRESOLVED:
        unresolved += 1
    else:
        if category.band_index is None or category.correctness_label is None:
            raise DataIntegrityError("resolved matured category is incomplete")
        index = category.band_index - 1
        if index < 0 or index >= state.partition.band_count:
            raise DataIntegrityError("matured category is inconsistent with the partition")
        if category.correctness_label is OutcomeLabel.HARMFUL:
            harmful[index] += 1
        elif category.correctness_label is OutcomeLabel.CORRECT:
            correct[index] += 1
        else:
            raise InvalidScientificDataError("unknown binary correctness label")
    return CategoricalState(
        identity=state.identity,
        partition=state.partition,
        counts=ObservableCounts(
            harmful_by_band=tuple(harmful),
            correct_by_band=tuple(correct),
            unresolved=unresolved,
        ),
    )


class ClosedProbabilityInterval(DomainModel):
    lower: Probability
    upper: Probability

    @model_validator(mode="after")
    def validate_order(self) -> Self:
        if not 0.0 <= self.lower <= self.upper <= 1.0:
            raise NumericalError("confidence interval lower endpoint exceeds upper endpoint")
        return self


class CategoricalConfidenceRegion(DomainModel):
    matured_count: Count
    intervals: tuple[ClosedProbabilityInterval, ...]

    @model_validator(mode="after")
    def validate_simplex_intersection(self) -> Self:
        if not self.intervals:
            raise NumericalError("categorical confidence region cannot be empty")
        lower_sum = sum_lower(interval.lower for interval in self.intervals)
        upper_sum = sum_upper(interval.upper for interval in self.intervals)
        if lower_sum > 1.0 or upper_sum < 1.0:
            raise NumericalError("categorical confidence rectangle has empty simplex intersection")
        return self


class ConfidenceSequenceUpdate(DomainModel):
    raw: CategoricalConfidenceRegion
    running: CategoricalConfidenceRegion


def bernoulli_confidence_interval(
    successes: Count,
    total: Count,
    anytime_delta: AnytimeConfidenceDelta,
    root_tolerance: ToleranceValue,
) -> ClosedProbabilityInterval:
    if total < 0 or successes < 0 or successes > total:
        raise InvalidScientificDataError("Bernoulli counts must satisfy 0 <= successes <= total")
    _validate_inversion_controls(anytime_delta, root_tolerance)
    with ctx.workprec(active_config.get().numerics.arbitrary_precision_bits):
        threshold = (arb(1) / arb(anytime_delta)).log()
        beta_term = _jeffreys_beta_ball(successes, total)
        return _invert_category_count(successes, total, threshold, root_tolerance, beta_term)


def _validate_inversion_controls(
    anytime_delta: AnytimeConfidenceDelta, root_tolerance: ToleranceValue
) -> None:
    if not 0.0 < anytime_delta < 1.0:
        raise InvalidScientificDataError("anytime delta must lie strictly between zero and one")
    if not isfinite(root_tolerance) or root_tolerance <= 0.0:
        raise InvalidScientificDataError("root tolerance must be finite and positive")


def raw_confidence_region(
    state: CategoricalState,
    anytime_delta: AnytimeConfidenceDelta,
    root_tolerance: ToleranceValue,
) -> CategoricalConfidenceRegion:
    delta = anytime_delta
    _validate_inversion_controls(delta, root_tolerance)
    counts = tuple(state.canonical_count_vector)
    total = state.matured_count
    with ctx.workprec(active_config.get().numerics.arbitrary_precision_bits):
        threshold = (arb(len(counts)) / arb(delta)).log()
        beta_terms = tuple(_jeffreys_beta_ball(count, total) for count in counts)
        intervals = tuple(
            _invert_category_count(count, total, threshold, root_tolerance, beta_term)
            for count, beta_term in zip(counts, beta_terms, strict=True)
        )
    return CategoricalConfidenceRegion(matured_count=total, intervals=intervals)


def confidence_sequence_excludes(
    state: CategoricalState,
    anytime_delta: AnytimeConfidenceDelta,
    probabilities: tuple[Probability, ...],
) -> bool:
    delta = anytime_delta
    if not 0.0 < delta < 1.0:
        raise InvalidScientificDataError("anytime delta must lie strictly between zero and one")
    counts = state.canonical_count_vector
    if len(probabilities) != len(counts):
        raise InvalidScientificDataError("probability vector must match the categorical state")
    if any(not 0.0 <= value <= 1.0 for value in probabilities):
        raise InvalidScientificDataError("category probabilities must lie in [0, 1]")
    total = state.matured_count
    with ctx.workprec(active_config.get().numerics.arbitrary_precision_bits):
        threshold = (arb(len(counts)) / arb(delta)).log()
        return any(
            _category_excluded(count, total, probability, threshold)
            for count, probability in zip(counts, probabilities, strict=True)
        )


def _category_excluded(
    successes: Count, total: Count, probability: Probability, threshold: arb
) -> SearchPredicate:
    beta_term = _jeffreys_beta_ball(successes, total)
    return _root_side(successes, total, probability, threshold, beta_term) is True


def _jeffreys_beta_ball(successes: Count, total: Count) -> arb:
    precision = ctx.prec
    return (
        _half_offset_lgamma(successes, precision)
        + _half_offset_lgamma(total - successes, precision)
        - _integer_lgamma(total + 1, precision)
        - 2 * _half_offset_lgamma(0, precision)
    )


@cache
def _half_offset_lgamma(count: Count, precision: ArbitraryPrecisionBits) -> arb:
    _ = precision
    return (arb(count) + arb(1) / 2).lgamma()


@cache
def _integer_lgamma(count: Count, precision: ArbitraryPrecisionBits) -> arb:
    _ = precision
    return arb(count).lgamma()


@dataclass(frozen=True, slots=True)
class _RootFilter:
    offset_low: ArbEndpointValue
    offset_high: ArbEndpointValue


def _root_filter(threshold: arb, beta_term: arb) -> _RootFilter:
    offset = beta_term - threshold
    return _RootFilter(offset_low=ball_lower(offset), offset_high=ball_upper(offset))


def _root_side(
    successes: Count,
    total: Count,
    probability: Probability,
    threshold: arb,
    beta_term: arb,
) -> SearchPredicate | None:
    value = _root_ball(successes, total, probability, threshold, beta_term)
    if value > 0:
        return True
    if value <= 0:
        return False
    return None


@dataclass(frozen=True, slots=True)
class _RootBracket:
    below: Probability
    above: Probability
    positive_below: SearchPredicate


def _root_estimate(
    successes: Count,
    total: Count,
    negative_end: Probability,
    positive_end: Probability,
    bounds: _RootFilter,
) -> Probability:
    offset = (bounds.offset_low + bounds.offset_high) / 2.0
    failures = total - successes
    estimate = _quadratic_estimate(total, negative_end, positive_end, offset)
    resolution = ldexp(abs(positive_end - negative_end), -44)
    for _ in range(64):
        value = offset - successes * log(estimate) - failures * log1p(-estimate)
        if value > 0.0:
            positive_end = estimate
        else:
            negative_end = estimate
        slope = failures / (1.0 - estimate) - successes / estimate
        step = estimate - value / slope if slope else estimate
        inside = min(negative_end, positive_end) < step < max(negative_end, positive_end)
        candidate = step if inside else (negative_end + positive_end) / 2.0
        if abs(candidate - estimate) <= resolution:
            return candidate
        estimate = candidate
    return estimate


def _quadratic_estimate(
    total: Count, negative_end: Probability, positive_end: Probability, offset: InformationResidual
) -> Probability:
    midpoint = (negative_end + positive_end) / 2.0
    center = negative_end
    if not 0.0 < center < 1.0:
        return midpoint
    entropy = -center * log(center) - (1.0 - center) * log1p(-center)
    divergence = max(0.0, -offset / total - entropy)
    spread = sqrt(2.0 * divergence * center * (1.0 - center))
    guess = center + spread if positive_end > negative_end else center - spread
    inside = min(negative_end, positive_end) < guess < max(negative_end, positive_end)
    return guess if inside else midpoint


def _advance_outside_bracket(
    lower: Probability,
    upper: Probability,
    root_tolerance: ToleranceValue,
    bracket: _RootBracket | None,
) -> tuple[Probability, Probability]:
    if bracket is None:
        return lower, upper
    while upper - lower > root_tolerance:
        midpoint = (lower + upper) / 2.0
        if midpoint in (lower, upper) or bracket.below < midpoint < bracket.above:
            break
        if midpoint <= bracket.below:
            lower = midpoint
        else:
            upper = midpoint
    return lower, upper


def _verified_bracket(
    successes: Count,
    total: Count,
    estimate: Probability,
    positive_below: SearchPredicate,
    threshold: arb,
    beta_term: arb,
) -> _RootBracket | None:
    width = ldexp(estimate, -40)
    for _ in range(8):
        below = estimate - width
        above = estimate + width
        below_side = _root_side(successes, total, below, threshold, beta_term)
        above_side = _root_side(successes, total, above, threshold, beta_term)
        if below_side is positive_below and above_side is (not positive_below):
            return _RootBracket(below=below, above=above, positive_below=positive_below)
        width *= 16.0
    return None


def _bracketed_side(
    successes: Count,
    total: Count,
    probability: Probability,
    threshold: arb,
    beta_term: arb,
    bracket: _RootBracket | None,
) -> SearchPredicate | None:
    if bracket is not None:
        if probability <= bracket.below:
            return bracket.positive_below
        if probability >= bracket.above:
            return not bracket.positive_below
    return _root_side(successes, total, probability, threshold, beta_term)


def _root_ball(
    successes: Count, total: Count, probability: Probability, threshold: arb, beta_term: arb
) -> arb:
    failures = total - successes
    if probability <= 0.0:
        return beta_term - threshold if successes == 0 else arb.pos_inf()
    if probability >= 1.0:
        return beta_term - threshold if failures == 0 else arb.pos_inf()
    x = arb(probability)
    return beta_term - successes * x.log() - failures * (1 - x).log() - threshold


def confidence_sequence_update(
    state: CategoricalState,
    anytime_delta: AnytimeConfidenceDelta,
    root_tolerance: ToleranceValue,
    previous_running: CategoricalConfidenceRegion | None,
) -> ConfidenceSequenceUpdate:
    raw = raw_confidence_region(state, anytime_delta, root_tolerance)
    if previous_running is None:
        return ConfidenceSequenceUpdate(raw=raw, running=raw)
    if len(previous_running.intervals) != len(raw.intervals):
        raise NumericalError("running confidence region category dimension changed")
    intervals = tuple(
        _intersect_running(previous, current)
        for previous, current in zip(previous_running.intervals, raw.intervals, strict=True)
    )
    return ConfidenceSequenceUpdate(
        raw=raw, running=_validated_running(state.matured_count, intervals)
    )


def running_confidence_region(
    state: CategoricalState,
    anytime_delta: AnytimeConfidenceDelta,
    root_tolerance: ToleranceValue,
    previous_running: CategoricalConfidenceRegion | None,
) -> CategoricalConfidenceRegion:
    """Return ``confidence_sequence_update(...).running`` bit for bit, without unused roots.

    A computed raw root is a point verified to lie outside the raw confidence set (or the unit
    boundary). So when a previous running endpoint is verified to lie inside that set, the
    intersection keeps it whatever the new root is, and one verified sign replaces the search.
    """
    if previous_running is None:
        return raw_confidence_region(state, anytime_delta, root_tolerance)
    counts = tuple(state.canonical_count_vector)
    total = state.matured_count
    if len(previous_running.intervals) != len(counts):
        raise NumericalError("running confidence region category dimension changed")
    _validate_inversion_controls(anytime_delta, root_tolerance)
    with ctx.workprec(active_config.get().numerics.arbitrary_precision_bits):
        threshold = (arb(len(counts)) / arb(anytime_delta)).log()
        intervals = tuple(
            _advance_category_count(previous, count, total, threshold, root_tolerance)
            for previous, count in zip(previous_running.intervals, counts, strict=True)
        )
    return _validated_running(total, intervals)


def _validated_running(
    matured_count: Count, intervals: tuple[ClosedProbabilityInterval, ...]
) -> CategoricalConfidenceRegion:
    if (
        sum_lower(interval.lower for interval in intervals) > 1.0
        or sum_upper(interval.upper for interval in intervals) < 1.0
    ):
        raise ConfidenceSequenceViolationError(
            "running confidence region intersection is empty at this prefix"
        )
    return CategoricalConfidenceRegion(matured_count=matured_count, intervals=intervals)


def _advance_category_count(
    previous: ClosedProbabilityInterval,
    successes: Count,
    total: Count,
    threshold: arb,
    root_tolerance: ToleranceValue,
) -> ClosedProbabilityInterval:
    if total == 0:
        return previous
    maximum_likelihood = successes / total
    beta_term = _jeffreys_beta_ball(successes, total)
    keep_lower = (
        successes == 0
        or previous.lower > maximum_likelihood
        or _root_side(successes, total, previous.lower, threshold, beta_term) is False
    )
    keep_upper = (
        successes == total
        or previous.upper < maximum_likelihood
        or _root_side(successes, total, previous.upper, threshold, beta_term) is False
    )
    if keep_lower and keep_upper:
        return previous
    bounds = _root_filter(threshold, beta_term)
    root = (successes, total, maximum_likelihood, threshold, root_tolerance, beta_term, bounds)
    return _running_interval(
        previous.lower if keep_lower else max(previous.lower, _lower_root(*root)),
        previous.upper if keep_upper else min(previous.upper, _upper_root(*root)),
    )


def _intersect_running(
    previous: ClosedProbabilityInterval, current: ClosedProbabilityInterval
) -> ClosedProbabilityInterval:
    return _running_interval(max(previous.lower, current.lower), min(previous.upper, current.upper))


def _running_interval(lower: Probability, upper: Probability) -> ClosedProbabilityInterval:
    if lower > upper:
        raise ConfidenceSequenceViolationError(
            "running confidence region intersection is empty at this prefix"
        )
    return ClosedProbabilityInterval(lower=lower, upper=upper)


def _invert_category_count(
    successes: Count,
    matured_count: Count,
    threshold: arb,
    root_tolerance: ToleranceValue,
    beta_term: arb,
) -> ClosedProbabilityInterval:
    success_count = successes
    total = matured_count
    if success_count < 0 or success_count > total:
        raise InvalidScientificDataError("categorical success count is outside [0, n]")
    if total == 0:
        return ClosedProbabilityInterval(lower=0.0, upper=1.0)
    maximum_likelihood = success_count / total
    bounds = _root_filter(threshold, beta_term)
    lower = 0.0
    if success_count > 0:
        lower = _lower_root(
            success_count, total, maximum_likelihood, threshold, root_tolerance, beta_term, bounds
        )
    upper = 1.0
    if success_count < total:
        upper = _upper_root(
            success_count, total, maximum_likelihood, threshold, root_tolerance, beta_term, bounds
        )
    return ClosedProbabilityInterval(lower=lower, upper=upper)


def _lower_root(
    successes: Count,
    total: Count,
    maximum_likelihood: Probability,
    threshold: arb,
    root_tolerance: ToleranceValue,
    beta_term: arb,
    bounds: _RootFilter,
) -> Probability:
    lower = 0.0
    upper = maximum_likelihood
    if _root_ball(successes, total, lower, threshold, beta_term) <= 0.0:
        return 0.0
    inner_is_certified = _root_side(successes, total, upper, threshold, beta_term) is False
    if not inner_is_certified:
        return 0.0
    estimate = _root_estimate(successes, total, upper, lower, bounds)
    bracket = _verified_bracket(successes, total, estimate, True, threshold, beta_term)
    lower, upper = _advance_outside_bracket(lower, upper, root_tolerance, bracket)
    while upper - lower > root_tolerance:
        midpoint = (lower + upper) / 2.0
        if midpoint in (lower, upper):
            break
        side = _bracketed_side(successes, total, midpoint, threshold, beta_term, bracket)
        if side is None:
            break
        if side:
            lower = midpoint
        else:
            upper = midpoint
    return lower


def _upper_root(
    successes: Count,
    total: Count,
    maximum_likelihood: Probability,
    threshold: arb,
    root_tolerance: ToleranceValue,
    beta_term: arb,
    bounds: _RootFilter,
) -> Probability:
    lower = maximum_likelihood
    upper = 1.0
    if _root_ball(successes, total, upper, threshold, beta_term) <= 0.0:
        return 1.0
    inner_is_certified = _root_side(successes, total, lower, threshold, beta_term) is False
    if not inner_is_certified:
        return 1.0
    estimate = _root_estimate(successes, total, lower, upper, bounds)
    bracket = _verified_bracket(successes, total, estimate, False, threshold, beta_term)
    lower, upper = _advance_outside_bracket(lower, upper, root_tolerance, bracket)
    while upper - lower > root_tolerance:
        midpoint = (lower + upper) / 2.0
        if midpoint in (lower, upper):
            break
        side = _bracketed_side(successes, total, midpoint, threshold, beta_term, bracket)
        if side is None:
            break
        if side:
            upper = midpoint
        else:
            lower = midpoint
    return upper
