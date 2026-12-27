> Optimal order of the free layer for a fixed order of the other layer. Order of the fixed layer. Mirror negative links (side="row" only). Solver time limit in seconds; practical up to about 25-40 free elements.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.one_sided_exact.html

# cocross.exact.one_sided_exact

cocross.exact.one_sided_exact(*matrix*, *fixed_order*, *side='row'*, *signed=False*, *time_limit=60.0*, *return_status=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/exact.html#one_sided_exact)

Optimal order of the free layer for a fixed order of the other layer.

Parameters:

**matrix**array-like or sparse

**fixed_order**array of int

Order of the fixed layer.

**side**{“row”, “col”}, default “row”

The free layer.

**signed**bool, default False

Mirror negative links (`side="row"` only).

**time_limit**float or None, default 60

Solver time limit in seconds; practical up to about 25-40 free elements.

**return_status**bool, default False

Also return whether optimality was proved.

Returns:

**order**ndarray of int

Order of the free layer.

**value**float

Its weighted crossing number.

**optimal**bool

Only with `return_status=True`.

Examples

```
>>> M = np.array([[0, 1], [1, 0]])
>>> one_sided_exact(M, np.array([0, 1]))
(array([1, 0]), 0.0)

```

In the book

Explained in [Chapter 4, Crossings and barycentric coordinates](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html); also used in [Chapter 5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html). Worked examples with parameter studies: [Counting crossings and checking the heuristics](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04a_counting.html#sphx-glr-auto-examples-book-ch04a-counting-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use one_sided_exact

!

[Counting crossings and checking the heuristics](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04a_counting.html)

Counting crossings and checking the heuristics
