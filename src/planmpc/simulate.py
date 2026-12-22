"""Paired disturbances and the simulation of both strategies."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List

import numpy as np

from .controller import MPCControllerCache
from .model import NOMINAL, C, ModelParams, build_model
from .plan import ExperimentConfig


@dataclass
class DisturbancePath:
    """Execution errors, missed sessions and the true athlete parameters of one season."""

    eps: np.ndarray
    missed: np.ndarray
    theta_true: ModelParams


def sample_theta_true(rng: np.random.Generator, mismatch: bool) -> ModelParams:
    """Athlete parameters: nominal, or drawn around the nominal values."""
    if not mismatch:
        return NOMINAL
    return ModelParams(
        tau_a=NOMINAL.tau_a * rng.uniform(0.85, 1.15),
        tau_f=NOMINAL.tau_f * rng.uniform(0.80, 1.20),
        k_a=NOMINAL.k_a * rng.uniform(0.90, 1.10),
        k_f=NOMINAL.k_f * rng.uniform(0.90, 1.10),
    )


def make_path(seed: int, sigma: float, miss_prob: float, mismatch: bool, T: int) -> DisturbancePath:
    """Reproducible disturbance sequence of one season."""
    rng = np.random.default_rng(seed)
    return DisturbancePath(
        eps=rng.normal(0.0, sigma, size=T),
        missed=rng.random(T) < miss_prob,
        theta_true=sample_theta_true(rng, mismatch),
    )


def execute_command(command: float, day: int, path: DisturbancePath, u_max: float) -> float:
    """Load actually executed for a prescribed load."""
    if path.missed[day]:
        return 0.0
    return float(np.clip(command * (1.0 + path.eps[day]), 0.0, u_max))


def simulate_mpc(path: DisturbancePath, cache: MPCControllerCache, cfg: ExperimentConfig,
                 ref_y: np.ndarray, x0: np.ndarray, prehistory6: np.ndarray):
    """Season with daily re-planning."""
    A_true, b_true, _ = build_model(path.theta_true, cfg.dt)
    x = np.asarray(x0, dtype=float).copy()
    executed_history: List[float] = list(np.asarray(prehistory6, dtype=float))
    command=[]; executed=[]; states=[x.copy()]; solve_times=[]; slacks=[]; weekly_slacks=[]; prescribed_weekly=[]
    for k in range(cfg.T):
        ctrl = cache.get(cfg.T-k)
        hist6 = np.asarray(executed_history[-6:], dtype=float)
        prev_exec = float(executed_history[-1])
        ref_segment = np.asarray(ref_y[k+1:k+ctrl.Np+1], dtype=float)
        if ref_segment.size != ctrl.Np:
            raise RuntimeError(
                f'Reference horizon mismatch at day {k}: expected {ctrl.Np}, got {ref_segment.size}; '
                f'ref_y length={len(ref_y)}, remaining={cfg.T-k}.'
            )
        sol = ctrl.solve(x, ref_segment, prev_exec, hist6)
        u_cmd = sol['u']
        # Operational 7-day prescription: six already executed days + today's command.
        # This is the quantity constrained for the action that is actually implemented.
        prescribed_weekly.append(float(hist6.sum() + u_cmd))
        u_exec = execute_command(u_cmd, k, path, cfg.u_max)
        x = A_true @ x + b_true[:,0] * u_exec
        command.append(u_cmd); executed.append(u_exec); executed_history.append(u_exec)
        states.append(x.copy()); solve_times.append(sol['solve_time']); slacks.append(np.max(sol['slack']))
        weekly_slacks.append(np.max(sol['weekly_slack']))
    states=np.asarray(states)
    return dict(command=np.asarray(command), executed=np.asarray(executed), states=states,
                y=states @ C.ravel(), fatigue=states[:,1], solve_times=np.asarray(solve_times),
                max_predicted_slack=np.asarray(slacks),
                max_predicted_weekly_slack=np.asarray(weekly_slacks),
                prescribed_weekly=np.asarray(prescribed_weekly), missed=path.missed.copy())


def simulate_fixed_plan(plan: np.ndarray, path: DisturbancePath, cfg: ExperimentConfig,
                        x0: np.ndarray, prehistory6: np.ndarray):
    """Season that follows a fixed calendar."""
    A_true, b_true, _ = build_model(path.theta_true, cfg.dt)
    x=np.asarray(x0, dtype=float).copy()
    executed_history: List[float] = list(np.asarray(prehistory6, dtype=float))
    command=[]; executed=[]; states=[x.copy()]; prescribed_weekly=[]
    for k in range(cfg.T):
        u_cmd=float(plan[k])
        hist6=np.asarray(executed_history[-6:], dtype=float)
        prescribed_weekly.append(float(hist6.sum() + u_cmd))
        u_exec=execute_command(u_cmd, k, path, cfg.u_max)
        x=A_true @ x + b_true[:,0]*u_exec
        command.append(u_cmd); executed.append(u_exec); executed_history.append(u_exec); states.append(x.copy())
    states=np.asarray(states)
    return dict(command=np.asarray(command), executed=np.asarray(executed), states=states,
                y=states @ C.ravel(), fatigue=states[:,1], solve_times=np.zeros(cfg.T),
                max_predicted_slack=np.zeros(cfg.T), max_predicted_weekly_slack=np.zeros(cfg.T),
                prescribed_weekly=np.asarray(prescribed_weekly), missed=path.missed.copy())
