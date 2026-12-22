from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import planmpc as pm
from planmpc.model import direct_convolution
from planmpc.study import rolling7

RESULTS = Path(__file__).resolve().parents[1] / "results"


def test_state_space_equals_convolution():
    load, x0 = np.array([20., 0., 35., 10.]), np.array([3., 1.])
    assert np.allclose(pm.simulate_state(load, pm.NOMINAL, x0)[0], direct_convolution(load, pm.NOMINAL, x0))


def test_initial_state_is_periodic():
    x = pm.simulate_state(pm.REFERENCE_LOAD[:7], pm.NOMINAL, pm.X0)[0]
    assert np.allclose(x[-1], pm.X0)


def test_plan_has_taper():
    w = pm.REFERENCE_LOAD.reshape(16, 7).sum(axis=1)
    assert w.max() == pytest.approx(100) and w[14] == pytest.approx(58) and w[15] == pytest.approx(50)


def test_controller_respects_daily_limit_and_last_day():
    c = pm.MPCController(pm.NOMINAL, pm.CFG, Np=1, Nu=1)
    s = c.solve(pm.X0, pm.REFERENCE_Y[-1:], pm.PREHISTORY6[-1], pm.PREHISTORY6)
    assert 0 <= s["u"] <= pm.CFG.u_max and s["plan"].shape == (1,)


def test_soft_weekly_limit_keeps_problem_solvable():
    c = pm.MPCController(pm.NOMINAL, pm.CFG, Np=3, Nu=3)
    h = np.full(6, pm.CFG.weekly_cap / 6 * 1.05)
    s = c.solve(pm.X0, pm.REFERENCE_Y[1:4], h[-1], h)
    assert np.isfinite(s["u"]) and s["weekly_slack"].max() > 0


def test_rolling_load():
    assert rolling7(np.array([1., 2.]), np.ones(6)).tolist() == [7., 8.]


def test_nominal_season_gives_no_advantage():
    s = pm.run_season("Nominal", pm.primary_seed("Nominal", 0), replace(pm.CFG))
    e = [np.sqrt(np.mean((s[m]["y"][1:] - pm.REFERENCE_Y[1:]) ** 2)) for m in ("MPC", "OpenLoop")]
    assert e[0] == pytest.approx(e[1], abs=1e-4)


@pytest.mark.parametrize("scenario", ["Missed-5", "Combined"])
def test_released_results_are_reproduced(scenario):
    ref = pd.read_csv(RESULTS / "replicate_metrics.csv")
    s = pm.run_season(scenario, pm.primary_seed(scenario, 0))
    for m in ("MPC", "OpenLoop"):
        rmse = np.sqrt(np.mean((s[m]["y"][1:] - pm.REFERENCE_Y[1:]) ** 2))
        old = ref[(ref.scenario == scenario) & (ref.method == m) & (ref.replicate == 0)].rmse.item()
        assert rmse == pytest.approx(old, abs=1e-3)
