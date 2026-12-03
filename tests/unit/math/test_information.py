from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt
import pytest

from tests.unit.conftest import summary
from trajcert.exceptions import InvalidProbabilityError, InvalidScientificDataError
from trajcert.math.information import (
    binary_entropy,
    binary_entropy_from_masses,
    information_profile,
    information_profile_second_derivative,
    latent_risk,
    minimum_information_point,
    observed_timing_information,
    profile_difference,
    resolved_timing_entropy,
    timing_gain,
    weighted_binary_entropy,
    xlogx,
)

_CENTRAL_DIFFERENCE_STEP = 1e-6


def test_information_guards_reject_invalid_inputs() -> None:
    observed = summary([0.2], [0.4], 0.4)
    with pytest.raises(InvalidScientificDataError, match="finite and positive"):
        _ = timing_gain(observed, observed, 0.0)
    with pytest.raises(InvalidScientificDataError, match="0 < u < c"):
        _ = information_profile_second_derivative(observed, 0.0)


def test_information_profile_geometry_and_derivatives() -> None:
    observed = summary([0.2, 0.0], [0.0, 0.4], 0.4)
    minimum = minimum_information_point(observed)
    assert minimum is not None
    assert resolved_timing_entropy(observed) == pytest.approx(0.0)
    timing_information = observed_timing_information(observed)
    assert timing_information is not None
    assert timing_information > 0.0
    assert latent_risk(observed, 0.1) == pytest.approx(0.3)
    u_star = float(minimum.hidden_terminal_harmful_mass)
    assert information_profile(observed, u_star) == pytest.approx(minimum.information_floor)
    central_difference_derivative = (
        information_profile(observed, u_star + _CENTRAL_DIFFERENCE_STEP)
        - information_profile(observed, u_star - _CENTRAL_DIFFERENCE_STEP)
    ) / (2.0 * _CENTRAL_DIFFERENCE_STEP)
    assert central_difference_derivative == pytest.approx(0.0, abs=1e-4)
    assert information_profile_second_derivative(observed, u_star) > 0.0


@pytest.mark.parametrize("hidden", [-0.1, 0.5])
def test_information_profile_rejects_hidden_mass_outside_unresolved_domain(hidden: float) -> None:
    observed = summary([0.2], [0.4], 0.4)
    with pytest.raises(InvalidScientificDataError):
        _ = information_profile(observed, hidden)


def test_information_handles_degenerate_and_coarsened_summaries() -> None:
    no_resolved = summary([0.0], [0.0], 1.0)
    assert observed_timing_information(no_resolved) is None
    assert minimum_information_point(no_resolved) is None
    fine = summary([0.1, 0.1], [0.2, 0.2], 0.4)
    coarse = summary([0.2], [0.4], 0.4)
    assert timing_gain(fine, coarse, 1e-12) >= 0.0
    assert profile_difference(fine, coarse, 0.1, 1e-12) >= 0.0


_ScalarEntropyFn = Callable[[float], float]
_PairedEntropyFn = Callable[[float, float], float]


@pytest.mark.parametrize(
    ("function", "value", "expected"),
    [
        (xlogx, 0.5, 0.5 * np.log(0.5)),
        (binary_entropy, 0.5, np.log(2.0)),
    ],
)
def test_entropy_primitives_take_a_single_probability(
    function: _ScalarEntropyFn, value: float, expected: float
) -> None:
    assert function(value) == pytest.approx(expected)


@pytest.mark.parametrize(
    ("function", "value", "expected"),
    [
        (binary_entropy_from_masses, (0.25, 0.25), 0.5 * np.log(2.0)),
        (weighted_binary_entropy, (0.5, 0.5), 0.5 * np.log(2.0)),
    ],
)
def test_entropy_primitives_take_a_mass_and_rate_pair(
    function: _PairedEntropyFn, value: tuple[float, float], expected: float
) -> None:
    assert function(*value) == pytest.approx(expected)


@pytest.mark.parametrize("mass", [0.0, np.array([0.0, 0.0])])
def test_weighted_entropy_allows_undefined_rate_for_zero_mass(
    mass: float | npt.NDArray[np.float64],
) -> None:
    assert np.allclose(weighted_binary_entropy(mass, None), 0.0)


def test_weighted_entropy_requires_rate_for_positive_mass() -> None:
    with pytest.raises(InvalidProbabilityError):
        _ = weighted_binary_entropy(0.1, None)
