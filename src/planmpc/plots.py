"""Figures of the article (sans-serif, colour-blind-safe, no embedded titles)."""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .model import NOMINAL
from .plan import CFG, REFERENCE_Y
from .study import NP_GRID, NU_GRID, SCENARIO_LABELS, SCENARIO_ORDER, paired_bootstrap, primary_seed, run_season

BLUE, VERM, GREEN, GREY, ORANGE = "#285780", "#D55E00", "#009E73", "#8A97A3", "#E69F00"
STYLE = {
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"],
    "font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "legend.fontsize": 7.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.7, "lines.linewidth": 1.4,
    "legend.frameon": False, "pdf.fonttype": 42, "savefig.bbox": "tight", "savefig.pad_inches": 0.03,
    "figure.dpi": 130, "mathtext.fontset": "dejavusans",
}
plt.rcParams.update(STYLE)


def _panel(ax, letter, dx=-0.02, dy=1.04):
    ax.text(dx, dy, letter, transform=ax.transAxes, fontweight="bold", fontsize=10, ha="right", va="bottom")


def benefit_and_cost(results: pd.DataFrame):
    """Paired differences of tracking error and of total executed load, one dot per season."""
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 2.9), sharey=True)
    rng = np.random.default_rng(3)
    for ax, metric, lab, letter in [(axes[0], "rmse", "Difference in tracking RMSE (model units)", "a"),
                                    (axes[1], "total_load", "Difference in total executed load (model units)", "b")]:
        for i, sc in enumerate(SCENARIO_ORDER):
            w = results[results.scenario.eq(sc)].pivot(index="replicate", columns="method", values=metric)
            d = (w["MPC"] - w["OpenLoop"]).to_numpy()
            e = paired_bootstrap(results, sc, metric)
            ax.scatter(d, i + rng.uniform(-0.24, 0.24, len(d)), s=7, color=GREY, alpha=0.45, lw=0, zorder=2)
            ax.errorbar(e["mean"], i, xerr=[[e["mean"] - e["ci_low"]], [e["ci_high"] - e["mean"]]], fmt="o",
                        color=BLUE if metric == "rmse" else VERM, ms=5, capsize=3, lw=1.6, zorder=4)
        ax.axvline(0, color="black", lw=0.8, ls="--", zorder=1)
        ax.set_xlabel(lab)
        _panel(ax, letter)
    axes[0].set_yticks(range(len(SCENARIO_ORDER)), [SCENARIO_LABELS[s] for s in SCENARIO_ORDER])
    axes[0].invert_yaxis()
    fig.tight_layout(w_pad=2)
    return fig


def median_season(results: pd.DataFrame, scenario: str = "Combined") -> int:
    """Season whose paired RMSE difference is closest to the scenario median."""
    w = results[results.scenario.eq(scenario)].pivot(index="replicate", columns="method", values="rmse")
    d = w["MPC"] - w["OpenLoop"]
    return int((d - d.median()).abs().round(9).idxmin())   # two middle seasons are equally close; take the first


def typical_season(results: pd.DataFrame, scenario: str = "Combined"):
    """Readiness, daily loads and tracking error of the median season."""
    rep = median_season(results, scenario)
    s = run_season(scenario, primary_seed(scenario, rep))
    mpc, ol, path = s["MPC"], s["OpenLoop"], s["path"]
    fig, ax = plt.subplots(3, 1, figsize=(7.1, 5.6), sharex=True, gridspec_kw={"height_ratios": [1.25, 1.1, 0.9]})
    days = np.arange(CFG.T + 1)
    ax[0].plot(days, REFERENCE_Y, color="black", ls="--", lw=1.2, label="target")
    ax[0].plot(days, mpc["y"], color=BLUE, label="MPC")
    ax[0].plot(days, ol["y"], color=VERM, ls="-.", label="fixed plan")
    ax[0].set_ylabel("Readiness\n(model units)")
    ax[0].legend(ncol=3, loc="upper left")
    d = days[1:]
    ax[1].bar(d, mpc["executed"], width=0.8, color=BLUE, alpha=0.45, lw=0, label="MPC, executed")
    ax[1].step(d, mpc["command"], where="mid", color=BLUE, lw=0.9, label="MPC, prescribed")
    ax[1].step(d, ol["executed"], where="mid", color=VERM, lw=0.8, alpha=0.85, label="fixed plan, executed")
    miss = np.where(path.missed)[0] + 1
    ax[1].scatter(miss, np.full(len(miss), -1.6), marker="x", s=20, color="black", lw=1.1, label="missed session", zorder=5)
    ax[1].set_ylabel("Daily load\n(model units)")
    ax[1].set_ylim(-3, 41)
    ax[1].legend(ncol=4, loc="upper left", columnspacing=1.1, handlelength=1.4)
    ax[2].plot(d, np.abs(mpc["y"][1:] - REFERENCE_Y[1:]), color=BLUE, label="MPC")
    ax[2].plot(d, np.abs(ol["y"][1:] - REFERENCE_Y[1:]), color=VERM, ls="-.", label="fixed plan")
    ax[2].set_ylabel("Absolute error\n(model units)")
    ax[2].set_xlabel("Day of the macrocycle")
    ax[2].legend(ncol=2, loc="upper left")
    for a, l in zip(ax, "abc"):
        a.axvspan(98, 112, color=ORANGE, alpha=0.12, lw=0)
        for x in (28, 56, 84):
            a.axvline(x, color=GREY, lw=0.6, ls=":")
        a.set_xlim(0, 112)
        _panel(a, l, dx=-0.075, dy=0.98)
    ax[2].set_xticks(range(0, 113, 14))
    ax[0].text(105, ax[0].get_ylim()[0], "taper", ha="center", va="bottom", fontsize=7.5)
    fig.align_ylabels(ax)
    fig.tight_layout(h_pad=0.8)
    return fig


def _surface(ax, df, value, fmt, label, log=False):
    from matplotlib.colors import LogNorm
    p = (df.groupby(["control_horizon", "prediction_horizon"])[value].mean().unstack()
         .reindex(index=NU_GRID, columns=NP_GRID))
    z = np.ma.masked_invalid(p.to_numpy(float))
    im = ax.imshow(z, origin="lower", aspect="auto", cmap="cividis_r", norm=LogNorm() if log else None)
    cb = ax.figure.colorbar(im, ax=ax, pad=0.02)
    cb.set_label(label)
    cb.outline.set_visible(False)
    mid = np.sqrt(z.min() * z.max()) if log else 0.5 * (z.min() + z.max())
    for i in range(z.shape[0]):
        for j in range(z.shape[1]):
            if not z.mask[i, j]:
                ax.text(j, i, format(z[i, j], fmt), ha="center", va="center", fontsize=6.6,
                        color="white" if z[i, j] > mid else "black")
    ax.set_xticks(range(len(NP_GRID)), NP_GRID)
    ax.set_yticks(range(len(NU_GRID)), NU_GRID)
    ax.set_xlabel("Prediction horizon (days)")
    ax.set_ylabel("Control horizon (days)")
    for s in ax.spines.values():
        s.set_visible(False)


def horizons(df: pd.DataFrame):
    """Tracking error for all horizon pairs and against the model time constants."""
    fig, ax = plt.subplots(1, 2, figsize=(7.3, 2.95), gridspec_kw={"width_ratios": [1.3, 1]})
    _surface(ax[0], df, "rmse", ".2f", "Mean RMSE (model units)", log=True)
    m = df.groupby(["control_horizon", "prediction_horizon"]).rmse.mean()
    for nu, col, mk in [(1, GREY, "s"), (3, VERM, "^"), (7, BLUE, "o")]:
        s = m.loc[nu]
        ax[1].plot(s.index, s.values, color=col, marker=mk, ms=4, label=f"control horizon {nu} d")
    ax[1].axvline(NOMINAL.tau_f, color="black", ls="--", lw=0.8)
    ax[1].axvline(NOMINAL.tau_a, color="black", ls=":", lw=1, zorder=0)
    ax[1].set_xscale("log")
    ax[1].set_yscale("log")
    ax[1].set_xticks(NP_GRID, NP_GRID)
    ax[1].minorticks_off()
    ax[1].set_yticks([0.5, 1, 2, 5, 10], ["0.5", "1", "2", "5", "10"])
    ax[1].set_ylim(0.4, 24)
    ax[1].text(NOMINAL.tau_f * 1.06, 22, "fatigue\n1.9 d", fontsize=7, va="top")
    ax[1].text(NOMINAL.tau_a * 0.94, 22, "fitness\n38 d", fontsize=7, va="top", ha="right")
    ax[1].set_xlabel("Prediction horizon (days)")
    ax[1].set_ylabel("Mean RMSE (model units)")
    ax[1].legend(loc="upper left", bbox_to_anchor=(0.36, 0.78), handlelength=1.6)
    _panel(ax[0], "a", dx=-0.1)
    _panel(ax[1], "b", dx=-0.12)
    fig.tight_layout(w_pad=1.5)
    return fig


def preferences(move: pd.DataFrame, load: pd.DataFrame):
    """Trade-offs set by the smoothness and the load weight."""
    fig, ax = plt.subplots(1, 2, figsize=(7.1, 2.7))
    a = move.groupby("w_du").agg(x=("mean_abs_delta_load", "mean"), y=("rmse", "mean"))
    b = load.groupby("w_u").agg(x=("total_load", "mean"), y=("rmse", "mean"))
    for i, (t, col, dflt, xl) in enumerate([(a, BLUE, 0.2, "Mean absolute day-to-day load change (model units)"),
                                            (b, VERM, 0.02, "Mean total executed load (model units)")]):
        ax[i].plot(t.x, t.y, color=col, marker="o", ms=4)
        ax[i].scatter(t.x[dflt], t.y[dflt], s=70, facecolor="none", edgecolor="black", lw=1.1, zorder=5)
        for w, r in t.iterrows():
            ax[i].annotate(f"{w:g}", (r.x, r.y), xytext=(5, 4), textcoords="offset points", fontsize=7)
        ax[i].set_xlabel(xl)
        ax[i].set_ylabel("Mean RMSE (model units)")
        _panel(ax[i], "ab"[i], dx=-0.1)
        ax[i].margins(0.08)
    fig.tight_layout(w_pad=2)
    return fig
