"""Banner, logo, favicon and the plan image of the documentation (docs/_static)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

import planmpc as pm  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "docs" / "_static"
NAVY, BRAND, VERM, BAND = "#14304a", "#285780", "#D55E00", "#EEF2F6"
plt.rcParams["savefig.bbox"] = "standard"
S = pm.run_season("Missed-5", pm.primary_seed("Missed-5", 4))


def curves(ax, x0, x1, y0, y1, lw):
    d = np.arange(20, 113)
    lo, hi = min(S["OpenLoop"]["y"][20:].min(), pm.REFERENCE_Y[20:].min()), pm.REFERENCE_Y.max()

    def t(y):
        return y0 + (y - lo) / (hi - lo) * (y1 - y0)
    x = x0 + (d - 20) / 92 * (x1 - x0)
    ax.plot(x, t(S["OpenLoop"]["y"][20:]), color=VERM, lw=lw * 0.8)
    ax.plot(x, t(pm.REFERENCE_Y[20:]), color=NAVY, lw=lw * 0.5, ls="--")
    ax.plot(x, t(S["MPC"]["y"][20:]), color=BRAND, lw=lw)


def main():
    OUT.mkdir(exist_ok=True)
    fig = plt.figure(figsize=(16, 4), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set(xlim=(0, 8), ylim=(0, 2))
    ax.axis("off")
    ax.add_patch(Rectangle((0.2, 0), 3.1, 2, color=BAND, lw=0))
    curves(ax, 0.4, 3.1, 0.35, 1.75, 4)
    ax.text(3.65, 1.25, "planmpc", fontsize=62, fontweight="bold", color=NAVY, va="center")
    ax.text(3.68, 0.66, "keeping a periodized training plan on course,\none day at a time", fontsize=20, color=BRAND,
            va="center", linespacing=1.3)
    ax.add_patch(Rectangle((3.68, 0.24), 0.7, 0.04, color=VERM))
    fig.savefig(OUT / "banner.png")
    fig = plt.figure(figsize=(4, 4), dpi=128)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set(xlim=(0, 3), ylim=(0, 3))
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.15, 0.15), 2.7, 2.7, boxstyle="round,pad=0,rounding_size=0.3", fc=BAND, lw=0))
    curves(ax, 0.4, 2.6, 0.55, 2.45, 7)
    fig.savefig(OUT / "logo.png", transparent=True)
    fig.savefig(OUT / "favicon.png", dpi=16, transparent=True)
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.1))
    ax[0].bar(np.arange(1, 17), pm.WEEKLY_LOAD, color=[BRAND] * 14 + [VERM] * 2, alpha=0.8)
    ax[0].set(xlabel="Week (taper in orange)", ylabel="Weekly load (% of peak week)")
    ax[1].plot(pm.REFERENCE_Y, color="black", ls="--")
    ax[1].set(xlabel="Day", ylabel="Target readiness (model units)")
    fig.tight_layout()
    fig.savefig(OUT / "plan_and_target.png", dpi=130)


if __name__ == "__main__":
    main()
