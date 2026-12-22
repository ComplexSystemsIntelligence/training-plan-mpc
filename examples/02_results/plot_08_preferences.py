"""
Coaching preferences
====================

Trade-offs set by the smoothness and the load weight.
"""
import os

import matplotlib.pyplot as plt
import pandas as pd

import planmpc as pm

BASE = "../../results/" if os.path.exists("../../results") else \
    "https://raw.githubusercontent.com/ComplexSystemsIntelligence/training-plan-mpc/main/results/"
fig = pm.plots.preferences(pd.read_csv(BASE + "move_weight_sensitivity.csv"),
                           pd.read_csv(BASE + "load_weight_sensitivity.csv"))
plt.show()
