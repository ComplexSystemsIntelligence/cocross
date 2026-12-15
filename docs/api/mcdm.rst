Decisions
=========

.. currentmodule:: cocross.mcdm

.. automodule:: cocross.mcdm
   :no-members:

Decision chains, AHP with its consistency ratio, ANP, QFD and DEMATEL as schemas; PROMETHEE and TOPSIS; the crossing-optimal ranking; the conflict matrix of the criteria.

Classes
-------

.. autosummary::
   :toctree: generated/
   :template: autosummary/class.rst

   PrometheeComparison

Functions
---------

.. autosummary::
   :toctree: generated/
   :template: autosummary/function.rst

   decision_chain
   ahp_priorities
   consistency_ratio
   ahp_tree
   ahp_global_priorities
   anp_supermatrix
   anp_limit_priorities
   qfd_houses
   qfd_propagate
   dematel
   preference_matrix
   promethee_flows
   topsis
   promethee_vs_crossing
   conflict_matrix
   conflict_index
   axis_order
   trade_off_pairs

Constants
---------

``RANDOM_INDEX``
   Saaty's random consistency index by matrix size (Saaty 1990, doi:10.1016/0377-2217(90)90057-i); sizes above 10 use 1.51.

``PREFERENCE_FUNCTIONS``
   One of ``'usual'``, ``'u-shape'``, ``'v-shape'``, ``'level'``, ``'linear'``, ``'gaussian'``.
