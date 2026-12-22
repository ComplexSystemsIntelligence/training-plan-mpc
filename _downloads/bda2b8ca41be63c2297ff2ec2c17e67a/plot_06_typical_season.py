"""
A typical season
================

The season whose paired difference is closest to the median of the combined scenario.
"""
import os

import matplotlib.pyplot as plt
import pandas as pd

import planmpc as pm

BASE = "../../results/" if os.path.exists("../../results") else \
    "https://raw.githubusercontent.com/ComplexSystemsIntelligence/training-plan-mpc/main/results/"
results = pd.read_csv(BASE + "replicate_metrics.csv")
fig = pm.plots.typical_season(results)
plt.show()
