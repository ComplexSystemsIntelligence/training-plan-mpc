"""Constrained receding-horizon controller and the equally informed open-loop plan."""
from __future__ import annotations

import time
from typing import Dict, Optional, Tuple

import cvxpy as cp
import numpy as np

from .model import C, CF, ModelParams, build_model, pred_mats
from .plan import ExperimentConfig


def expand_controls(V, Np: int, Nu: int):
    """Hold the last free move constant over the rest of the prediction horizon."""
    if Np < 1 or Nu < 1 or Nu > Np:
        raise ValueError(f'Invalid horizons: Np={Np}, Nu={Nu}')
    if Nu == Np:
        return V
    tail = [cp.reshape(V[-1], (1,), order='C') for _ in range(Np - Nu)]
    return cp.hstack([V] + tail)


def input_increment_expression(U, previous_u, Np: int):
    """Return [u_0-u_-1, u_1-u_0, ...] without creating a zero-length CVXPY slice.

    CVXPY rejects expressions with shape (0,), which occurs at the final day when
    the shrinking prediction horizon is Np=1.  In that case the first increment is
    the complete increment vector.
    """
    first = cp.reshape(U[0] - previous_u, (1,), order='C')
    if Np == 1:
        return first
    return cp.hstack([first, U[1:] - U[:-1]])


class MPCController:
    """Daily quadratic program for one pair of horizons (compiled once, solved every day)."""

    def __init__(self, theta: ModelParams, cfg: ExperimentConfig, Np: int, Nu: Optional[int] = None):
        self.theta = theta
        self.cfg = cfg
        self.Np = int(Np)
        self.Nu = int(min(Nu if Nu is not None else cfg.control_horizon, self.Np))
        A, b, _ = build_model(theta, cfg.dt)
        self.A, self.b = A, b
        self.Sx, self.Su = pred_mats(A, b, C, self.Np)
        self.Fx, self.Fu = pred_mats(A, b, CF, self.Np)

        self.xp = cp.Parameter(2)
        self.refp = cp.Parameter(self.Np)
        self.prev_u = cp.Parameter()
        self.hist6 = cp.Parameter(6)
        self.V = cp.Variable(self.Nu)
        self.slack = cp.Variable(self.Np, nonneg=True)          # fatigue slack
        self.weekly_slack = cp.Variable(self.Np, nonneg=True)   # rolling-load slack
        U = expand_controls(self.V, self.Np, self.Nu)
        self.Uexpr = U

        Y = self.Sx @ self.xp + self.Su @ U
        F = self.Fx @ self.xp + self.Fu @ U
        dU = input_increment_expression(U, self.prev_u, self.Np)

        track_term = cp.sum_squares((Y - self.refp) / cfg.scale_y) / self.Np
        load_term = cp.sum_squares(U / cfg.scale_u) / self.Np
        move_term = cp.sum_squares(dU / cfg.scale_u) / self.Np
        slack_term = cp.sum_squares(self.slack / cfg.scale_f) / self.Np
        weekly_slack_term = cp.sum_squares(self.weekly_slack / cfg.scale_weekly) / self.Np
        objective = (cfg.w_y*track_term + cfg.w_u*load_term + cfg.w_du*move_term
                     + cfg.w_slack*slack_term + cfg.w_weekly_slack*weekly_slack_term)

        constraints = [U >= 0, U <= cfg.u_max, F <= cfg.fatigue_cap + self.slack]
        z = cp.hstack([self.hist6, U])
        for i in range(self.Np):
            end = 6 + i
            constraints.append(cp.sum(z[end-6:end+1]) <= cfg.weekly_cap + self.weekly_slack[i])
        self.problem = cp.Problem(cp.Minimize(objective), constraints)

    def solve(self, x, ref_segment, previous_executed, history6):
        x_arr = np.asarray(x, dtype=float).reshape(-1)
        ref_arr = np.asarray(ref_segment, dtype=float).reshape(-1)
        hist_arr = np.asarray(history6, dtype=float).reshape(-1)
        if x_arr.size != 2:
            raise ValueError(f'Expected state dimension 2, got {x_arr.shape}.')
        if ref_arr.size != self.Np:
            raise ValueError(f'Expected reference segment of length {self.Np}, got {ref_arr.size}.')
        if hist_arr.size != 6:
            raise ValueError(f'Expected six executed-history values, got {hist_arr.size}.')
        if not (np.all(np.isfinite(x_arr)) and np.all(np.isfinite(ref_arr)) and np.all(np.isfinite(hist_arr))):
            raise ValueError('Non-finite value supplied to MPC parameters.')

        self.xp.value = x_arr
        self.refp.value = ref_arr
        self.prev_u.value = float(previous_executed)
        self.hist6.value = hist_arr

        t0 = time.perf_counter()
        status = 'not_solved'; solver_used = None; last_error = None
        for solver, kwargs in [
            (cp.OSQP, dict(warm_start=True, max_iter=50000, eps_abs=1e-6, eps_rel=1e-6, polish=True)),
            (cp.CLARABEL, dict()),
            (cp.SCS, dict(max_iters=50000, eps=1e-5)),
        ]:
            try:
                self.problem.solve(solver=solver, verbose=False, **kwargs)
                status = self.problem.status; solver_used = str(solver)
                if status in (cp.OPTIMAL, cp.OPTIMAL_INACCURATE):
                    break
            except Exception as exc:
                last_error = repr(exc)
        elapsed = time.perf_counter() - t0
        if status not in (cp.OPTIMAL, cp.OPTIMAL_INACCURATE) or self.V.value is None:
            raise RuntimeError(f'MPC solve failed: {status}; {last_error}')
        plan = np.asarray(self.Uexpr.value, dtype=float).ravel()
        return dict(
            u=float(np.clip(plan[0], 0, self.cfg.u_max)), plan=plan,
            slack=np.asarray(self.slack.value, dtype=float).copy(),
            weekly_slack=np.asarray(self.weekly_slack.value, dtype=float).copy(),
            status=status, solver=solver_used, solve_time=elapsed, objective=float(self.problem.value)
        )


class MPCControllerCache:
    """Controllers for the shrinking horizon at the end of the macrocycle."""

    def __init__(self, theta: ModelParams, cfg: ExperimentConfig, prediction_horizon: Optional[int] = None,
                 control_horizon: Optional[int] = None):
        self.theta = theta
        self.cfg = cfg
        self.Np_max = int(prediction_horizon or cfg.prediction_horizon)
        self.Nu_max = int(control_horizon or cfg.control_horizon)
        self.cache: Dict[Tuple[int,int], MPCController] = {}

    def get(self, remaining: int) -> MPCController:
        if remaining < 1:
            raise ValueError(f'MPC cache requested with non-positive remaining horizon: {remaining}')
        Np = int(min(self.Np_max, remaining))
        Nu = int(min(self.Nu_max, Np))
        key = (Np, Nu)
        if key not in self.cache:
            self.cache[key] = MPCController(self.theta, self.cfg, Np=Np, Nu=Nu)
        return self.cache[key]


def solve_open_loop(theta: ModelParams, cfg: ExperimentConfig, ref_y: np.ndarray,
                    x0: np.ndarray, prehistory6: np.ndarray):
    """Optimize the whole macrocycle once, with full knowledge of the target."""
    A, b, _ = build_model(theta, cfg.dt)
    Sx, Su = pred_mats(A, b, C, cfg.T)
    Fx, Fu = pred_mats(A, b, CF, cfg.T)
    U = cp.Variable(cfg.T)
    slack = cp.Variable(cfg.T, nonneg=True)
    weekly_slack = cp.Variable(cfg.T, nonneg=True)
    Y = Sx @ x0 + Su @ U
    F = Fx @ x0 + Fu @ U
    target = ref_y[1:cfg.T+1]
    prev_u = float(prehistory6[-1])
    dU = input_increment_expression(U, prev_u, cfg.T)

    track_term = cp.sum_squares((Y-target)/cfg.scale_y) / cfg.T
    load_term = cp.sum_squares(U/cfg.scale_u) / cfg.T
    move_term = cp.sum_squares(dU/cfg.scale_u) / cfg.T
    slack_term = cp.sum_squares(slack/cfg.scale_f) / cfg.T
    weekly_slack_term = cp.sum_squares(weekly_slack/cfg.scale_weekly) / cfg.T
    objective = (cfg.w_y*track_term + cfg.w_u*load_term + cfg.w_du*move_term
                 + cfg.w_slack*slack_term + cfg.w_weekly_slack*weekly_slack_term)

    constraints = [U >= 0, U <= cfg.u_max, F <= cfg.fatigue_cap + slack]
    z = cp.hstack([np.asarray(prehistory6, dtype=float), U])
    for i in range(cfg.T):
        end = 6 + i
        constraints.append(cp.sum(z[end-6:end+1]) <= cfg.weekly_cap + weekly_slack[i])

    problem = cp.Problem(cp.Minimize(objective), constraints)
    t0 = time.perf_counter(); status = None; solver_used = None; last_error = None
    for solver, kwargs in [
        (cp.OSQP, dict(max_iter=100000, eps_abs=1e-6, eps_rel=1e-6, polish=True)),
        (cp.CLARABEL, dict()),
        (cp.SCS, dict(max_iters=100000, eps=1e-5)),
    ]:
        try:
            problem.solve(solver=solver, verbose=False, **kwargs)
            status = problem.status; solver_used = str(solver)
            if status in (cp.OPTIMAL, cp.OPTIMAL_INACCURATE):
                break
        except Exception as exc:
            last_error = repr(exc)
    elapsed = time.perf_counter() - t0
    if status not in (cp.OPTIMAL, cp.OPTIMAL_INACCURATE) or U.value is None:
        raise RuntimeError(f'Open-loop solve failed: {status}; {last_error}')
    return dict(plan=np.asarray(U.value, dtype=float), slack=np.asarray(slack.value, dtype=float),
                weekly_slack=np.asarray(weekly_slack.value, dtype=float),
                status=status, solver=solver_used, solve_time=elapsed, objective=float(problem.value))
