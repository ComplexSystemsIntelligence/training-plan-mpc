"""The 16-week periodized plan, its target trajectory and the numerical settings of the study."""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
import pandas as pd

from .model import NOMINAL, C, ModelParams, build_model, simulate_state


@dataclass(frozen=True)
class ExperimentConfig:
    """Horizons, limits, weights and scales of the controller and of the comparison."""

    dt: float = 1.0
    T: int = 112                         # 16 weeks
    prediction_horizon: int = 42        # 6 weeks
    control_horizon: int = 42           # no move blocking in primary experiment
    u_max: float = 100.0
    weekly_cap: float = 432.0
    fatigue_cap: float = 13.0
    w_y: float = 1.0
    w_u: float = 0.02
    w_du: float = 0.20
    w_slack: float = 1e4              # model-fatigue soft-constraint penalty
    w_weekly_slack: float = 1e4       # rolling 7-day load soft-constraint penalty
    scale_y: float = 1.0
    scale_u: float = 1.0
    scale_f: float = 1.0
    scale_weekly: float = 1.0
    target_start: int = 85               # realization / target block
    target_end: int = 113                # exclusive; days 85--112 = final mesocycle


BASE_CFG = ExperimentConfig()

WEEKLY_RELATIVE_LOAD = np.array([
    0.67, 0.75, 0.83, 0.67,   # weeks 1-4: accumulation / foundation
    0.75, 0.83, 0.92, 0.73,   # weeks 5-8: development
    0.83, 0.92, 1.00, 0.80,   # weeks 9-12: specific development
    0.92, 1.00, 0.58, 0.50,   # weeks 13-16: overload, taper, recovery
], dtype=float)
REFERENCE_WEEKLY_SCALE = 100.0   # normalized model-unit scale, not TSS/TRIMP/sRPE
WEEKLY_LOAD = REFERENCE_WEEKLY_SCALE * WEEKLY_RELATIVE_LOAD
MICROCYCLE = np.array([1.00, 0.80, 1.10, 0.60, 1.20, 0.70, 0.00], dtype=float)
MICROCYCLE = MICROCYCLE / MICROCYCLE.sum()
PHASES = [
    (0, 28, 'Accumulation'),
    (28, 56, 'Development'),
    (56, 84, 'Specific'),
    (84, 112, 'Realization + two-week taper'),
]


def build_periodized_load() -> np.ndarray:
    """Daily loads of the 16-week plan."""
    return np.concatenate([week_total * MICROCYCLE for week_total in WEEKLY_LOAD])


def periodic_initial_state(week_load: np.ndarray, theta: ModelParams, dt: float = 1.0) -> np.ndarray:
    """State reached by repeating one week indefinitely."""
    A, b, _ = build_model(theta, dt)
    rhs = np.zeros(2)
    for j, u in enumerate(np.asarray(week_load, dtype=float)):
        rhs += (np.linalg.matrix_power(A, 6 - j) @ b)[:, 0] * float(u)
    return np.linalg.solve(np.eye(2) - np.linalg.matrix_power(A, 7), rhs)

REFERENCE_LOAD = build_periodized_load()
assert len(REFERENCE_LOAD) == BASE_CFG.T
FIRST_WEEK = REFERENCE_LOAD[:7].copy()
X0 = periodic_initial_state(FIRST_WEEK, NOMINAL, BASE_CFG.dt)
PREHISTORY6 = FIRST_WEEK[1:].copy()   # Tue-Sun from the preceding identical week; day 0 is Monday.
PREVIOUS_LOAD = float(PREHISTORY6[-1])

REFERENCE_STATES, REFERENCE_Y, REFERENCE_F = simulate_state(REFERENCE_LOAD, NOMINAL, X0, BASE_CFG.dt)

# Reference-based numerical scales make objective weights dimensionless and interpretable.
scale_y = max(float(np.ptp(REFERENCE_Y)), 1.0)
scale_u = max(float(np.max(REFERENCE_LOAD)), 1.0)
scale_f = max(float(np.max(REFERENCE_F)), 1.0)
max_weekly_reference = float(pd.Series(REFERENCE_LOAD).rolling(7, min_periods=1).sum().max())

CFG = replace(
    BASE_CFG,
    u_max=1.25 * float(np.max(REFERENCE_LOAD)),
    weekly_cap=1.20 * max_weekly_reference,
    fatigue_cap=1.20 * scale_f,
    scale_y=scale_y,
    scale_u=scale_u,
    scale_f=scale_f,
    scale_weekly=max_weekly_reference,
)
STRESS_CFG = replace(
    CFG,
    weekly_cap=1.02 * max_weekly_reference,
    fatigue_cap=1.02 * scale_f,
)
