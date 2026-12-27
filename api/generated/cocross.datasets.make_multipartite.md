> Aligned blocks planted on any schema graph (a multipartite graph). Every set is cut into k blocks and block b of a set is linked to block b of every neighbouring set, so one order per set shows all relations as block diagonal at…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_multipartite.html

# cocross.datasets.make_multipartite

cocross.datasets.make_multipartite(*schema_spec*, ***, *k=3*, *density=0.5*, *noise=0.05*, *random_state=0*, *shuffle=True*, *sizes=20*, *weights='binary'*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/datasets.html#make_multipartite)

Aligned blocks planted on any schema graph (a multipartite graph).

Every set is cut into `k` blocks and block `b` of a set is linked to block `b` of every neighbouring set, so one order per set shows all relations as block diagonal at once. The schema graph is given as a list of edges or as a networkx graph; an edge from a set to itself is a one-mode relation (a symmetric design structure matrix), repeated edges are parallel relations.

Parameters:

**schema_spec**list of (source, target) or (source, target, name), or networkx.Graph

The relations. Nodes of a networkx graph may carry a `size` and edges a `name`; a MultiGraph gives parallel relations.

**k**int, default 3

Number of planted blocks in every set.

**density, noise**float, default 0.5, 0.05

Link probabilities inside and outside the blocks.

**random_state**int, optional, default 0

**shuffle**bool, default True

Present the elements in a random order.

**sizes**int or dict of str to int, default 20

Size of every set (a dict may leave sets out: 20).

**weights**{“binary”, “counts”, “lognormal”}, default “binary”

Returns:

**schema**Schema

**truth**dict

`labels`, `orders`, `cells`, `n_blocks`, `edges` and `params` as for the other generators.

Examples

```
>>> s, truth = make_multipartite([("author", "paper"), ("paper", "concept"), ("paper", "paper")],
...                              sizes={"author": 12, "paper": 15, "concept": 9}, random_state=0)
>>> [r.name for r in s.relations], s.relations[2].one_mode
(['author-paper', 'paper-concept', 'paper-paper'], True)

```

In the book

Explained in [Chapter 3, Bipartite and multipartite graphs](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html); also used in [Chapter 12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html). Worked examples with parameter studies: [Structured block matrices of generated schemas](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch03a_structured_matrices.html#sphx-glr-auto-examples-book-ch03a-structured-matrices-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use make_multipartite

!

[Structured block matrices of generated schemas](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch03a_structured_matrices.html)

Structured block matrices of generated schemas
