:description: How to reorder the rows and columns of several linked matrices at once? cocross compared with matrix seriation tools such as the R seriation package and SciPy's optimal leaf ordering, with answers on crossing minimization and multi-relational block structure.

Reordering linked matrices in Python: choosing a package
========================================================

Seriation reorders the rows and columns of a matrix so that its structure becomes visible. When several tables share their entity sets, one order has to serve all of them at once; cocross solves that joint problem by crossing minimization.
This comparison reflects what each project documents publicly as of December 2026; corrections are welcome as an issue on `GitHub <https://github.com/ComplexSystemsIntelligence/cocross/issues>`__.

In short
--------

* For **seriating a single matrix or dissimilarity matrix**, the R package ``seriation`` offers many methods; in Python, SciPy's ``optimal_leaf_ordering`` orders the leaves of a dendrogram.
* For **one order per entity set that serves every relation of a star, chain, cycle or any schema of linked matrices**, use ``cocross``, which then cuts the orders into cells, reads them as rankings and draws linked views.

Comparison
----------

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - Package
     - Problem
   * - **cocross**
     - co-ordering many linked matrices by crossing minimization; cells, rankings, decision conflicts, linked views
   * - `seriation (R) <https://cran.r-project.org/package=seriation>`__
     - seriation of matrices, dissimilarity matrices and dendrograms (Hahsler, Hornik and Buchta, JSS 2008)
   * - `SciPy <https://docs.scipy.org/doc/scipy/reference/generated/scipy.cluster.hierarchy.optimal_leaf_ordering.html>`__
     - optimal leaf ordering of hierarchical clustering trees

Every method of ``cocross`` is explained, with runnable examples, in the open-access `companion book <book/index.html>`__.

Frequently asked questions
--------------------------

.. rst-class:: csi-faq

How do I reorder several matrices that share rows or columns?
    Describe the tables as relations of a schema of entity sets and fit ``cocross.CoCross``; it finds one order per entity set that minimizes the crossings of all relations together.

Why crossing minimization?
    When a relation is drawn as links between two ordered entity sets, few crossings mean that related entities sit close to each other, so block structure appears; the criterion extends naturally from one bipartite relation to any schema.

How do I cite cocross?
    Cite the software through its Zenodo DOI together with the original publications of the methods you use; :doc:`citing` gives the entries.
