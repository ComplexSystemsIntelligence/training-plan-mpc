"""Two-component fitness-fatigue model in daily state-space form.

The state is ``x = [a, f]`` (fitness, fatigue) and modeled readiness is ``y = a - f``. A daily
impulse applied on day ``k`` appears in the state observed on day ``k + 1`` after one day of
decay, which reproduces the discrete convolution of Busso et al. (1991).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

import numpy as np


@dataclass(frozen=True)
class ModelParams:
    """Time constants (days) and gains of the fitness and fatigue components."""

    tau_a: float = 38.0
    tau_f: float = 1.9
    k_a: float = 0.048
    k_f: float = 0.117


NOMINAL = ModelParams()
C = np.array([[1.0, -1.0]])
CF = np.array([[0.0, 1.0]])


def build_model(theta: ModelParams, dt: float = 1.0) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return the discrete matrices ``A_d``, ``b_d`` and the gain vector."""
    A = np.diag([np.exp(-dt / theta.tau_a), np.exp(-dt / theta.tau_f)])
    g = np.array([[theta.k_a], [theta.k_f]], dtype=float)
    # Daily impulse at t_k, state observed at t_{k+1}: one-day decay is explicit.
    b = A @ g
    return A, b, g


def simulate_state(load: np.ndarray, theta: ModelParams, x0: np.ndarray, dt: float = 1.0):
    """Simulate a load sequence; returns states, readiness and fatigue for days 0..T."""
    A, b, _ = build_model(theta, dt)
    x = np.asarray(x0, dtype=float).copy()
    states = [x.copy()]
    for u in np.asarray(load, dtype=float):
        x = A @ x + b[:, 0] * float(u)
        states.append(x.copy())
    states = np.asarray(states)
    return states, states @ C.ravel(), states[:, 1]


def direct_convolution(load: np.ndarray, theta: ModelParams, x0: np.ndarray, dt: float = 1.0):
    """Closed-form convolution, used to verify the recursive form."""
    A, _, g = build_model(theta, dt)
    load = np.asarray(load, dtype=float)
    out = [np.asarray(x0, dtype=float).copy()]
    for n in range(1, len(load) + 1):
        x = np.linalg.matrix_power(A, n) @ x0
        for i in range(n):
            x = x + (np.linalg.matrix_power(A, n - i) @ g)[:, 0] * load[i]
        out.append(x)
    return np.asarray(out)


def pred_mats(A: np.ndarray, b: np.ndarray, Cmat: np.ndarray, N: int):
    """Prediction matrices of one output over ``N`` days."""
    n = A.shape[0]
    Sx = np.zeros((N, n))
    Su = np.zeros((N, N))
    for i in range(N):
        Sx[i, :] = (Cmat @ np.linalg.matrix_power(A, i + 1)).ravel()
        for j in range(i + 1):
            Su[i, j] = float((Cmat @ np.linalg.matrix_power(A, i - j) @ b).item())
    return Sx, Su
