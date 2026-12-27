> One table drawn from a classical kind of bipartite graph. In the planted order every kind has a typical look: k diagonal blocks, a link inside a block with probability density (default 0.7): groups of rows using groups of columns;

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.bipartite_pattern.html

# cocross.datasets.bipartite_pattern

cocross.datasets.bipartite_pattern(*kind*, *n_rows=30*, *n_cols=40*, ***, *k=4*, *noise=0.0*, *weights='binary'*, *random_state=0*, *shuffle=True*, *density=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/datasets.html#bipartite_pattern)

One table drawn from a classical kind of bipartite graph.

In the planted order every kind has a typical look:

`"blocks"`

`k` diagonal blocks, a link inside a block with probability `density` (default 0.7): groups of rows using groups of columns;

`"biclique"`

`k` disjoint complete bicliques (blocks with every link present); the crossings inside a block cannot be avoided, none between blocks;

`"complete"`

every row linked to every column: all orders are equally good;

`"nested"`

the rows’ neighbourhoods are nested (an ordered staircase in the upper-left corner), as in ecological networks; `density` (default 0.5) is the share of ones;

`"banded"`

a band of half-width `1/(2k)` (in scaled positions) along the diagonal: a continuous gradient, no groups;

`"staircase"`

every row holds one run of consecutive columns, with starts and ends that never go back (the consecutive-ones property);

`"checkerboard"`

`kxk` groups, block `(a,b)` dense when `a+b` is even: it is two block-diagonal groups in disguise (`truth["block_orders"]`);

`"random"`

independent links with probability `density` (default 0.2): nothing to find;

`"powerlaw"`

Chung-Lu style links between rows and columns with power-law degrees (exponent about 2.5), share of ones `density` (default 0.15): hubs and a long tail;

`"robinson"`

a one-mode symmetric matrix (`n_cols` is ignored) whose values fall away from the diagonal (points on a line, linked when closer than `1/k`), the shape of Robinson (1951, doi:10.2307/276978) that seriation looks for.

Parameters:

**kind**str

One of `PATTERN_KINDS`.

**n_rows, n_cols**int, default 30, 40

Table size (`robinson` is `n_rowsxn_rows`).

**k**int, default 4

Number of groups (blocks, bicliques, checkerboard), or the band and neighbourhood scale (banded, staircase, robinson); also the number of label groups of the other kinds.

**noise**float, default 0.0

Every entry is flipped (link removed or added) with this probability (symmetric pairs together for `robinson`).

**weights**{“binary”, “counts”, “lognormal”}, default “binary”

Link weights; links of the pattern are heavier than noise links, and for `banded` and `robinson` the weights also fall away from the diagonal.

**random_state**int, optional, default 0

Seed.

**shuffle**bool, default True

Present rows and columns in a random order (the same one for `robinson`).

**density**float, optional

Link probability where the kind has one (see above).

Returns:

**matrix**ndarray of shape (n_rows, n_cols)

**truth**dict

`row_order` and `col_order` (the planted orders, so `matrix[np.ix_(row_order,col_order)]` is the pattern), `row_labels` and `col_labels` (planted group of every row and column, as presented), the same as `orders` and `labels` dicts with keys `"row"` and `"col"`, `planted_crossings` (weighted crossings of the planted orders), `kind`, `one_mode`, `params`; `block_orders` for `checkerboard`.

Examples

```
>>> m, truth = bipartite_pattern("blocks", 12, 16, k=3, random_state=0)
>>> m.shape, truth["kind"], sorted(set(truth["row_labels"].tolist()))
((12, 16), 'blocks', [0, 1, 2])

```

In the book

Explained in [Chapter 3, Bipartite and multipartite graphs](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html); also used in [Chapter 4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html), [Chapter 5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html), [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). Worked examples with parameter studies: [Structured block matrices of generated schemas](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch03a_structured_matrices.html#sphx-glr-auto-examples-book-ch03a-structured-matrices-py), [Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html#sphx-glr-auto-examples-book-ch04b-beyond-py), [Weighting a count table before ordering](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html#sphx-glr-auto-examples-book-ch05b-weighting-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use bipartite_pattern

!

[Structured block matrices of generated schemas](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch03a_structured_matrices.html)

Structured block matrices of generated schemas

!

[Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html)

Crossings of chains, records and uncertain links

!

[Weighting a count table before ordering](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html)

Weighting a count table before ordering
