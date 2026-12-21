> Polish orders by local search on the crossings. Start orders (not modified). Adjacent exchange of neighbours, or sifting (move every element to its best slot). Ignored with objective="max", which always uses single-element moves.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.refine_orders.html

# cocross.refine.refine_orders

cocross.refine.refine_orders(*schema*, *orders*, *method='adjacent'*, *normalized=True*, *max_rounds=10*, *sets=None*, *include_anchored=False*, *max_size=3000*, *budget=20000*, ***, *objective='sum'*, *tolerance=0.02*, *groups=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/refine.html#refine_orders)

Polish orders by local search on the crossings.

Parameters:

**schema**Schema

**orders**dict of str to ndarray

Start orders (not modified).

**method**{“adjacent”, “sifting”}, default “adjacent”

Adjacent exchange of neighbours, or sifting (move every element to its best slot). Ignored with `objective="max"`, which always uses single-element moves.

**normalized**bool, default True

Minimise the sum of crossing ratios (as `CoCross(objective="normalized")`) or of raw weighted crossings.

**max_rounds**int, default 10

Rounds over all sets (and passes within a set).

**sets**list of str, optional

Sets to refine; all free sets by default. Fixed anchors are never moved.

**include_anchored**bool, default False

Also refine sets with a soft anchor (the crossing objective ignores the anchor, so this may move them away from their target).

**max_size**int, default 3000

Sets with more elements are left alone (use the multilevel option for big data).

**budget**int, default 20000

Maximum number of exact move evaluations per set and round for relations that are not pairwise (one-mode, mirrored), and in total for `objective="max"`.

**objective**{“sum”, “max”}, default “sum”

`"sum"` lowers the total crossing objective. `"max"` is the local min-max refinement: it lowers the largest per-element crossing count ([`element_crossings()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.element_crossings.html#cocross.refine.element_crossings)) of the refined sets. The worst element is treated first: it is sifted to its best slots, the elements of its set whose links cross its links are moved to the other side of it, and its neighbours in the linked sets are sifted; the move giving the smallest largest count (then the fewest elements at that count, then the smallest total) is taken, as long as the total objective stays within `tolerance` of the start.

**tolerance**float, default 0.02

Largest relative increase of the total objective allowed by `objective="max"` (0.02 = 2 %).

**groups**dict of str to ndarray, optional

Group (cell) label of every element per set; an element then moves only inside the run of its group, so cells that are runs stay runs.

Returns:

dict of str to ndarray

Refined orders. With `"sum"` the objective is never higher than at the start; with `"max"` the largest per-element count is never higher and the total grows by at most `tolerance`.

Examples

```
>>> import numpy as np
>>> from cocross import Schema
>>> s = Schema()
>>> _ = s.add_relation("a", "b", np.eye(4))
>>> out = refine_orders(s, {"a": np.array([1, 0, 2, 3]), "b": np.arange(4)})
>>> out["a"].tolist()
[0, 1, 2, 3]

```

In the book

Explained in [Chapter 6, Co-ordering many tables](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html); also used in [Chapter 8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html), [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). Worked examples with parameter studies: [Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html#sphx-glr-auto-examples-book-ch06c-dsm-modules-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use refine_orders

!

[Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html)

Keeping the modules of a DSM whole
