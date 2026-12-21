> This example counts the kinds of crossings of Chapter 4 of the book that go beyond one table: the crossings of every relation of a chain and their weighted sum, the crossings of the paths that run through the chain, the crossings…

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html

# Crossings of chains, records and uncertain links

This example counts the kinds of crossings of [Chapter 4 of the book](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html) that go beyond one table: the crossings of every relation of a chain and their weighted sum, the crossings of the paths that run through the chain, the crossings of records drawn as polylines across parallel axes, and the expected crossings of links that exist only with a probability. Each part ends with a small parameter study.

In the book

This page is a worked example of [Chapter 4 of the book](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html), *Crossings and barycentric coordinates*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#worked-ch04b) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). The chapter’s other worked example: [Counting crossings and checking the heuristics](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04a_counting.html#sphx-glr-auto-examples-book-ch04a-counting-py). Every function used below links to its page in the API reference.

## A chain of three sets

A generated chain supplier - part - product with three aligned blocks, as in a small bill of materials. The rows of every table are shuffled, so the identity orders carry no information.

```Python
import numpy as np
import pandas as pd

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), context, datasets, metrics, seriate

[names](https://docs.python.org/3/builtins/stdtypes.html#list) = ["supplier", "part", "product"]
[s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [datasets.make_chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_chain.html#cocross.datasets.make_chain)(
    (12, 15, 10), n_blocks=3, random_state=1, [names](https://docs.python.org/3/builtins/stdtypes.html#list)=[names](https://docs.python.org/3/builtins/stdtypes.html#list)
)
for [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) in [s.relations](https://docs.python.org/3/builtins/stdtypes.html#list):
    print([r.name](https://docs.python.org/3/builtins/stdtypes.html#str), [r.matrix.shape](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.shape.html#scipy.sparse.csr_matrix.shape), [r.matrix.nnz](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.nnz.html#scipy.sparse.csr_matrix.nnz), "links")

```

```
supplier-part (12, 15) 36 links
part-product (15, 10) 39 links

```

## Relation crossings and the objective

`relation_crossings` counts one relation under a dict of orders, with `normalized=True` its crossing ratio; `total_objective` adds the ratios (or, with `normalized=False`, the raw counts).

```Python
[identity](https://docs.python.org/3/builtins/stdtypes.html#dict) = {n: [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)([s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)[n].n) for n in [names](https://docs.python.org/3/builtins/stdtypes.html#list)}
[fitted](https://docs.python.org/3/builtins/stdtypes.html#dict) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)).orders_
[rows](https://docs.python.org/3/builtins/stdtypes.html#list) = 
for [label](https://docs.python.org/3/builtins/stdtypes.html#str), [orders](https://docs.python.org/3/builtins/stdtypes.html#dict) in (("identity", [identity](https://docs.python.org/3/builtins/stdtypes.html#dict)), ("co-ordered", [fitted](https://docs.python.org/3/builtins/stdtypes.html#dict))):
    for [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) in [s.relations](https://docs.python.org/3/builtins/stdtypes.html#list):
        [c](https://docs.python.org/3/builtins/functions.html#float) = [metrics.relation_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.relation_crossings.html#cocross.metrics.relation_crossings)([r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation), [orders](https://docs.python.org/3/builtins/stdtypes.html#dict))
        [q](https://docs.python.org/3/builtins/functions.html#float) = [metrics.relation_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.relation_crossings.html#cocross.metrics.relation_crossings)([r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation), [orders](https://docs.python.org/3/builtins/stdtypes.html#dict), normalized=True)
        [rows](https://docs.python.org/3/builtins/stdtypes.html#list).append([[label](https://docs.python.org/3/builtins/stdtypes.html#str), [r.name](https://docs.python.org/3/builtins/stdtypes.html#str), [c](https://docs.python.org/3/builtins/functions.html#float), [q](https://docs.python.org/3/builtins/functions.html#float)])
    [total](https://docs.python.org/3/builtins/functions.html#float) = [metrics.total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html#cocross.metrics.total_objective)([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [orders](https://docs.python.org/3/builtins/stdtypes.html#dict))
    [raw](https://docs.python.org/3/builtins/functions.html#float) = [metrics.total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html#cocross.metrics.total_objective)([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [orders](https://docs.python.org/3/builtins/stdtypes.html#dict), normalized=False)
    [rows](https://docs.python.org/3/builtins/stdtypes.html#list).append([[label](https://docs.python.org/3/builtins/stdtypes.html#str), "objective", [raw](https://docs.python.org/3/builtins/functions.html#float), [total](https://docs.python.org/3/builtins/functions.html#float)])
[cols](https://docs.python.org/3/builtins/stdtypes.html#list) = ["orders", "relation", "crossings", "ratio"]
print([pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)([rows](https://docs.python.org/3/builtins/stdtypes.html#list), columns=[cols](https://docs.python.org/3/builtins/stdtypes.html#list)).round(3).to_string(index=False))

```

```
    orders      relation  crossings  ratio
  identity supplier-part      319.0  1.154
  identity  part-product      313.0  0.986
  identity     objective      632.0  2.140
co-ordered supplier-part       76.0  0.275
co-ordered  part-product       65.0  0.205
co-ordered     objective      141.0  0.480

```

## Paths through the chain

Every supplier reaches products through parts. A path crossing counts a pair of supplier-part-product walks whose polylines cross; a link that carries many walks counts once per walk. The table compares the path crossings with the plain sum of the relation crossings for the identity orders, for random orders and for the co-ordered ones.

```Python
[rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.Generator) = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(0)
[random_orders](https://docs.python.org/3/builtins/stdtypes.html#dict) = {n: [rng.permutation](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.permutation.html#numpy.random.Generator.permutation)([s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)[n].n) for n in [names](https://docs.python.org/3/builtins/stdtypes.html#list)}
[rows](https://docs.python.org/3/builtins/stdtypes.html#list) = 
for [label](https://docs.python.org/3/builtins/stdtypes.html#str), [orders](https://docs.python.org/3/builtins/stdtypes.html#dict) in (
    ("identity", [identity](https://docs.python.org/3/builtins/stdtypes.html#dict)),
    ("random", [random_orders](https://docs.python.org/3/builtins/stdtypes.html#dict)),
    ("co-ordered", [fitted](https://docs.python.org/3/builtins/stdtypes.html#dict)),
):
    [rel](https://docs.python.org/3/builtins/functions.html#float) = sum(
        [metrics.relation_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.relation_crossings.html#cocross.metrics.relation_crossings)([r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation), [orders](https://docs.python.org/3/builtins/stdtypes.html#dict)) for [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) in [s.relations](https://docs.python.org/3/builtins/stdtypes.html#list)
    )
    [path](https://docs.python.org/3/builtins/functions.html#float) = [metrics.path_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.path_crossings.html#cocross.metrics.path_crossings)([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [orders](https://docs.python.org/3/builtins/stdtypes.html#dict), [names](https://docs.python.org/3/builtins/stdtypes.html#list))
    [rows](https://docs.python.org/3/builtins/stdtypes.html#list).append([[label](https://docs.python.org/3/builtins/stdtypes.html#str), [rel](https://docs.python.org/3/builtins/functions.html#float), [path](https://docs.python.org/3/builtins/functions.html#float), [path](https://docs.python.org/3/builtins/functions.html#float) / [rel](https://docs.python.org/3/builtins/functions.html#float)])
[cols](https://docs.python.org/3/builtins/stdtypes.html#list) = ["orders", "relation crossings", "path crossings", "ratio"]
print([pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)([rows](https://docs.python.org/3/builtins/stdtypes.html#list), columns=[cols](https://docs.python.org/3/builtins/stdtypes.html#list)).round(2).to_string(index=False))

```

```
    orders  relation crossings  path crossings  ratio
  identity               632.0          4532.0   7.17
    random               613.0          4768.0   7.78
co-ordered               141.0          1274.0   9.04

```

## Reading the chain

Co-ordering removes most crossings of both relations and most of the path crossings too, but the last column grows: the crossings that remain lie on links inside the blocks, which carry many walks, so each of them costs more path crossings than an average crossing of a random order. When a chain is shown as a storyline or a Sankey diagram, the path crossings are what the reader sees, while the algorithm optimises the relation crossings; the ratio says how far the two views differ.

## Records on parallel axes

Two hundred synthetic orders of a shop, each with a customer segment, a product category and a carrier. Most records follow the pattern segment -> two categories -> one carrier; a share of them is random. `context.records_schema` turns the records into a chain of contingency tables between neighbouring axes and returns the records as element codes.

```Python
[segments](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(["office", "workshop", "garden"])
[categories](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
    ["paper", "toner", "drill", "saw", "seed", "hose"]
)
[carriers](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(["post", "courier", "freight"])

def make_records([noise](https://docs.python.org/3/builtins/functions.html#float), n=200, seed=0):
    """Records that follow the pattern except for a share ``noise``."""
    g = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(seed)
    seg = g.integers(0, 3, n)
    cat = [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)(
        g.random(n) < [noise](https://docs.python.org/3/builtins/functions.html#float),
        g.integers(0, 6, n),
        2 * seg + g.integers(0, 2, n),
    )
    car = [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)(g.random(n) < [noise](https://docs.python.org/3/builtins/functions.html#float), g.integers(0, 3, n), cat // 2)
    return [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)(
        {
            "segment": [segments](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[seg],
            "category": [categories](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[cat],
            "carrier": [carriers](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[car],
        }
    )

[axes](https://docs.python.org/3/builtins/stdtypes.html#list) = ["segment", "category", "carrier"]
[rec](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = make_records(0.15)
[schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [codes](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [context.records_schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.records_schema.html#cocross.context.records_schema)([rec](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), [axes](https://docs.python.org/3/builtins/stdtypes.html#list))
print([rec.head](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.head.html#pandas.DataFrame.head)(4).to_string(index=False))
for [a](https://docs.python.org/3/builtins/stdtypes.html#str) in [axes](https://docs.python.org/3/builtins/stdtypes.html#list):
    print([a](https://docs.python.org/3/builtins/stdtypes.html#str), [schema.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)[[a](https://docs.python.org/3/builtins/stdtypes.html#str)].labels)

```

```
 segment category carrier
  garden     hose freight
workshop    drill courier
workshop    drill courier
  office    toner    post
segment ['garden', 'office', 'workshop']
category ['drill', 'hose', 'paper', 'saw', 'seed', 'toner']
carrier ['courier', 'freight', 'post']

```

## Hyperedge crossings

In the alphabetical orders of the values the polylines cross many times on both gaps; fitting the chain of contingency tables orders the values of every axis so that the polylines run in bundles.

```Python
[sorted_orders](https://docs.python.org/3/builtins/stdtypes.html#dict) = {[a](https://docs.python.org/3/builtins/stdtypes.html#str): [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)([schema.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)[[a](https://docs.python.org/3/builtins/stdtypes.html#str)].n) for [a](https://docs.python.org/3/builtins/stdtypes.html#str) in [axes](https://docs.python.org/3/builtins/stdtypes.html#list)}
[model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
for [label](https://docs.python.org/3/builtins/stdtypes.html#str), [orders](https://docs.python.org/3/builtins/stdtypes.html#dict) in (
    ("alphabetical", [sorted_orders](https://docs.python.org/3/builtins/stdtypes.html#dict)),
    ("fitted", [model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)),
):
    [gaps](https://docs.python.org/3/builtins/stdtypes.html#dict) = [metrics.hyperedge_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.hyperedge_crossings.html#cocross.metrics.hyperedge_crossings)([codes](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), [orders](https://docs.python.org/3/builtins/stdtypes.html#dict), per_gap=True)
    print(f"{[label](https://docs.python.org/3/builtins/stdtypes.html#str):12s}", {f"{[a](https://docs.python.org/3/builtins/stdtypes.html#str)}-{b}": v for ([a](https://docs.python.org/3/builtins/stdtypes.html#str), b), v in [gaps](https://docs.python.org/3/builtins/stdtypes.html#dict).items()})
for [a](https://docs.python.org/3/builtins/stdtypes.html#str) in [axes](https://docs.python.org/3/builtins/stdtypes.html#list):
    print([a](https://docs.python.org/3/builtins/stdtypes.html#str), [[schema.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)[[a](https://docs.python.org/3/builtins/stdtypes.html#str)].labels[i] for i in [model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)[[a](https://docs.python.org/3/builtins/stdtypes.html#str)]])

```

```
alphabetical {'segment-category': 6877.0, 'category-carrier': 3696.0}
fitted       {'segment-category': 830.0, 'category-carrier': 612.0}
segment ['office', 'garden', 'workshop']
category ['paper', 'toner', 'hose', 'seed', 'drill', 'saw']
carrier ['post', 'freight', 'courier']

```

## How much noise the order tolerates

A parameter study over the share of random records. For every noise level the records are fitted, and the hyperedge crossings of each gap are divided by the expected crossings of its contingency table under random orders, so that the levels compare. Without noise the polylines can be drawn without a single crossing; the ratios grow with the share of random records and approach those of random orders only when most records are random.

```Python
[study](https://docs.python.org/3/builtins/stdtypes.html#list) = 
for [noise](https://docs.python.org/3/builtins/functions.html#float) in (0.0, 0.15, 0.3, 0.5, 0.8):
    [sch](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [cod](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [context.records_schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.records_schema.html#cocross.context.records_schema)(make_records([noise](https://docs.python.org/3/builtins/functions.html#float)), [axes](https://docs.python.org/3/builtins/stdtypes.html#list))
    [orders](https://docs.python.org/3/builtins/stdtypes.html#dict) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([sch](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)).orders_
    [gaps](https://docs.python.org/3/builtins/stdtypes.html#dict) = [metrics.hyperedge_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.hyperedge_crossings.html#cocross.metrics.hyperedge_crossings)([cod](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), [orders](https://docs.python.org/3/builtins/stdtypes.html#dict), per_gap=True)
    [expected](https://docs.python.org/3/builtins/stdtypes.html#list) = [
        [metrics.expected_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.expected_crossings.html#cocross.metrics.expected_crossings)([r.matrix](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix)) for [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) in [sch.relations](https://docs.python.org/3/builtins/stdtypes.html#list)
    ]
    [ratios](https://docs.python.org/3/builtins/stdtypes.html#list) = [v / e for v, e in zip([gaps](https://docs.python.org/3/builtins/stdtypes.html#dict).values(), [expected](https://docs.python.org/3/builtins/stdtypes.html#list))]
    [study](https://docs.python.org/3/builtins/stdtypes.html#list).append([[noise](https://docs.python.org/3/builtins/functions.html#float), *[np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)([ratios](https://docs.python.org/3/builtins/stdtypes.html#list), 3)])
[cols](https://docs.python.org/3/builtins/stdtypes.html#list) = ["noise", "ratio segment-category", "ratio category-carrier"]
print([pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)([study](https://docs.python.org/3/builtins/stdtypes.html#list), columns=[cols](https://docs.python.org/3/builtins/stdtypes.html#list)).to_string(index=False))

```

```
noise  ratio segment-category  ratio category-carrier
 0.00                   0.000                   0.000
 0.15                   0.133                   0.097
 0.30                   0.247                   0.230
 0.50                   0.338                   0.501
 0.80                   0.595                   0.807

```

## Uncertain links

A noisy block table whose links are certain, plus forty candidate links suggested by a model between the blocks. If every candidate exists with probability `p`, the expected crossings of given orders are the crossings of the table of probabilities. Ordering the certain links alone ignores the candidates; ordering the probability table minimises the expectation itself.

```Python
[W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [_](https://docs.python.org/3/builtins/stdtypes.html#dict) = [datasets.bipartite_pattern](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.bipartite_pattern.html#cocross.datasets.bipartite_pattern)(
    "blocks", 20, 24, k=3, [noise](https://docs.python.org/3/builtins/functions.html#float)=0.0, random_state=4
)
[cand](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = ([rng.random](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.random.html#numpy.random.Generator.random)([W.shape](https://docs.python.org/3/builtins/stdtypes.html#tuple)) < 0.1) & ([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) == 0)
[order_certain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.SeriationResult.html#cocross.seriate.SeriationResult) = [seriate.seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html#cocross.seriate.seriate)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), "barycenter", random_state=0)
[rows](https://docs.python.org/3/builtins/stdtypes.html#list) = 
for [p](https://docs.python.org/3/builtins/functions.html#float) in (0.1, 0.3, 0.5, 0.7, 0.9):
    [P](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) > 0, 1.0, 0.0) + [p](https://docs.python.org/3/builtins/functions.html#float) * [cand](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)
    [order_p](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.SeriationResult.html#cocross.seriate.SeriationResult) = [seriate.seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html#cocross.seriate.seriate)([P](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), "barycenter", random_state=0)
    [e_certain](https://docs.python.org/3/builtins/functions.html#float) = [metrics.probabilistic_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.probabilistic_crossings.html#cocross.metrics.probabilistic_crossings)(
        [P](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [order_certain.row_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [order_certain.col_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)
    )
    [e_p](https://docs.python.org/3/builtins/functions.html#float) = [metrics.probabilistic_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.probabilistic_crossings.html#cocross.metrics.probabilistic_crossings)(
        [P](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [order_p.row_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [order_p.col_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)
    )
    [moved](https://docs.python.org/3/builtins/functions.html#float) = [metrics.kendall_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.kendall_distance.html#cocross.metrics.kendall_distance)(
        [order_certain.row_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [order_p.row_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), undirected=True
    )
    [rows](https://docs.python.org/3/builtins/stdtypes.html#list).append([[p](https://docs.python.org/3/builtins/functions.html#float), [e_certain](https://docs.python.org/3/builtins/functions.html#float), [e_p](https://docs.python.org/3/builtins/functions.html#float), [moved](https://docs.python.org/3/builtins/functions.html#float)])
[cols](https://docs.python.org/3/builtins/stdtypes.html#list) = [
    "p",
    "E[C] certain order",
    "E[C] expected order",
    "row distance",
]
[study_p](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)([rows](https://docs.python.org/3/builtins/stdtypes.html#list), columns=[cols](https://docs.python.org/3/builtins/stdtypes.html#list))
print([study_p.round](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.round.html#pandas.DataFrame.round)(3).to_string(index=False))

```

```
  p  E[C] certain order  E[C] expected order  row distance
0.1              454.45               457.53         0.221
0.3              700.45               629.53         0.411
0.5              969.25               779.50         0.405
0.7             1260.85               941.75         0.411
0.9             1575.25              1121.55         0.421

```

## A Monte Carlo check

Sampling tables from the probabilities and counting their crossings confirms the closed form for one probability level.

```Python
[P](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) > 0, 1.0, 0.0) + 0.5 * [cand](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)
[ro](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [co](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [order_certain.row_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [order_certain.col_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)
[samples](https://docs.python.org/3/builtins/stdtypes.html#list) = [
    [metrics.crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html#cocross.metrics.crossings)(([rng.random](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.random.html#numpy.random.Generator.random)([P.shape](https://docs.python.org/3/builtins/stdtypes.html#tuple)) < [P](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)).astype(float), [ro](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [co](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
    for [_](https://docs.python.org/3/builtins/stdtypes.html#dict) in range(3000)
]
print(
    "closed form", round([metrics.probabilistic_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.probabilistic_crossings.html#cocross.metrics.probabilistic_crossings)([P](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [ro](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [co](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)), 1)
)
print("simulated  ", round(float([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([samples](https://docs.python.org/3/builtins/stdtypes.html#list))), 1))

```

```
closed form 969.2
simulated   968.6

```

## Reading the uncertain links

For a low probability the order of the probability table brings nothing, and the heuristic may even find a slightly worse order. As the candidates become likely, that order moves away from the order of the certain links (the Kendall distance in the last column) and saves a growing share of the expected crossings. When some links are uncertain, it pays to order the table of probabilities rather than the certain part alone.

Expected crossings of a block table with forty uncertain candidate links against their probability, for the order fitted to the certain links and for the order fitted to the probability table.

```Python
import matplotlib.pyplot as plt

[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure), [ax](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.html#matplotlib.axes.Axes) = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(4.6, 2.6))
[ax.plot](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.plot.html#matplotlib.axes.Axes.plot)(
    [study_p](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["p"],
    [study_p](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["E[C] certain order"],
    "o-",
    [label](https://docs.python.org/3/builtins/stdtypes.html#str)="order of the certain links",
)
[ax.plot](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.plot.html#matplotlib.axes.Axes.plot)(
    [study_p](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["p"],
    [study_p](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["E[C] expected order"],
    "s--",
    [label](https://docs.python.org/3/builtins/stdtypes.html#str)="order of the probability table",
)
[ax.set_xlabel](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.set_xlabel.html#matplotlib.axes.Axes.set_xlabel)("probability of the candidate links")
[ax.set_ylabel](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.set_ylabel.html#matplotlib.axes.Axes.set_ylabel)("expected crossings")
[ax.legend](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.legend.html#matplotlib.axes.Axes.legend)(frameon=False)
[fig.tight_layout](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.tight_layout.html#matplotlib.figure.Figure.tight_layout)()

```

![ch04b beyond](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch04b_beyond_001.png)

## What to do next

Chains are co-ordered in [Chapter 6 of the book](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html), records and time series of tables in [Chapter 8 of the book](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html), and signed and uncertain weights are treated in [Chapter 7 of the book](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html).

**Total running time of the script:** (0 minutes 1.866 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
