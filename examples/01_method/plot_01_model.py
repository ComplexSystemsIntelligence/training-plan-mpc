"""
Fitness, fatigue and readiness
==============================

A single session first lowers readiness, because fatigue dominates, and its benefit peaks about a week later.
"""
import matplotlib.pyplot as plt
import numpy as np

import planmpc as pm

load = np.zeros(60)
load[0] = 1
states, readiness, _ = pm.simulate_state(load, pm.NOMINAL, np.zeros(2))
fig, ax = plt.subplots(figsize=(6.4, 3.4))
ax.plot(states[:, 0], color=pm.plots.BLUE, label="fitness")
ax.plot(-states[:, 1], color=pm.plots.VERM, ls="--", label="fatigue (negative)")
ax.plot(readiness, color="black", lw=2, label="readiness")
ax.axhline(0, color="grey", lw=0.6)
ax.set_xlabel("Days after the session")
ax.set_ylabel("Response (model units)")
ax.legend()
plt.show()
print("readiness peaks on day", readiness.argmax())
