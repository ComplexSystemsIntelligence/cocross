> Crossings that the links of every row and every column take part in. A crossing involves two links, hence two rows and two columns; it is charged in full to each of them.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.per_element_crossings.html

# cocross.metrics.per_element_crossings

cocross.metrics.per_element_crossings(*matrix*, *row_order=None*, *col_order=None*, ***, *signed=False*, *weighted=True*, *pair='product'*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/metrics.html#per_element_crossings)

Crossings that the links of every row and every column take part in.

A crossing involves two links, hence two rows and two columns; it is charged in full to each of them. So `row_counts[i]` is the summed cost of the crossings on the links of row `i`, and both arrays add up to twice [`crossings()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html#cocross.metrics.crossings). The largest entries point at the elements that a local refinement should move first, and a view can shade elements by them.

Parameters:

**matrix**array-like or sparse matrix of shape (n_rows, n_cols)

Link weights; zero means no link.

**row_order, col_order**array of int, optional

Orders of the two layers; identity when omitted. For a one-mode relation pass the same order twice; the crossings of element `i` are then `row_counts[i]+col_counts[i]` (a crossing between a link leaving `i` and a link entering `i` is counted twice).

**signed**bool, default False

Draw negative links to the mirror position of their column.

**weighted**bool, default True

Use the link weights; with False every link counts 1.

**pair**{“product”, “min”, “max”, “unit”}, default “product”

Cost of one crossing (see [`crossings()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html#cocross.metrics.crossings)).

Returns:

**row_counts**ndarray of shape (n_rows,)

**col_counts**ndarray of shape (n_cols,)

Indexed by element (not by position).

Examples

```
>>> r, c = per_element_crossings(np.array([[0, 1, 0], [1, 0, 0], [0, 0, 1]]))
>>> r.tolist(), c.tolist()
([1.0, 1.0, 0.0], [1.0, 1.0, 0.0])

```

In the book

Explained in [Chapter 4, Crossings and barycentric coordinates](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html); also used in [Chapter 1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html). Worked examples with parameter studies: [A first look at the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch01a_first_look.html#sphx-glr-auto-examples-book-ch01a-first-look-py), [Counting crossings and checking the heuristics](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04a_counting.html#sphx-glr-auto-examples-book-ch04a-counting-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use per_element_crossings

!

[A first look at the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch01a_first_look.html)

A first look at the Southern Women

!

[Counting crossings and checking the heuristics](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04a_counting.html)

Counting crossings and checking the heuristics
