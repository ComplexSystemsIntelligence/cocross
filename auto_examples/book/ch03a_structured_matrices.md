> This example generates multipartite graphs of three shapes, a star, a chain and a cycle, writes each as a supra-adjacency (block) matrix, checks that the pattern of non-zero blocks is the adjacency matrix of the schema graph…

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch03a_structured_matrices.html

# Structured block matrices of generated schemas

This example generates multipartite graphs of three shapes, a star, a chain and a cycle, writes each as a supra-adjacency (block) matrix, checks that the pattern of non-zero blocks is the adjacency matrix of the schema graph, co-orders the schemas and measures how well the planted groups are recovered as the noise grows. It ends with the permutation by groups that turns a co-ordered block matrix into a block-diagonal one.

In the book

This page is a worked example of [Chapter 3 of the book](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html), *Bipartite and multipartite graphs*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#worked-ch03a) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). Every function used below links to its page in the API reference.

## Three schemas from one generator

`make_multipartite` takes the schema as a list of edges between set names and plants `k` groups that are aligned across all sets. The same call gives a star, a chain or a cycle; a loop would add a one-mode table.

```Python
import numpy as np

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), datasets, viz
from cocross.datasets import [block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)

[SPECS](https://docs.python.org/3/builtins/stdtypes.html#dict) = {
    "star": [("A", "B"), ("A", "C"), ("A", "D")],
    "chain": [("A", "B"), ("B", "C"), ("C", "D")],
    "cycle": [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A")],
}
[schemas](https://docs.python.org/3/builtins/stdtypes.html#dict) = {}
for [name](https://docs.python.org/3/builtins/stdtypes.html#str), [spec](https://docs.python.org/3/builtins/stdtypes.html#list) in [SPECS](https://docs.python.org/3/builtins/stdtypes.html#dict).items():
    [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [datasets.make_multipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_multipartite.html#cocross.datasets.make_multipartite)(
        [spec](https://docs.python.org/3/builtins/stdtypes.html#list), k=3, [sizes](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)=15, density=0.6, [noise](https://docs.python.org/3/builtins/functions.html#float)=0.03, random_state=1
    )
    [schemas](https://docs.python.org/3/builtins/stdtypes.html#dict)[[name](https://docs.python.org/3/builtins/stdtypes.html#str)] = ([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict))
    print(
        f"{[name](https://docs.python.org/3/builtins/stdtypes.html#str):6s} kind={[s.kind](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.kind)():6s}",
        {k: v.n for k, v in [s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict).items()},
    )

```

```
star   kind=star   {'A': 15, 'B': 15, 'C': 15, 'D': 15}
chain  kind=chain  {'A': 15, 'B': 15, 'C': 15, 'D': 15}
cycle  kind=cycle  {'A': 15, 'B': 15, 'C': 15, 'D': 15}

```

## The block pattern is the schema graph

`Schema.block_matrix` returns the sparse supra-adjacency matrix and the offsets of the sets. Summing the links of every block gives a small matrix, one entry per pair of sets: its non-zero pattern is the adjacency matrix of the schema graph, an arrowhead for the star, a tridiagonal matrix for the chain and a band with two corners for the cycle.

```Python
for [name](https://docs.python.org/3/builtins/stdtypes.html#str), ([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)) in [schemas](https://docs.python.org/3/builtins/stdtypes.html#dict).items():
    [B](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix), [off](https://docs.python.org/3/builtins/stdtypes.html#dict) = [s.block_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.block_matrix)()
    [sets](https://docs.python.org/3/builtins/stdtypes.html#list) = list([off](https://docs.python.org/3/builtins/stdtypes.html#dict))
    [pattern](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.zeros](https://numpy.org/doc/stable/reference/generated/numpy.zeros.html#numpy.zeros)((len([sets](https://docs.python.org/3/builtins/stdtypes.html#list)), len([sets](https://docs.python.org/3/builtins/stdtypes.html#list))), dtype=int)
    for [p](https://docs.python.org/3/builtins/functions.html#int), [a](https://docs.python.org/3/builtins/stdtypes.html#str) in enumerate([sets](https://docs.python.org/3/builtins/stdtypes.html#list)):
        for [q](https://docs.python.org/3/builtins/functions.html#int), [b](https://docs.python.org/3/builtins/stdtypes.html#str) in enumerate([sets](https://docs.python.org/3/builtins/stdtypes.html#list)):
            [block](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix) = [B](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix)[[off](https://docs.python.org/3/builtins/stdtypes.html#dict)[[a](https://docs.python.org/3/builtins/stdtypes.html#str)][0] : [off](https://docs.python.org/3/builtins/stdtypes.html#dict)[[a](https://docs.python.org/3/builtins/stdtypes.html#str)][1], [off](https://docs.python.org/3/builtins/stdtypes.html#dict)[[b](https://docs.python.org/3/builtins/stdtypes.html#str)][0] : [off](https://docs.python.org/3/builtins/stdtypes.html#dict)[[b](https://docs.python.org/3/builtins/stdtypes.html#str)][1]]
            [pattern](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[p](https://docs.python.org/3/builtins/functions.html#int), [q](https://docs.python.org/3/builtins/functions.html#int)] = int([block.nnz](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.nnz.html#scipy.sparse.csr_matrix.nnz) > 0)
    print([name](https://docs.python.org/3/builtins/stdtypes.html#str), [B.shape](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.shape.html#scipy.sparse.csr_matrix.shape), "non-zeros:", [B.nnz](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.nnz.html#scipy.sparse.csr_matrix.nnz))
    print([pattern](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))

```

```
star (60, 60) non-zeros: 302
[[0 1 1 1]
 [1 0 0 0]
 [1 0 0 0]
 [1 0 0 0]]
chain (60, 60) non-zeros: 296
[[0 1 0 0]
 [1 0 1 0]
 [0 1 0 1]
 [0 0 1 0]]
cycle (60, 60) non-zeros: 392
[[0 1 0 1]
 [1 0 1 0]
 [0 1 0 1]
 [1 0 1 0]]

```

## Co-ordering is a block-diagonal permutation

A fitted model gives one order per set. Passing it to `block_matrix` permutes every block by the orders of its two sets; the number of links and the block pattern do not change, only the positions inside blocks.

```Python
[s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [schemas](https://docs.python.org/3/builtins/stdtypes.html#dict)["chain"]
[model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
[B0](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix), [off](https://docs.python.org/3/builtins/stdtypes.html#dict) = [s.block_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.block_matrix)()
[B1](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix), [_](https://docs.python.org/3/builtins/stdtypes.html#dict) = [s.block_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.block_matrix)(orders=[model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross))
print(
    "same links:",
    [B0.nnz](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.nnz.html#scipy.sparse.csr_matrix.nnz) == [B1.nnz](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.nnz.html#scipy.sparse.csr_matrix.nnz),
    " same total:",
    [B0.sum](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.sum.html#scipy.sparse.csr_matrix.sum)() == [B1.sum](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.sum.html#scipy.sparse.csr_matrix.sum)(),
)
for [name](https://docs.python.org/3/builtins/stdtypes.html#str) in [s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict):
    [contig](https://docs.python.org/3/builtins/functions.html#float) = [block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)(
        [model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)[[name](https://docs.python.org/3/builtins/stdtypes.html#str)], [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"][[name](https://docs.python.org/3/builtins/stdtypes.html#str)]
    )
    print(f"  {[name](https://docs.python.org/3/builtins/stdtypes.html#str)}: contiguity {[contig](https://docs.python.org/3/builtins/functions.html#float):.2f}")

```

```
same links: True  same total: True
  A: contiguity 1.00
  B: contiguity 1.00
  C: contiguity 1.00
  D: contiguity 1.00

```

## The co-ordered chain as a picture

`viz.block_matrix` draws the matrix with every set on both axes. The planted groups appear as a staircase in every filled block.

Block matrix of the co-ordered chain schema; every set is in its found order on both axes and the empty blocks are grey.

```Python
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.block_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.block_matrix.html#cocross.viz.block_matrix)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), title=" ", figsize=(4.4, 4.3))

```

!

## A parameter study: noise

The generator adds a share of flipped entries. For each shape and noise level the table gives the mean block contiguity over the four sets (1 means every planted group is one run) and the total crossing ratio of the found orders, averaged over three data sets.

```Python
def study([spec](https://docs.python.org/3/builtins/stdtypes.html#list), [noise](https://docs.python.org/3/builtins/functions.html#float), seed):
    """Mean contiguity and crossing ratio of one generated schema."""
    [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [datasets.make_multipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_multipartite.html#cocross.datasets.make_multipartite)(
        [spec](https://docs.python.org/3/builtins/stdtypes.html#list), k=3, [sizes](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)=15, density=0.6, [noise](https://docs.python.org/3/builtins/functions.html#float)=[noise](https://docs.python.org/3/builtins/functions.html#float), random_state=seed
    )
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=seed).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    lab = [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"]
    [con](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64) = [[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)([m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)[k], lab[k]) for k in [s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)]
    return [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([con](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64)), [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(list([m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross).crossing_ratios_.values()))

print(f"{'noise':>5s} " + " ".join(f"{n:>13s}" for n in [SPECS](https://docs.python.org/3/builtins/stdtypes.html#dict)))
for [noise](https://docs.python.org/3/builtins/functions.html#float) in (0.0, 0.03, 0.06, 0.1, 0.15):
    [row](https://docs.python.org/3/builtins/stdtypes.html#list) = 
    for [spec](https://docs.python.org/3/builtins/stdtypes.html#list) in [SPECS](https://docs.python.org/3/builtins/stdtypes.html#dict).values():
        [res](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([study([spec](https://docs.python.org/3/builtins/stdtypes.html#list), [noise](https://docs.python.org/3/builtins/functions.html#float), seed) for seed in range(3)])
        [con](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64), [ratio](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64) = [res](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).mean(axis=0)
        [row](https://docs.python.org/3/builtins/stdtypes.html#list).append(f"{[con](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64):5.2f} / {[ratio](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64):4.2f}")
    print(f"{[noise](https://docs.python.org/3/builtins/functions.html#float):5.2f} " + " ".join(f"{x:>13s}" for x in [row](https://docs.python.org/3/builtins/stdtypes.html#list)))

```

```
noise          star         chain         cycle
 0.00   1.00 / 0.13   1.00 / 0.13   1.00 / 0.15
 0.03   0.96 / 0.18   1.00 / 0.21   1.00 / 0.23
 0.06   0.74 / 0.27   0.85 / 0.26   0.96 / 0.29
 0.10   0.74 / 0.36   0.76 / 0.37   0.87 / 0.38
 0.15   0.40 / 0.47   0.52 / 0.47   0.54 / 0.48

```

Without noise every group is recovered in all three shapes. With noise the contiguity falls faster than the crossing ratio rises: the orders stay good in the sense of crossings, but groups are split at their borders. [Chapter 6 of the book](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html) returns to this with a cell-preserving variant.

## Sorting by group instead of by set

A permutation that ignores the sets and sorts all rows and columns by planted group turns the block matrix into a block-diagonal one: each diagonal square holds the elements of one group from every set. The share of links inside the squares measures how separate the groups are.

```Python
[s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [schemas](https://docs.python.org/3/builtins/stdtypes.html#dict)["cycle"]
[m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
[B](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix), [off](https://docs.python.org/3/builtins/stdtypes.html#dict) = [s.block_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.block_matrix)(orders=[m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross))
[labels](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.concatenate](https://numpy.org/doc/stable/reference/generated/numpy.concatenate.html#numpy.concatenate)(
    [[np.asarray](https://numpy.org/doc/stable/reference/generated/numpy.asarray.html#numpy.asarray)([truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"][k])[[m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)[k]] for k in [off](https://docs.python.org/3/builtins/stdtypes.html#dict)]
)
[perm](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)([labels](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), kind="stable")
[D](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [B](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix)[[perm](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)][:, [perm](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)].toarray()
[same](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [labels](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[perm](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)][:, None] == [labels](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[perm](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)][None, :]
[inside](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64) = [D](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[same](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)].sum() / [D](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).sum()
print(f"links inside the group squares: {[inside](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64):.3f}")
[sizes](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.bincount](https://numpy.org/doc/stable/reference/generated/numpy.bincount.html#numpy.bincount)([labels](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
print("group sizes across all sets:", [sizes](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).tolist())

```

```
links inside the group squares: 0.934
group sizes across all sets: [20, 20, 20]

```

## When the order inside the groups matters

Contiguity is the right yardstick for blocks, whose inner order is arbitrary. For a band the whole order is the structure, and `order_agreement` compares a found order with the planted one by the absolute Kendall correlation (1 means equal or reversed).

```Python
from cocross import [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)
from cocross.datasets import [order_agreement](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.order_agreement.html#cocross.datasets.order_agreement)

for [noise](https://docs.python.org/3/builtins/functions.html#float) in (0.0, 0.05, 0.1):
    [w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [t](https://docs.python.org/3/builtins/stdtypes.html#dict) = [datasets.bipartite_pattern](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.bipartite_pattern.html#cocross.datasets.bipartite_pattern)("banded", 30, 40, [noise](https://docs.python.org/3/builtins/functions.html#float)=[noise](https://docs.python.org/3/builtins/functions.html#float))
    [band](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)()
    [band.add_relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_relation)("rows", "cols", [w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([band](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    [agree](https://docs.python.org/3/builtins/functions.html#float) = [order_agreement](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.order_agreement.html#cocross.datasets.order_agreement)([m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["rows"], [t](https://docs.python.org/3/builtins/stdtypes.html#dict)["row_order"])
    print(f"noise {[noise](https://docs.python.org/3/builtins/functions.html#float):4.2f}: row order agreement {[agree](https://docs.python.org/3/builtins/functions.html#float):.3f}")

```

```
noise 0.00: row order agreement 1.000
noise 0.05: row order agreement 0.862
noise 0.10: row order agreement 0.720

```

## What to do next

The planted labels are unknown in real data; [Chapter 9 of the book](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html) cuts the orders into cells and recovers such groups from the co-ordered matrix alone.

```Python
print("sets:", list([off](https://docs.python.org/3/builtins/stdtypes.html#dict)), " elements:", [B.shape](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.shape.html#scipy.sparse.csr_matrix.shape)[0])

```

```
sets: ['A', 'B', 'C', 'D']  elements: 60

```

**Total running time of the script:** (0 minutes 12.555 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
