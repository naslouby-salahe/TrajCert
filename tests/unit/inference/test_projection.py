from __future__ import annotations

from math import inf, isinf, log
from random import Random

import numpy as np
import pytest
from flint import arb, ctx

import trajcert.inference.projection as projection_module
from tests.unit.conftest import categorical_state
from trajcert.data.laws import ObservableCounts, build_partition, summarize_observable_masses
from trajcert.data.ledger import LedgerIdentity
from trajcert.exceptions import InvalidScientificDataError, NumericalError
from trajcert.inference.confidence import CategoricalState, raw_confidence_region
from trajcert.inference.envelope import (
    ObservableSummaryEnvelope,
    ScalarEnvelope,
    singleton_summary_envelope,
    summary_envelope_from_confidence,
)
from trajcert.inference.projection import (
    CertificationAssessment,
    DecisionBudgets,
    ProjectionResult,
    ProjectionTerminationReason,
    classify_certification,
    project_upper_risk,
)
from trajcert.math.oracle import (
    OracleMassInterval,
    ProjectionOracleInput,
    feasible_projection_lower_oracle,
)
from trajcert.types import ActionChannel, ClientId, EpochId, NumericStatus, ScientificState


def _singleton_envelope() -> ObservableSummaryEnvelope:
    summary = summarize_observable_masses(
        build_partition(1, 1, 8.0),
        np.array([0.5]),
        np.array([0.0]),
        0.5,
        1e-12,
    )
    return singleton_summary_envelope(summary)


def test_project_upper_risk_singleton_envelope() -> None:
    envelope = _singleton_envelope()
    result = project_upper_risk(envelope, 0.0, 1e-12, 1e-10, 1e-12, 128, 1e-6, 2000000)

    assert isinstance(result, ProjectionResult)
    assert result.termination_reason is ProjectionTerminationReason.EXACT_SINGLETON
    assert result.visited_nodes == 1
    assert result.surviving_boxes == 1
    assert result.final_gap == 0.0
    assert 0.0 <= result.proven_upper <= 1.0
    assert result.intrinsic_risk_lower_bound == pytest.approx(1.0)


def test_project_upper_risk_singleton_zero_resolved_mass_has_no_intrinsic_bound() -> None:
    envelope = ObservableSummaryEnvelope(
        partition=build_partition(1, 1, 8.0),
        harmful_by_band=(ScalarEnvelope(lower=0.0, upper=0.0),),
        correct_by_band=(ScalarEnvelope(lower=0.0, upper=0.0),),
        unresolved=ScalarEnvelope(lower=1.0, upper=1.0),
        resolved_harmful=ScalarEnvelope(lower=0.0, upper=0.0),
        resolved_correct=ScalarEnvelope(lower=0.0, upper=0.0),
        resolved_entropy=ScalarEnvelope(lower=0.0, upper=0.0),
    )
    result = project_upper_risk(envelope, 0.0, 1e-12, 1e-10, 1e-12, 128, 1e-8, 200_000)
    assert result.termination_reason is ProjectionTerminationReason.EXACT_SINGLETON
    assert result.intrinsic_risk_lower_bound is None


def test_project_upper_risk_validates_arguments() -> None:
    envelope = _singleton_envelope()
    with pytest.raises(InvalidScientificDataError, match="nonnegative"):
        _ = project_upper_risk(envelope, -0.1, 1e-12, 1e-10, 1e-12, 128, 1e-6, 2000000)
    with pytest.raises(InvalidScientificDataError, match="bit count"):
        _ = project_upper_risk(envelope, 0.0, 1e-12, 1e-10, 1e-12, 0, 1e-6, 2000000)
    with pytest.raises(InvalidScientificDataError, match="outer_max_nodes"):
        _ = project_upper_risk(envelope, 0.0, 1e-12, 1e-10, 1e-12, 128, 1e-6, 0)
    with pytest.raises(InvalidScientificDataError, match="outer_gap"):
        _ = project_upper_risk(envelope, 0.0, 1e-12, 1e-10, 1e-12, 128, 0.0, 2000000)


def test_project_upper_risk_non_singleton_terminates_at_node_cap() -> None:
    partition = build_partition(2, 2, 8.0)
    state = categorical_state((3, 0, 0, 2, 1), 2)
    confidence = raw_confidence_region(state, 0.05, 1e-6)
    envelope = summary_envelope_from_confidence(partition, confidence)
    result = project_upper_risk(envelope, 0.05, 1e-12, 1e-10, 1e-12, 128, 1e-6, 1)

    assert result.termination_reason is ProjectionTerminationReason.NODE_CAP
    assert result.visited_nodes >= 1
    assert result.sensitivity_budget == pytest.approx(0.05)
    assert 0.0 <= result.compatibility_lower_bound <= 1.0


def _non_singleton_envelope() -> ObservableSummaryEnvelope:
    partition = build_partition(2, 2, 8.0)
    state = categorical_state((3, 0, 0, 2, 1), 2)
    confidence = raw_confidence_region(state, 0.05, 1e-6)
    return summary_envelope_from_confidence(partition, confidence)


def test_compatibility_search_failure_propagates_as_numerical_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    envelope = _non_singleton_envelope()

    def fail(*_args: object, **_kwargs: object) -> object:
        raise ArithmeticError("injected compatibility failure")

    monkeypatch.setattr(projection_module, "_compatibility_step", fail)
    with pytest.raises(NumericalError, match="compatibility search failed"):
        _ = project_upper_risk(envelope, 0.05, 1e-12, 1e-10, 1e-12, 128, 1e-6, 1)


def test_intrinsic_search_failure_propagates_as_numerical_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    envelope = _non_singleton_envelope()

    def fail(*_args: object, **_kwargs: object) -> object:
        raise ArithmeticError("injected intrinsic failure")

    monkeypatch.setattr(projection_module, "_intrinsic_step", fail)
    with pytest.raises(NumericalError, match="intrinsic search failed"):
        _ = project_upper_risk(envelope, 0.05, 1e-12, 1e-10, 1e-12, 128, 1e-6, 1)


def test_arb_bound_helpers_return_infinities_for_indeterminate_values(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(ctx, "prec", 128)
    indeterminate = (arb(1e-300, 1e-250) / arb(1e-300)).log()
    assert not indeterminate.is_finite()
    assert projection_module.arb_lower(indeterminate) == -inf
    assert projection_module.arb_upper(indeterminate) == inf


def test_mass_entropy_bounds_does_not_crash_on_near_degenerate_intervals() -> None:
    lower = projection_module.mass_entropy_lower(1e-300, 1e-250, 1e-300, 1e-250)
    upper = projection_module.mass_entropy_upper(1e-300, 1e-250, 1e-300, 1e-250)
    assert lower >= 0.0
    assert upper >= 0.0
    assert not isinf(lower)


_NEAR_DEGENERATE_POSITIVE_RESIDUAL = (
    (
        0.08125056883908303,
        0.08125056883908303,
        0.02422430951454932,
        0.0,
        0.0,
        0.0,
        0.0,
        0.0009309008846267661,
    ),
    (
        0.5813726308440688,
        0.17659950165399277,
        0.047038144958518616,
        0.0032012367907254605,
        0.0032012367907254605,
        0.0009309008846267661,
        0.0,
        0.0,
    ),
)
_NEAR_DEGENERATE_NEGATIVE_RESIDUAL = (
    (
        0.08337007213322067,
        0.08337007213322067,
        0.08337007213322067,
        0.0066522772387030416,
        0.0,
        0.0,
        0.0,
        0.0,
    ),
    (
        0.5608727730419432,
        0.1407136021533006,
        0.03936742868348238,
        0.0012866344516320777,
        1.0269624448713216e-06,
        0.0006282587464039141,
        0.0003677823224279564,
        0.0,
    ),
)


@pytest.mark.parametrize(
    ("bands", "expected_hidden"),
    [
        (_NEAR_DEGENERATE_POSITIVE_RESIDUAL, 2.0**-56),
        (_NEAR_DEGENERATE_NEGATIVE_RESIDUAL, 0.0),
    ],
)
def test_minimum_profile_point_caps_hidden_mass_at_exact_unresolved_residual(
    monkeypatch: pytest.MonkeyPatch,
    bands: tuple[tuple[float, ...], tuple[float, ...]],
    expected_hidden: float,
) -> None:
    # Coverage Stress near-degeneracy streams: the float unresolved field (1 ulp of 1.0)
    # exceeds the exact band residual (2**-56, or slightly negative), which previously
    # drove an arb terminal mass negative and the information floor to inf.
    monkeypatch.setattr(ctx, "prec", 128)
    harmful, correct = bands
    summary = summarize_observable_masses(
        build_partition(8, 8, 8.0), np.array(harmful), np.array(correct), 2.0**-53, 1e-12
    )
    point = projection_module.minimum_profile_point(summary)

    assert point is not None
    assert point.hidden_terminal_harmful_mass == expected_hidden
    assert 0.0 <= point.information_floor < inf


def test_minimum_profile_point_leaves_interior_hidden_mass_unchanged() -> None:
    summary = summarize_observable_masses(
        build_partition(2, 2, 8.0), np.array([0.1, 0.2]), np.array([0.3, 0.1]), 0.3, 1e-12
    )
    point = projection_module.minimum_profile_point(summary)

    assert point is not None
    expected = summary.resolved_harmful_mass * summary.unresolved_mass / summary.resolved_mass
    assert point.hidden_terminal_harmful_mass == expected


def test_projection_search_failure_reports_arithmetic_fallback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    envelope = _non_singleton_envelope()

    def fail(*_args: object, **_kwargs: object) -> object:
        raise ArithmeticError("injected projection failure")

    monkeypatch.setattr(projection_module, "_projection_step", fail)
    result = project_upper_risk(envelope, 0.05, 1e-12, 1e-10, 1e-12, 128, 1e-6, 1)
    assert result.termination_reason is ProjectionTerminationReason.ARITHMETIC_FALLBACK
    assert 0.0 <= result.proven_upper <= 1.0


def test_entropy_bounds_follow_the_active_arb_precision(monkeypatch: pytest.MonkeyPatch) -> None:
    arguments = (0.1, 0.2, 0.3, 0.35)
    with monkeypatch.context() as precision:
        precision.setattr(ctx, "prec", 30)
        coarse = (
            projection_module.mass_entropy_lower(*arguments),
            projection_module.mass_entropy_upper(*arguments),
        )
        precision.setattr(ctx, "prec", 300)
        fine = (
            projection_module.mass_entropy_lower(*arguments),
            projection_module.mass_entropy_upper(*arguments),
        )
        precision.setattr(ctx, "prec", 30)
        repeated = (
            projection_module.mass_entropy_lower(*arguments),
            projection_module.mass_entropy_upper(*arguments),
        )
    assert repeated == coarse
    assert fine[0] >= coarse[0]
    assert fine[1] <= coarse[1]
    assert fine != coarse


_DECISION_CASES = (
    ((3, 0, 0, 2, 1), 0.05),
    ((40, 10, 5, 30, 15), 0.05),
    ((2, 20, 1, 25, 2), 0.2),
    ((10, 10, 10, 10, 60), 0.1),
    ((0, 30, 0, 40, 5), 0.02),
    ((25, 5, 20, 5, 3), 0.5),
)


def _decision_envelope(counts: tuple[int, ...]) -> ObservableSummaryEnvelope:
    state = categorical_state(counts, 2)
    confidence = raw_confidence_region(state, 0.05, 1e-6)
    return summary_envelope_from_confidence(state.partition, confidence)


def _boundary_budgets(intrinsic: float | None) -> tuple[float, ...]:
    budgets = [0.0, 0.05, 0.2, 0.5, 1.0]
    if intrinsic is not None:
        budgets.extend(min(1.0, max(0.0, intrinsic + shift)) for shift in (-1e-6, -1e-12, 0.0))
    return tuple(budgets)


@pytest.mark.parametrize(("counts", "rho"), _DECISION_CASES)
def test_intrinsic_budget_preserves_certification_decisions(
    counts: tuple[int, ...], rho: float
) -> None:
    state = categorical_state(counts, 2)
    envelope = _decision_envelope(counts)
    full = project_upper_risk(envelope, rho, 1e-12, 1e-10, 1e-12, 128, 1e-6, 2000)
    for beta in _boundary_budgets(full.intrinsic_risk_lower_bound):
        decided = project_upper_risk(
            envelope,
            rho,
            1e-12,
            1e-10,
            1e-12,
            128,
            1e-6,
            2000,
            budgets=DecisionBudgets(intrinsic=beta),
        )
        assert decided.model_copy(update={"intrinsic_risk_lower_bound": None}) == (
            full.model_copy(update={"intrinsic_risk_lower_bound": None})
        )
        assert (decided.intrinsic_risk_lower_bound is None) is (
            full.intrinsic_risk_lower_bound is None
        )
        if decided.intrinsic_risk_lower_bound is not None:
            assert full.intrinsic_risk_lower_bound is not None
            assert decided.intrinsic_risk_lower_bound <= full.intrinsic_risk_lower_bound
        expected = classify_certification(state, full, rho, beta, 0, 0, 1e-12)
        observed = classify_certification(state, decided, rho, beta, 0, 0, 1e-12)
        assert observed.scientific_state is expected.scientific_state


@pytest.mark.parametrize(("counts", "rho"), _DECISION_CASES)
def test_skipped_intrinsic_leaves_projection_unchanged(counts: tuple[int, ...], rho: float) -> None:
    envelope = _decision_envelope(counts)
    full = project_upper_risk(envelope, rho, 1e-12, 1e-10, 1e-12, 128, 1e-6, 2000)
    skipped = project_upper_risk(
        envelope,
        rho,
        1e-12,
        1e-10,
        1e-12,
        128,
        1e-6,
        2000,
        budgets=DecisionBudgets(skip_intrinsic=True),
    )
    assert skipped.model_copy(update={"intrinsic_risk_lower_bound": None}) == (
        full.model_copy(update={"intrinsic_risk_lower_bound": None})
    )
    if full.intrinsic_risk_lower_bound is None:
        assert skipped.intrinsic_risk_lower_bound is None
    else:
        assert skipped.intrinsic_risk_lower_bound == 0.0


def _identity() -> LedgerIdentity:
    return LedgerIdentity(
        client_id=ClientId("client"),
        action_channel_id=ActionChannel.AUTOMATIC,
        epoch_id=EpochId("epoch"),
    )


def _state(resolved_harmful: int, resolved_correct: int) -> CategoricalState:
    partition = build_partition(1, 1, 8.0)
    return CategoricalState(
        identity=_identity(),
        partition=partition,
        counts=ObservableCounts(
            harmful_by_band=(resolved_harmful,),
            correct_by_band=(resolved_correct,),
            unresolved=0,
        ),
    )


def _projection(
    proven_upper: float,
    compatibility_lower_bound: float,
    intrinsic_risk_lower_bound: float | None,
    sensitivity_budget: float = 0.05,
) -> ProjectionResult:
    return ProjectionResult(
        sensitivity_budget=sensitivity_budget,
        precision_bits=128,
        visited_nodes=1,
        surviving_boxes=1,
        feasible_incumbent=proven_upper,
        proven_upper=proven_upper,
        final_gap=0.0,
        termination_reason=ProjectionTerminationReason.EXACT_SINGLETON,
        compatibility_lower_bound=compatibility_lower_bound,
        intrinsic_risk_lower_bound=intrinsic_risk_lower_bound,
    )


def test_classify_certification_rejects_invalid_budget_or_guard() -> None:
    state = _state(3, 2)
    projection = _projection(0.05, 0.0, None)
    with pytest.raises(InvalidScientificDataError, match="certification budget"):
        _ = classify_certification(state, projection, -0.1, 0.5, 5, 1, 1e-12)
    with pytest.raises(InvalidScientificDataError, match="certification budget"):
        _ = classify_certification(state, projection, 0.05, 1.5, 5, 1, 1e-12)
    with pytest.raises(InvalidScientificDataError, match="certification budget"):
        _ = classify_certification(state, projection, 0.05, -0.2, 5, 1, 1e-12)
    with pytest.raises(InvalidScientificDataError, match="comparison guard"):
        _ = classify_certification(state, projection, 0.05, 0.5, 5, 1, 0.0)


def test_classify_certification_marks_technical_failure_without_projection() -> None:
    assessment = classify_certification(_state(3, 2), None, 0.05, 0.5, 5, 1, 1e-12)
    assert assessment.numeric_status is NumericStatus.TECHNICAL_FAIL
    assert assessment.scientific_state is None
    assert assessment.projection_upper is None
    assert isinstance(assessment, CertificationAssessment)


def test_classify_certification_insufficient_evidence() -> None:
    state = _state(1, 0)
    assessment = classify_certification(state, _projection(0.05, 0.0, None), 0.05, 0.5, 5, 1, 1e-12)
    assert assessment.scientific_state is ScientificState.INSUFFICIENT_EVIDENCE
    assert assessment.numeric_status is NumericStatus.FINITE


def test_classify_certification_model_incompatible() -> None:
    projection = _projection(0.05, 0.2, None)
    assessment = classify_certification(_state(3, 2), projection, 0.05, 0.5, 5, 1, 1e-12)
    assert assessment.scientific_state is ScientificState.MODEL_INCOMPATIBLE
    assert assessment.compatibility_lower_bound == pytest.approx(0.2)


def test_classify_certification_intrinsically_uncertifiable() -> None:
    projection = _projection(0.05, 0.01, 0.4, sensitivity_budget=0.05)
    assessment = classify_certification(_state(3, 2), projection, 0.05, 0.2, 5, 1, 1e-12)
    assert assessment.scientific_state is ScientificState.INTRINSICALLY_UNCERTIFIABLE


def test_classify_certification_certified() -> None:
    projection = _projection(0.05, 0.01, 0.05)
    assessment = classify_certification(_state(3, 2), projection, 0.05, 0.5, 5, 1, 1e-12)
    assert assessment.scientific_state is ScientificState.CERTIFIED
    assert assessment.projection_upper == pytest.approx(0.05)


def test_classify_certification_uncertified() -> None:
    projection = _projection(0.4, 0.01, None)
    assessment = classify_certification(_state(3, 2), projection, 0.05, 0.2, 5, 1, 1e-12)
    assert assessment.scientific_state is ScientificState.UNCERTIFIED


_ROOT_ATOL = 1e-12
_IDENTITY_ATOL = 1e-10
_GUARD = 1e-12
_PRECISION_BITS = 128
_ORACLE_DIGITS = 60
_ORACLE_GRID = 21
_ORACLE_CANDIDATES = 8
_ORACLE_STEPS = 12
_DELTA = 0.05
_CONFIDENCE_ROOT_ATOL = 1e-12
_LOOSE_GAP = 5e-3
_NODE_BUDGET = 400
_DIRECTION_SLACK = 1e-12
_STRICT_GAP = 1e-9
_MINIMUM_RISK = 0.5
_MINIMUM_RISK_SLACK = 1e-2


def _envelope(counts: tuple[int, ...], bands: int) -> ObservableSummaryEnvelope:
    state = categorical_state(counts, bands)
    confidence = raw_confidence_region(state, _DELTA, _CONFIDENCE_ROOT_ATOL)
    return summary_envelope_from_confidence(build_partition(bands, bands, 8.0), confidence)


def _oracle_best_feasible(
    envelope: ObservableSummaryEnvelope, rho: float, bands: int
) -> float | None:
    oracle_input = ProjectionOracleInput(
        partition=build_partition(bands, bands, 8.0),
        harmful_by_band=tuple(
            OracleMassInterval(lower=item.lower, upper=item.upper)
            for item in envelope.harmful_by_band
        ),
        correct_by_band=tuple(
            OracleMassInterval(lower=item.lower, upper=item.upper)
            for item in envelope.correct_by_band
        ),
        unresolved=OracleMassInterval(
            lower=envelope.unresolved.lower, upper=envelope.unresolved.upper
        ),
    )
    return feasible_projection_lower_oracle(
        oracle_input,
        rho,
        _ORACLE_DIGITS,
        _GUARD,
        _ORACLE_GRID,
        _ORACLE_CANDIDATES,
        _ORACLE_STEPS,
    ).best_feasible_risk


def _project(
    envelope: ObservableSummaryEnvelope, rho: float, gap: float, nodes: int
) -> ProjectionResult:
    return project_upper_risk(
        envelope, rho, _ROOT_ATOL, _IDENTITY_ATOL, _GUARD, _PRECISION_BITS, gap, nodes
    )


def _narrow_envelope(
    harmful: float, correct: float, unresolved: float, radius: float
) -> ObservableSummaryEnvelope:
    def interval(value: float) -> ScalarEnvelope:
        return ScalarEnvelope(lower=max(0.0, value - radius), upper=min(1.0, value + radius))

    return ObservableSummaryEnvelope(
        partition=build_partition(1, 1, 8.0),
        harmful_by_band=(interval(harmful),),
        correct_by_band=(interval(correct),),
        unresolved=interval(unresolved),
        resolved_harmful=interval(harmful),
        resolved_correct=interval(correct),
        resolved_entropy=ScalarEnvelope(lower=0.0, upper=log(2.0)),
    )


def _root_upper(envelope: ObservableSummaryEnvelope) -> float:
    return min(1.0, envelope.resolved_harmful.upper + envelope.unresolved.upper)


def test_gap_pruned_box_remains_in_reported_upper_bound(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    envelope = _envelope((3, 0, 0, 2, 1), 2)
    gap = 1e-3
    incumbent = _root_upper(envelope) - gap / 2.0

    def fixed_incumbent(*_args: object) -> float:
        return incumbent

    monkeypatch.setattr(projection_module, "_verified_incumbent", fixed_incumbent)
    result = _project(envelope, 0.5, gap, _NODE_BUDGET)
    assert result.proven_upper >= _root_upper(envelope)
    assert result.final_gap is not None
    assert result.final_gap <= gap
    assert result.termination_reason is ProjectionTerminationReason.CONVERGED


def test_box_resolution_termination_is_not_reported_as_objective_convergence(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    envelope = _envelope((3, 0, 0, 2, 1), 2)

    def no_incumbent(*_args: object) -> None:
        return None

    monkeypatch.setattr(projection_module, "_verified_incumbent", no_incumbent)
    monkeypatch.setattr(projection_module, "_scan_projection_incumbent", no_incumbent)
    result = _project(envelope, 0.5, 1.0, _NODE_BUDGET)
    assert result.termination_reason is ProjectionTerminationReason.BOX_RESOLUTION
    assert result.feasible_incumbent is None
    assert result.final_gap is None
    assert result.proven_upper >= _root_upper(envelope)


@pytest.mark.parametrize(
    ("counts", "bands", "rho"),
    [
        ((2, 200, 17), 1, 0.1),
        ((40, 160, 3, 90, 7), 2, 0.02),
        ((5, 30, 0, 140, 25), 2, 0.05),
        ((12, 60, 9), 1, 0.002),
        ((1, 90, 2, 40, 0), 2, 0.1),
        ((9, 25, 4, 33, 6), 2, 0.2),
    ],
)
def test_proven_upper_dominates_independent_feasible_oracle(
    counts: tuple[int, ...], bands: int, rho: float
) -> None:
    envelope = _envelope(counts, bands)
    result = _project(envelope, rho, _LOOSE_GAP, _NODE_BUDGET)
    best = _oracle_best_feasible(envelope, rho, bands)
    if best is not None:
        assert result.proven_upper >= best - _DIRECTION_SLACK
    if result.feasible_incumbent is not None:
        assert result.proven_upper >= result.feasible_incumbent - _DIRECTION_SLACK
        assert result.final_gap is not None
        assert result.final_gap >= 0.0


@pytest.mark.parametrize("seed", [3, 11, 29])
def test_randomized_envelopes_never_report_upper_below_verified_feasible_risk(seed: int) -> None:
    rng = Random(seed)
    bands = 2
    for _ in range(2):
        total = rng.randint(40, 300)
        weights = [rng.gammavariate(0.7, 1.0) for _ in range(2 * bands + 1)]
        draws = rng.choices(range(len(weights)), weights=weights, k=total)
        counts = tuple(draws.count(index) for index in range(len(weights)))
        rho = rng.choice([0.0, 0.01, 0.05, 0.15])
        envelope = _envelope(counts, bands)
        result = _project(envelope, rho, _LOOSE_GAP, _NODE_BUDGET)
        best = _oracle_best_feasible(envelope, rho, bands)
        if best is not None:
            assert result.proven_upper >= best - _DIRECTION_SLACK


def test_near_degenerate_envelope_stays_conservative() -> None:
    envelope = _envelope((0, 400, 0, 0, 1), 2)
    result = _project(envelope, 0.02, _LOOSE_GAP, _NODE_BUDGET)
    best = _oracle_best_feasible(envelope, 0.02, 2)
    assert 0.0 <= result.proven_upper <= 1.0
    if best is not None:
        assert result.proven_upper >= best - _DIRECTION_SLACK


def test_zero_resolved_mass_envelope_has_no_intrinsic_bound_and_unit_upper() -> None:
    partition = build_partition(2, 2, 8.0)
    zero = ScalarEnvelope(lower=0.0, upper=0.0)
    envelope = ObservableSummaryEnvelope(
        partition=partition,
        harmful_by_band=(ScalarEnvelope(lower=0.0, upper=0.2),) * 2,
        correct_by_band=(ScalarEnvelope(lower=0.0, upper=0.2),) * 2,
        unresolved=ScalarEnvelope(lower=0.2, upper=1.0),
        resolved_harmful=ScalarEnvelope(lower=0.0, upper=0.4),
        resolved_correct=ScalarEnvelope(lower=0.0, upper=0.4),
        resolved_entropy=ScalarEnvelope(lower=zero.lower, upper=0.3),
    )
    result = _project(envelope, 0.05, _LOOSE_GAP, _NODE_BUDGET)
    assert result.intrinsic_risk_lower_bound is None
    assert result.proven_upper == pytest.approx(1.0)


def test_node_budget_exhaustion_is_not_reported_as_convergence() -> None:
    envelope = _envelope((40, 160, 3, 90, 7), 2)
    result = _project(envelope, 0.05, _STRICT_GAP, 3)
    assert result.termination_reason is ProjectionTerminationReason.NODE_CAP
    assert result.surviving_boxes >= 1
    assert result.final_gap is None or result.final_gap > _STRICT_GAP


def test_arithmetic_fallback_keeps_the_active_box_in_the_upper_bound(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    envelope = _envelope((40, 160, 3, 90, 7), 2)

    def fail(*_args: object, **_kwargs: object) -> object:
        raise ArithmeticError("injected projection failure")

    monkeypatch.setattr(projection_module, "_projection_step", fail)
    result = _project(envelope, 0.05, 1e-6, 50)
    assert result.termination_reason is ProjectionTerminationReason.ARITHMETIC_FALLBACK
    assert result.proven_upper >= _root_upper(envelope)


@pytest.mark.parametrize("rho", [0.005, 0.01, 0.02, 0.03, 0.05, 0.08, 0.1, 0.15])
def test_incumbent_search_uses_the_hidden_mass_of_the_minimum_information_point(
    rho: float,
) -> None:
    envelope = _narrow_envelope(0.3, 0.3, 0.4, 1e-6)
    result = _project(envelope, rho, 1e-6, 1)
    assert result.feasible_incumbent is not None
    assert result.feasible_incumbent >= 0.5 - 1e-5
    assert result.proven_upper >= result.feasible_incumbent


def test_intrinsic_lower_bound_is_the_latent_risk_at_the_minimum_information_point() -> None:
    envelope = _narrow_envelope(0.3, 0.3, 0.4, 1e-4)
    result = _project(envelope, 0.2, 1e-6, _NODE_BUDGET)
    assert result.intrinsic_risk_lower_bound is not None
    assert result.intrinsic_risk_lower_bound >= _MINIMUM_RISK - _MINIMUM_RISK_SLACK
    assert result.intrinsic_risk_lower_bound <= _MINIMUM_RISK + _STRICT_GAP


@pytest.mark.parametrize("offset", [-0.01, 0.01])
def test_certification_decision_follows_the_direction_of_the_proven_bound(offset: float) -> None:
    counts = (40, 160, 3, 90, 7)
    state = categorical_state(counts, 2)
    envelope = _envelope(counts, 2)
    rho = 0.05
    result = _project(envelope, rho, 1e-4, 4 * _NODE_BUDGET)
    assessment = classify_certification(
        state, result, rho, min(1.0, result.proven_upper + offset), 5, 1, _GUARD
    )
    if offset > 0.0:
        assert assessment.scientific_state is ScientificState.CERTIFIED
    else:
        assert assessment.scientific_state is not ScientificState.CERTIFIED


@pytest.mark.parametrize(
    ("counts", "bands", "rho"),
    [
        ((40, 160, 3, 90, 7), 2, 0.05),
        ((5, 30, 0, 140, 25), 2, 0.05),
        ((2, 200, 17), 1, 0.1),
    ],
)
def test_decision_targeted_search_matches_the_certification_decision(
    counts: tuple[int, ...], bands: int, rho: float
) -> None:
    envelope = _envelope(counts, bands)
    full = _project(envelope, rho, 1e-4, 4 * _NODE_BUDGET)
    for budget, certifiable in ((full.proven_upper + 0.02, True), (0.0, False)):
        targeted = project_upper_risk(
            envelope,
            rho,
            _ROOT_ATOL,
            _IDENTITY_ATOL,
            _GUARD,
            _PRECISION_BITS,
            1e-4,
            4 * _NODE_BUDGET,
            budgets=DecisionBudgets(projection=min(1.0, budget)),
        )
        assert (targeted.proven_upper <= min(1.0, budget)) is certifiable
        assert targeted.visited_nodes <= full.visited_nodes
        assert targeted.proven_upper >= full.proven_upper - _DIRECTION_SLACK
        expected = (
            ProjectionTerminationReason.DECISION_CERTIFIED
            if certifiable
            else ProjectionTerminationReason.DECISION_REFUTED
        )
        assert targeted.termination_reason in {expected, ProjectionTerminationReason.CONVERGED}
