"""Draw the result figures of the article from results/*.csv into figures/ (PDF and PNG)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import pandas as pd  # noqa: E402

from planmpc import plots  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
R, F = ROOT / "results", ROOT / "figures"
F.mkdir(exist_ok=True)


def read(name):
    return pd.read_csv(R / f"{name}.csv")


primary, horizon = read("replicate_metrics"), read("horizon_surface")
for name, fig in {
    "fig3_benefit_and_cost": plots.benefit_and_cost(primary),
    "fig4_typical_season": plots.typical_season(primary),
    "fig5_horizons": plots.horizons(horizon),
    "fig6_preferences": plots.preferences(read("move_weight_sensitivity"), read("load_weight_sensitivity")),
}.items():
    fig.savefig(F / f"{name}.pdf")
    fig.savefig(F / f"{name}.png", dpi=300)
    print(name)
