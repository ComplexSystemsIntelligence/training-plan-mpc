Method
======

The scheme separates the design of a plan, which stays with the coach, from its execution, which
is entrusted to a controller.

The training-response model
---------------------------

The two-component model describes the athlete by a slowly decaying fitness state :math:`a` and a
rapidly decaying fatigue state :math:`f`. Modeled readiness is their difference. With one sample per
day,

.. math::

   \mathbf{x}_{k+1} = \mathbf{A}_d \mathbf{x}_k + \mathbf{b}_d u_k, \qquad y_k = a_k - f_k ,

where :math:`u_k` is the daily training impulse. The nominal parameters (time constants of 38 and
1.9 days) are the mean values of Busso et al. (1991).

From plan to target
-------------------

The coach's 16-week plan is passed through the nominal model. The resulting readiness trajectory
is the target :math:`r_k`. The controller therefore reproduces the state that the calendar was meant
to create, not the calendar itself.

.. image:: _static/plan_and_target.png
   :alt: The periodized plan and the target trajectory
   :width: 90%

The daily decision
------------------

Every day the controller plans the loads of the coming days so that four concerns are balanced:

.. list-table::
   :header-rows: 1
   :widths: 26 40 34

   * - Concern
     - Meaning
     - Setting
   * - Tracking
     - stay close to the target readiness
     - ``w_y = 1``
   * - Total load
     - do not close every gap by adding work
     - ``w_u = 0.02``
   * - Smoothness
     - avoid abrupt day-to-day changes
     - ``w_du = 0.20``
   * - Limits
     - seven-day load and fatigue limits are exceeded only as a last resort
     - soft limits with large penalties

Only the first planned load is prescribed. On the next day the new state is observed and the problem is
solved again. The problem is a convex quadratic program and is solved in a few milliseconds.

The comparison
--------------

The fixed plan solves the same problem once, for the whole macrocycle and with full knowledge of the
target. Both strategies then face the same execution errors, missed sessions and athlete
parameters, so the difference between them is the effect of feedback alone.
