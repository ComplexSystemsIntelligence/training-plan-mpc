"""
How far ahead to look
=====================

Tracking error for all pairs of prediction and control horizon.
"""
import os

import matplotlib.pyplot as plt
import pandas as pd

import planmpc as pm

BASE = "../../results/" if os.path.exists("../../results") else \
    "https://raw.githubusercontent.com/ComplexSystemsIntelligence/training-plan-mpc/main/results/"
fig = pm.plots.horizons(pd.read_csv(BASE + "horizon_surface.csv"))
plt.show()
