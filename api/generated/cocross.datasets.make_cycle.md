> A cyclic schema whose last relation links back to the first set. With twist=True the closing relation links block b to block k - 1 - b: the blocks still exist, but no set of orders makes every relation block diagonal at once (a…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cycle.html

# cocross.datasets.make_cycle

cocross.datasets.make_cycle(*sizes=(30,40,30,40)*, *n_blocks=4*, *density=0.6*, *noise=0.05*, *weights='binary'*, *twist=False*, *shuffle=True*, *random_state=None*, *names=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/datasets.html#make_cycle)

A cyclic schema whose last relation links back to the first set.

With `twist=True` the closing relation links block `b` to block `k-1-b`: the blocks still exist, but no set of orders makes every relation block diagonal at once (a frustrated cycle). The best one can do is to let one relation show an anti-diagonal.

Parameters:

**sizes**sequence of int, default (30, 40, 30, 40)

At least three sets.

**n_blocks**int, default 4

**density, noise**float

**weights**{“binary”, “counts”, “lognormal”}, default “binary”

**twist**bool, default False

Reverse the block mapping of the closing relation.

**shuffle**bool, default True

**random_state**int, optional

**names**sequence of str, optional

Returns:

**schema**Schema

**truth**dict

Also `"frustrated"` (the value of `twist`).

Examples

```
>>> s, truth = make_cycle((10, 10, 10), n_blocks=2, random_state=0)
>>> s.kind()
'cycle'

```

In the book

Explained in [Chapter 6, Co-ordering many tables](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html); also used in [Chapter 3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html). Worked examples with parameter studies: [Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html#sphx-glr-auto-examples-book-ch06b-chain-cycle-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use make_cycle

!

[Cyclic schemas: when the tables close a loop](https://complexsystemsintelligence.github.io/cocross/auto_examples/05_cyclic_schema.html)

Cyclic schemas: when the tables close a loop

!

[Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html)

Co-ordering chains and cycles
