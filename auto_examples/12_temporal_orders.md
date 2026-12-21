> When the same tables are observed period after period, each period can be ordered on its own, but then the pictures jump: an order and its reversal are equally good, and small changes in the data reshuffle whole blocks.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/12_temporal_orders.html

# Orders over time: stable pictures of drifting blocks

When the same tables are observed period after period, each period can be ordered on its own, but then the pictures jump: an order and its reversal are equally good, and small changes in the data reshuffle whole blocks. Tying every period to the previous one with a *temporal coupling* keeps the orders stable and lets the real changes show. The example plants blocks whose members drift between periods and compares independent fits with coupled ones; it ends by inserting new elements into a fitted order.

Run: python examples/12_temporal_orders.py [–plot]

In the book

[Chapter 8 of the book](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html), *Context, anchors and time*, explains the method. Its worked examples, [Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html#sphx-glr-auto-examples-book-ch08a-context-anchor-py), [Finding the elements that move](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08b_time.html#sphx-glr-auto-examples-book-ch08b-time-py), go through the functions and their parameters step by step.

```Python
from __future__ import annotations

import sys
from pathlib import [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)

import numpy as np

from cocross import [order_to_pos](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order_to_pos.html#cocross.order_to_pos)
from cocross.datasets import [block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity), [make_temporal](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_temporal.html#cocross.datasets.make_temporal)
from cocross.dynamic import [fit_sequence](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.fit_sequence.html#cocross.dynamic.fit_sequence), [insert_elements](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.insert_elements.html#cocross.dynamic.insert_elements), [temporal_drift](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.temporal_drift.html#cocross.dynamic.temporal_drift)

[OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) = [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)(__file__).resolve().parent / "output" if "__file__" in globals() else [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)("output")

```

## The data

Six periods of a 50 x 30 table with four blocks. Between two periods ten per cent of the rows move to a neighbouring block.

```Python
[schemas](https://docs.python.org/3/builtins/stdtypes.html#list), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [make_temporal](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_temporal.html#cocross.datasets.make_temporal)(6, 50, 30, n_blocks=4, [drift](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)=0.1, random_state=0)
print(f"{len([schemas](https://docs.python.org/3/builtins/stdtypes.html#list))} periods, rows that moved: {[len(m) for m in [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)['moved']]}")

```

```
6 periods, rows that moved: [5, 5, 5, 5, 5]

```

## Coupling strength

The drift is the normalised Kendall distance between the unit orders of consecutive periods, ignoring a reversal; the contiguity measures the blocks of each period. Without coupling the orders change far more than the data do: almost half of the pairs swap, although only five rows moved. A small coupling (0.1-0.2) more than halves the drift and even improves the blocks, because every period starts from a good picture. From 0.5 on the orders freeze, the crossings rise, and the picture stops following the data.

```Python
print("\ncoupling  mean drift  max drift  mean contiguity  mean crossing ratio")
[runs](https://docs.python.org/3/builtins/stdtypes.html#dict) = {}
for [mu](https://docs.python.org/3/builtins/functions.html#float) in (0.0, 0.05, 0.1, 0.2, 0.5, 1.0):
    [models](https://docs.python.org/3/builtins/stdtypes.html#list) = [fit_sequence](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.fit_sequence.html#cocross.dynamic.fit_sequence)([schemas](https://docs.python.org/3/builtins/stdtypes.html#list), temporal_coupling=[mu](https://docs.python.org/3/builtins/functions.html#float), random_state=0)
    [runs](https://docs.python.org/3/builtins/stdtypes.html#dict)[[mu](https://docs.python.org/3/builtins/functions.html#float)] = [models](https://docs.python.org/3/builtins/stdtypes.html#list)
    [drift](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [temporal_drift](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.temporal_drift.html#cocross.dynamic.temporal_drift)([models](https://docs.python.org/3/builtins/stdtypes.html#list), "unit", undirected=True)
    [cont](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64) = [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(
        [[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)(m.orders_["unit"], lab["unit"]) for m, lab in zip([models](https://docs.python.org/3/builtins/stdtypes.html#list), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"])]
    )
    [ratio](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64) = [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([m.crossing_ratios_["unit-feature"] for m in [models](https://docs.python.org/3/builtins/stdtypes.html#list)])
    print(f"{[mu](https://docs.python.org/3/builtins/functions.html#float):8.2f}  {[drift](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).mean():10.3f}  {[drift](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).max():9.3f}  {[cont](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64):15.2f}  {[ratio](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64):19.3f}")

```

```
coupling  mean drift  max drift  mean contiguity  mean crossing ratio
    0.00       0.433      0.468             0.29                0.331
    0.05       0.228      0.279             0.32                0.347
    0.10       0.202      0.227             0.34                0.353
    0.20       0.177      0.198             0.36                0.360
    0.50       0.066      0.174             0.20                0.479
    1.00       0.000      0.000             0.21                0.578

```

## Who moves?

With coupling 0.2 the rows that changed block between two periods should move further along the order than the rows that stayed. The table gives the mean shift of the two groups at every step, in positions. The moved rows travel four to six times as far as the others: the coupling damps the noise, not the change.

```Python
[models](https://docs.python.org/3/builtins/stdtypes.html#list) = [runs](https://docs.python.org/3/builtins/stdtypes.html#dict)[0.2]
print("\nstep  shift of moved rows  shift of the others")
for [t](https://docs.python.org/3/builtins/functions.html#int) in range(1, len([models](https://docs.python.org/3/builtins/stdtypes.html#list))):
    [shift](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.abs](https://numpy.org/doc/stable/reference/generated/numpy.ufunc.html#numpy.ufunc)([models](https://docs.python.org/3/builtins/stdtypes.html#list)[[t](https://docs.python.org/3/builtins/functions.html#int)].positions_["unit"] - [models](https://docs.python.org/3/builtins/stdtypes.html#list)[[t](https://docs.python.org/3/builtins/functions.html#int) - 1].positions_["unit"])
    [moved](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.zeros](https://numpy.org/doc/stable/reference/generated/numpy.zeros.html#numpy.zeros)(50, bool)
    [moved](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["moved"][[t](https://docs.python.org/3/builtins/functions.html#int) - 1]] = True
    print(f"{[t](https://docs.python.org/3/builtins/functions.html#int) - 1}->{[t](https://docs.python.org/3/builtins/functions.html#int)}  {[shift](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[moved](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)].mean():19.1f}  {[shift](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[~[moved](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)].mean():19.1f}")

```

```
step  shift of moved rows  shift of the others
0->1                 15.8                  3.6
1->2                 24.0                  4.8
2->3                 22.8                  3.6
3->4                 21.0                  5.4
4->5                 20.8                  4.3

```

## New elements

`insert_elements` places new rows into a fitted order by their links, without refitting: the cheap way to keep a picture up to date. Copies of existing rows land close to their originals, a few places off because a single barycentre step does not see the order of the neighbours inside a block.

```Python
[last](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [models](https://docs.python.org/3/builtins/stdtypes.html#list)[-1]
[new_rows](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [schemas](https://docs.python.org/3/builtins/stdtypes.html#list)[-1].relation("unit-feature").matrix[:3].toarray()
[extended](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [insert_elements](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.insert_elements.html#cocross.dynamic.insert_elements)([last](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), "unit", {"unit-feature": [new_rows](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)}, labels=["new_a", "new_b", "new_c"])
[where](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [order_to_pos](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order_to_pos.html#cocross.order_to_pos)([np.asarray](https://numpy.org/doc/stable/reference/generated/numpy.asarray.html#numpy.asarray)([extended](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)))
print("\nthree new rows, copies of the first three rows of the last period")
for [i](https://docs.python.org/3/builtins/functions.html#int) in range(3):
    print(
        f"  copy of {[schemas](https://docs.python.org/3/builtins/stdtypes.html#list)[-1].sets['unit'].labels[[i](https://docs.python.org/3/builtins/functions.html#int)]}: position {[where](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[50 + [i](https://docs.python.org/3/builtins/functions.html#int)]:2d}, original at {[where](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[i](https://docs.python.org/3/builtins/functions.html#int)]:2d}"
    )

if "--plot" in [sys.argv](https://docs.python.org/3/builtins/stdtypes.html#list):
    import matplotlib.pyplot as plt

    from cocross import viz

    [OUT.mkdir](https://docs.python.org/3/library/pathlib.html#pathlib.Path.mkdir)(exist_ok=True)
    [viz.small_multiples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.small_multiples.html#cocross.viz.small_multiples)([runs](https://docs.python.org/3/builtins/stdtypes.html#dict)[0.0]).savefig([OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "12_independent.png", dpi=150)
    [viz.small_multiples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.small_multiples.html#cocross.viz.small_multiples)([runs](https://docs.python.org/3/builtins/stdtypes.html#dict)[0.5]).savefig([OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "12_coupled.png", dpi=150)
    [viz.rank_bump](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.rank_bump.html#cocross.viz.rank_bump)([m.orders_["unit"] for m in [runs](https://docs.python.org/3/builtins/stdtypes.html#dict)[0.5]]).savefig([OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "12_bump.png", dpi=150)
    print("\nSaved 12_independent.png, 12_coupled.png and 12_bump.png")

```

- ![Relation unit-feature over 6 periods, period 1  ratio 0.32, period 2  ratio 0.34, period 3  ratio 0.33, period 4  ratio 0.32, period 5  ratio 0.33, period 6  ratio 0.34](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_12_temporal_orders_001.png)- ![Relation unit-feature over 6 periods, period 1  ratio 0.32, period 2  ratio 0.50, period 3  ratio 0.42, period 4  ratio 0.56, period 5  ratio 0.61, period 6  ratio 0.45](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_12_temporal_orders_002.png)- ![Rank changes across orders (1 = first)](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_12_temporal_orders_003.png)```
three new rows, copies of the first three rows of the last period
  copy of unit_0: position 43, original at 49
  copy of unit_1: position 38, original at 47
  copy of unit_2: position 11, original at  8

Saved 12_independent.png, 12_coupled.png and 12_bump.png

```**Total running time of the script:** (0 minutes 5.040 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
