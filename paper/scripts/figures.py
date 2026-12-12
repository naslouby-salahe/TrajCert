"""Render the sensitivity and power panels from the archived study tables."""
import csv
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import yaml
from scipy.special import xlogy

PAPER = Path(__file__).resolve().parents[1]
TABLES = PAPER.parent / "results/project_summary/tables/main"
OUT = PAPER / "figures"
mpl.rcParams.update({
    "font.size": 8, "axes.titlesize": 8.2, "axes.titleweight": "bold",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.linewidth": .55, "axes.labelpad": 2.5, "xtick.major.size": 2.3,
    "ytick.major.size": 2.3, "pdf.fonttype": 42, "text.color": "#202933",
})
COLORS = ["#273953", "#00786C", "#AA4700", "#7054A3"]
BANDS = (1, 2, 4, 8)


def records(name):
    with (TABLES / (name + ".csv")).open() as f:
        return list(csv.DictReader(f))


def entropy(p):
    p = np.clip(p, 0, 1)
    return -xlogy(p, p) - xlogy(1-p, 1-p)


def sensitivity():
    law = yaml.safe_load((PAPER.parent / "configs/trajcert.yaml").read_text())["laws"][
        "timing_terminal_harmful_late"]
    a = law["theta"]*(1-law["q1"])
    b = (1-law["theta"])*(1-law["q0"])
    c = 1-a-b
    p = a/(a+b)
    obs = {int(r["K"]): r for r in records("trajectory_decision_value")
           if r["law_name"] == "Timing and terminal: harmful outcomes resolve late"
           and r["rho"] == "0.05" and r["beta"] == "0.06"}
    fig, (left, right) = plt.subplots(1, 2, figsize=(4.72, 2.17))
    fig.subplots_adjust(left=.132, right=.985, bottom=.21, top=.78, wspace=.46)
    left.set(title="(a) Information profile", xlabel="Candidate risk", ylabel="Information (nats)",
             xlim=(.031,.082), ylim=(-.005,.135), xticks=[.04,.05,.06,.07,.08],
             yticks=[0,.025,.05,.075,.1,.125])
    right.set(title="(b) Sharp upper risk", xlabel="Budget (nats)", ylabel="Upper risk", xlim=(-.002,.084),
              ylim=(.034,.081), xticks=[0,.02,.04,.06,.08], yticks=[.04,.05,.06,.07,.08])
    for ax in (left, right):
        ax.grid(axis="y", color="#DDDFE3", linewidth=.5)
        ax.set_axisbelow(True)
    left.axhline(.05, color=".35", lw=.9, ls=":")
    right.axhline(.06, color=".35", lw=.9, ls=":")
    right.axvline(.05, color=".35", lw=.9, ls=":")
    for i, K in enumerate(BANDS):
        r = obs[K]
        def profile(t):
            return entropy(t) - (a+b)*entropy(p) - c*entropy((t-a)/c) + float(r["tau"])
        bound = float(r["risk_upper"])
        assert abs(profile(bound)-.05) < 1e-10
        assert abs(profile(.06)-float(r["safety_frontier"])) < 1e-10
        t = np.linspace(p, a+c, 1001)
        if K in (1,8):
            all_t = np.r_[np.linspace(a, p, 200), t]
            style = "-" if K == 1 else "--"
            left.plot(all_t, profile(all_t), style, color=COLORS[i], lw=1.45, label=f"$K={K}$")
            left.plot(bound, .05, "o", color=COLORS[i], ms=4)
            left.plot(p, float(r["tau"]), "s", ms=3.6, color=COLORS[i])
            right.plot(profile(t), t, style, color=COLORS[i], lw=1.45)
            right.plot(.05, bound, "o", ms=4, color=COLORS[i])
            right.plot(float(r["tau"]), p, "s", ms=3.6, color=COLORS[i])
            right.plot(profile(.06), .06, "o", markerfacecolor="white", ms=4, color=COLORS[i])
    fig.legend(ncols=2, loc="upper center", frameon=False, borderaxespad=0)
    fig.savefig(OUT / "information_profile.pdf", metadata={"CreationDate": None})
    plt.close(fig)


def power():
    obs = {(r["scenario_name"], int(r["K"]), int(r["n_matured"])): r
           for r in records("certification_power")}
    scenarios = ["Strong timing contrast power", "Matched no-timing control",
                 "Endpoint-uncertifiable budget"]
    titles = [r"(a) Timing, $\beta=.09$", r"(b) Null, $\beta=.09$", r"(c) Timing, $\beta=.07$"]
    fig, axes = plt.subplots(1, 3, figsize=(4.72, 2.62), sharey=True)
    fig.subplots_adjust(left=.097, right=.984, bottom=.21, top=.80, wspace=.18)
    for j, (ax, scenario, title) in enumerate(zip(axes, scenarios, titles)):
        ax.set(title=title, ylim=(-.055,1.055), xlim=(-.5,2.5), xticks=[0,1,2],
               yticks=[0,.25,.5,.75,1], yticklabels=["0",".25",".50",".75","1"])
        times = [5,20,50] if j < 2 else [10,20,50]
        ax.set_xticklabels(times)
        ax.grid(axis="y", color="#DDDFE3", lw=.55)
        for i, K in enumerate(BANDS):
            rows = [obs[scenario,K,t*1000] for t in times]
            v, lo, hi = (np.array([float(r["ever_certified_"+field]) for r in rows])
                         for field in ["rate","cp_lower","cp_upper"])
            ax.errorbar(np.arange(3)+(i-1.5)*.19, v, yerr=[v-lo,hi-v], color=COLORS[i],
                        ls="none", marker="os^D"[i], ms=3, elinewidth=.85, capsize=1.4,
                        capthick=.7, label=f"$K={K}$" if not j else None)
    fig.text(.54,.03,"Matured observations (thousands)", ha="center")
    fig.legend(ncols=4, loc="upper center", frameon=False, borderaxespad=0,
               columnspacing=1.5, handlelength=1)
    fig.savefig(OUT / "certification_power.pdf", metadata={"CreationDate": None})
    plt.close(fig)


if __name__ == "__main__":
    sensitivity()
    power()
