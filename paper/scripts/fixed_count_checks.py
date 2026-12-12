"""Reproduce the fixed-count comparisons in the TrajCert results section.

Run from the repository root with PYTHONPATH=. .venv/bin/python paper/scripts/fixed_count_checks.py.
No random sampling or modification of study outputs.
"""

from flint import arb, ctx

from trajcert.config import PRODUCTION_CONFIG_PATH, TrajCertConfig, active_config
from trajcert.data.laws import ObservableCounts, build_partition
from trajcert.data.ledger import LedgerIdentity
from trajcert.experiments.power import resolve_power_case
from trajcert.inference.confidence import (
    CategoricalState,
    ClosedProbabilityInterval,
    raw_confidence_region,
)
from trajcert.inference.envelope import summary_envelope_from_confidence
from trajcert.inference.projection import DecisionBudgets, project_upper_risk
from trajcert.math.enclosure import ball_lower
from trajcert.types import ActionChannel, ArbEndpointValue, ClientId, EpochId

BETA = 0.09
RHO = 0.08


def threshold_margin(
    counts: list[int], intervals: tuple[ClosedProbabilityInterval, ...], beta: float, rho: float
) -> ArbEndpointValue:
    """Directed lower bound on information required at beta, minus rho."""
    n = sum(counts)
    a = sum(counts[:-1:2])
    c = counts[-1]
    assert c > 0
    x = arb(beta)
    z = (n * x - a) / c
    if not (z > 0 and z < 1):
        raise ValueError("The empirical threshold split must be interior for this diagnostic.")
    a_max = sum(arb(i.upper) for i in intervals[:-1:2])
    b_min = sum(arb(i.lower) for i in intervals[1:-1:2])
    assert (1 - x) * a_max < x * b_min
    bound = x * (z / x).log() + (1 - x) * ((1 - z) / (1 - x)).log()
    for j in range(0, len(counts) - 1, 2):
        w = (arb(counts[j]) + arb(1) / 2) / (counts[j] + counts[j + 1] + 1)
        for interval, ratio in [(intervals[j], w / z), (intervals[j + 1], (1 - w) / (1 - z))]:
            slope = ratio.log()
            bound += min(ball_lower(slope * arb(t)) for t in (interval.lower, interval.upper))
    return ball_lower(bound - arb(rho))


def compare(name: str, counts: list[int], beta: float, rho: float) -> None:
    k = (len(counts) - 1) // 2
    state = CategoricalState(
        identity=LedgerIdentity(
            client_id=ClientId("client"),
            action_channel_id=ActionChannel.AUTOMATIC,
            epoch_id=EpochId("epoch"),
        ),
        partition=build_partition(k, k, 8.0),
        counts=ObservableCounts(
            harmful_by_band=tuple(counts[:-1:2]),
            correct_by_band=tuple(counts[1:-1:2]),
            unresolved=counts[-1],
        ),
    )
    region = raw_confidence_region(state, 0.05, 1e-12)
    envelope = summary_envelope_from_confidence(state.partition, region)
    search = project_upper_risk(
        envelope,
        rho,
        1e-12,
        1e-10,
        1e-12,
        128,
        1e-6,
        20_000,
        budgets=DecisionBudgets(projection=beta, skip_intrinsic=True),
    )
    with ctx.workprec(128):
        margin = threshold_margin(counts, region.intervals, beta, rho)
    print(
        name,
        sum(counts),
        k,
        beta,
        search.proven_upper,
        margin,
        search.termination_reason,
        counts,
        flush=True,
    )


def main() -> None:
    cfg = TrajCertConfig.from_yaml(PRODUCTION_CONFIG_PATH)
    active_config.set(cfg)
    compare("symmetric", [40000, 40000, 20000], 0.55, 0.0)
    for scenario in cfg.sequential.certification_power.scenarios:
        if scenario.risk_budget != BETA or scenario.sensitivity_budget != RHO:
            continue
        probabilities = resolve_power_case(scenario, 8).truth
        for n in (5000, 20000, 50000):
            quotas = [n * p for p in probabilities]
            fine = [int(q) for q in quotas]
            order = sorted(range(len(fine)), key=lambda i: (fine[i] - quotas[i], i))
            for i in order[: n - sum(fine)]:
                fine[i] += 1
            for k in (1, 2, 4, 8):
                width = 16 // k
                counts = [
                    sum(fine[i + j : i + width : 2]) for i in range(0, 16, width) for j in (0, 1)
                ]
                compare(str(scenario.law), [*counts, fine[-1]], BETA, RHO)


if __name__ == "__main__":
    main()
