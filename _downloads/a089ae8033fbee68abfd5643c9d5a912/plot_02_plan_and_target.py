"""
The plan and its target trajectory
==================================

The coach's calendar is passed through the model. The resulting readiness trajectory is what the controller follows.
"""
import matplotlib.pyplot as plt
import numpy as np

import planmpc as pm

fig, ax = plt.subplots(2, 1, figsize=(7.4, 4.8))
ax[0].bar(np.arange(1, 17), pm.WEEKLY_LOAD, color=[pm.plots.BLUE] * 14 + [pm.plots.VERM] * 2, alpha=0.75)
ax[0].set_xticks(range(1, 17))
ax[0].set_xlabel("Week (taper in orange)")
ax[0].set_ylabel("Weekly load\n(% of peak week)")
ax[1].plot(pm.REFERENCE_Y, color="black", ls="--")
ax[1].set_xlabel("Day")
ax[1].set_ylabel("Target readiness\n(model units)")
fig.tight_layout()
plt.show()
