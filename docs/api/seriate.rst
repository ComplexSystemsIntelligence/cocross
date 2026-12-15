Ordering a single table
=======================

.. currentmodule:: cocross.seriate

.. automodule:: cocross.seriate
   :no-members:

Fifteen ways to order one two-mode or one-mode table: crossing minimisation (barycentre, median, insertion, local search, exact, annealing), spectral and correspondence orders, and neighbour-similarity methods (rank order clustering, bond energy, optimal leaf ordering), with a side-by-side comparison.

Classes
-------

.. autosummary::
   :toctree: generated/
   :template: autosummary/class.rst

   SeriationResult

Functions
---------

.. autosummary::
   :toctree: generated/
   :template: autosummary/function.rst

   seriate
   one_sided
   compare

Constants
---------

``METHODS``
   Names and one-line descriptions.

   .. list-table::
      :widths: 22 78

      * - ``identity``
        - keep the input order
      * - ``random``
        - a uniformly random permutation, the baseline every method must beat
      * - ``degree``
        - sort rows and columns by weighted degree, heaviest first
      * - ``barycenter``
        - alternate weighted barycentres of the other side, multi-start
      * - ``median``
        - alternate weighted medians of the other side (Eades and Wormald 1994)
      * - ``greedy_insertion``
        - insert elements one by one where they add the fewest crossings, alternating sides
      * - ``adjacent``
        - barycentre start, then swap neighbours while the crossings fall
      * - ``sifting``
        - barycentre start, then move every element to its best slot (Matuszewski et al. 1999)
      * - ``exact``
        - exact one-sided linear-ordering steps; the global optimum on tiny tables
      * - ``spectral``
        - Fiedler vectors of the row and column similarity graphs (Atkins et al. 1998)
      * - ``ra``
        - reciprocal averaging, the first correspondence-analysis axis (Hill 1973)
      * - ``roc``
        - rank order clustering of the binarised table (King 1980)
      * - ``bea``
        - bond energy algorithm, greedy placement maximising neighbour products (McCormick et al. 1972)
      * - ``olo``
        - average-linkage dendrograms with optimal leaf ordering (Bar-Joseph et al. 2001)
      * - ``anneal``
        - simulated annealing on the weighted crossings with swaps and insertions
