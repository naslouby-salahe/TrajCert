from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from enum import StrEnum
from fractions import Fraction
from itertools import combinations
from math import isqrt, nextafter

from mpmath import log, mp, mpf, sqrt

from trajcert.config import active_config
from trajcert.data.laws import ObservableSummary
from trajcert.exceptions import NumericalError
from trajcert.telemetry import (
    log_recovered,
)
from trajcert.types import (
    CategoryIndex,
    ComparatorAssumption,
    ComparatorObservationAccess,
    Count,
    DomainModel,
    GridPointCount,
    Mass,
    OracleDigits,
    RiskInterval,
    TelemetryEvent,
    ToleranceValue,
)


class CallbackStatus(StrEnum):
    APPLICABLE = "APPLICABLE"
    MODEL_INCOMPATIBLE = "MODEL_INCOMPATIBLE"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    NUMERICALLY_UNSTABLE = "NUMERICALLY_UNSTABLE"
    SEARCH_UNRESOLVED = "SEARCH_UNRESOLVED"


class CallbackIntervalInterpretation(StrEnum):
    CONVEX_HULL_OF_ACCEPTED_ROOTS = "CONVEX_HULL_OF_ACCEPTED_ROOTS"
    UNIQUE_EXACT_ROOT_ENCLOSURE = "UNIQUE_EXACT_ROOT_ENCLOSURE"


class CallbackSearchEvidence(StrEnum):
    NOT_SEARCHED = "NOT_SEARCHED"
    EXACT_PAIR_EXCLUSION = "EXACT_PAIR_EXCLUSION"
    EXACT_PAIR_ISOLATION = "EXACT_PAIR_ISOLATION"
    GRID_LOCAL_MINIMA_UNVERIFIED = "GRID_LOCAL_MINIMA_UNVERIFIED"


class CallbackResult(DomainModel):
    status: CallbackStatus
    accepted_hidden_roots: tuple[Mass, ...]
    latent_risk_interval: RiskInterval | None
    conservative_outer_risk_interval: RiskInterval | None = None
    interval_interpretation: CallbackIntervalInterpretation | None = None
    search_evidence: CallbackSearchEvidence = CallbackSearchEvidence.NOT_SEARCHED
    informative_bands: Count
    observation_access: ComparatorObservationAccess
    assumptions: ComparatorAssumption
    exact_equality_to_trajcert: bool | None = None


@dataclass(frozen=True, slots=True)
class _CallbackData:
    harmful: tuple[mpf, ...]
    correct: tuple[mpf, ...]
    unresolved: mpf
    harmful_future: tuple[mpf, ...]
    correct_future: tuple[mpf, ...]


_CallbackObjective = Callable[[_CallbackData, mpf], mpf]


@contextmanager
def _working_digits(digits: OracleDigits) -> Iterator[None]:
    previous_digits = mp.dps
    mp.dps = digits
    try:
        yield
    finally:
        mp.dps = previous_digits


def alho_common_slope_callback(
    summary: ObservableSummary,
    oracle_digits: OracleDigits,
) -> CallbackResult:
    config = active_config.get().comparators.callback
    with _working_digits(oracle_digits):
        data = _data(summary)
        informative_indices = tuple(
            index
            for index in range(len(data.harmful))
            if _log_odds_ratio(data, index, data.unresolved / 2) is not None
        )
        informative = len(informative_indices)
        assumptions = ComparatorAssumption.COMMON_LOG_ODDS_SLOPE
        if informative < config.minimum_comparable_bands:
            return _not_applicable(informative, assumptions)
        pairs = tuple(combinations(informative_indices, 2))
        if not pairs:
            return _not_applicable(informative, assumptions)
        threshold = 2 * Fraction(repr(config.common_slope_tolerance))
        if any(
            (gap := _pair_log_gap_lower_bound(summary, first, second)) * gap > threshold
            for first, second in pairs
        ):
            return _empty_result(
                CallbackStatus.MODEL_INCOMPATIBLE,
                informative,
                assumptions,
                CallbackSearchEvidence.EXACT_PAIR_EXCLUSION,
            )
        try:
            roots = _accepted_roots(
                data,
                oracle_digits,
                _common_slope_objective,
                mpf(repr(config.common_slope_tolerance)),
                config.grid_points,
                mpf(repr(config.minimum_bracket_width)),
                mpf(repr(config.root_deduplication_tolerance)),
            )
        except NumericalError as exc:
            log_recovered(TelemetryEvent.COMPARATOR_NUMERICALLY_UNSTABLE, exc)
            return _empty_result(CallbackStatus.NUMERICALLY_UNSTABLE, informative, assumptions)
        outer = _common_slope_outer_interval(summary, pairs, config.grid_points)
        return _result(summary, roots, informative, assumptions, outer)


def stable_resistance_callback(
    summary: ObservableSummary,
    oracle_digits: OracleDigits,
) -> CallbackResult:
    config = active_config.get().comparators.callback
    assumptions = ComparatorAssumption.TWO_BAND_STABLE_RESISTANCE
    if (
        summary.partition.band_count < config.minimum_comparable_bands
        or max(config.stable_resistance_first_band, config.stable_resistance_second_band)
        >= summary.partition.band_count
    ):
        return _not_applicable(0, assumptions)
    with _working_digits(oracle_digits):
        data = _data(summary)
        informative_bands = sum(
            _log_odds_ratio(data, index, data.unresolved / 2) is not None
            for index in (config.stable_resistance_first_band, config.stable_resistance_second_band)
        )
        if informative_bands < config.minimum_comparable_bands:
            return _not_applicable(informative_bands, assumptions)
        gap = _pair_log_gap_lower_bound(
            summary, config.stable_resistance_first_band, config.stable_resistance_second_band
        )
        if gap > Fraction(repr(config.stable_equality_tolerance)):
            return _empty_result(
                CallbackStatus.MODEL_INCOMPATIBLE,
                informative_bands,
                assumptions,
                CallbackSearchEvidence.EXACT_PAIR_EXCLUSION,
            )
        try:
            isolated = _isolate_pair_root(
                summary,
                data,
                config.stable_resistance_first_band,
                config.stable_resistance_second_band,
                config.minimum_bracket_width,
                config.stable_equality_tolerance,
            )
            if isolated is not None:
                return _isolated_pair_result(summary, isolated, informative_bands, assumptions)
            roots = _accepted_roots(
                data,
                oracle_digits,
                _stable_resistance_objective,
                mpf(repr(config.stable_equality_tolerance)),
                config.grid_points,
                mpf(repr(config.minimum_bracket_width)),
                mpf(repr(config.root_deduplication_tolerance)),
            )
        except NumericalError as exc:
            log_recovered(TelemetryEvent.COMPARATOR_NUMERICALLY_UNSTABLE, exc)
            return _empty_result(
                CallbackStatus.NUMERICALLY_UNSTABLE, informative_bands, assumptions
            )
        return _result(summary, roots, informative_bands, assumptions)


def _accepted_roots(
    data: _CallbackData,
    oracle_digits: OracleDigits,
    objective: _CallbackObjective,
    acceptance_tolerance: mpf,
    grid_points: GridPointCount,
    minimum_bracket_width: mpf,
    deduplication_tolerance: mpf,
) -> tuple[mpf, ...]:
    previous_digits = mp.dps
    mp.dps = oracle_digits
    try:
        if data.unresolved == mpf(0):
            value = objective(data, mpf(0))
            return (mpf(0),) if value <= acceptance_tolerance else ()
        denominator = mpf(grid_points - 1)
        grid = tuple(data.unresolved * mpf(index) / denominator for index in range(grid_points))
        values = tuple(objective(data, hidden) for hidden in grid)
        local_indices = tuple(
            index
            for index, value in enumerate(values)
            if (index == 0 or value <= values[index - 1])
            and (index == grid_points - 1 or value <= values[index + 1])
            and (
                (index > 0 and value < values[index - 1])
                or (index + 1 < grid_points and value < values[index + 1])
            )
        )
        candidates = [
            grid[index] for index in (0, grid_points - 1) if values[index] <= acceptance_tolerance
        ]
        for index in local_indices:
            left = grid[max(0, index - 1)]
            right = grid[min(grid_points - 1, index + 1)]
            root, minimum = _golden_minimize(data, objective, left, right, minimum_bracket_width)
            if minimum <= acceptance_tolerance:
                candidates.append(root)
        accepted = _deduplicate(tuple(sorted(candidates)), deduplication_tolerance)
        if not all(
            objective(data, mpf(repr(float(candidate)))) <= acceptance_tolerance
            for candidate in accepted
        ):
            raise NumericalError(
                "callback candidate is not representable at the required tolerance"
            )
        return accepted
    finally:
        mp.dps = previous_digits


def _golden_minimize(
    data: _CallbackData,
    objective: _CallbackObjective,
    left: mpf,
    right: mpf,
    minimum_bracket_width: mpf,
) -> tuple[mpf, mpf]:
    if left == right:
        return left, objective(data, left)
    ratio = (sqrt(mpf(5)) - mpf(1)) / mpf(2)
    x_left = right - ratio * (right - left)
    x_right = left + ratio * (right - left)
    f_left = objective(data, x_left)
    f_right = objective(data, x_right)
    while right - left > minimum_bracket_width:
        if not left < x_left < x_right < right:
            raise NumericalError("callback minimization exhausted its working precision")
        if f_left <= f_right:
            right = x_right
            x_right = x_left
            f_right = f_left
            x_left = right - ratio * (right - left)
            f_left = objective(data, x_left)
        else:
            left = x_left
            x_left = x_right
            f_left = f_right
            x_right = left + ratio * (right - left)
            f_right = objective(data, x_right)
    midpoint = (left + right) / mpf(2)
    return midpoint, objective(data, midpoint)


def _common_slope_objective(data: _CallbackData, hidden: mpf) -> mpf:
    values = tuple(
        value
        for index in range(len(data.harmful))
        if (value := _log_odds_ratio(data, index, hidden)) is not None
    )
    minimum_comparable_bands = active_config.get().comparators.callback.minimum_comparable_bands
    if len(values) < minimum_comparable_bands:
        return mpf("inf")
    mean = sum(values, mpf(0)) / mpf(len(values))
    return sum(((value - mean) ** 2 for value in values), mpf(0))


def _stable_resistance_objective(data: _CallbackData, hidden: mpf) -> mpf:
    callback_config = active_config.get().comparators.callback
    first = _log_odds_ratio(data, callback_config.stable_resistance_first_band, hidden)
    second = _log_odds_ratio(data, callback_config.stable_resistance_second_band, hidden)
    if first is None or second is None:
        return mpf("inf")
    return abs(first - second)


def _log_odds_ratio(data: _CallbackData, index: CategoryIndex, hidden: mpf) -> mpf | None:
    harmful_band = data.harmful[index]
    correct_band = data.correct[index]
    if harmful_band <= mpf(0) or correct_band <= mpf(0):
        return None
    harmful_future = data.harmful_future[index]
    correct_future = data.correct_future[index]
    numerator = harmful_band * (correct_future + data.unresolved - hidden)
    denominator = correct_band * (harmful_future + hidden)
    if numerator <= mpf(0) or denominator <= mpf(0):
        return None
    return log(numerator / denominator)


def _deduplicate(values: tuple[mpf, ...], deduplication_tolerance: mpf) -> tuple[mpf, ...]:
    kept: list[mpf] = []
    for value in values:
        if not kept or abs(value - kept[-1]) > deduplication_tolerance:
            kept.append(value)
    return tuple(kept)


def _pair_log_gap_lower_bound(
    summary: ObservableSummary, first: CategoryIndex, second: CategoryIndex
) -> Fraction:
    """Bound the absolute log-odds gap over the whole hidden-mass domain."""
    pair = _pair_polynomial(summary, first, second)
    if pair is None:
        return Fraction(0)
    constant, linear, quadratic, upper = pair
    unresolved = Fraction(repr(summary.unresolved_mass))
    minimum = _quadratic_absolute_lower_bound(constant, linear, quadratic, unresolved)
    # For positive x and y, |log(x/y)| >= |x-y| / max(x,y).
    return minimum / upper


def _pair_polynomial(
    summary: ObservableSummary, first: CategoryIndex, second: CategoryIndex
) -> tuple[Fraction, Fraction, Fraction, Fraction] | None:
    harmful = tuple(Fraction(repr(float(value))) for value in summary.harmful_by_band)
    correct = tuple(Fraction(repr(float(value))) for value in summary.correct_by_band)
    unresolved = Fraction(repr(summary.unresolved_mass))
    harmful_first = sum(harmful[first + 1 :], Fraction(0))
    harmful_second = sum(harmful[second + 1 :], Fraction(0))
    correct_first = sum(correct[first + 1 :], Fraction(0))
    correct_second = sum(correct[second + 1 :], Fraction(0))
    if (
        min(
            harmful[first],
            harmful[second],
            correct[first],
            correct[second],
            harmful_first,
            harmful_second,
            correct_first,
            correct_second,
        )
        <= 0
    ):
        return None
    left = harmful[first] * correct[second]
    right = harmful[second] * correct[first]
    first_remaining = correct_first + unresolved
    second_remaining = correct_second + unresolved
    constant = left * first_remaining * harmful_second - right * second_remaining * harmful_first
    linear = left * (first_remaining - harmful_second) - right * (second_remaining - harmful_first)
    quadratic = right - left
    upper = max(
        left * first_remaining * (harmful_second + unresolved),
        right * second_remaining * (harmful_first + unresolved),
    )
    return constant, linear, quadratic, upper


def _isolate_pair_root(
    summary: ObservableSummary,
    data: _CallbackData,
    first: CategoryIndex,
    second: CategoryIndex,
    width: ToleranceValue,
    tolerance: ToleranceValue,
) -> tuple[Fraction, Fraction] | None:
    # For ordered informative bands, the ratio of their response odds is
    # strictly monotone: both nested remaining-mass factors increase with u.
    # Exact rational signs therefore isolate the unique zero when bracketed.
    pair = _pair_polynomial(summary, first, second)
    if pair is None:
        return None
    constant, linear, quadratic, _ = pair
    left, right = Fraction(0), Fraction(repr(summary.unresolved_mass))
    left_value = constant
    right_value = constant + linear * right + quadratic * right * right
    if left_value == 0:
        return _accepted_exact_pair(data, left, tolerance)
    if right_value == 0:
        return _accepted_exact_pair(data, right, tolerance)
    if (left_value < 0) == (right_value < 0):
        return None
    return _bisect_pair_root(data, (constant, linear, quadratic), (left, right), width, tolerance)


def _bisect_pair_root(
    data: _CallbackData,
    polynomial: tuple[Fraction, Fraction, Fraction],
    bracket: tuple[Fraction, Fraction],
    width: ToleranceValue,
    tolerance: ToleranceValue,
) -> tuple[Fraction, Fraction]:
    constant, linear, quadratic = polynomial
    left, right = bracket
    left_value = constant + linear * left + quadratic * left * left
    target_width = Fraction(repr(width))
    while True:
        midpoint = (left + right) / 2
        rendered = mpf(repr(float(midpoint)))
        acceptable = _stable_resistance_objective(data, rendered) <= mpf(repr(tolerance))
        if right - left <= target_width and acceptable:
            return left, right
        if not acceptable and float(left) == float(right):
            raise NumericalError("callback root is not representable at the required tolerance")
        value = constant + linear * midpoint + quadratic * midpoint * midpoint
        if value == 0:
            return _accepted_exact_pair(data, midpoint, tolerance)
        if (value < 0) == (left_value < 0):
            left, left_value = midpoint, value
        else:
            right = midpoint


def _accepted_exact_pair(
    data: _CallbackData, root: Fraction, tolerance: ToleranceValue
) -> tuple[Fraction, Fraction]:
    rendered = mpf(repr(float(root)))
    if _stable_resistance_objective(data, rendered) > mpf(repr(tolerance)):
        raise NumericalError("callback root is not representable at the required tolerance")
    return root, root


def _isolated_pair_result(
    summary: ObservableSummary,
    isolated: tuple[Fraction, Fraction],
    informative: Count,
    assumptions: ComparatorAssumption,
) -> CallbackResult:
    left, right = isolated
    harmful = sum((Fraction(repr(float(value))) for value in summary.harmful_by_band), Fraction(0))
    lower = nextafter(float(harmful + left), 0.0)
    upper = nextafter(float(harmful + right), 1.0)
    return CallbackResult(
        status=CallbackStatus.APPLICABLE,
        accepted_hidden_roots=(float((left + right) / 2),),
        latent_risk_interval=RiskInterval(lower=lower, upper=upper),
        conservative_outer_risk_interval=_outer_risk_interval(summary),
        interval_interpretation=CallbackIntervalInterpretation.UNIQUE_EXACT_ROOT_ENCLOSURE,
        search_evidence=CallbackSearchEvidence.EXACT_PAIR_ISOLATION,
        informative_bands=informative,
        observation_access=ComparatorObservationAccess.BANDWISE_LOG_ODDS,
        assumptions=assumptions,
    )


def _quadratic_absolute_lower_bound(
    constant: Fraction, linear: Fraction, quadratic: Fraction, endpoint: Fraction
) -> Fraction:
    values = [constant, constant + linear * endpoint + quadratic * endpoint * endpoint]
    if quadratic:
        vertex = -linear / (2 * quadratic)
        if 0 < vertex < endpoint:
            values.append(constant + linear * vertex + quadratic * vertex * vertex)
    if min(values) <= 0 <= max(values):
        return Fraction(0)
    return min(abs(value) for value in values)


def _common_slope_outer_interval(
    summary: ObservableSummary,
    pairs: tuple[tuple[CategoryIndex, CategoryIndex], ...],
    grid_points: GridPointCount,
) -> RiskInterval:
    unresolved = Fraction(repr(summary.unresolved_mass))
    lower, upper = Fraction(0), unresolved
    if unresolved == 0:
        return _outer_risk_interval(summary)
    tolerance = 2 * Fraction(repr(active_config.get().comparators.callback.common_slope_tolerance))
    radicand = tolerance.numerator * tolerance.denominator
    root = isqrt(radicand)
    gap_upper = Fraction(root + (root * root < radicand), tolerance.denominator)
    target_width = unresolved / (grid_points - 1)
    for first, second in pairs:
        pair = _pair_polynomial(summary, first, second)
        if pair is None:
            continue
        constant, linear, quadratic, bound = pair
        threshold = gap_upper * bound
        while upper - lower > target_width:
            midpoint = (lower + upper) / 2
            left_excluded = _quadratic_interval_excluded(
                constant, linear, quadratic, lower, midpoint, threshold
            )
            right_excluded = _quadratic_interval_excluded(
                constant, linear, quadratic, midpoint, upper, threshold
            )
            if left_excluded == right_excluded:
                break
            if left_excluded:
                lower = midpoint
            else:
                upper = midpoint
    return _outer_risk_interval(summary, lower, upper)


def _quadratic_interval_excluded(
    constant: Fraction,
    linear: Fraction,
    quadratic: Fraction,
    lower: Fraction,
    upper: Fraction,
    threshold: Fraction,
) -> bool:
    shifted_constant = constant + linear * lower + quadratic * lower * lower
    shifted_linear = linear + 2 * quadratic * lower
    return (
        _quadratic_absolute_lower_bound(shifted_constant, shifted_linear, quadratic, upper - lower)
        > threshold
    )


def _data(summary: ObservableSummary) -> _CallbackData:
    harmful = tuple(mpf(repr(float(value))) for value in summary.harmful_by_band)
    correct = tuple(mpf(repr(float(value))) for value in summary.correct_by_band)
    return _CallbackData(
        harmful=harmful,
        correct=correct,
        unresolved=mpf(repr(summary.unresolved_mass)),
        harmful_future=tuple(sum(harmful[index + 1 :], mpf(0)) for index in range(len(harmful))),
        correct_future=tuple(sum(correct[index + 1 :], mpf(0)) for index in range(len(correct))),
    )


def _result(
    summary: ObservableSummary,
    roots: tuple[mpf, ...],
    informative: Count,
    assumptions: ComparatorAssumption,
    outer: RiskInterval | None = None,
) -> CallbackResult:
    conservative_outer = _outer_risk_interval(summary) if outer is None else outer
    if not roots:
        return CallbackResult(
            status=CallbackStatus.SEARCH_UNRESOLVED,
            accepted_hidden_roots=(),
            latent_risk_interval=None,
            conservative_outer_risk_interval=conservative_outer,
            search_evidence=CallbackSearchEvidence.GRID_LOCAL_MINIMA_UNVERIFIED,
            informative_bands=informative,
            observation_access=ComparatorObservationAccess.BANDWISE_LOG_ODDS,
            assumptions=assumptions,
        )
    harmful = summary.resolved_harmful_mass
    rendered = tuple(float(value) for value in roots)
    return CallbackResult(
        status=CallbackStatus.APPLICABLE,
        accepted_hidden_roots=rendered,
        latent_risk_interval=RiskInterval(
            lower=harmful + rendered[0],
            upper=harmful + rendered[-1],
        ),
        conservative_outer_risk_interval=conservative_outer,
        interval_interpretation=CallbackIntervalInterpretation.CONVEX_HULL_OF_ACCEPTED_ROOTS,
        search_evidence=CallbackSearchEvidence.GRID_LOCAL_MINIMA_UNVERIFIED,
        informative_bands=informative,
        observation_access=ComparatorObservationAccess.BANDWISE_LOG_ODDS,
        assumptions=assumptions,
    )


def _outer_risk_interval(
    summary: ObservableSummary,
    hidden_lower: Fraction | None = None,
    hidden_upper: Fraction | None = None,
) -> RiskInterval:
    harmful = sum((Fraction(repr(float(value))) for value in summary.harmful_by_band), Fraction(0))
    lower_hidden = Fraction(0) if hidden_lower is None else hidden_lower
    unresolved = Fraction(repr(summary.unresolved_mass)) if hidden_upper is None else hidden_upper
    lower = min(1.0, max(0.0, nextafter(float(harmful + lower_hidden), 0.0)))
    upper = min(1.0, nextafter(float(harmful + unresolved), 1.0))
    return RiskInterval(lower=lower, upper=upper)


def _not_applicable(informative: Count, assumptions: ComparatorAssumption) -> CallbackResult:
    return _empty_result(CallbackStatus.NOT_APPLICABLE, informative, assumptions)


def _empty_result(
    status: CallbackStatus,
    informative: Count,
    assumptions: ComparatorAssumption,
    evidence: CallbackSearchEvidence = CallbackSearchEvidence.NOT_SEARCHED,
) -> CallbackResult:
    return CallbackResult(
        status=status,
        accepted_hidden_roots=(),
        latent_risk_interval=None,
        search_evidence=evidence,
        informative_bands=informative,
        observation_access=ComparatorObservationAccess.BANDWISE_LOG_ODDS,
        assumptions=assumptions,
    )
