> Cell-preserving co-ordering: orders in which every cell stays whole. Crossing minimisation alone may split a dense module of a design structure matrix into pieces, because interleaving two modules saves a few crossings.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html

# cocross.cells.cohesive_order

cocross.cells.cohesive_order(*model*, ***, *on=None*, *n_cells=None*, *rounds=5*, *objective='modularity'*, *buses=True*, *max_cells=20*, *min_size=1*, *relation_weighting='equal_mass'*, *sweeps=5*, *tolerance=0.05*, *random_state=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/cells.html#cohesive_order)

Cell-preserving co-ordering: orders in which every cell stays whole.

Crossing minimisation alone may split a dense module of a design structure matrix into pieces, because interleaving two modules saves a few crossings. This procedure gives up a few crossings for cells that are runs of the order. Starting from the orders of a fitted model, every round does, for every segmented set `S`:

1. cut the current order of `S` into cells by the exact dynamic programme of [`joint_segment()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.joint_segment.html#cocross.cells.joint_segment) (all relations of `S`); then move single elements to the cell where the linearised cell objective gains most, and merge pairs of cells, while the objective improves (an element that the order left among the wrong neighbours joins its own module). With `buses=True` the elements densely linked to more than half of the cells (link density at least half the mean density inside the cells) are taken out as a bus cell of their own, as is usual for design structure matrices;

2. order the cells as units by block-level barycentres: the barycentre of a cell is the weighted mean position of the neighbours of all its members over every relation (one-mode links between cells use the cell centres); then adjacent swaps of whole cells while the crossing objective falls;

3. order the members inside every cell by their local barycentres and by sifting restricted to the cell, so that every cell remains a run.

Sets that are not segmented follow by barycentre updates. Among the rounds whose crossing objective exceeds that of the start by at most `tolerance`, the one with the best cell objective is returned (ties: fewer crossings); round 0 is the start itself. Repulsive (negative) links of signed relations are ignored when cells are formed.

Parameters:

**model**CoCross or Schema

A fitted model (its orders are the start) or a schema, which is first fitted by `CoCross(random_state=random_state)`.

**on**str or sequence of str, optional

The sets to segment; default every set with an active relation (fixed anchors excluded).

**n_cells**int, “auto”, or dict of str to int or “auto”, optional

Number of cells per segmented set; default `"auto"` (chosen by the objective, see [`segment()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html#cocross.cells.segment)). With a number, cells are not merged.

**rounds**int, default 5

Number of rounds.

**objective**{“efficacy”, “density”, “modularity”}, default “modularity”

The cell objective of the segmentation and of the element moves.

**buses**bool, default True

Take out bus elements (see step 1).

**max_cells**int, default 20

Largest number of cells tried with `"auto"`.

**min_size**int, default 1

Smallest cell.

**relation_weighting**{“equal_mass”, “inverse_size”, “none”}, default “equal_mass”

Balancing of the relations in the barycentres.

**sweeps**int, default 5

Barycentre sweeps per step.

**tolerance**float or None, default 0.05

Largest relative increase of the crossing objective over the start that a returned round may have (0.05 = 5 %); None for no limit.

**random_state**int, optional

Seed of the CoCross fit when `model` is a schema.

Returns:

CohesiveOrder

Notes

Grouping efficacy rewards small dense cells, so on sparse data (`density` 0.5) `objective="efficacy"` may cut a module into a few adjacent cells; the module is still a run of the order. On design structure matrices `objective="modularity"` keeps one cell per module. On `datasets.make_dsm` (defaults, ten seeds) the block contiguity of plain CoCross is 0.55; it rises to 0.78 with efficacy and to 0.91 with modularity, while the mean crossing objective stays within 0.3 % of CoCross.

Examples

A design structure matrix with four modules and two bus components: plain crossing minimisation interleaves the modules, the cohesive order keeps every module and the buses as runs.

```
>>> from cocross import CoCross, datasets
>>> s, truth = datasets.make_dsm(40, 4, random_state=0)
>>> base = CoCross(random_state=0).fit(s)
>>> res = cohesive_order(base, objective="modularity")
>>> lab = truth["labels"]["component"]
>>> round(datasets.block_contiguity(base.orders_["component"], lab), 2)
0.44
>>> round(datasets.block_contiguity(res.orders_["component"], lab), 2)
1.0
>>> sorted(res.buses_["component"].tolist()) == sorted(truth["buses"].tolist())
True

```

In the book

Explained in [Chapter 15, Evaluation, limits and software design](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html); also used in [Chapter 6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html), [Chapter 9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html), [Chapter 12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html#sphx-glr-auto-examples-book-ch06a-star-py), [Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html#sphx-glr-auto-examples-book-ch06c-dsm-modules-py), [Tool magazines: groups, Pareto front and switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14a_tools.html#sphx-glr-auto-examples-book-ch14a-tools-py), [Traceability with a house of quality](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html#sphx-glr-auto-examples-book-ch14b-traceability-py), [A benchmark of your own](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch15a_benchmark.html#sphx-glr-auto-examples-book-ch15a-benchmark-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use cohesive_order

!

[Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html)

Keeping the modules of a DSM whole

!

[Tool magazines: groups, Pareto front and switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14a_tools.html)

Tool magazines: groups, Pareto front and switches

!

[Traceability with a house of quality](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html)

Traceability with a house of quality

!

[A benchmark of your own](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch15a_benchmark.html)

A benchmark of your own
