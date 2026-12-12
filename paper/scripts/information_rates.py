"""Information rates and first-order sampling-cost lower bounds for the strong-contrast law.

Computes I(p) = min KL(p || w) over observable laws w that admit a completion with risk >= beta and
mutual information <= rho, for the strong-contrast law merged to K = 1, 2, 4, 8 bands, and the implied
lower bound log(1/delta) / I(p) on expected cases for any valid rule of power one.

Run from the repository root: .venv/bin/python paper/scripts/information_rates.py
Deterministic (fixed seeds); no study outputs are read or modified.
"""

import numpy as np
from scipy.optimize import minimize
from scipy.special import xlogy

RHO, DELTA, STARTS, SEEDS = 0.08, 0.05, 30, 3
LAW = dict(theta=0.02, q1=0.30, q0=0.20, lam1=1.5, lam0=-0.6)


def entropy(x):
    return -xlogy(x, x) - xlogy(1 - x, 1 - x)


def law(theta, q1, q0, lam1, lam0, bands=8):
    j = np.arange(1, bands + 1)
    w1, w0 = np.exp(lam1 * j), np.exp(lam0 * j)
    a = theta * (1 - q1) * w1 / w1.sum()
    b = (1 - theta) * (1 - q0) * w0 / w0.sum()
    return a, b, theta * q1 + (1 - theta) * q0


def merge(a, b, bands):
    g = len(a) // bands
    return (a.reshape(bands, g).sum(1), b.reshape(bands, g).sum(1))


def mutual_information(joint):
    pz, py = joint.sum(1), joint.sum(0)
    return float(np.sum(xlogy(joint, joint) - xlogy(joint, np.outer(pz, py))))


def rate(a, b, c, beta, seed):
    k = len(a)
    p = np.concatenate([a, b, [c]])
    ua = LAW["theta"] * LAW["q1"]
    rng = np.random.default_rng(seed)

    def table(x):
        return np.column_stack([np.append(x[:k], x[2 * k]), np.append(x[k:2 * k], x[2 * k + 1])])

    def kl(x):
        w = np.maximum(np.concatenate([x[:k], x[k:2 * k], [x[2 * k] + x[2 * k + 1]]]), 1e-300)
        return float(np.sum(xlogy(p, p) - p * np.log(w)))

    cons = [
        {"type": "eq", "fun": lambda x: x.sum() - 1},
        {"type": "ineq", "fun": lambda x: RHO - mutual_information(np.maximum(table(x), 0))},
        {"type": "ineq", "fun": lambda x: x[:k].sum() + x[2 * k] - beta},
    ]
    best = np.inf
    for s in range(STARTS):
        x0 = np.concatenate([a, b, [ua, c - ua]])
        if s:
            x0 = x0 * np.exp(rng.normal(0, 0.5, 2 * k + 2))
        if s % 2:
            x0[2 * k] += rng.uniform(0, 0.1)
        x0 = x0 / x0.sum()
        r = minimize(kl, x0, method="SLSQP", bounds=[(1e-12, 1)] * (2 * k + 2),
                     constraints=cons, options={"maxiter": 500, "ftol": 1e-14})
        x = r.x
        feasible = (abs(x.sum() - 1) < 1e-8 and mutual_information(np.maximum(table(x), 0)) <= RHO + 1e-9
                    and x[:k].sum() + x[2 * k] >= beta - 1e-9)
        if r.success and feasible:
            best = min(best, r.fun)
    return best


if __name__ == "__main__":
    a8, b8, c = law(**{"theta": LAW["theta"], "q1": LAW["q1"], "q0": LAW["q0"],
                       "lam1": LAW["lam1"], "lam0": LAW["lam0"]})
    for beta in (0.09, 0.07):
        for bands in (1, 2, 4, 8):
            a, b = merge(a8, b8, bands)
            vals = [rate(a, b, c, beta, seed) for seed in range(SEEDS)]
            info = min(vals)
            cost = np.log(1 / DELTA) / info if info > 1e-9 else float("inf")
            print(f"beta={beta} K={bands} I={info:.6f} spread={max(vals) - min(vals):.1e} "
                  f"log(1/delta)/I={cost:,.0f}")
