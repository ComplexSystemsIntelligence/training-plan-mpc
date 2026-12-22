"""Run the simulations of the article and write results/*.csv.

    python tools/reproduce_results.py                      # everything (about half an hour on two cores)
    python tools/reproduce_results.py primary stress       # selected experiments
    python tools/reproduce_results.py --reps 5 --out demo  # quick look with few seasons
"""
import argparse
import json
import os
import platform
from dataclasses import asdict
from pathlib import Path

import cvxpy
import numpy
import pandas

import planmpc as pm
from planmpc import study

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("experiments", nargs="*", default=list(pm.EXPERIMENTS))
ap.add_argument("--reps", type=int, default=None)
ap.add_argument("--workers", type=int, default=os.cpu_count())
ap.add_argument("--out", default=str(Path(__file__).resolve().parents[1] / "results"))


def main():
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(exist_ok=True)
    for name in a.experiments:
        df = pm.run_experiment(name, reps=a.reps, workers=a.workers)
        df.to_csv(out / pm.EXPERIMENTS[name], index=False)
        print(f"{name}: {len(df)} rows -> {pm.EXPERIMENTS[name]}", flush=True)
        if name == "primary":
            pm.summarize(df).to_csv(out / "summary_by_scenario.csv", index=False)
            pm.paired_effects(df).to_csv(out / "paired_effects.csv", index=False)
        if name == "horizon":
            pandas.DataFrame([pm.paired_horizons(df, *p) for p in [(7, 3), (14, 3), (14, 7)]]).to_csv(
                out / "compact_horizon_comparison.csv", index=False)
        if name == "confirmation":
            pandas.DataFrame([{"scenario": s, **pm.paired_horizons(df[df.scenario.eq(s)], *p)}
                              for s in study.CONFIRMATION_SCENARIOS for p in study.CONFIRMATION_PAIRS[1:]]).to_csv(
                out / "horizon_confirmation_effects.csv", index=False)
    (out / "config.json").write_text(json.dumps({
        "seed": study.SEED, "bootstrap_resamples": study.BOOT_REPS, "model": asdict(pm.NOMINAL),
        "primary": asdict(pm.CFG), "stress": asdict(pm.STRESS_CFG), "scenarios": pm.SCENARIOS,
        "weekly_load": pm.WEEKLY_LOAD.tolist(), "python": platform.python_version(), "numpy": numpy.__version__,
        "pandas": pandas.__version__, "cvxpy": cvxpy.__version__}, indent=2))


if __name__ == "__main__":
    main()
