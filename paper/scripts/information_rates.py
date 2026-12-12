"""Information rates and first-order sampling-cost lower bounds for the strong-contrast law.

Computes I(p) = min KL(p || w) over observable laws w that admit a completion with risk >= beta and
mutual information <= rho, for the strong-contrast law merged to K = 1, 2, 4, 8 bands, and the implied
lower bound log(1/delta) / I(p) on expected cases for any valid rule of power one.

Structure used. Write the completed table over (resolution record, label) as x and its risk as R. Then
MI(x) = h(R) - H(Y | Z)(x), where h is the binary entropy. For fixed R the constraint MI <= rho reads
H(Y | Z) >= h(R) - rho, a superlevel set of a concave function, and the risk constraint is linear, so the
problem is convex: a converged feasible solution is globally optimal for that R. The remaining search is
one-dimensional over R in [beta, 0.6]. It is done on a grid with local refinement, so the reported values
are numerical estimates of I(p), not proofs of global optimality over R.

Run from the repository root: .venv/bin/python paper/scripts/information_rates.py
Deterministic; no study outputs are read or modified.
"""

import numpy as np
from scipy.optimize import minimize, minimize_scalar
from scipy.special import xlogy

RHO, DELTA, GRID = 0.08, 0.05, 241
LAW = dict(theta=0.02, q1=0.30, q0=0.20, lam1=1.5, lam0=-0.6)


def entropy(r):
    return float(-xlogy(r, r) - xlogy(1 - r, 1 - r))


def law(theta, q1, q0, lam1, lam0, bands=8):
    j = np.arange(1, bands + 1)
    w1, w0 = np.exp(lam1 * j), np.exp(lam0 * j)
    a = theta * (1 - q1) * w1 / w1.sum()
    b = (1 - theta) * (1 - q0) * w0 / w0.sum()
    return a, b, theta * q1 + (1 - theta) * q0


def merge(a, b, bands):
    g = len(a) // bands
    return a.reshape(bands, g).sum(1), b.reshape(bands, g).sum(1)


def convex_divergence(a, b, c, risk):
    """Minimum KL(p || w) over completions with total harm mass `risk` and MI <= RHO (convex program)."""
    k = len(a)
    p = np.concatenate([a, b, [c]])
    harm = np.zeros(2 * k + 2)
    harm[:k] = 1
    harm[2 * k] = 1

    def observable(x):
        return np.maximum(np.concatenate([x[:2 * k], [x[2 * k] + x[2 * k + 1]]]), 1e-300)

    def kl(x):
        return float(np.sum(xlogy(p, p) - p * np.log(observable(x))))

    def kl_grad(x):
        w = observable(x)
        g = np.zeros(2 * k + 2)
        g[:2 * k] = -p[:2 * k] / w[:2 * k]
        g[2 * k] = g[2 * k + 1] = -p[2 * k] / w[2 * k]
        return g

    def rows(x):
        return np.append(x[:k], x[2 * k]), np.append(x[k:2 * k], x[2 * k + 1])

    def cond_entropy(x):
        h_, s_ = rows(x)
        m = h_ + s_
        return float(-xlogy(h_, h_).sum() - xlogy(s_, s_).sum() + xlogy(m, m).sum())

    def cond_entropy_grad(x):
        h_, s_ = (np.maximum(v, 1e-300) for v in rows(x))
        m = h_ + s_
        g = np.zeros(2 * k + 2)
        g[:k], g[2 * k] = np.log(m / h_)[:k], np.log(m / h_)[k]
        g[k:2 * k], g[2 * k + 1] = np.log(m / s_)[:k], np.log(m / s_)[k]
        return g

    cons = [
        {"type": "eq", "fun": lambda x: x.sum() - 1, "jac": lambda x: np.ones(2 * k + 2)},
        {"type": "eq", "fun": lambda x: harm @ x - risk, "jac": lambda x: harm},
        {"type": "ineq", "fun": lambda x: cond_entropy(x) - (entropy(risk) - RHO), "jac": cond_entropy_grad},
    ]
    hv = np.concatenate([a, [c * risk]])
    sv = np.concatenate([b, [c * (1 - risk)]])
    x0 = np.concatenate([hv[:k] * risk / hv.sum(), sv[:k] * (1 - risk) / sv.sum(),
                         [hv[k] * risk / hv.sum()], [sv[k] * (1 - risk) / sv.sum()]])
    r = minimize(kl, x0, jac=kl_grad, method="SLSQP", bounds=[(1e-14, 1)] * (2 * k + 2),
                 constraints=cons, options={"maxiter": 1000, "ftol": 1e-15})
    x = r.x
    feasible = (abs(x.sum() - 1) < 1e-9 and abs(harm @ x - risk) < 1e-9
                and cond_entropy(x) >= entropy(risk) - RHO - 1e-9)
    return r.fun if feasible else np.inf


def information_rate(a, b, c, beta):
    grid = np.linspace(beta, 0.6, GRID)
    vals = np.array([convex_divergence(a, b, c, r) for r in grid])
    i = int(np.argmin(vals))
    lo, hi = grid[max(i - 1, 0)], grid[min(i + 1, GRID - 1)]
    refined = minimize_scalar(lambda r: convex_divergence(a, b, c, r), bounds=(lo, hi),
                              method="bounded", options={"xatol": 1e-10})
    return max(min(vals[i], refined.fun), 0.0), grid[i]


if __name__ == "__main__":
    a8, b8, c = law(**LAW)
    for beta in (0.09, 0.07):
        for bands in (1, 2, 4, 8):
            a, b = merge(a8, b8, bands)
            info, risk = information_rate(a, b, c, beta)
            cost = np.log(1 / DELTA) / info if info > 1e-9 else float("inf")
            print(f"beta={beta} K={bands} I={info:.6f} minimizing_risk={risk:.4f} "
                  f"log(1/delta)/I={cost:,.0f}")
