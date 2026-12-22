Results
=======

All values are in normalized model units. The season-level data are in the ``results`` folder of the
repository, and every figure is drawn in the :doc:`auto_examples/index`.

Feedback keeps the athlete close to the plan
--------------------------------------------

.. image:: _static/fig3_benefit_and_cost.png
   :alt: Benefit and price of daily feedback
   :class: fc-figure

.. list-table:: Mean tracking error (RMSE) over 100 paired seasons
   :header-rows: 1

   * - Scenario
     - MPC
     - Fixed plan
     - Reduction
     - MPC better
   * - 10% execution error
     - 0.180
     - 0.246
     - 24.5%
     - 100 of 100
   * - 20% execution error
     - 0.232
     - 0.395
     - 37.9%
     - 100 of 100
   * - 10% error and missed sessions
     - 0.288
     - 0.808
     - 61.4%
     - 100 of 100
   * - Model mismatch
     - 0.406
     - 1.273
     - 52.2%
     - 89 of 100
   * - Combined
     - 0.499
     - 1.427
     - 56.0%
     - 97 of 100

When training goes exactly as planned, both strategies give the same result. The benefit of feedback
grows with the disturbance and is largest in the final four weeks.

A typical season
----------------

.. image:: _static/fig4_typical_season.png
   :alt: A typical season under combined disturbances
   :class: fc-figure

This simulated athlete adapts more strongly than the model assumes. Under the fixed plan, readiness
rises above the target. The controller observes the surplus and prescribes less work, which halves the
error of the season. A small offset remains because the controller keeps using the nominal model.

How far ahead to look
---------------------

.. image:: _static/fig5_horizons.png
   :alt: Tracking error against the prediction and control horizon
   :class: fc-figure

Horizons of one to three days fail, because within such a window a session looks like fatigue only.
From about one week onward the accuracy stays on a plateau.

Coaching preferences
--------------------

.. image:: _static/fig6_preferences.png
   :alt: Trade-offs set by the two weights
   :class: fc-figure

The smoothness weight sets how strongly the daily prescription may fluctuate, and the load weight sets
how much missed work is repaid. Circles mark the values of the main comparison.

The results are simulations with a simple model. They describe the behavior of the controller, not the
training of real athletes, and the limits used here are not medical thresholds.
