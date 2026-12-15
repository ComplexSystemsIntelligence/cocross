Rankings
========

.. currentmodule:: cocross.rank

.. automodule:: cocross.rank
   :no-members:

Orientation, Kemeny refinement, consensus, rank aggregation by six methods and their comparison, rank intervals, leagues, SerialRank and the sum of ranking differences.

Classes
-------

.. autosummary::
   :toctree: generated/
   :template: autosummary/class.rst

   Aggregation

Functions
---------

.. autosummary::
   :toctree: generated/
   :template: autosummary/function.rst

   oriented
   crossing_matrix
   linear_ordering_cost
   kemeny_refine
   kemeny_exact
   consensus
   rank_intervals
   leagues
   serialrank
   srd
   srd_random
   kendall_tau_distance
   aggregate
   compare_aggregations

Constants
---------

``AGGREGATION_METHODS``
   One of ``'borda'``, ``'copeland'``, ``'median'``, ``'mc4'``, ``'kemeny'``, ``'serialrank'``.
