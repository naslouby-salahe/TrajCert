from __future__ import annotations

import random
from math import inf, nextafter

import pytest

from tests.unit.conftest import summary
from trajcert.config import PRODUCTION_CONFIG_PATH, TrajCertConfig
from trajcert.data.laws import (
    LawParameters,
    ObservableSummary,
    build_partition,
    summarize_law_on_partition,
)
from trajcert.exceptions import InvalidScientificDataError
from trajcert.math import solver
from trajcert.math.information import (
    information_profile_residual,
    information_profile_with_resolved_entropy,
    observed_timing_information,
    resolved_timing_entropy,
)
from trajcert.math.solver import (
    assess_compatibility,
    complete_case_arrival_only,
    sharp_risk_set,
    solve_hidden_mass_interval,
    unresolved_as_harm_upper,
)
from trajcert.types import CompatibilityRegime, LawKey, LawName, RootBranch, RootStatus


@pytest.mark.parametrize(
    ("observed", "rho", "regime", "interval"),
    [
        (summary([0.0], [0.0], 1.0), 0.0, CompatibilityRegime.NO_RESOLVED_MASS, (0.0, 1.0)),
        (summary([0.2], [0.8], 0.0), 0.0, CompatibilityRegime.NO_UNRESOLVED_MASS, (0.0, 0.0)),
        (summary([0.2, 0.0], [0.0, 0.4], 0.4), 0.0, CompatibilityRegime.MODEL_INCOMPATIBLE, None),
        (summary([0.2, 0.0], [0.0, 0.4], 0.4), 0.6, CompatibilityRegime.COMPATIBLE_INTERVAL, None),
    ],
)
def test_solver_handles_all_non_singleton_branches(
    observed: ObservableSummary,
    rho: float,
    regime: CompatibilityRegime,
    interval: tuple[float, float] | None,
) -> None:
    result = solve_hidden_mass_interval(observed, rho, 1e-8, 1e-7)
    assert result.compatibility.regime is regime
    if interval is not None:
        assert result.interval is not None
        assert (result.interval.lower, result.interval.upper) == pytest.approx(interval)
    elif regime is CompatibilityRegime.MODEL_INCOMPATIBLE:
        assert result.interval is None
    else:
        assert result.interval is not None
        assert result.lower_root is not None
        assert result.upper_root is not None
        assert result.lower_root.status in (RootStatus.BISECTION, RootStatus.EXACT_BOUNDARY)


def test_solver_bisects_interior_roots_and_rejects_invalid_tolerances() -> None:
    observed = summary([0.2, 0.0], [0.0, 0.4], 0.4)
    result = solve_hidden_mass_interval(observed, 0.45, 1e-8, 1e-7)
    assert result.lower_root is not None
    assert result.upper_root is not None
    assert result.lower_root.status is RootStatus.BISECTION
    assert result.upper_root.status is RootStatus.BISECTION
    with pytest.raises(Exception, match="root_atol"):
        _ = solve_hidden_mass_interval(observed, 0.45, 0.0, 1e-7)


_TIGHT_ROOT_ATOL = 1e-10
_LOOSE_IDENTITY_ATOL = 1e-3


def test_solver_bisection_narrows_to_root_atol_not_identity_atol() -> None:
    observed = summary([0.2, 0.0], [0.0, 0.4], 0.4)
    result = solve_hidden_mass_interval(observed, 0.45, _TIGHT_ROOT_ATOL, _LOOSE_IDENTITY_ATOL)
    assert result.lower_root is not None
    assert result.upper_root is not None
    for root in (result.lower_root, result.upper_root):
        assert root.status is RootStatus.BISECTION
        assert root.width <= _TIGHT_ROOT_ATOL


@pytest.mark.parametrize(("width", "tolerance", "expected"), [(0.0, 0.1, 0), (0.1, 0.1, 2)])
def test_solver_boundary_helper_values(width: float, tolerance: float, expected: int) -> None:
    assert solver.compute_iteration_cap(width, tolerance) == expected
    solver.validate_final_signs(RootBranch.LOWER, 0.0, -1.0)
    with pytest.raises(Exception, match="sign-valid"):
        solver.validate_initial_signs(RootBranch.LOWER, 0.0, -1.0)
    with pytest.raises(Exception, match="sign-valid"):
        solver.validate_initial_signs(RootBranch.UPPER, 1.0, 0.0)


def _random_summary(rng: random.Random) -> ObservableSummary:
    bands = rng.choice((1, 2, 4, 8))
    weights = [rng.random() for _ in range(2 * bands + 1)]
    scale = sum(weights)
    masses = [weight / scale for weight in weights]
    harmful, correct = masses[:bands], masses[bands : 2 * bands]
    unresolved = 1.0 - sum(harmful) - sum(correct)
    return summary(harmful, correct, max(0.0, unresolved))


def _oracle_root(
    observed: ObservableSummary,
    rho: float,
    entropy: float,
    bounds: tuple[float, float],
    descending: bool,
) -> tuple[float, float]:
    lower, upper = bounds
    while upper - lower > _ORACLE_ATOL:
        midpoint = (lower + upper) / 2.0
        residual = information_profile_with_resolved_entropy(observed, midpoint, entropy) - rho
        if residual == 0.0:
            return midpoint, midpoint
        if (residual > 0.0) is descending:
            lower = midpoint
        else:
            upper = midpoint
    return lower, upper


_ORACLE_ATOL = 1e-12
_ORACLE_CASES = 60


@pytest.mark.parametrize("seed", [1, 2, 3, 4])
def test_solver_roots_match_plain_bisection_bitwise(seed: int) -> None:
    rng = random.Random(seed)
    checked = 0
    while checked < _ORACLE_CASES:
        observed = _random_summary(rng)
        rho = rng.uniform(0.0, 0.3)
        result = solve_hidden_mass_interval(observed, rho, _ORACLE_ATOL, 1e-7)
        lower_root, upper_root = result.lower_root, result.upper_root
        if lower_root is None or upper_root is None:
            continue
        minimum = result.compatibility.minimum_information_point
        assert minimum is not None
        entropy = resolved_timing_entropy(observed)
        u_dagger = minimum.hidden_terminal_harmful_mass
        if lower_root.status is RootStatus.BISECTION:
            expected = _oracle_root(observed, rho, entropy, (0.0, u_dagger), descending=True)
            assert (lower_root.lower.hex(), lower_root.upper.hex()) == tuple(
                value.hex() for value in expected
            )
        if upper_root.status is RootStatus.BISECTION:
            bounds = (u_dagger, observed.unresolved_mass)
            expected = _oracle_root(observed, rho, entropy, bounds, descending=False)
            assert (upper_root.lower.hex(), upper_root.upper.hex()) == tuple(
                value.hex() for value in expected
            )
        checked += 1


@pytest.mark.parametrize("seed", [5, 6])
def test_information_profile_residual_matches_profile_minus_budget(seed: int) -> None:
    rng = random.Random(seed)
    for _ in range(400):
        observed = _random_summary(rng)
        entropy = resolved_timing_entropy(observed)
        hidden = rng.uniform(0.0, observed.unresolved_mass)
        rho = rng.uniform(0.0, 1.0)
        expected = information_profile_with_resolved_entropy(observed, hidden, entropy) - rho
        observed_value = information_profile_residual(observed, hidden, entropy, rho)
        assert observed_value.hex() == expected.hex()


_ROOT_ATOL = 1e-10
_IDENTITY_ATOL = 1e-9


def test_sharp_risk_set_empty_below_tau() -> None:
    observed = summary([0.2, 0.0], [0.0, 0.4], 0.4)
    result = sharp_risk_set(observed, 0.0, _ROOT_ATOL, _IDENTITY_ATOL)
    assert result.solve_result.compatibility.regime is CompatibilityRegime.MODEL_INCOMPATIBLE
    assert result.hidden_mass is None
    assert result.latent_risk is None
    assert result.identified_width is None


def test_sharp_risk_set_singleton_at_tau() -> None:
    observed = summary([0.2], [0.4], 0.4)
    tau = observed_timing_information(observed)
    assert tau is not None
    result = sharp_risk_set(observed, tau, _ROOT_ATOL, _IDENTITY_ATOL)
    assert (
        result.solve_result.compatibility.regime
        is CompatibilityRegime.MINIMUM_INFORMATION_SINGLETON
    )
    assert result.hidden_mass is not None
    assert result.hidden_mass.lower == pytest.approx(result.hidden_mass.upper)
    assert pytest.approx(0.0, abs=1e-9) == result.identified_width


def test_sharp_risk_set_interval_above_tau_is_nested_and_matches_bounds() -> None:
    observed = summary([0.2], [0.4], 0.4)
    result = sharp_risk_set(observed, 0.5, _ROOT_ATOL, _IDENTITY_ATOL)
    assert result.solve_result.compatibility.regime is CompatibilityRegime.COMPATIBLE_INTERVAL
    assert result.latent_risk is not None
    harmful = observed.resolved_harmful_mass
    assert result.latent_risk.lower >= harmful
    assert result.latent_risk.upper <= harmful + observed.unresolved_mass
    assert result.identified_width is not None
    assert result.identified_width > 0.0


def test_unresolved_as_harm_upper_matches_worst_case_formula() -> None:
    observed = summary([0.2], [0.4], 0.4)
    assert pytest.approx(0.6) == unresolved_as_harm_upper(observed)


def test_complete_case_arrival_only_matches_resolved_ratio() -> None:
    observed = summary([0.2], [0.4], 0.4)
    assert complete_case_arrival_only(observed) == pytest.approx(1.0 / 3.0)


def test_complete_case_arrival_only_undefined_without_resolved_mass() -> None:
    observed = summary([0.0], [0.0], 1.0)
    assert complete_case_arrival_only(observed) is None


def test_compatibility_guard_rejects_invalid_rho() -> None:
    observed = summary([0.2], [0.4], 0.4)
    with pytest.raises(InvalidScientificDataError, match="finite and nonnegative"):
        _ = assess_compatibility(observed, -0.1)


@pytest.mark.parametrize(
    ("observed", "rho", "regime"),
    [
        (summary([0.0], [0.0], 1.0), 0.0, CompatibilityRegime.NO_RESOLVED_MASS),
        (summary([0.2], [0.8], 0.0), 0.0, CompatibilityRegime.NO_UNRESOLVED_MASS),
        (summary([0.2, 0.0], [0.0, 0.4], 0.4), 0.0, CompatibilityRegime.MODEL_INCOMPATIBLE),
        (
            summary([0.2, 0.0], [0.0, 0.4], 0.4),
            None,
            CompatibilityRegime.MINIMUM_INFORMATION_SINGLETON,
        ),
        (summary([0.2, 0.0], [0.0, 0.4], 0.4), 0.6, CompatibilityRegime.COMPATIBLE_INTERVAL),
    ],
)
def test_compatibility_regimes(
    observed: ObservableSummary, rho: float | None, regime: CompatibilityRegime
) -> None:
    if rho is None:
        rho = observed_timing_information(observed)
        assert rho is not None
    assert assess_compatibility(observed, rho).regime is regime


@pytest.mark.parametrize("bands", [2, 4, 8])
def test_floor_decision_flips_exactly_at_the_adjacent_representable_budget(bands: int) -> None:
    numerics = TrajCertConfig.from_yaml(PRODUCTION_CONFIG_PATH).numerics
    law = LawParameters(
        key=LawKey.HIGH_PREVALENCE,
        name=LawName("Floor boundary law"),
        theta=0.2,
        q1=0.3,
        q0=0.05,
        lambda1=0.45,
        lambda0=-0.15,
    )
    observed = summarize_law_on_partition(
        law, build_partition(8, bands, 8.0), numerics.comparison_guard
    )
    floor = observed_timing_information(observed)
    assert floor is not None
    below, at, above = (
        solve_hidden_mass_interval(observed, rho, numerics.root_atol, numerics.identity_atol)
        for rho in (nextafter(floor, 0.0), floor, nextafter(floor, inf))
    )
    assert below.compatibility.regime is CompatibilityRegime.MODEL_INCOMPATIBLE
    assert below.interval is None
    assert at.compatibility.regime is CompatibilityRegime.MINIMUM_INFORMATION_SINGLETON
    assert above.compatibility.regime is CompatibilityRegime.COMPATIBLE_INTERVAL
    assert at.interval is not None
    assert above.interval is not None
    assert above.interval.lower <= at.interval.lower <= at.interval.upper <= above.interval.upper
