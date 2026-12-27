> Catalogue of cell (block) measures, unweighted and weighted. Notation. A is the matrix (n rows, m columns), a link is a non-zero entry, w_ij = |a_ij| its weight. Every row and column has a cell label;

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cell_metrics.html

# cocross.cells.cell_metrics

cocross.cells.cell_metrics(*matrix_or_relation*, *row_cells=None*, *col_cells=None*, ***, *weighted=None*, *q=0.5*, *relation=None*, *row_order=None*, *col_order=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/cells.html#cell_metrics)

Catalogue of cell (block) measures, unweighted and weighted.

Notation. `A` is the matrix (`n` rows, `m` columns), a link is a non-zero entry, `w_ij=|a_ij|` its weight. Every row and column has a cell label; an entry is *inside* when its row and its column carry the same label (`-1` means no cell, never inside). `e` is the number of links and `W` their total weight, `w_bar=W/e` the mean link weight. `e_in` and `W_in` count the links (weight) inside; `e_out=e-e_in` and `W_out=W-W_in` are the *exceptional elements*, links outside the cells. A *void* is an empty entry inside a cell; `v` is their number and `N_in` the number of inside entries.

Unweighted measures (links counted as ones):

- density of a cell: links inside it over its entries, and overall `e_in/N_in`;

- grouping efficiency (Chandrasekharan and Rajagopalan 1986, doi:10.1080/00207548608919741) `q*eta_1+(1-q)*eta_2` with `eta_1=e_in/N_in` the share of ones inside and `eta_2` the share of zeros among the entries outside, `q=0.5` by default;

- grouping efficacy (Kumar and Chandrasekharan 1990, doi:10.1080/00207549008942706) `(e-e_out)/(e+v)`: one when the cells hold every link and no void;

- mean squared residue (Cheng and Church 2000): the squared residues `a_ij-a_iJ-a_Ij+a_IJ` of every cell (row, column and cell means) summed over all cells and divided by `N_in`; zero for additive (coherent) cells;

- bipartite modularity (Barber 2007, doi:10.1103/physreve.76.066102) `Q=(1/E)sum_ij(a_ij-k_id_j/E)[cell_i=cell_j]` with row sums `k`, column sums `d` and total `E`; for a symmetric one-mode matrix it equals Newman’s modularity (Newman 2006, doi:10.1073/pnas.0601602103);

- bond energy (McCormick et al. 1972, [`cocross.metrics.bond_energy()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.bond_energy.html#cocross.metrics.bond_energy)) of the matrix in the order.

The weighted version measures every link in units of the mean link weight: a link of weight `w` counts `w/w_bar` ones, a void still counts one. So `e_in`, `e_out` become `W_in/w_bar` and `W_out/w_bar`, the cell density is `e*_in/(e*_in+v)`, `eta_1=e*_in/(e*_in+v)`, `eta_2=z_out/(z_out+e*_out)` with `z_out` the empty entries outside, the residues, the modularity and the bond energy use the weights instead of ones, and the *weighted grouping efficacy* is `(W-W_out)/(W+w_bar*v)`: a heavy exceptional link costs more than a light one and a void costs one mean link. For binary data both versions agree.

Parameters:

**matrix_or_relation**array-like, sparse matrix, DataFrame, Relation, Schema or fitted model

The matrix; with a [`Cells`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) result in `row_cells` a schema or model gives the relation (`relation`, default the first relation of the cells).

**row_cells, col_cells**array of int, list of lists of int, or Cells

Cell label of every row and column (or the members of every cell). `col_cells` defaults to `row_cells` for a square (one-mode) matrix. A [`Cells`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) result in `row_cells` gives both.

**weighted**bool, optional

Use the weighted versions; default: weighted when the links do not all have the same absolute value.

**q**float, default 0.5

Weight of `eta_1` in the grouping efficiency.

**relation**str, optional

Relation name when the cells come from a [`Cells`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) result.

**row_order, col_order**array of int, optional

Orders for the bond energy; default the orders of a [`Cells`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html#cocross.cells.Cells) result, otherwise the cells as runs in label order (input order inside, unassigned last).

Returns:

dict

`weighted`, `n_cells`, `links`, `links_inside`, `exceptional`, `weight`, `weight_inside`, `exceptional_weight`, `voids`, `density`, `grouping_efficiency`, `grouping_efficacy` (always the unweighted one), `weighted_grouping_efficacy` (always the weighted one), `msr`, `modularity`, `bond_energy` and `cells` (a DataFrame with one row per cell: rows, columns, entries, links, weight, voids, density, msr). `density`, the grouping efficiency, `msr`, `modularity` and `bond_energy` follow `weighted`.

References

Chandrasekharan, M. P. and Rajagopalan, R. (1986). An ideal seed non-hierarchical clustering algorithm for cellular manufacturing. *Int. J. Production Research* 24(2), 451-463. doi:10.1080/00207548608919741 (grouping efficiency).

Kumar, C. S. and Chandrasekharan, M. P. (1990). Grouping efficacy. *Int. J. Production Research*. doi:10.1080/00207549008942706

Barber, M. J. (2007). Modularity and community detection in bipartite networks. *Physical Review E* 76, 066102. doi:10.1103/physreve.76.066102

Newman, M. E. J. (2006). Modularity and community structure in networks. *Proceedings of the National Academy of Sciences*. doi:10.1073/pnas.0601602103

Cheng, Y. and Church, G. M. (2000). Biclustering of expression data. Proc. ISMB 2000, 93-103.

Examples

Two cells in a 3 x 4 table: rows 0-1 with columns 0-1, row 2 with columns 2-3. Six links, five inside, one exceptional (row 1, column 3), one void (row 1, column 1).

```
>>> import numpy as np
>>> a = np.array([[1, 1, 0, 0], [1, 0, 0, 1], [0, 0, 1, 1]])
>>> r = cell_metrics(a, [0, 0, 1], [0, 0, 1, 1])
>>> r["exceptional"], r["voids"]
(1, 1)
>>> round(r["grouping_efficacy"], 4)  # (6 - 1) / (6 + 1)
0.7143
>>> round(r["grouping_efficiency"], 4)  # 0.5 * 5/6 + 0.5 * 5/6
0.8333
>>> round(r["modularity"], 4)  # (5 - 18 / 6) / 6
0.3333
>>> r["bond_energy"]
4.0

```

A weight of 3 on the first link: W = 8, w_bar = 4/3, and the weighted efficacy is (8 - 1) / (8 + 4/3).

```
>>> a_w = np.array([[3, 1, 0, 0], [1, 0, 0, 1], [0, 0, 1, 1]])
>>> r = cell_metrics(a_w, [0, 0, 1], [0, 0, 1, 1])
>>> r["weighted"], round(r["weighted_grouping_efficacy"], 4)
(True, 0.75)

```

In the book

Explained in [Chapter 9, From orders to cells](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html); also used in [Chapter 6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html), [Chapter 12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html#sphx-glr-auto-examples-book-ch06c-dsm-modules-py), [Cell measures and objectives, weighted and binarised](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09a_metrics.html#sphx-glr-auto-examples-book-ch09a-metrics-py), [One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html#sphx-glr-auto-examples-book-ch12a-views-py), [A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html#sphx-glr-auto-examples-book-ch14c-ranking-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use cell_metrics

!

[Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html)

Keeping the modules of a DSM whole

!

[Cell measures and objectives, weighted and binarised](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09a_metrics.html)

Cell measures and objectives, weighted and binarised

!

[One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html)

One model, every family of view

!

[A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html)

A university ranking: conflicts, consensus and leagues
