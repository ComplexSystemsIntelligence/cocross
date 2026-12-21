> Overlapping blocks: neighbouring blocks share some rows and columns. In the planted order every block is an interval of rows and of columns;

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_overlapping.html

# cocross.datasets.make_overlapping

cocross.datasets.make_overlapping(*n_rows=60*, *n_cols=40*, *n_blocks=4*, *overlap=0.25*, *density=0.7*, *noise=0.03*, *weights='binary'*, *shuffle=True*, *random_state=None*, *names=('row','col')*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/datasets.html#make_overlapping)

Overlapping blocks: neighbouring blocks share some rows and columns.

In the planted order every block is an interval of rows and of columns; consecutive intervals overlap by `overlap` times the block size, so the elements in an overlap belong to two blocks. A row and a column are linked with probability `density` when they share a block.

Parameters:

**n_rows, n_cols**int

**n_blocks**int, default 4

**overlap**float, default 0.25

Overlap of consecutive blocks, as a share of the block size.

**density, noise**float

**weights**{“binary”, “counts”, “lognormal”}, default “binary”

**shuffle**bool, default True

**random_state**int, optional

**names**(str, str), default (“row”, “col”)

Returns:

**schema**Schema

**truth**dict

`blocks` is a list of `{set:indices}` dicts (the format of [`cocross.io.from_blockclust()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_blockclust.html#cocross.io.from_blockclust)); `membership` holds a boolean matrix (elements x blocks) per set; `labels` holds the first block of every element.

Examples

```
>>> s, truth = make_overlapping(30, 20, 3, random_state=0)
>>> len(truth["blocks"])
3

```

In the book

Explained in [Chapter 3, Bipartite and multipartite graphs](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html); also used in [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
