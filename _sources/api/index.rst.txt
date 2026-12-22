API reference
=============

.. currentmodule:: planmpc

Model and plan
--------------

.. autosummary::
   :toctree: generated

   ModelParams
   build_model
   simulate_state
   ExperimentConfig
   build_periodized_load
   periodic_initial_state

Controller and fixed plan
-------------------------

.. autosummary::
   :toctree: generated

   MPCController
   MPCControllerCache
   solve_open_loop

Simulation
----------

.. autosummary::
   :toctree: generated

   make_path
   simulate_mpc
   simulate_fixed_plan
   run_season

Experiments
-----------

.. autosummary::
   :toctree: generated

   run_experiment
   summarize
   paired_effects
   paired_horizons

Figures
-------

.. autosummary::
   :toctree: generated

   plots.benefit_and_cost
   plots.typical_season
   plots.horizons
   plots.preferences
