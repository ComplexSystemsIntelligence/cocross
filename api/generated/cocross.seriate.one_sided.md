> Order one side of a table while the other side keeps a fixed order. This is the one-sided crossing minimisation problem, the building block of every sweep: with the columns fixed (side="row") the crossings between two rows depend…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.one_sided.html

# cocross.seriate.one_sided

cocross.seriate.one_sided(*matrix*, *fixed_order*, *method='barycenter'*, ***, *side='row'*, *weighting=None*, *signed=False*, *random_state=None*, ***method_kw*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/seriate.html#one_sided)

Order one side of a table while the other side keeps a fixed order.

This is the one-sided crossing minimisation problem, the building block of every sweep: with the columns fixed (`side="row"`) the crossings between two rows depend only on which of them comes first, so the problem is a linear ordering problem (Jünger and Mutzel 1997).

Parameters:

**matrix**array-like or sparse matrix of shape (n_rows, n_cols)

Link weights.

**fixed_order**array of int

Order of the fixed side (the columns when `side="row"`).

**method**str, default “barycenter”

`"identity"`, `"random"`, `"degree"`, `"barycenter"` (weighted mean position of the neighbours), `"median"` (weighted median; Eades and Wormald 1994), `"greedy_insertion"` (insert elements, heaviest first, at the slot of fewest crossings), `"adjacent"` and `"sifting"` (barycentre, then adjacent exchange or sifting on the crossing matrix; Matuszewski et al. 1999), `"exact"` (the optimum, [`cocross.exact.one_sided_exact()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.one_sided_exact.html#cocross.exact.one_sided_exact)) or `"anneal"` (barycentre, then simulated annealing on the crossing matrix with `n_steps`, `window`, `t_ratio`).

**side**{“row”, “col”}, default “row”

The free side.

**weighting**str, optional

Transform of [`cocross.weights.transform_matrix()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.transform_matrix.html#cocross.weights.transform_matrix) applied first.

**signed**bool, default False

Mirror rule for negative links.

**random_state**int or None

Seed (`random` and `anneal`).

****method_kw**

`time_limit` for `exact`; `n_steps`, `window`, `t_ratio` for `anneal`.

Returns:

ndarray of int

Order of the free side.

References

Jünger, M. and Mutzel, P. (1997). 2-layer straightline crossing minimization: performance of exact and heuristic algorithms. *Journal of Graph Algorithms and Applications* 1(1), 1-25. doi:10.7155/jgaa.00001

Examples

```
>>> import numpy as np
>>> one_sided(np.array([[0, 1], [1, 0]]), [0, 1], "exact").tolist()
[1, 0]

```

In the book

Explained in [Chapter 5, Ordering a single table](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html); also used in [Chapter 4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html), [Chapter 8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html). Worked examples with parameter studies: [Counting crossings and checking the heuristics](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04a_counting.html#sphx-glr-auto-examples-book-ch04a-counting-py), [Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html#sphx-glr-auto-examples-book-ch05a-methods-py), [Weighting a count table before ordering](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html#sphx-glr-auto-examples-book-ch05b-weighting-py), [Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html#sphx-glr-auto-examples-book-ch08a-context-anchor-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use one_sided

!

[Counting crossings and checking the heuristics](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04a_counting.html)

Counting crossings and checking the heuristics

!

[Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html)

Comparing ordering methods on the Southern Women

!

[Weighting a count table before ordering](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html)

Weighting a count table before ordering

!

[Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html)

Roles, a supplementary test and a goal in a product knowledge graph
