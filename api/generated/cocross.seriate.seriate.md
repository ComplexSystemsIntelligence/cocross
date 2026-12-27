> Order the rows and columns of one table. Link weights; zero means no link. A DataFrame gives labels. The input order and a random permutation (baselines).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html

# cocross.seriate.seriate

cocross.seriate.seriate(*matrix*, *method='barycenter'*, ***, *one_mode=None*, *weighting=None*, *signed=None*, *n_init=8*, *max_iter=50*, *random_state=None*, ***method_kw*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/seriate.html#seriate)

Order the rows and columns of one table.

Parameters:

**matrix**array-like, sparse matrix or pandas.DataFrame of shape (n_rows, n_cols)

Link weights; zero means no link. A DataFrame gives labels.

**method**str, default “barycenter”

One of `METHODS`:

`"identity"`, `"random"`

The input order and a random permutation (baselines).

`"degree"`

Rows and columns by decreasing weighted degree.

`"barycenter"`

Minimises crossings heuristically: every row moves to the weighted mean position of its columns, then every column to the mean of its rows, until the crossings stop falling (`patience` sweeps); `n_init` starts, the first from `init` (default the joint spectral start of [`cocross.order.spectral_orders()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.spectral_orders.html#cocross.order.spectral_orders)), the others random. The two-layer step of the Sugiyama framework; see Jünger and Mutzel (1997) for its quality against the optimum.

`"median"`

As `barycenter` with weighted medians, which ignore a few stray links (Eades and Wormald 1994).

`"greedy_insertion"`

Minimises crossings: rebuilds one side at a time by inserting its elements (heaviest first) at the slot that adds the fewest crossings against the fixed other side, and alternates sides (heuristic compared in Jünger and Mutzel 1997).

`"adjacent"`, `"sifting"`

Minimise crossings by local search from the `barycenter` result (`init`): swap neighbours, or move every element to its best slot (Matuszewski, Schönfeld and Molitor 1999); wraps [`cocross.refine.refine_orders()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.refine_orders.html#cocross.refine.refine_orders). Never worse than the start.

`"exact"`

Minimises crossings exactly where it can: one side is solved as a linear ordering problem (Jünger and Mutzel 1997) by dynamic programming or [`cocross.exact.solve_lop()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.solve_lop.html#cocross.exact.solve_lop), alternating sides until no step helps. When the smaller side has at most `max_brute` (8) elements and the larger at most `max_partner` (24), the global two-sided optimum is found by enumerating the smaller side with a lower bound. One-mode tables: brute force up to 8 elements. Raises `ValueError` when a side exceeds `max_size` (60). `res.info["optimal"]` says whether the global optimum was proved.

`"spectral"`

Atkins, Boman and Hendrickson (1998): rows sorted by the Fiedler vector of the Laplacian of the row similarity `|A||A|^T`, columns by that of `|A|^T|A|` (one-mode: of `|A|+|A|^T`); this recovers a consecutive-ones (banded) or Robinson order exactly when one exists. Done per connected component, the column direction chosen to agree with the rows.

`"ra"`

Reciprocal averaging (Hill 1973): rows and columns sorted by the first non-trivial correspondence-analysis axis of `|A|`, per connected component; rows sit at the weighted mean of their columns’ scores and vice versa.

`"roc"`

Rank order clustering (King 1980) of the binary pattern: rows are sorted by their 0/1 words read across the current column order (largest first), then columns down the rows, until nothing moves. Maximises the top-left concentration of ones.

`"bea"`

Bond energy algorithm (McCormick, Schweitzer and White 1972): maximises the bond energy [`cocross.metrics.bond_energy()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.bond_energy.html#cocross.metrics.bond_energy) by placing one column at a time at the slot of largest gain, rows likewise; `n_init` start elements.

`"olo"`

Average-linkage dendrograms of the rows and of the columns (`metric`, default cosine distance of the absolute profiles; Euclidean distance would group sparse rows by their degree rather than by their neighbours) with the leaf order that maximises the similarity of neighbours (Bar-Joseph, Gifford and Jaakkola 2001; [`scipy.cluster.hierarchy.optimal_leaf_ordering()`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.cluster.hierarchy.optimal_leaf_ordering.html#scipy.cluster.hierarchy.optimal_leaf_ordering)).

`"anneal"`

Simulated annealing on the weighted crossings from the `barycenter` result: adjacent swaps and insertions within `window` slots, sides alternating in `phases`, geometric cooling over `n_steps` moves from `t_start` (by default the median uphill move is accepted with probability one half) down to `t_ratio*t_start`. Returns the best orders visited, so never worse than its start (Kirkpatrick, Gelatt and Vecchi 1983).

`bea` and `olo` order the two sides independently; the column order is reversed when that gives fewer crossings (their own criteria do not change under the reversal).

**one_mode**bool, optional

Rows and columns are the same set and share one order. By default true exactly when the table is square and symmetric.

**weighting**str, optional

A transform of [`cocross.weights.transform_matrix()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.transform_matrix.html#cocross.weights.transform_matrix) (`"log1p"`, `"sqrt"`, `"rank"`, `"binary"`, `"row"`, `"col"`, `"chi2"`, `"residual"`) applied before ordering. The reported crossings are always those of the input table.

**signed**bool, optional

Use the mirror rule for negative links; by default true when the table has negative entries.

**n_init**int, default 8

Starts of the multi-start methods (`barycenter`, `median`, `greedy_insertion`, `bea` and the starts of `adjacent`, `sifting`, `exact`, `anneal`).

**max_iter**int, default 50

Maximum number of sweeps or iterations.

**random_state**int or None

Seed of the random starts and moves.

****method_kw**

Method options: `init` (start: `"spectral"` for the joint normalised-Laplacian start of [`cocross.order.spectral_orders()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.spectral_orders.html#cocross.order.spectral_orders), `"atkins"` for the result of the `spectral` method, `"identity"`, `"random"`, `"degree"`, another method name such as `"ra"`, or a pair of orders), `patience`; `max_rounds` and `budget` (`adjacent`, `sifting`); `max_brute`, `max_partner`, `max_size`, `time_limit` (`exact`); `metric`, `linkage_method` (`olo`); `n_steps`, `t_start`, `t_ratio`, `phases`, `window` (`anneal`).

Returns:

SeriationResult

References

King, J. R. (1980). Machine-component grouping in production flow analysis: an approach using a rank order clustering algorithm. *International Journal of Production Research* 18(2), 213-232. doi:10.1080/00207548008919662

McCormick, W. T., Schweitzer, P. J. and White, T. W. (1972). Problem decomposition and data reorganization by a clustering technique. *Operations Research* 20(5), 993-1009. doi:10.1287/opre.20.5.993

Atkins, J. E., Boman, E. G. and Hendrickson, B. (1998). A spectral algorithm for seriation and the consecutive ones problem. *SIAM Journal on Computing* 28(1), 297-310. doi:10.1137/s0097539795285771

Hill, M. O. (1973). Reciprocal averaging: an eigenvector method of ordination. *Journal of Ecology* 61(1), 237-249. doi:10.2307/2258931

Bar-Joseph, Z., Gifford, D. K. and Jaakkola, T. S. (2001). Fast optimal leaf ordering for hierarchical clustering. *Bioinformatics* 17(suppl. 1), S22-S29. doi:10.1093/bioinformatics/17.suppl_1.s22

Eades, P. and Wormald, N. C. (1994). Edge crossings in drawings of bipartite graphs. *Algorithmica* 11(4), 379-403. doi:10.1007/bf01187020

Jünger, M. and Mutzel, P. (1997). 2-layer straightline crossing minimization: performance of exact and heuristic algorithms. *Journal of Graph Algorithms and Applications* 1(1), 1-25. doi:10.7155/jgaa.00001

Matuszewski, C., Schönfeld, R. and Molitor, P. (1999). Using sifting for k-layer straightline crossing minimization. *Graph Drawing (GD’99)*, LNCS 1731, 217-224. doi:10.1007/3-540-46648-7_22

Kirkpatrick, S., Gelatt, C. D. and Vecchi, M. P. (1983). Optimization by simulated annealing. *Science* 220(4598), 671-680. doi:10.1126/science.220.4598.671

Examples

```
>>> import numpy as np
>>> a = np.array([[0, 1, 1], [1, 0, 0], [0, 1, 1]])
>>> res = seriate(a, "exact")
>>> res.crossings  # the 2 x 2 biclique of rows 0, 2 and columns 1, 2 must cross once
1.0
>>> res.info["optimal"]
True

```

In the book

Explained in [Chapter 5, Ordering a single table](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html); also used in [Chapter 1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html), [Chapter 4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html), [Chapter 6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html), [Chapter 7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html), [Chapter 8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html), [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). Worked examples with parameter studies: [A first look at the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch01a_first_look.html#sphx-glr-auto-examples-book-ch01a-first-look-py), [Counting crossings and checking the heuristics](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04a_counting.html#sphx-glr-auto-examples-book-ch04a-counting-py), [Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html#sphx-glr-auto-examples-book-ch04b-beyond-py), [Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html#sphx-glr-auto-examples-book-ch05a-methods-py), [Weighting a count table before ordering](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html#sphx-glr-auto-examples-book-ch05b-weighting-py), [Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html#sphx-glr-auto-examples-book-ch08a-context-anchor-py), [A benchmark of your own](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch15a_benchmark.html#sphx-glr-auto-examples-book-ch15a-benchmark-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use seriate

!

[Counting crossings and checking the heuristics](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04a_counting.html)

Counting crossings and checking the heuristics

!

[Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html)

Crossings of chains, records and uncertain links

!

[Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html)

Comparing ordering methods on the Southern Women

!

[Weighting a count table before ordering](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html)

Weighting a count table before ordering

!

[A benchmark of your own](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch15a_benchmark.html)

A benchmark of your own
