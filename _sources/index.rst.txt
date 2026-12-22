planmpc: executing periodized training plans under uncertainty
==============================================================

.. image:: _static/banner.png
   :alt: planmpc
   :class: fc-banner

A periodized training plan is written for an expected athlete but executed by the real one.
Sessions are missed, loads are not executed exactly, and the athlete may adapt differently than
assumed. **planmpc** keeps the plan on course: the coach's periodization defines the target
trajectory of a fitness–fatigue model, and model predictive control adjusts the next day's load
so that the athlete stays close to it.

The package and this site accompany the article *Executing periodized training plans under
uncertainty: constrained receding-horizon control of a fitness–fatigue model* (J. Abonyi).

.. raw:: html

   <div class="fc-key">
   <p><b>Main result.</b> In paired simulations of a 16-week macrocycle, daily re-planning adds nothing when
   training goes as planned. When execution errors, missed sessions and an imperfect athlete model occur
   together, it more than halves the deviation from the plan, and a look-ahead of one to two weeks is enough.</p>
   </div>

.. code-block:: bash

   pip install git+https://github.com/ComplexSystemsIntelligence/training-plan-mpc

.. grid:: 1 2 2 3
   :gutter: 3

   .. grid-item-card:: Method
      :link: method
      :link-type: doc
      :class-card: fc-blue

      The fitness–fatigue model, the target trajectory and the daily optimization problem.

   .. grid-item-card:: Results
      :link: results
      :link-type: doc
      :class-card: fc-verm

      The benefit of feedback, its price in training load, the horizon and the coaching weights.

   .. grid-item-card:: Example gallery
      :link: auto_examples/index
      :link-type: doc
      :class-card: fc-green

      Runnable examples: the model, one season day by day, and every result figure.

   .. grid-item-card:: Reproduction
      :link: reproduce
      :link-type: doc
      :class-card: fc-orange

      The notebook and the script that recompute every number of the article.

   .. grid-item-card:: API reference
      :link: api/index
      :link-type: doc
      :class-card: fc-pink

      Model, plan, controller, simulation, experiments and figures.

.. toctree::
   :maxdepth: 1
   :hidden:

   method
   results
   auto_examples/index
   reproduce
   api/index
   citing
