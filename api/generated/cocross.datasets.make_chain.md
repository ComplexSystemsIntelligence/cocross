> A chain schema A - B - C -... with aligned blocks. A chain is the shape of a bill of materials (product, module, part, material) or of traceability (requirement, function, component, test).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_chain.html

# cocross.datasets.make_chain

cocross.datasets.make_chain(*sizes=(40,50,30,40)*, *n_blocks=4*, *density=0.6*, *noise=0.05*, *weights='binary'*, *shuffle=True*, *random_state=None*, *names=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/datasets.html#make_chain)

A chain schema `A-B-C-...` with aligned blocks.

A chain is the shape of a bill of materials (product, module, part, material) or of traceability (requirement, function, component, test).

Parameters:

**sizes**sequence of int, default (40, 50, 30, 40)

Set sizes along the chain.

**n_blocks**int, default 4

**density, noise**float

Link probabilities inside and outside the blocks.

**weights**{“binary”, “counts”, “lognormal”}, default “binary”

**shuffle**bool, default True

**random_state**int, optional

**names**sequence of str, optional

Set names; default `"A"`, `"B"`, …

Returns:

**schema**Schema

**truth**dict

Examples

```
>>> s, truth = make_chain((10, 12, 8, 6), n_blocks=2, random_state=1)
>>> s.kind()
'chain'

```

In the book

Explained in [Chapter 6, Co-ordering many tables](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html); also used in [Chapter 3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html), [Chapter 4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html), [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). Worked examples with parameter studies: [Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html#sphx-glr-auto-examples-book-ch04b-beyond-py), [Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html#sphx-glr-auto-examples-book-ch06b-chain-cycle-py), [A benchmark of your own](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch15a_benchmark.html#sphx-glr-auto-examples-book-ch15a-benchmark-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use make_chain

!

[Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html)

Crossings of chains, records and uncertain links

!

[Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html)

Co-ordering chains and cycles

!

[A benchmark of your own](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch15a_benchmark.html)

A benchmark of your own
