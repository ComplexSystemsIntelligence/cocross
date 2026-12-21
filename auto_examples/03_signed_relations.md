> A negative link says “keep these apart”: a conflict between two engineering characteristics in a QFD roof, a trade-off between two goals, a drug that counteracts a symptom.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/03_signed_relations.html

# Signed relations: attraction, repulsion and the mirror rule

A negative link says “keep these apart”: a conflict between two engineering characteristics in a QFD roof, a trade-off between two goals, a drug that counteracts a symptom. Averaging the positions of negative neighbours makes no sense, so cocross pulls an element towards the *mirrored* position of a negatively linked partner. The example plants attraction inside blocks and repulsion between opposite blocks, and compares three ways to treat the signs.

Run: python examples/03_signed_relations.py [–plot]

In the book

[Chapter 7 of the book](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html), *Weights, signs and uncertainty in multipartite networks*, explains the method. Its worked examples, [Relation weights in a star with a dominant table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07a_relation_weights.html#sphx-glr-auto-examples-book-ch07a-relation-weights-py), [A signed roof and uncertain ratings in a QFD chain](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07b_signed_uncertain.html#sphx-glr-auto-examples-book-ch07b-signed-uncertain-py), go through the functions and their parameters step by step.

```Python
from __future__ import annotations

import sys
from pathlib import [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)

import numpy as np

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), Schema
from cocross.datasets import [block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity), [make_signed](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_signed.html#cocross.datasets.make_signed)
from cocross.metrics import [crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html#cocross.metrics.crossings)
from cocross.weights import [negative_share](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.negative_share.html#cocross.weights.negative_share), [split_signed](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.split_signed.html#cocross.weights.split_signed)

[OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) = [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)(__file__).resolve().parent / "output" if "__file__" in globals() else [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)("output")

```

## A signed two-mode relation

Forty rows, thirty columns and three blocks. Row block b is linked positively to column block b and negatively to the opposite block 2 - b.

```Python
[schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [make_signed](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_signed.html#cocross.datasets.make_signed)(40, 30, n_blocks=3, random_state=0)
[rel](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) = [schema.relations](https://docs.python.org/3/builtins/stdtypes.html#list)[0]
print([schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
print(f"negative share of the links: {[negative_share](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.negative_share.html#cocross.weights.negative_share)([rel.matrix](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix)):.2f}")

def recovery(model: [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), names=("row", "col")) -> float:
    return float([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)(model.orders_[k], [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"][k]) for k in names]))

```

```
Schema(sets=[row(40), col(30)], relations=[row-col[core]], kind='pair')
negative share of the links: 0.31

```

## Three ways to treat the signs

`signed`: the mirror rule. `absolute`: the signs are dropped, so a conflict counts as attraction. `positiveonly`: the negative links are deleted. The last columns follow the rows of the first block: where their positive and their negative partners sit, on a 0-1 scale. Dropping the signs mixes the blocks. Deleting the negative links finds the blocks, but the conflicting partners end up in the middle. The mirror rule sends them to the far end and has by far the fewest signed crossings, at the price of a few elements placed between blocks.

```Python
[pos](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix), [neg](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix) = [split_signed](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.split_signed.html#cocross.weights.split_signed)([rel.matrix](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix))
[variants](https://docs.python.org/3/builtins/stdtypes.html#dict) = {
    "signed": [schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema),
    "absolute": [Schema.from_matrices](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.from_matrices)({("row", "col"): abs([rel.matrix](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix))}),
    "positive only": [Schema.from_matrices](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.from_matrices)({("row", "col"): [pos](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix)}),
}
print("\ntreatment      recovery  signed crossings  first row block -> position of its partners")
for [name](https://docs.python.org/3/builtins/stdtypes.html#str), [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) in [variants](https://docs.python.org/3/builtins/stdtypes.html#dict).items():
    [s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["row"].labels = [schema.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["row"].labels
    [s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["col"].labels = [schema.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["col"].labels
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    [c](https://docs.python.org/3/builtins/functions.html#float) = [crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html#cocross.metrics.crossings)([rel.matrix](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix), [m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["row"], [m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["col"], signed=True)
    [cpos](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [m.positions_](https://docs.python.org/3/builtins/stdtypes.html#dict)["col"] / (len([m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["col"]) - 1)
    [rows0](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"]["row"] == [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"]["row"][[m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["row"][0]]
    [plus](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [rel.matrix.toarray](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.toarray.html#scipy.sparse.csr_matrix.toarray)()[[rows0](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)] > 0
    [minus](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [rel.matrix.toarray](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.toarray.html#scipy.sparse.csr_matrix.toarray)()[[rows0](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)] < 0
    print(
        f"{[name](https://docs.python.org/3/builtins/stdtypes.html#str):13s}  {recovery([m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)):8.2f}  {[c](https://docs.python.org/3/builtins/functions.html#float):16.0f}  "
        f"positive partners at {[np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([cpos](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[np.nonzero](https://numpy.org/doc/stable/reference/generated/numpy.nonzero.html#numpy.nonzero)([plus](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))[1]]):.2f}, "
        f"negative at {[np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([cpos](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[np.nonzero](https://numpy.org/doc/stable/reference/generated/numpy.nonzero.html#numpy.nonzero)([minus](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))[1]]) if [minus](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).any() else float('nan'):.2f}"
    )

```

```
treatment      recovery  signed crossings  first row block -> position of its partners
signed             0.75              4949  positive partners at 0.16, negative at 0.84
absolute           0.15             13306  positive partners at 0.17, negative at 0.47
positive only      1.00              8702  positive partners at 0.16, negative at 0.54

```

## A signed one-mode relation

The roof of a QFD house or the interaction matrix of goals is one-mode: the same set on both axes, one order for rows and columns. Synergies gather in blocks; conflicts push blocks 0 and 2 to opposite ends, with the neutral block 1 between them.

```Python
[roof](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [rtruth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [make_signed](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_signed.html#cocross.datasets.make_signed)(24, n_blocks=3, one_mode=True, density=0.6, random_state=1, names=("goal",))
[m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([roof](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
[z](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [rtruth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"]["goal"][[m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["goal"]]
print("\ngoal blocks along the order:", "".join(str(v) for v in [z](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)))
print(
    f"contiguity {[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)([m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)['goal'], [rtruth](https://docs.python.org/3/builtins/stdtypes.html#dict)['labels']['goal']):.2f}, ratio {[m.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict)['goal-goal']:.3f}"
)

if "--plot" in [sys.argv](https://docs.python.org/3/builtins/stdtypes.html#list):
    import matplotlib.pyplot as plt

    from cocross import viz

    [OUT.mkdir](https://docs.python.org/3/library/pathlib.html#pathlib.Path.mkdir)(exist_ok=True)
    [viz.mosaic](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html#cocross.viz.mosaic)([CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)), title="signed relation").savefig(
        [OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "03_signed.png", dpi=150
    )
    [viz.mosaic](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html#cocross.viz.mosaic)([m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), title="signed one-mode relation").savefig([OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "03_roof.png", dpi=150)
    print("\nSaved 03_signed.png and 03_roof.png")

```

- ![signed relation](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_03_signed_relations_001.png)- ![signed one-mode relation](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_03_signed_relations_002.png)```
goal blocks along the order: 222222221111111100000000
contiguity 1.00, ratio 0.298

Saved 03_signed.png and 03_roof.png

```**Total running time of the script:** (0 minutes 2.473 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
