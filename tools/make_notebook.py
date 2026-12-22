"""Build notebooks/training_plan_mpc.ipynb from the package sources, so that it shows exactly the code that is run."""
import re
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
REPO = "ComplexSystemsIntelligence/training-plan-mpc"
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell


def module(name):
    s = (ROOT / "src" / "planmpc" / f"{name}.py").read_text(encoding="utf-8")
    s = s.replace("from __future__ import annotations\n", "")
    s = re.sub(r"^from \.[a-z_]+ import \([^)]*\)\n", "", s, flags=re.M)
    return re.sub(r"^from \.[a-z_]+ import .*\n", "", s, flags=re.M).strip() + "\n"


cells = [
    md(f"""# Executing periodized training plans under uncertainty

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/{REPO}/blob/main/notebooks/training_plan_mpc.ipynb)
[![docs](https://img.shields.io/badge/docs-method%20%2B%20gallery-285780)](https://complexsystemsintelligence.github.io/training-plan-mpc)

Complete implementation and results of the article *Executing periodized training plans under uncertainty: constrained
receding-horizon control of a fitness-fatigue model* (J. Abonyi). The coach's plan defines the target trajectory of a
fitness-fatigue model, and model predictive control adjusts the next day's load to follow it.

By default the main comparison is recomputed, and the sensitivity analyses are read from the released results. Set
`FULL = True` to recompute everything."""),
    code(f"""import os
try:
    import cvxpy, osqp
except ImportError:
    !pip -q install cvxpy osqp clarabel
FULL = False
BASE = '../results/' if os.path.exists('../results') else 'https://raw.githubusercontent.com/{REPO}/main/results/'"""),
    md("## 1. The fitness-fatigue model"), code(module("model")),
    md("## 2. The periodized plan and its target trajectory\n\nThe plan is passed through the nominal model; the resulting "
       "readiness is the target. The limits and scales of the controller follow from the plan."),
    code(module("plan")),
    md("## 3. The daily optimization problem\n\nThe controller solves a small quadratic program every day and prescribes only the "
       "first load. The fixed plan solves the same problem once for the whole macrocycle."),
    code(module("controller")),
    md("## 4. Disturbances and simulation"), code(module("simulate")),
    md("## 5. Scenarios, outcomes and experiments"), code(module("study")),
    md("## 6. Figures"), code(module("plots")),
    md("## 7. Main comparison\n\nOne hundred paired seasons per scenario. Both strategies face the same disturbances and the same athlete."),
    code("results = run_experiment('primary')\nsummarize(results).round(3)"),
    code("paired_effects(results).query(\"metric == 'rmse'\").round(3)"),
    code("benefit_and_cost(results);"),
    code("typical_season(results);"),
    md("## 8. Planning horizon"),
    code("horizon = run_experiment('horizon') if FULL else pd.read_csv(BASE + 'horizon_surface.csv')\nhorizons(horizon);"),
    code("pd.DataFrame([paired_horizons(horizon, *p) for p in [(7, 3), (14, 3), (14, 7)]]).round(4)"),
    md("Shorter horizons on 100 new seasons in three scenarios:"),
    code("confirmation = run_experiment('confirmation') if FULL else pd.read_csv(BASE + 'horizon_confirmation.csv')\n"
         "pd.DataFrame([{'scenario': s, **paired_horizons(confirmation[confirmation.scenario.eq(s)], *p)}\n"
         "              for s in CONFIRMATION_SCENARIOS for p in CONFIRMATION_PAIRS[1:]]).round(4)"),
    md("## 9. Coaching preferences"),
    code("move = run_experiment('move_weight') if FULL else pd.read_csv(BASE + 'move_weight_sensitivity.csv')\n"
         "load = run_experiment('load_weight') if FULL else pd.read_csv(BASE + 'load_weight_sensitivity.csv')\npreferences(move, load);"),
    md("## 10. Stress test with tight limits"),
    code("stress = run_experiment('stress')\nstress.groupby('method')[['rmse', 'max_weekly_excess', 'weekly_exceed_days', "
         "'max_fatigue_excess']].mean().round(3)"),
]
nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                                "language_info": {"name": "python"}})
(ROOT / "notebooks").mkdir(exist_ok=True)
nbf.write(nb, ROOT / "notebooks" / "training_plan_mpc.ipynb")
