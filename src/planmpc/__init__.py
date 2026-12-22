"""planmpc: executing periodized training plans with model predictive control."""
from .controller import MPCController, MPCControllerCache, solve_open_loop
from .model import NOMINAL, ModelParams, build_model, simulate_state
from .plan import (CFG, PREHISTORY6, REFERENCE_LOAD, REFERENCE_STATES, REFERENCE_Y, STRESS_CFG, WEEKLY_LOAD, X0,
                   ExperimentConfig, build_periodized_load, periodic_initial_state)
from .simulate import DisturbancePath, make_path, simulate_fixed_plan, simulate_mpc
from .study import (EXPERIMENTS, SCENARIO_LABELS, SCENARIO_ORDER, SCENARIOS, open_loop_plan, paired_bootstrap,
                    paired_effects, paired_horizons, primary_seed, run_experiment, run_season, summarize)

from . import plots  # noqa: E402

__version__ = "1.0.0"
