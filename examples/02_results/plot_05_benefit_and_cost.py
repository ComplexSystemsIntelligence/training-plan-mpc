"""
Benefit and price of daily feedback
===================================

Paired differences in tracking error and in total executed load, one dot per simulated season.
"""
import os

import matplotlib.pyplot as plt
import pandas as pd

import planmpc as pm

BASE = "../../results/" if os.path.exists("../../results") else \
    "https://raw.githubusercontent.com/ComplexSystemsIntelligence/training-plan-mpc/main/results/"
results = pd.read_csv(BASE + "replicate_metrics.csv")
fig = pm.plots.benefit_and_cost(results)
plt.show()
