> Ordering a single table: classical seriation and one-table crossing minimisation. One two-mode table (rows and columns are different sets) or one one-mode table (rows and columns are the same set and share one order) is reordered…

Source: https://complexsystemsintelligence.github.io/cocross/api/seriate.html

# Ordering a single table

Ordering a single table: classical seriation and one-table crossing minimisation.

One two-mode table (rows and columns are different sets) or one one-mode table (rows and columns are the same set and share one order) is reordered so that its structure shows. The methods fall into three families, and they optimise different things:

- **Crossing minimisation** (`barycenter`, `median`, `greedy_insertion`, `adjacent`, `sifting`, `exact`, `anneal`) draws the table as a two-layer graph and reduces the weighted number of crossing links (the objective of the whole package, [`cocross.metrics.crossings()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html#cocross.metrics.crossings)).

- **Spectral and correspondence methods** (`spectral`, `ra`) relax the order to real coordinates: the Fiedler vector of a similarity graph (Atkins, Boman and Hendrickson 1998) or the first axis of correspondence analysis (reciprocal averaging, Hill 1973), and sort them.

- **Neighbour-similarity methods** (`roc`, `bea`, `olo`) put similar rows next to similar rows and similar columns next to similar columns: rank order clustering of the binary table (King 1980), the bond energy algorithm (McCormick, Schweitzer and White 1972) and optimal leaf ordering of a dendrogram (Bar-Joseph, Gifford and Jaakkola 2001). They order the two sides separately, so they find blocks but not necessarily the alignment of the row blocks with the column blocks.

[`seriate()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html#cocross.seriate.seriate) runs one method and returns a [`SeriationResult`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.SeriationResult.html#cocross.seriate.SeriationResult) (orders, crossings, crossing ratio, time, history); [`one_sided()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.one_sided.html#cocross.seriate.one_sided) orders one side against a fixed order of the other; [`compare()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.compare.html#cocross.seriate.compare) runs several methods on the same table and returns a table of crossings, crossing ratio, bond energy, Moran’s I and time. `METHODS` lists the method names with a one-line description.

Signed tables: the crossings are counted with the mirror rule of [`cocross.metrics.crossings()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html#cocross.metrics.crossings) when `signed` is true. `barycenter`, `median`, `adjacent` and `sifting` follow the mirror rule; `identity`, `random`, `degree`, `spectral`, `ra`, `roc`, `bea` and `olo` order the absolute values; `greedy_insertion`, `exact` and `anneal` refuse negative links when `signed` is true (their pairwise cost is not defined for a mirrored free layer).

Fifteen ways to order one two-mode or one-mode table: crossing minimisation (barycentre, median, insertion, local search, exact, annealing), spectral and correspondence orders, and neighbour-similarity methods (rank order clustering, bond energy, optimal leaf ordering), with a side-by-side comparison.

## Classes

| [`SeriationResult`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.SeriationResult.html#cocross.seriate.SeriationResult)(row_order, col_order, ...[, ...]) | Orders of one table found by [`seriate()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html#cocross.seriate.seriate). |
|---|---|

## Functions

| [`seriate`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html#cocross.seriate.seriate)(matrix[, method, one_mode, ...]) | Order the rows and columns of one table. |
|---|---|
| [`one_sided`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.one_sided.html#cocross.seriate.one_sided)(matrix, fixed_order[, method, ...]) | Order one side of a table while the other side keeps a fixed order. |
| [`compare`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.compare.html#cocross.seriate.compare)(matrix[, methods, one_mode, ...]) | Run several seriation methods on one table and tabulate their quality. |

## Constants

`METHODS`

Names and one-line descriptions.

| `identity` | keep the input order |
|---|---|
| `random` | a uniformly random permutation, the baseline every method must beat |
| `degree` | sort rows and columns by weighted degree, heaviest first |
| `barycenter` | alternate weighted barycentres of the other side, multi-start |
| `median` | alternate weighted medians of the other side (Eades and Wormald 1994) |
| `greedy_insertion` | insert elements one by one where they add the fewest crossings, alternating sides |
| `adjacent` | barycentre start, then swap neighbours while the crossings fall |
| `sifting` | barycentre start, then move every element to its best slot (Matuszewski et al. 1999) |
| `exact` | exact one-sided linear-ordering steps; the global optimum on tiny tables |
| `spectral` | Fiedler vectors of the row and column similarity graphs (Atkins et al. 1998) |
| `ra` | reciprocal averaging, the first correspondence-analysis axis (Hill 1973) |
| `roc` | rank order clustering of the binarised table (King 1980) |
| `bea` | bond energy algorithm, greedy placement maximising neighbour products (McCormick et al. 1972) |
| `olo` | average-linkage dendrograms with optimal leaf ordering (Bar-Joseph et al. 2001) |
| `anneal` | simulated annealing on the weighted crossings with swaps and insertions |
