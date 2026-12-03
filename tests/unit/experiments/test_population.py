from __future__ import annotations

import pytest

from tests.unit.conftest import summary
from trajcert.config import active_config
from trajcert.data.laws import (
    LAW_DISPLAY_NAMES,
    LawParameters,
    ObservableSummary,
    TrajectoryPartition,
    build_full_law,
    build_partition,
    summarize_full_law,
)
from trajcert.exceptions import InvalidScientificDataError
from trajcert.experiments.population import (
    PopulationUtilityResult,
    evaluate_partition_coherence,
    evaluate_same_endpoint_different_timing,
    evaluate_trajectory_decision,
    population_sensitivity_utility,
)
from trajcert.math.information import observed_timing_information
from trajcert.types import CompatibilityRegime, LawKey, ScientificState

_FINE_BAND_COUNT = 3
_COARSE_BAND_COUNT = 1
_ROOT_ATOL = 1e-8
_IDENTITY_ATOL = 1e-8
_COMPARISON_GUARD = 1e-12
_TIMING_BUDGET = 0.05


def _coherent_fine_summary() -> ObservableSummary:
    return summary([0.2, 0.3, 0.1], [0.1, 0.1, 0.1], 0.1)


def _coarse_partition() -> TrajectoryPartition:
    return build_partition(_FINE_BAND_COUNT, _COARSE_BAND_COUNT, 1.0)


def _law_summary(key: LawKey, band_count: int) -> ObservableSummary:
    config = active_config.get()
    law = config.laws[key]
    parameters = LawParameters(
        key=key,
        name=LAW_DISPLAY_NAMES[key],
        theta=law.theta,
        q1=law.q1,
        q0=law.q0,
        lambda1=law.lambda1,
        lambda0=law.lambda0,
    )
    partition = build_partition(
        config.method.finest_bands, band_count, config.method.terminal_horizon
    )
    return summarize_full_law(partition, build_full_law(parameters, band_count), _COMPARISON_GUARD)


def test_partition_coherence_passes_for_refined_timing() -> None:
    fine = _coherent_fine_summary()
    result = evaluate_partition_coherence(
        fine,
        _coarse_partition(),
        _TIMING_BUDGET,
        _ROOT_ATOL,
        _IDENTITY_ATOL,
        _COMPARISON_GUARD,
    )
    assert result.passed
    assert result.fine_tau == pytest.approx(0.01834500701737518)
    assert result.coarse_tau == 0.0
    assert result.timing_gain == pytest.approx(0.01834500701737518)
    assert result.fine_lower == pytest.approx(0.62550843556722)
    assert result.fine_upper == pytest.approx(0.6985523780186971)
    assert result.max_profile_difference_error <= _IDENTITY_ATOL


def test_partition_coherence_below_tau_has_no_latent_risk() -> None:
    fine = _coherent_fine_summary()
    tau = float(observed_timing_information(fine) or 0.0)
    result = evaluate_partition_coherence(
        fine,
        _coarse_partition(),
        tau / 2.0,
        _ROOT_ATOL,
        _IDENTITY_ATOL,
        _COMPARISON_GUARD,
    )
    assert result.fine_lower is None
    assert result.coarse_lower is None
    assert result.passed


def test_partition_coherence_rejects_zero_resolved_mass() -> None:
    fine = summary([0.0, 0.0, 0.0], [0.0, 0.0, 0.0], 1.0)
    coarse = _coarse_partition()
    with pytest.raises(InvalidScientificDataError, match="timing gain is undefined"):
        _ = evaluate_partition_coherence(
            fine,
            coarse,
            _TIMING_BUDGET,
            _ROOT_ATOL,
            _IDENTITY_ATOL,
            _COMPARISON_GUARD,
        )


def test_same_endpoint_identical_summaries_pass() -> None:
    observable = _coherent_fine_summary()
    result = evaluate_same_endpoint_different_timing(
        observable, observable, _TIMING_BUDGET, _ROOT_ATOL, _IDENTITY_ATOL
    )
    assert result.passed
    assert result.upper_tightening == 0.0
    assert result.no_timing_tau == result.timing_tau


def test_same_endpoint_different_endpoint_masses_fail() -> None:
    no_timing = _coherent_fine_summary()
    different_endpoint = summary([0.3, 0.1, 0.1], [0.2, 0.1, 0.1], 0.1)
    result = evaluate_same_endpoint_different_timing(
        no_timing, different_endpoint, _TIMING_BUDGET, _ROOT_ATOL, _IDENTITY_ATOL
    )
    assert not result.passed


def test_same_endpoint_below_tau_has_no_latent_risk() -> None:
    observable = _coherent_fine_summary()
    result = evaluate_same_endpoint_different_timing(
        observable, observable, 0.001, _ROOT_ATOL, _IDENTITY_ATOL
    )
    assert result.passed
    assert result.no_timing_lower is None
    assert result.timing_lower is None
    assert result.upper_tightening is None


def test_same_endpoint_law_family_shows_timing_tightening() -> None:
    no_timing = _law_summary(LawKey.SAME_ENDPOINT_NO_TIMING, 4)
    with_timing = _law_summary(LawKey.SAME_ENDPOINT_WITH_TIMING, 4)
    result = evaluate_same_endpoint_different_timing(
        no_timing, with_timing, _TIMING_BUDGET, _ROOT_ATOL, _IDENTITY_ATOL
    )
    assert result.passed
    assert result.timing_tau > result.no_timing_tau
    assert result.no_timing_upper is not None
    assert result.timing_upper is not None
    assert result.upper_tightening == pytest.approx(
        float(result.no_timing_upper) - float(result.timing_upper)
    )


_SENSITIVITY_BUDGET = 0.1
_NEAR_ZERO = 1e-9


def test_population_utility_model_incompatible() -> None:
    result = population_sensitivity_utility(summary([0.2, 0.0], [0.0, 0.4], 0.4), 0.0)
    assert isinstance(result, PopulationUtilityResult)
    assert result.compatibility_regime is CompatibilityRegime.MODEL_INCOMPATIBLE
    assert result.tau is not None
    assert result.risk_lower is None
    assert result.risk_upper is None
    assert result.identified_width is None
    assert result.absolute_tightening is None
    assert result.relative_unresolved_gain is None
    assert not result.materially_nonvacuous
    assert result.unresolved_as_harm_upper == pytest.approx(0.6, abs=_NEAR_ZERO)


def test_population_utility_minimum_information_singleton() -> None:
    result = population_sensitivity_utility(summary([0.2], [0.4], 0.4), 0.0)
    assert result.compatibility_regime is CompatibilityRegime.MINIMUM_INFORMATION_SINGLETON
    assert result.risk_lower is not None
    assert result.risk_upper is not None
    assert result.risk_lower == pytest.approx(1 / 3, abs=_NEAR_ZERO)
    assert result.risk_upper == pytest.approx(1 / 3, abs=_NEAR_ZERO)
    assert result.identified_width is not None
    assert result.identified_width == pytest.approx(0.0, abs=_NEAR_ZERO)
    assert result.absolute_tightening is not None
    assert result.absolute_tightening == pytest.approx(0.6 - 1 / 3, abs=_NEAR_ZERO)
    assert result.relative_unresolved_gain is not None
    assert result.relative_unresolved_gain == pytest.approx((0.6 - 1 / 3) / 0.4, abs=_NEAR_ZERO)
    assert result.materially_nonvacuous


def test_population_utility_compatible_interval() -> None:
    result = population_sensitivity_utility(summary([0.2], [0.4], 0.4), _SENSITIVITY_BUDGET)
    assert result.compatibility_regime is CompatibilityRegime.COMPATIBLE_INTERVAL
    assert result.risk_lower is not None
    assert result.risk_upper is not None
    assert result.risk_lower <= result.risk_upper
    assert result.identified_width is not None
    assert result.identified_width > 0.0
    assert result.absolute_tightening is not None
    assert result.absolute_tightening > 0.0
    assert result.relative_unresolved_gain is not None
    assert result.relative_unresolved_gain > 0.0
    assert result.materially_nonvacuous


def test_population_utility_without_unresolved_mass_has_no_relative_gain() -> None:
    result = population_sensitivity_utility(summary([0.2], [0.8], 0.0), 0.0)
    assert result.compatibility_regime is CompatibilityRegime.NO_UNRESOLVED_MASS
    assert result.relative_unresolved_gain is None
    assert result.absolute_tightening is not None
    assert result.absolute_tightening == pytest.approx(0.0, abs=_NEAR_ZERO)
    assert not result.materially_nonvacuous


_BANDS = (8, 4, 2, 1)
_BETAS = (0.05, 0.06, 0.10)
_TOLERANCE = 1e-9


def _law(key: LawKey) -> LawParameters:
    law = active_config.get().laws[key]
    return LawParameters(
        key=key,
        name=LAW_DISPLAY_NAMES[key],
        theta=law.theta,
        q1=law.q1,
        q0=law.q0,
        lambda1=law.lambda1,
        lambda0=law.lambda0,
    )


def test_primary_demonstration_changes_the_decision_and_matches_the_oracle() -> None:
    result = evaluate_trajectory_decision(
        _law(LawKey.TIMING_TERMINAL_HARMFUL_LATE), 0.05, _BANDS, _BETAS
    )
    profiles = {profile.band_count: profile for profile in result.profiles}
    assert profiles[1].risk_upper == pytest.approx(0.065835, abs=1e-6)
    assert profiles[8].risk_upper == pytest.approx(0.055241, abs=1e-6)
    for profile in result.profiles:
        assert profile.oracle_abs_error is not None
        assert profile.oracle_abs_error < _TOLERANCE
    by_beta = {
        band: {decision.risk_budget: decision.state for decision in profile.decisions}
        for band, profile in profiles.items()
    }
    assert by_beta[1][0.06] is ScientificState.UNCERTIFIED
    assert by_beta[8][0.06] is ScientificState.CERTIFIED
    assert by_beta[2][0.06] is ScientificState.CERTIFIED
    assert by_beta[1][0.10] is ScientificState.CERTIFIED


def test_no_path_dependence_control_has_identical_bounds_for_every_partition() -> None:
    result = evaluate_trajectory_decision(_law(LawKey.NO_PATH_DEPENDENCE), 0.05, _BANDS, _BETAS)
    uppers = {profile.risk_upper for profile in result.profiles}
    assert (
        len(uppers) == 1
        or max(abs(a - b) for a in uppers for b in uppers if a is not None and b is not None)
        < _TOLERANCE
    )
    states = {tuple(decision.state for decision in p.decisions) for p in result.profiles}
    assert len(states) == 1


def test_incompatible_budget_is_reported_as_model_incompatible() -> None:
    result = evaluate_trajectory_decision(
        _law(LawKey.TIMING_TERMINAL_HARMFUL_LATE), 0.01, _BANDS, _BETAS
    )
    finest = next(profile for profile in result.profiles if profile.band_count == 8)
    assert finest.risk_upper is None
    assert all(d.state is ScientificState.MODEL_INCOMPATIBLE for d in finest.decisions)
