Reproducing the results
=======================

Notebook
--------

``notebooks/training_plan_mpc.ipynb`` contains the complete implementation in readable cells and recomputes
the main comparison and every figure. It runs locally or in Google Colab.

.. image:: https://colab.research.google.com/assets/colab-badge.svg
   :target: https://colab.research.google.com/github/ComplexSystemsIntelligence/training-plan-mpc/blob/main/notebooks/training_plan_mpc.ipynb
   :alt: Open in Colab

Script
------

.. code-block:: bash

   git clone https://github.com/ComplexSystemsIntelligence/training-plan-mpc
   cd training-plan-mpc
   pip install -r requirements-article.txt && pip install -e .
   python tools/reproduce_results.py      # all simulations, results/*.csv
   python tools/make_figures.py           # figures/*.pdf and *.png

All random seeds are fixed. Computation times depend on the machine; all other results are reproducible.

.. list-table::
   :header-rows: 1
   :widths: 42 58

   * - File
     - Content
   * - ``replicate_metrics.csv``
     - main comparison: every season, both strategies, all outcomes
   * - ``summary_by_scenario.csv``, ``paired_effects.csv``
     - means, and paired differences with bootstrap intervals
   * - ``horizon_surface.csv``
     - all pairs of prediction and control horizon
   * - ``horizon_confirmation.csv``
     - shorter horizons on 100 new seasons in three scenarios
   * - ``move_weight_sensitivity.csv``, ``load_weight_sensitivity.csv``
     - the two weight sweeps
   * - ``constraint_stress.csv``
     - the stress test with tight limits
   * - ``config.json``
     - seeds, settings and package versions
