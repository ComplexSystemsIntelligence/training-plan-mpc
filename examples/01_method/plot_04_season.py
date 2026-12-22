"""
A season with and without feedback
==================================

Both strategies face the same missed sessions, execution errors and athlete.
"""
import matplotlib.pyplot as plt

import planmpc as pm

season = pm.run_season("Missed-5", pm.primary_seed("Missed-5", 4))
fig, ax = plt.subplots(figsize=(7.4, 3.4))
ax.plot(pm.REFERENCE_Y, "k--", label="target")
ax.plot(season["MPC"]["y"], color=pm.plots.BLUE, label="MPC")
ax.plot(season["OpenLoop"]["y"], color=pm.plots.VERM, ls="-.", label="fixed plan")
ax.set_xlabel("Day")
ax.set_ylabel("Readiness (model units)")
ax.legend(ncol=3)
plt.show()
print("missed sessions:", int(season["path"].missed.sum()))
