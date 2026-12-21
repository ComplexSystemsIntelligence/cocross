> A signed relation: attraction inside the blocks, repulsion between opposite blocks. Row block b has positive links to column block b and negative links to the opposite block k - 1 - b.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_signed.html

# cocross.datasets.make_signed

cocross.datasets.make_signed(*n_rows=40*, *n_cols=30*, *n_blocks=3*, *density=0.5*, *noise=0.03*, *negative=0.6*, *one_mode=False*, *weights='binary'*, *shuffle=True*, *random_state=None*, *names=('row','col')*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/datasets.html#make_signed)

A signed relation: attraction inside the blocks, repulsion between opposite blocks.

Row block `b` has positive links to column block `b` and negative links to the opposite block `k-1-b`. Under the mirror rule of cocross a negative link pulls an element to the mirrored position of its partner, so both kinds of links agree with the planted order.

Parameters:

**n_rows, n_cols**int

Set sizes (`n_cols` is ignored when `one_mode`).

**n_blocks**int, default 3

**density, noise**float

Probabilities of positive links inside and of noise links outside the blocks; noise links get a random sign.

**negative**float, default 0.6

Probability of a negative link between opposite blocks, relative to `density`.

**one_mode**bool, default False

A symmetric one-mode relation (a QFD roof, SDG interactions).

**weights**{“binary”, “counts”, “lognormal”}, default “binary”

Magnitudes of the links.

**shuffle**bool, default True

**random_state**int, optional

**names**(str, str), default (“row”, “col”)

Set names; only the first is used when `one_mode`.

Returns:

**schema**Schema

**truth**dict

Also `"n_negative"` (number of negative entries).

Examples

```
>>> s, truth = make_signed(20, 15, random_state=0)
>>> s.relations[0].signed
True

```

In the book

Explained in [Chapter 3, Bipartite and multipartite graphs](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html); also used in [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use make_signed

!

[Signed relations: attraction, repulsion and the mirror rule](https://complexsystemsintelligence.github.io/cocross/auto_examples/03_signed_relations.html)

Signed relations: attraction, repulsion and the mirror rule
