> Real links carry weights: quantities in a bill of materials, flows, counts of co-occurrence.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/02_weighted_links.html

# Weighted links: transforms, heavy tails and relation weights

Real links carry weights: quantities in a bill of materials, flows, counts of co-occurrence. The barycentre of a weighted link pulls in proportion to its weight, so a handful of very heavy links can drag an order away from the blocks. The example plants blocks with log-normal weights, adds a few extreme links, and compares the weight transforms of [`cocross.weights`](https://complexsystemsintelligence.github.io/cocross/api/weights.html#module-cocross.weights). It then shows how the relation weighting decides how much a small table counts next to a large one.

Run: python examples/02_weighted_links.py [–plot]

In the book

[Chapter 7 of the book](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html), *Weights, signs and uncertainty in multipartite networks*, explains the method. Its worked examples, [Relation weights in a star with a dominant table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07a_relation_weights.html#sphx-glr-auto-examples-book-ch07a-relation-weights-py), [A signed roof and uncertain ratings in a QFD chain](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07b_signed_uncertain.html#sphx-glr-auto-examples-book-ch07b-signed-uncertain-py), go through the functions and their parameters step by step.

```Python
from __future__ import annotations

import sys
from pathlib import [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)

import numpy as np

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)
from cocross.datasets import [block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity), [make_star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_star.html#cocross.datasets.make_star)
from cocross.weights import [apply_transform](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.apply_transform.html#cocross.weights.apply_transform)

[OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) = [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)(__file__).resolve().parent / "output" if "__file__" in globals() else [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)("output")

```

## Heavy-tailed weights

Forty objects, two attribute sets, four blocks and log-normal weights. Ten noise links outside the blocks get a weight 50 times the median: think of a few bulk orders in a sales table.

```Python
[schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [make_star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_star.html#cocross.datasets.make_star)(40, (30, 24), n_blocks=4, weights="lognormal", noise=0.08, random_state=1)
[rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.Generator) = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(1)
[heavy](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)()
for [name](https://docs.python.org/3/builtins/stdtypes.html#str), [es](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.EntitySet.html#cocross.schema.EntitySet) in [schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema).sets.items():
    [heavy.add_set](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_set)([name](https://docs.python.org/3/builtins/stdtypes.html#str), [es.labels](https://docs.python.org/3/builtins/stdtypes.html#list))
for [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) in [schema.relations](https://docs.python.org/3/builtins/stdtypes.html#list):
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [r.matrix.toarray](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.toarray.html#scipy.sparse.csr_matrix.toarray)()
    [za](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [zb](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"][[r.source](https://docs.python.org/3/builtins/stdtypes.html#str)], [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"][[r.target](https://docs.python.org/3/builtins/stdtypes.html#str)]
    [outside](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.argwhere](https://numpy.org/doc/stable/reference/generated/numpy.argwhere.html#numpy.argwhere)(([m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) > 0) & ([za](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:, None] != [zb](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[None, :]))
    [pick](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [outside](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[rng.choice](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.choice.html#numpy.random.Generator.choice)(len([outside](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)), size=5, replace=False)]
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)[[pick](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:, 0], [pick](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:, 1]] = 50 * [np.median](https://numpy.org/doc/stable/reference/generated/numpy.median.html#numpy.median)([m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)[[m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) > 0])
    [heavy.add_relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_relation)([r.source](https://docs.python.org/3/builtins/stdtypes.html#str), [r.target](https://docs.python.org/3/builtins/stdtypes.html#str), [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [name](https://docs.python.org/3/builtins/stdtypes.html#str)=[r.name](https://docs.python.org/3/builtins/stdtypes.html#str))

def recovery(model: [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)) -> float:
    """Mean block contiguity over the sets."""
    return float([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)(model.orders_[k], [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"][k]) for k in [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"]]))

```

## Which transform?

Every transform is applied to all relations before the fit; the recovery is measured against the planted blocks. Without the extreme links every weighted variant finds the blocks; `binary` does not, because it throws away the information that links inside the blocks are heavier than the noise. With the extreme links the raw weights fail; `rank` and `log1p` tame them best, `chi2` (division by the row and column totals, as in correspondence analysis) helps only in part.

```Python
print("transform  recovery  recovery with heavy links")
for [how](https://docs.python.org/3/builtins/stdtypes.html#str) in ("none", "log1p", "sqrt", "rank", "binary", "chi2"):
    [clean](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([apply_transform](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.apply_transform.html#cocross.weights.apply_transform)([schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [how](https://docs.python.org/3/builtins/stdtypes.html#str)))
    [dirty](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([apply_transform](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.apply_transform.html#cocross.weights.apply_transform)([heavy](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [how](https://docs.python.org/3/builtins/stdtypes.html#str)))
    print(f"{[how](https://docs.python.org/3/builtins/stdtypes.html#str):9s}  {recovery([clean](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)):8.2f}  {recovery([dirty](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)):25.2f}")

```

```
transform  recovery  recovery with heavy links
none           1.00                       0.33
log1p          1.00                       0.78
sqrt           1.00                       0.38
rank           1.00                       0.87
binary         0.31                       0.31
chi2           1.00                       0.57

```

## Relation weighting

A star of one large table (200 attribute elements, dense) and one small table (12 elements) whose two blocks disagree with the four blocks of the large one, so the object order has to choose. With `relation_weighting="none"` and with `"equal_mass"` (every table the same total pull) the large table wins; `"inverse_size"` divides the pull by the number of attribute elements, as Pigler et al. (2016) did, and hands the object order to the small table.

```Python
[big](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [tb](https://docs.python.org/3/builtins/stdtypes.html#dict) = [make_star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_star.html#cocross.datasets.make_star)(40, (200,), n_blocks=4, density=0.5, random_state=2, names=("object", "word"))
[small](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [ts](https://docs.python.org/3/builtins/stdtypes.html#dict) = [make_star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_star.html#cocross.datasets.make_star)(40, (12,), n_blocks=2, density=0.7, random_state=3, names=("object", "tag"))
[mixed](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)()
[mixed.add_set](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_set)("object", [big.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["object"].labels)
[mixed.add_relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_relation)("object", "word", [big.relations](https://docs.python.org/3/builtins/stdtypes.html#list)[0].matrix, [name](https://docs.python.org/3/builtins/stdtypes.html#str)="object-word")
[mixed.add_relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_relation)("object", "tag", [small.relations](https://docs.python.org/3/builtins/stdtypes.html#list)[0].matrix, [name](https://docs.python.org/3/builtins/stdtypes.html#str)="object-tag")
print("\nweighting      object blocks of words  object blocks of tags  ratio words  ratio tags")
for [weighting](https://docs.python.org/3/builtins/stdtypes.html#str) in ("none", "equal_mass", "inverse_size"):
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(relation_weighting=[weighting](https://docs.python.org/3/builtins/stdtypes.html#str), random_state=0).fit([mixed](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    print(
        f"{[weighting](https://docs.python.org/3/builtins/stdtypes.html#str):13s}  {[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)([m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)['object'], [tb](https://docs.python.org/3/builtins/stdtypes.html#dict)['labels']['object']):22.2f}"
        f"  {[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)([m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)['object'], [ts](https://docs.python.org/3/builtins/stdtypes.html#dict)['labels']['object']):21.2f}"
        f"  {[m.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict)['object-word']:11.3f}  {[m.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict)['object-tag']:10.3f}"
    )

if "--plot" in [sys.argv](https://docs.python.org/3/builtins/stdtypes.html#list):
    import matplotlib.pyplot as plt

    from cocross import viz

    [OUT.mkdir](https://docs.python.org/3/library/pathlib.html#pathlib.Path.mkdir)(exist_ok=True)
    [m_none](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([heavy](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    [m_log](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([apply_transform](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.apply_transform.html#cocross.weights.apply_transform)([heavy](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), "log1p"))
    [viz.mosaic](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html#cocross.viz.mosaic)([m_none](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), title="raw weights").savefig([OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "02_raw.png", dpi=150)
    [viz.mosaic](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html#cocross.viz.mosaic)([m_log](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), title="log1p weights").savefig([OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "02_log1p.png", dpi=150)
    print("\nSaved 02_raw.png and 02_log1p.png")

```

- ![raw weights](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_02_weighted_links_001.png)- ![log1p weights](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_02_weighted_links_002.png)```
weighting      object blocks of words  object blocks of tags  ratio words  ratio tags
none                             0.43                   0.11        0.387       0.501
equal_mass                       0.43                   0.11        0.393       0.483
inverse_size                     0.17                   1.00        0.455       0.406

Saved 02_raw.png and 02_log1p.png

```**Total running time of the script:** (0 minutes 6.368 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
