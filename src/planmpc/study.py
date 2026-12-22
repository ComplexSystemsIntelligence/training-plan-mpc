"""Scenarios, outcomes and the experiments of the article."""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from functools import lru_cache
from typing import Iterable, Optional

import numpy as np
import pandas as pd

from .controller import MPCControllerCache, solve_open_loop
from .model import NOMINAL
from .plan import CFG, PREHISTORY6, REFERENCE_Y, STRESS_CFG, X0, ExperimentConfig
from .simulate import make_path, simulate_fixed_plan, simulate_mpc

SEED = 20261006
BOOT_REPS = 10000
NP_GRID = [1, 3, 7, 14, 21, 28, 42, 56]
NU_GRID = [1, 3, 7, 14, 28, 42]
W_DU_GRID = [0.0, 0.01, 0.03, 0.05, 0.10, 0.20, 0.50, 1.0, 2.0]
W_U_GRID = [0.0, 0.005, 0.01, 0.02, 0.05, 0.10]
CONFIRMATION_PAIRS = [(42, 42), (42, 14), (42, 7), (14, 7)]
CONFIRMATION_SCENARIOS = ["Execution-20", "ModelMismatch", "Combined"]
SCENARIO_LABELS = {
    "Nominal": "As planned",
    "Execution-10": "10% execution error",
    "Execution-20": "20% execution error",
    "Missed-5": "10% error + missed sessions",
    "ModelMismatch": "Model mismatch",
    "Combined": "Combined",
}

SCENARIOS = {
    'Nominal': dict(sigma=0.0, miss_prob=0.0, mismatch=False),
    'Execution-10': dict(sigma=0.10, miss_prob=0.0, mismatch=False),
    'Execution-20': dict(sigma=0.20, miss_prob=0.0, mismatch=False),
    'Missed-5': dict(sigma=0.10, miss_prob=0.05, mismatch=False),
    'ModelMismatch': dict(sigma=0.0, miss_prob=0.0, mismatch=True),
    'Combined': dict(sigma=0.15, miss_prob=0.05, mismatch=True),
}
SCENARIO_ORDER = ['Execution-10','Execution-20','Missed-5','ModelMismatch','Combined']


def rolling7(load: np.ndarray, prehistory6: np.ndarray) -> np.ndarray:
    """Rolling seven-day load."""
    z = np.concatenate([np.asarray(prehistory6, dtype=float), np.asarray(load, dtype=float)])
    out=[]
    for i in range(len(load)):
        end=6+i
        out.append(float(z[end-6:end+1].sum()))
    return np.asarray(out)


def metrics(sim, cfg: ExperimentConfig, ref_y: np.ndarray, method: str, scenario: str, replicate: int):
    """Outcomes of one simulated season."""
    y=sim['y'][1:cfg.T+1]; target=ref_y[1:cfg.T+1]
    fatigue=sim['fatigue'][1:cfg.T+1]; executed=sim['executed']; command=sim['command']
    r7=rolling7(executed, PREHISTORY6)
    # For feedback control, prescription compliance must use the six EXECUTED
    # preceding days that the controller actually saw, not a synthetic roll-up of
    # the whole command sequence against the initial prehistory.
    r7_cmd=np.asarray(sim['prescribed_weekly'], dtype=float)
    days=np.arange(1,cfg.T+1)
    target_mask=(days>=cfg.target_start)&(days<cfg.target_end)
    return dict(
        scenario=scenario, replicate=replicate, method=method,
        rmse=float(np.sqrt(np.mean((y-target)**2))),
        mae=float(np.mean(np.abs(y-target))),
        target_mae=float(np.mean(np.abs(y[target_mask]-target[target_mask]))),
        total_load=float(executed.sum()), mean_load=float(executed.mean()),
        max_daily_load=float(executed.max()),
        mean_abs_delta_load=float(np.mean(np.abs(np.diff(executed)))) if len(executed)>1 else 0.0,
        max_fatigue=float(fatigue.max()),
        max_fatigue_excess=float(np.maximum(fatigue-cfg.fatigue_cap,0).max()),
        cumulative_fatigue_excess=float(np.maximum(fatigue-cfg.fatigue_cap,0).sum()),
        max_weekly_load=float(r7.max()),
        max_weekly_excess=float(np.maximum(r7-cfg.weekly_cap,0).max()),
        weekly_exceed_days=int(np.sum(r7>cfg.weekly_cap+1e-9)),
        max_prescribed_weekly_load=float(r7_cmd.max()),
        max_prescribed_weekly_excess=float(np.maximum(r7_cmd-cfg.weekly_cap,0).max()),
        prescribed_weekly_exceed_days=int(np.sum(r7_cmd>cfg.weekly_cap+1e-9)),
        median_solve_time=float(np.median(sim['solve_times'])) if method=='MPC' else 0.0,
        p95_solve_time=float(np.quantile(sim['solve_times'],.95)) if method=='MPC' else 0.0,
        max_predicted_slack=float(np.max(sim['max_predicted_slack'])),
        max_predicted_weekly_slack=float(np.max(sim['max_predicted_weekly_slack']))
    )

@lru_cache(maxsize=None)
def open_loop_plan(stress: bool = False) -> np.ndarray:
    """The fixed optimal calendar under the primary or the tight limits."""
    cfg = STRESS_CFG if stress else CFG
    return solve_open_loop(NOMINAL, cfg, REFERENCE_Y, X0, PREHISTORY6)["plan"]


@lru_cache(maxsize=64)
def _cache(cfg: ExperimentConfig) -> MPCControllerCache:
    return MPCControllerCache(NOMINAL, cfg)


def run_season(scenario: str, seed: int, cfg: ExperimentConfig = CFG, open_loop: bool = True,
               stress: bool = False) -> dict:
    """Simulate one season under identical disturbances for both strategies."""
    path = make_path(seed, T=cfg.T, **SCENARIOS[scenario])
    out = {"path": path, "MPC": simulate_mpc(path, _cache(cfg), cfg, REFERENCE_Y, X0, PREHISTORY6)}
    if open_loop:
        out["OpenLoop"] = simulate_fixed_plan(open_loop_plan(stress), path, cfg, X0, PREHISTORY6)
    return out


def primary_seed(scenario: str, replicate: int) -> int:
    """Seed of a season of the main comparison."""
    return SEED + 10000 * (list(SCENARIOS).index(scenario) + 1) + replicate


def _primary(job):
    scenario, rep = job
    sims = run_season(scenario, primary_seed(scenario, rep))
    return [metrics(sims[m], CFG, REFERENCE_Y, m, scenario, rep) for m in ("MPC", "OpenLoop")]


def _horizon(job):
    Np, Nu, rep = job
    cfg = replace(CFG, prediction_horizon=Np, control_horizon=Nu)
    sim = run_season("Combined", SEED + 500000 + rep, cfg, open_loop=False)["MPC"]
    return [{"prediction_horizon": Np, "control_horizon": Nu,
             **metrics(sim, cfg, REFERENCE_Y, "MPC", f"Np{Np}-Nu{Nu}", rep)}]


def _move_weight(job):
    w, rep = job
    cfg = replace(CFG, w_du=w)
    sim = run_season("Combined", SEED + 700000 + rep, cfg, open_loop=False)["MPC"]
    return [{"w_du": w, **metrics(sim, cfg, REFERENCE_Y, "MPC", f"wdu-{w}", rep)}]


def _load_weight(job):
    w, rep = job
    cfg = replace(CFG, w_u=w)
    sim = run_season("Combined", SEED + 800000 + rep, cfg, open_loop=False)["MPC"]
    return [{"w_u": w, **metrics(sim, cfg, REFERENCE_Y, "MPC", f"wu-{w}", rep)}]


def _stress(rep):
    sims = run_season("Combined", SEED + 900000 + rep, STRESS_CFG, stress=True)
    return [metrics(sims[m], STRESS_CFG, REFERENCE_Y, m, "ConstraintStress", rep) for m in ("MPC", "OpenLoop")]


def _confirm(job):
    s_idx, scenario, rep, Np, Nu = job
    cfg = replace(CFG, prediction_horizon=Np, control_horizon=Nu)
    sim = run_season(scenario, SEED + 2_500_000 + 10000 * (s_idx + 1) + rep, cfg, open_loop=False)["MPC"]
    return [{"prediction_horizon": Np, "control_horizon": Nu,
             **metrics(sim, cfg, REFERENCE_Y, "MPC", scenario, rep)}]


def _jobs(name: str, reps: Optional[int]) -> tuple:
    n = {"primary": 100, "confirmation": 100, "stress": 50}.get(name, 30) if reps is None else reps
    if name == "primary":
        return _primary, [(s, r) for s in SCENARIOS for r in range(1 if s == "Nominal" else n)]
    if name == "horizon":
        return _horizon, [(p, u, r) for p in NP_GRID for u in NU_GRID if u <= p for r in range(n)]
    if name == "move_weight":
        return _move_weight, [(w, r) for w in W_DU_GRID for r in range(n)]
    if name == "load_weight":
        return _load_weight, [(w, r) for w in W_U_GRID for r in range(n)]
    if name == "stress":
        return _stress, list(range(n))
    if name == "confirmation":
        return _confirm, [(i, s, r, p, u) for i, s in enumerate(CONFIRMATION_SCENARIOS)
                          for p, u in CONFIRMATION_PAIRS for r in range(n)]
    raise ValueError(f"Unknown experiment: {name}")


EXPERIMENTS = {
    "primary": "replicate_metrics.csv",
    "horizon": "horizon_surface.csv",
    "move_weight": "move_weight_sensitivity.csv",
    "load_weight": "load_weight_sensitivity.csv",
    "stress": "constraint_stress.csv",
    "confirmation": "horizon_confirmation.csv",
}


def run_experiment(name: str, reps: Optional[int] = None, workers: int = 1) -> pd.DataFrame:
    """Run one experiment; ``reps`` seasons per setting (default: the number used in the article)."""
    fun, jobs = _jobs(name, reps)
    if workers > 1:
        with ProcessPoolExecutor(workers) as ex:
            rows: Iterable = ex.map(fun, jobs, chunksize=15)
            return pd.DataFrame([r for rr in rows for r in rr])
    return pd.DataFrame([r for j in jobs for r in fun(j)])


def paired_bootstrap(df, scenario, metric, n_boot=BOOT_REPS, seed=SEED):
    wide=(df[df.scenario.eq(scenario)].pivot(index='replicate',columns='method',values=metric).dropna())
    delta=(wide['MPC']-wide['OpenLoop']).to_numpy()
    rel=((wide['OpenLoop']-wide['MPC'])/wide['OpenLoop']).to_numpy() if metric=='rmse' else None
    if len(delta)==1:
        return dict(n=1,mean=float(delta[0]),median=float(delta[0]),ci_low=np.nan,ci_high=np.nan,
                    relative_reduction=np.nan,relative_ci_low=np.nan,relative_ci_high=np.nan,
                    mpc_win_rate=float(delta[0] < 0))
    rng=np.random.default_rng(seed)
    idx=rng.integers(0,len(delta),size=(n_boot,len(delta)))
    bmean=delta[idx].mean(axis=1)
    out=dict(n=len(delta),mean=float(delta.mean()),median=float(np.median(delta)),
             ci_low=float(np.quantile(bmean,.025)),ci_high=float(np.quantile(bmean,.975)),
             relative_reduction=np.nan,relative_ci_low=np.nan,relative_ci_high=np.nan,
             mpc_win_rate=float(np.mean(delta<0)))
    if rel is not None:
        brel=rel[idx].mean(axis=1)
        out.update(relative_reduction=float(rel.mean()),relative_ci_low=float(np.quantile(brel,.025)),
                   relative_ci_high=float(np.quantile(brel,.975)))
    return out


def summarize(results: pd.DataFrame) -> pd.DataFrame:
    """Means by scenario and strategy."""
    return (results.groupby(["scenario", "method"], as_index=False)
            .agg(rmse_mean=("rmse", "mean"), rmse_sd=("rmse", "std"), mae_mean=("mae", "mean"),
                 target_mae_mean=("target_mae", "mean"), total_load_mean=("total_load", "mean"),
                 mean_abs_delta_load_mean=("mean_abs_delta_load", "mean"),
                 max_fatigue_excess_mean=("max_fatigue_excess", "mean"),
                 max_weekly_excess_mean=("max_weekly_excess", "mean"),
                 median_solve_time=("median_solve_time", "median")))


def paired_effects(results: pd.DataFrame) -> pd.DataFrame:
    """Paired differences (MPC minus open loop) with bootstrap intervals."""
    return pd.DataFrame([{"scenario": s, "metric": m, **paired_bootstrap(results, s, m)}
                         for s in SCENARIO_ORDER
                         for m in ("rmse", "mae", "target_mae", "total_load", "mean_abs_delta_load")])


def paired_horizons(df: pd.DataFrame, Np: int, Nu: int, base=(42, 42), n_boot: int = 10000,
                    seed: Optional[int] = None) -> dict:
    """Paired RMSE difference of one horizon pair against the 42/42 controller."""
    def pick(p, u):
        return df[(df.prediction_horizon == p) & (df.control_horizon == u)].set_index("replicate").rmse
    delta = (pick(Np, Nu) - pick(*base)).to_numpy()
    rng = np.random.default_rng(SEED + Np * 100 + Nu if seed is None else seed)
    boot = delta[rng.integers(0, len(delta), size=(n_boot, len(delta)))].mean(axis=1)
    return dict(prediction_horizon=Np, control_horizon=Nu, n=len(delta), mean_rmse=float(pick(Np, Nu).mean()),
                mean_delta=float(delta.mean()), ci_low=float(np.quantile(boot, .025)),
                ci_high=float(np.quantile(boot, .975)), lower_rmse_share=float(np.mean(delta < 0)))
