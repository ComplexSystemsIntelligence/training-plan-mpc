"""
One daily decision
==================

After a missed session the athlete is below the target. The controller plans the coming loads, but only the first one
is prescribed.
"""
import matplotlib.pyplot as plt
import numpy as np

import planmpc as pm

day = 40
load = pm.REFERENCE_LOAD.copy()
load[day - 1] = 0                                             # yesterday's session was missed
states, readiness, _ = pm.simulate_state(load[:day], pm.NOMINAL, pm.X0)
controller = pm.MPCController(pm.NOMINAL, pm.CFG, Np=14, Nu=14)
s = controller.solve(states[-1], pm.REFERENCE_Y[day + 1:day + 15], load[day - 1], load[day - 6:day])
predicted = pm.simulate_state(s["plan"], pm.NOMINAL, states[-1])[1]

fig, ax = plt.subplots(2, 1, figsize=(7.2, 4.8), sharex=True)
ax[0].plot(range(day - 14, day + 15), pm.REFERENCE_Y[day - 14:day + 15], "k--", label="target")
ax[0].plot(range(day - 14, day + 1), readiness[day - 14:], color="black", label="realized")
ax[0].plot(range(day, day + 15), predicted, color=pm.plots.BLUE, ls=":", lw=2.2, label="predicted")
ax[0].set_ylabel("Readiness")
ax[0].legend(ncol=3)
ax[1].bar(range(day - 14, day), load[day - 14:day], color="lightgrey", label="executed")
ax[1].bar(range(day, day + 14), s["plan"], color=pm.plots.BLUE, alpha=0.35, label="planned")
ax[1].bar([day], s["plan"][:1], color="black", label="prescribed today")
ax[1].set_ylabel("Daily load")
ax[1].set_xlabel("Day")
ax[1].legend(ncol=3)
fig.tight_layout()
plt.show()
