from __future__ import annotations

from math import exp, log, sqrt
from typing import Protocol

import numpy as np
import pytest
from mpmath import log as mp_log
from mpmath import mp, mpf, workdps
from scipy.optimize import OptimizeResult

from tests.unit.conftest import summary
from trajcert.comparators import callback as callback_module
from trajcert.comparators import population as pattern_mixture_module
from trajcert.comparators.callback import (
    CallbackIntervalInterpretation,
    CallbackSearchEvidence,
    CallbackStatus,
    alho_common_slope_callback,
    stable_resistance_callback,
)
from trajcert.comparators.population import (
    LegacyApplicability,
    PatternMixtureStatus,
    endpoint_partition,
    endpoint_path_information_bound,
    endpoint_summary,
    fit_pattern_mixture,
    legacy_bandwise_odds_ratio,
)
from trajcert.comparators.sequential import (
    IgnorableDelayStatus,
    ignorable_delay_update,
    repeated_static_projection,
    repeated_static_region,
)
from trajcert.config import active_config
from trajcert.data.laws import ObservableCounts, build_partition, configured_laws
from trajcert.data.ledger import LedgerIdentity
from trajcert.exceptions import InvalidScientificDataError
from trajcert.experiments.dispatch import population_summary
from trajcert.inference.confidence import CategoricalState
from trajcert.inference.projection import ProjectionTerminationReason
from trajcert.types import (
    ActionChannel,
    ClientId,
    ComparatorAssumption,
    ComparatorObservationAccess,
    EpochId,
    LawKey,
    mass_tuple,
)

_COMPARISON_GUARD = 1e-12


def _state(counts: tuple[int, ...], band_count: int = 2) -> CategoricalState:
    partition = build_partition(band_count, band_count, 8.0)
    harmful = tuple(counts[index] for index in range(0, len(counts) - 1, 2))
    correct = tuple(counts[index] for index in range(1, len(counts) - 1, 2))
    return CategoricalState(
        identity=LedgerIdentity(
            client_id=ClientId("client"),
            action_channel_id=ActionChannel.AUTOMATIC,
            epoch_id=EpochId("epoch"),
        ),
        partition=partition,
        counts=ObservableCounts(
            harmful_by_band=harmful,
            correct_by_band=correct,
            unresolved=counts[-1],
        ),
    )


def test_endpoint_partition_coarsens_to_single_band() -> None:
    observable = summary([0.2, 0.3], [0.3, 0.1], 0.1)
    partition = endpoint_partition(observable)
    assert partition.band_count == 1
    assert partition.finest_band_count == len(observable.harmful_by_band)


def test_endpoint_summary_aggregates_bands() -> None:
    reduced = endpoint_summary(summary([0.2, 0.3], [0.3, 0.1], 0.1), 1e-12)
    assert reduced.harmful_by_band[0] == pytest.approx(0.5)
    assert reduced.correct_by_band[0] == pytest.approx(0.4)
    assert reduced.unresolved_mass == pytest.approx(0.1)


def test_endpoint_path_information_bound_orders_latent_risk() -> None:
    bound = endpoint_path_information_bound(
        summary([0.2, 0.3], [0.3, 0.1], 0.1), 0.05, 1e-8, 1e-8, 1e-12
    )
    assert bound.latent_risk is not None
    assert bound.latent_risk.lower <= bound.latent_risk.upper
    assert bound.latent_risk.lower >= 0.0


def test_repeated_static_region_empty_state_returns_unit_intervals() -> None:
    region = repeated_static_region(_state((0, 0, 0, 0, 0)), 0.05)
    assert all(interval.lower == 0.0 and interval.upper == 1.0 for interval in region.intervals)


def test_repeated_static_region_moves_mass_around_observed_frequencies() -> None:
    region = repeated_static_region(_state((3, 0, 0, 2, 1)), 0.05)
    assert region.intervals[0].lower > 0.0
    assert region.intervals[0].upper < 1.0
    assert region.intervals[1].lower == 0.0


def test_repeated_static_projection_terminates_at_node_cap() -> None:
    numerics = active_config.get().numerics.model_copy(
        update={
            "root_atol": 1e-8,
            "identity_atol": 1e-8,
            "comparison_guard": 1e-12,
            "arbitrary_precision_bits": 128,
            "outer_gap": 1e-6,
            "outer_max_nodes": 200,
        }
    )
    result = repeated_static_projection(
        _state((3, 0, 0, 2, 1)),
        0.05,
        0.05,
        numerics,
    )
    assert result.termination_reason is ProjectionTerminationReason.NODE_CAP
    assert result.visited_nodes >= 1
    assert 0.0 <= result.proven_upper <= 1.0


def test_ignorable_delay_update_violated_assumption() -> None:
    result = ignorable_delay_update(_state((3, 0, 0, 2, 1)), 0.05, 1e-8, None, False)
    assert result.status is IgnorableDelayStatus.ASSUMPTION_VIOLATED
    assert result.interval is None


def test_ignorable_delay_update_empty_state_returns_unit_interval() -> None:
    result = ignorable_delay_update(_state((0, 0, 0, 0, 1)), 0.05, 1e-8, None, True)
    assert result.interval is not None
    assert result.interval.lower == 0.0
    assert result.interval.upper == 1.0


def test_ignorable_delay_update_intersects_previous_running() -> None:
    previous = ignorable_delay_update(_state((3, 0, 0, 2, 1)), 0.05, 1e-8, None, True)
    assert previous.interval is not None
    result = ignorable_delay_update(_state((3, 0, 0, 2, 1)), 0.05, 1e-8, previous.interval, True)
    assert result.status is IgnorableDelayStatus.APPLICABLE
    assert result.interval is not None
    assert result.interval.lower == previous.interval.lower
    assert result.interval.upper == previous.interval.upper


def test_legacy_bandwise_odds_ratio_rejects_invalid_gamma() -> None:
    observable = summary([0.2, 0.3], [0.3, 0.1], 0.1)
    with pytest.raises(InvalidScientificDataError, match="at least one"):
        _ = legacy_bandwise_odds_ratio(observable, 0.9, _COMPARISON_GUARD)


def test_legacy_bandwise_odds_ratio_all_zero_bands_applicable() -> None:
    result = legacy_bandwise_odds_ratio(
        summary([0.0, 0.0], [0.0, 0.0], 1.0), 1.5, _COMPARISON_GUARD
    )
    assert result.applicability is LegacyApplicability.APPLICABLE
    assert result.hidden_mass_interval is not None
    assert result.informative_bands == 0


def test_legacy_bandwise_odds_ratio_zero_edge_band_incompatible() -> None:
    assert (
        legacy_bandwise_odds_ratio(
            summary([0.0, 0.2], [0.1, 0.1], 0.6), 1.5, _COMPARISON_GUARD
        ).applicability
        is LegacyApplicability.MODEL_INCOMPATIBLE
    )
    assert (
        legacy_bandwise_odds_ratio(
            summary([0.2, 0.0], [0.1, 0.1], 0.6), 1.5, _COMPARISON_GUARD
        ).applicability
        is LegacyApplicability.MODEL_INCOMPATIBLE
    )


def test_legacy_bandwise_odds_ratio_symmetric_bands_applicable() -> None:
    observable = summary([0.2, 0.2], [0.2, 0.2], 0.2)
    result = legacy_bandwise_odds_ratio(observable, 1.5, _COMPARISON_GUARD)
    assert result.applicability is LegacyApplicability.APPLICABLE
    assert result.hidden_mass_interval is not None
    assert result.hidden_mass_interval.lower == pytest.approx(0.08)
    assert result.hidden_mass_interval.upper == pytest.approx(0.12)
    assert result.latent_risk_interval is not None
    assert result.latent_risk_interval.lower == pytest.approx(0.48)
    assert result.latent_risk_interval.upper == pytest.approx(0.52)
    assert result.informative_bands == len(observable.harmful_by_band)
    assert result.observation_access is ComparatorObservationAccess.BANDWISE_ODDS_RATIO
    assert result.assumptions is ComparatorAssumption.LEGACY_BANDWISE_ODDS_RATIO
    assert result.exact_equality_to_trajcert is None


def test_legacy_bandwise_odds_ratio_tolerates_knife_edge_roundoff() -> None:
    observable = summary(
        [0.1956521739130435, 0.0676328502415459], [0.15, 0.105], 0.4817149758454106
    )
    result = legacy_bandwise_odds_ratio(observable, 1.5, _COMPARISON_GUARD)
    assert result.applicability is LegacyApplicability.APPLICABLE
    assert result.hidden_mass_interval is not None
    assert result.hidden_mass_interval.lower == pytest.approx(0.23671497584541068, abs=1e-9)
    assert result.hidden_mass_interval.upper == pytest.approx(0.23671497584541068, abs=1e-9)


def test_pattern_mixture_requires_two_nonempty_bands() -> None:
    assert (
        fit_pattern_mixture(summary([0.0, 0.0], [0.0, 0.0], 1.0)).status
        is PatternMixtureStatus.NOT_APPLICABLE
    )
    assert (
        fit_pattern_mixture(summary([0.0, 0.3], [0.0, 0.1], 0.6)).status
        is PatternMixtureStatus.NOT_APPLICABLE
    )


def test_pattern_mixture_fits_applicable_model() -> None:
    config = active_config.get().comparators.pattern_mixture
    result = fit_pattern_mixture(summary([0.2, 0.3], [0.3, 0.1], 0.1))
    assert result.status is PatternMixtureStatus.APPLICABLE
    assert result.intercept is not None
    assert result.slope is not None
    assert result.gradient_infinity_norm is not None
    assert len(result.points) == len(config.c)
    assert result.observation_access is ComparatorObservationAccess.REPEATED_ATTEMPT_SEQUENCE
    assert result.assumptions is ComparatorAssumption.REPEATED_ATTEMPT_PATTERN_MIXTURE
    assert result.exact_equality_to_trajcert is None


def test_pattern_mixture_matches_independent_two_band_logit_solution() -> None:
    observable = summary([0.1, 0.3], [0.3, 0.1], 0.2)
    result = fit_pattern_mixture(observable)
    assert result.status is PatternMixtureStatus.APPLICABLE
    assert result.intercept == pytest.approx(-3 * log(3), abs=1e-6)
    assert result.slope == pytest.approx(2 * log(3), abs=1e-6)
    for point in result.points:
        odds = exp((1.0 + 2.0 * point.sensitivity_c) * log(3.0))
        expected_probability = odds / (1 + odds)
        assert point.terminal_harmful_probability == pytest.approx(expected_probability, abs=1e-6)
        assert point.latent_risk == pytest.approx(0.4 + 0.2 * expected_probability, abs=1e-6)
    assert fit_pattern_mixture(observable) == result


def test_pattern_mixture_reports_separation_as_numerical_instability() -> None:
    result = fit_pattern_mixture(summary([0.0, 0.4], [0.4, 0.0], 0.2))
    assert result.status is PatternMixtureStatus.BASELINE_NUMERICALLY_UNSTABLE
    assert not result.points


@pytest.mark.parametrize(
    ("coefficients", "success", "objective"),
    (
        ((20.0, 0.0), True, 0.0),
        ((0.0, 0.0), True, 0.0),
        ((float("nan"), 0.0), True, 0.0),
        ((-3 * log(3), 2 * log(3)), False, 0.0),
        ((-3 * log(3), 2 * log(3)), True, float("nan")),
    ),
)
def test_pattern_mixture_rejects_invalid_optimizer_results(
    monkeypatch: pytest.MonkeyPatch,
    coefficients: tuple[float, float],
    success: bool,
    objective: float,
) -> None:
    def optimizer(*_args: object, **_kwargs: object) -> OptimizeResult:
        result = OptimizeResult()
        result.x = np.asarray(coefficients)
        result.fun = objective
        result.success = success
        return result

    monkeypatch.setattr(pattern_mixture_module, "minimize", optimizer)
    if coefficients == (20.0, 0.0):
        probability = 1 / (1 + exp(-20.0))
        observable = summary(
            [0.4 * probability, 0.4 * probability],
            [0.4 * (1 - probability), 0.4 * (1 - probability)],
            0.2,
        )
    else:
        observable = summary([0.1, 0.3], [0.3, 0.1], 0.2)
    result = fit_pattern_mixture(observable)
    assert result.status is PatternMixtureStatus.BASELINE_NUMERICALLY_UNSTABLE
    assert result.points == ()
    if coefficients == (20.0, 0.0):
        assert result.gradient_infinity_norm is not None
        assert result.gradient_infinity_norm < active_config.get().comparators.pattern_mixture.gtol


def test_alho_common_slope_callback_not_applicable_without_two_bands() -> None:
    result = alho_common_slope_callback(summary([0.0, 0.0], [0.3, 0.1], 0.6), 50)
    assert result.status is CallbackStatus.NOT_APPLICABLE
    assert result.informative_bands == 0


def test_alho_common_slope_callback_finds_common_slope_root() -> None:
    observable = summary([0.2, 0.3], [0.3, 0.1], 0.1)
    result = alho_common_slope_callback(observable, 50)
    assert result.status is CallbackStatus.APPLICABLE
    assert result.accepted_hidden_roots == pytest.approx((0.09438309802370014,))
    assert (
        result.interval_interpretation
        is CallbackIntervalInterpretation.CONVEX_HULL_OF_ACCEPTED_ROOTS
    )
    assert result.search_evidence is CallbackSearchEvidence.GRID_LOCAL_MINIMA_UNVERIFIED
    assert result.informative_bands == len(observable.harmful_by_band)
    assert result.observation_access is ComparatorObservationAccess.BANDWISE_LOG_ODDS
    assert result.assumptions is ComparatorAssumption.COMMON_LOG_ODDS_SLOPE
    assert result.exact_equality_to_trajcert is None


def test_alho_common_slope_callback_three_bands() -> None:
    observable = summary([0.2, 0.2, 0.2], [0.1, 0.1, 0.1], 0.1)
    result = alho_common_slope_callback(observable, 50)
    assert result.status is CallbackStatus.APPLICABLE
    assert result.accepted_hidden_roots == pytest.approx((1 / 15,))
    assert result.informative_bands == len(observable.harmful_by_band)


def test_alho_common_slope_callback_without_unresolved_mass() -> None:
    result = alho_common_slope_callback(summary([0.2, 0.3], [0.3, 0.2], 0.0), 50)
    # The last response-odds ratio is undefined when no mass remains at risk.
    assert result.status is CallbackStatus.NOT_APPLICABLE
    assert result.informative_bands == 1
    assert result.accepted_hidden_roots == ()


def test_stable_resistance_callback_requires_two_bands() -> None:
    result = stable_resistance_callback(summary([0.2], [0.3], 0.5), 50)
    assert result.status is CallbackStatus.NOT_APPLICABLE


def test_stable_resistance_requires_two_informative_attempts() -> None:
    result = stable_resistance_callback(summary([0.0, 0.2], [0.1, 0.2], 0.5), 50)
    assert result.status is CallbackStatus.NOT_APPLICABLE
    assert result.latent_risk_interval is None


def test_callback_search_without_a_root_is_not_a_proof_of_incompatibility(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def no_roots(*_args: object) -> tuple[mpf, ...]:
        return ()

    monkeypatch.setattr(callback_module, "_accepted_roots", no_roots)
    result = stable_resistance_callback(summary([0.2, 0.3], [0.3, 0.1], 0.1), 50)
    assert result.status is CallbackStatus.SEARCH_UNRESOLVED
    assert result.latent_risk_interval is None
    assert result.conservative_outer_risk_interval is not None
    assert result.conservative_outer_risk_interval.lower <= 0.5
    assert result.conservative_outer_risk_interval.upper >= 0.6


def test_callback_candidate_hull_is_distinct_from_conservative_outer_interval() -> None:
    observable = summary([0.2, 0.3], [0.3, 0.1], 0.1)
    result = alho_common_slope_callback(observable, 50)
    assert result.status is CallbackStatus.APPLICABLE
    assert result.latent_risk_interval is not None
    assert result.conservative_outer_risk_interval is not None
    assert result.conservative_outer_risk_interval.lower <= 0.5
    assert result.conservative_outer_risk_interval.upper >= 0.6
    assert result.conservative_outer_risk_interval.lower < result.latent_risk_interval.lower


def test_common_slope_outer_interval_contains_tolerance_feasible_points() -> None:
    observable = summary([0.2, 0.2, 0.2], [0.1, 0.1, 0.1], 0.1)
    result = alho_common_slope_callback(observable, 50)
    assert result.conservative_outer_risk_interval is not None
    interval = result.conservative_outer_risk_interval
    assert interval.lower > 0.6
    assert interval.upper < 0.7
    tolerance = active_config.get().comparators.callback.common_slope_tolerance
    with workdps(100):
        harmful = (mpf("0.2"),) * 3
        correct = (mpf("0.1"),) * 3
        for offset in ("-1e-12", "0", "1e-12"):
            hidden = mpf(1) / 15 + mpf(offset)
            logs = tuple(
                mp_log(
                    harmful[index]
                    * (sum(correct[index + 1 :]) + mpf("0.1") - hidden)
                    / (correct[index] * (sum(harmful[index + 1 :]) + hidden))
                )
                for index in range(3)
            )
            mean = sum(logs) / 3
            objective = sum((value - mean) ** 2 for value in logs)
            assert objective <= mpf(repr(tolerance))
            assert mpf(repr(interval.lower)) <= mpf("0.6") + hidden
            assert mpf("0.6") + hidden <= mpf(repr(interval.upper))


class _CallbackInputs(Protocol):
    harmful: tuple[mpf, ...]
    unresolved: mpf


def test_grid_callback_rejects_candidate_lost_in_float_conversion(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def objective(data: _CallbackInputs, hidden: mpf) -> mpf:
        return abs(hidden / data.unresolved - mpf(1) / 10000)

    monkeypatch.setattr(callback_module, "_common_slope_objective", objective)
    observable = summary([0.1, 0.1, 2e-320], [0.4, 0.4, 5e-321], 1.234e-319)
    result = alho_common_slope_callback(observable, 100)
    assert result.status is CallbackStatus.NUMERICALLY_UNSTABLE
    assert result.accepted_hidden_roots == ()


def test_callback_input_is_created_at_requested_precision(monkeypatch: pytest.MonkeyPatch) -> None:
    observed: list[tuple[int, bool]] = []

    def capture(data: _CallbackInputs, *_args: object) -> tuple[mpf, ...]:
        observed.append((mp.dps, data.harmful[0] == mpf("0.12345678901234566")))
        return (data.unresolved / 2,)

    monkeypatch.setattr(callback_module, "_accepted_roots", capture)
    observable = summary([0.12345678901234566, 0.2], [0.3, 0.2], 0.17654321098765434)
    ambient_digits = 15
    monkeypatch.setattr(mp, "dps", ambient_digits)
    stable_resistance_callback(observable, 50)
    assert mp.dps == ambient_digits
    assert observed == [(50, True)]


def test_callback_precision_exhaustion_is_reported() -> None:
    result = stable_resistance_callback(summary([0.2, 0.3], [0.3, 0.1], 0.1), 15)
    assert result.status is CallbackStatus.NUMERICALLY_UNSTABLE
    assert result.latent_risk_interval is None


def test_stable_callback_rejects_unrepresentable_near_degenerate_root() -> None:
    observable = summary([0.1, 0.1, 2.001e-320], [0.4, 0.4, 5e-321], 1e-319)
    result = stable_resistance_callback(observable, 100)
    assert result.status is CallbackStatus.NUMERICALLY_UNSTABLE
    assert result.accepted_hidden_roots == ()
    assert result.latent_risk_interval is None


def test_stable_callback_refines_a_tiny_but_representable_root() -> None:
    observable = summary([0.1, 0.1, 2e-320], [0.4, 0.4, 5e-321], 1e-319)
    result = stable_resistance_callback(observable, 100)
    assert result.status is CallbackStatus.APPLICABLE
    assert result.accepted_hidden_roots == (5e-321,)
    assert result.search_evidence is CallbackSearchEvidence.EXACT_PAIR_ISOLATION


def test_stable_resistance_callback_finds_equality_root() -> None:
    result = stable_resistance_callback(summary([0.2, 0.3], [0.3, 0.1], 0.1), 50)
    assert result.status is CallbackStatus.APPLICABLE
    assert result.accepted_hidden_roots == pytest.approx((0.09438309802370014,))
    assert result.observation_access is ComparatorObservationAccess.BANDWISE_LOG_ODDS
    assert result.assumptions is ComparatorAssumption.TWO_BAND_STABLE_RESISTANCE


@pytest.mark.parametrize(
    "law_key",
    (
        LawKey.TIMING_HARMFUL_LATE,
        LawKey.TIMING_TERMINAL_HARMFUL_LATE,
        LawKey.TIMING_TERMINAL_HARMFUL_EARLY,
        LawKey.HIGH_UNRESOLVEDNESS,
        LawKey.LOW_PREVALENCE,
        LawKey.HIGH_PREVALENCE,
        LawKey.NEAR_DEGENERACY,
        LawKey.SAME_ENDPOINT_WITH_TIMING,
        LawKey.STRONG_TIMING_LATE,
    ),
)
def test_callback_separation_proves_original_unresolved_cases_incompatible(
    law_key: LawKey,
) -> None:
    config = active_config.get()
    law = next(item for item in configured_laws() if item.key is law_key)
    partition = build_partition(
        config.method.finest_bands, config.method.finest_bands, config.method.terminal_horizon
    )
    observable = population_summary(law, partition)
    harmful_masses = mass_tuple(observable.harmful_by_band)
    correct_masses = mass_tuple(observable.correct_by_band)
    threshold = max(
        config.comparators.callback.stable_equality_tolerance,
        sqrt(2 * config.comparators.callback.common_slope_tolerance),
    )
    # This independent numerical cross-check complements the exact exclusion proof.
    for step in range(101):
        hidden = observable.unresolved_mass * step / 100
        odds: list[float] = []
        for index in (0, 1):
            harmful = harmful_masses[index]
            correct = correct_masses[index]
            future_harmful = sum(harmful_masses[index + 1 :])
            future_correct = sum(correct_masses[index + 1 :])
            odds.append(
                harmful
                * (future_correct + observable.unresolved_mass - hidden)
                / (correct * (future_harmful + hidden))
            )
        assert abs(log(odds[0] / odds[1])) > threshold
    for result in (
        alho_common_slope_callback(observable, config.numerics.oracle_digits),
        stable_resistance_callback(observable, config.numerics.oracle_digits),
    ):
        assert result.status is CallbackStatus.MODEL_INCOMPATIBLE
        assert result.search_evidence is CallbackSearchEvidence.EXACT_PAIR_EXCLUSION


def test_callback_exclusion_does_not_reject_known_root_or_undefined_boundary() -> None:
    observable = summary([0.2, 0.3], [0.3, 0.1], 0.1)
    assert stable_resistance_callback(observable, 50).status is CallbackStatus.APPLICABLE


def test_common_slope_exclusion_checks_later_informative_pairs() -> None:
    observable = summary(
        [0.0979381443298969, 0.1362047876987594, 0.024812161453782983, 0.12484710816005591],
        [0.1083347894460947, 0.14930980255110954, 0.15498864232046128, 0.09828761139262625],
        0.10527695264721298,
    )
    stable = stable_resistance_callback(observable, 50)
    common = alho_common_slope_callback(observable, 50)
    assert stable.search_evidence is CallbackSearchEvidence.EXACT_PAIR_ISOLATION
    assert common.status is CallbackStatus.MODEL_INCOMPATIBLE
    assert common.search_evidence is CallbackSearchEvidence.EXACT_PAIR_EXCLUSION


@pytest.mark.parametrize(
    ("harmful", "correct", "expected_hidden"),
    (
        ([0.08, 0.1, 0.1], [0.12, 0.2, 0.2], 0.0),
        ([0.05, 0.1, 0.1], [0.15, 0.2, 0.2], 0.2),
    ),
)
def test_callback_accepts_exact_boundary_solutions(
    harmful: list[float], correct: list[float], expected_hidden: float
) -> None:
    observable = summary(harmful, correct, 0.2)
    for result in (
        alho_common_slope_callback(observable, 50),
        stable_resistance_callback(observable, 50),
    ):
        assert result.status is CallbackStatus.APPLICABLE
        assert result.accepted_hidden_roots == pytest.approx((expected_hidden,), abs=1e-14)


@pytest.mark.parametrize(
    ("law_key", "expected_hidden"),
    (
        (LawKey.NO_PATH_DEPENDENCE, 0.005),
        (LawKey.TERMINAL_HARMFUL_UNRESOLVED, 0.00233333333333333),
        (LawKey.INTRINSIC_IMPOSSIBILITY, 0.015),
        (LawKey.SAME_ENDPOINT_NO_TIMING, 0.0046927374301676),
        (LawKey.STRONG_TIMING_NULL, 0.00354385964912281),
    ),
)
def test_stable_callback_isolates_unique_root_and_encloses_independent_reference(
    law_key: LawKey, expected_hidden: float
) -> None:
    config = active_config.get()
    law = next(item for item in configured_laws() if item.key is law_key)
    partition = build_partition(
        config.method.finest_bands, config.method.finest_bands, config.method.terminal_horizon
    )
    observable = population_summary(law, partition)
    result = stable_resistance_callback(observable, config.numerics.oracle_digits)
    assert result.status is CallbackStatus.APPLICABLE
    assert result.search_evidence is CallbackSearchEvidence.EXACT_PAIR_ISOLATION
    assert (
        result.interval_interpretation is CallbackIntervalInterpretation.UNIQUE_EXACT_ROOT_ENCLOSURE
    )
    assert result.accepted_hidden_roots == pytest.approx((expected_hidden,), abs=1e-14)
    assert result.latent_risk_interval is not None
    common = alho_common_slope_callback(observable, config.numerics.oracle_digits)
    assert common.conservative_outer_risk_interval is not None

    # Solve the first two odds equalities independently at higher precision.
    with workdps(100):
        harmful = tuple(mpf(repr(value)) for value in mass_tuple(observable.harmful_by_band))
        correct = tuple(mpf(repr(value)) for value in mass_tuple(observable.correct_by_band))
        unresolved = mpf(repr(observable.unresolved_mass))

        def difference(hidden: mpf) -> mpf:
            left = harmful[0] * correct[1] * (sum(correct[1:]) + unresolved - hidden)
            left *= sum(harmful[2:]) + hidden
            right = harmful[1] * correct[0] * (sum(correct[2:]) + unresolved - hidden)
            right *= sum(harmful[1:]) + hidden
            return left - right

        left, right = mpf(0), unresolved
        left_value = difference(left)
        assert left_value * difference(right) < 0
        for _ in range(250):
            midpoint = (left + right) / 2
            if difference(midpoint) * left_value > 0:
                left = midpoint
            else:
                right = midpoint
        reference_risk = sum(harmful) + (left + right) / 2
        assert mpf(repr(result.latent_risk_interval.lower)) <= reference_risk
        assert reference_risk <= mpf(repr(result.latent_risk_interval.upper))
        checked = 0
        for offset in ("-1e-14", "0", "1e-14"):
            hidden = (left + right) / 2 + mpf(offset)
            logs = tuple(
                mp_log(
                    harmful[index]
                    * (sum(correct[index + 1 :]) + unresolved - hidden)
                    / (correct[index] * (sum(harmful[index + 1 :]) + hidden))
                )
                for index in range(len(harmful))
            )
            mean = sum(logs) / len(logs)
            objective = sum((value - mean) ** 2 for value in logs)
            if objective <= mpf(repr(config.comparators.callback.common_slope_tolerance)):
                risk = sum(harmful) + hidden
                assert mpf(repr(common.conservative_outer_risk_interval.lower)) <= risk
                assert risk <= mpf(repr(common.conservative_outer_risk_interval.upper))
                checked += 1
        assert checked > 0
