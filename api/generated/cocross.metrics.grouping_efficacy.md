> Grouping efficacy of a cell assignment (Kumar and Chandrasekharan 1990). Source: doi:10.1080/00207549008942706.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.grouping_efficacy.html

# cocross.metrics.grouping_efficacy

cocross.metrics.grouping_efficacy(*matrix*, *row_labels*, *col_labels*, *weighted=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/metrics.html#grouping_efficacy)

Grouping efficacy of a cell assignment (Kumar and Chandrasekharan 1990).

Source: doi:10.1080/00207549008942706.

`GE=(e-e_out)/(e+e_void)` with `e` the number of links (ones), `e_out` the exceptional links outside the diagonal blocks and `e_void` the empty entries inside the blocks. A block is the set of entries whose row and column carry the same cell label.

Parameters:

**matrix**array-like or sparse matrix

Incidence (any non-zero is a one) or weights.

**row_labels, col_labels**array of int

Cell of every row and every column (negative means “no cell”).

**weighted**bool, default False

Count link weights instead of ones; a void then costs the mean link weight.

Returns:

float

In `[0,1]`; 1 for perfect blocks without voids or exceptions.

In the book

Explained in [Chapter 9, From orders to cells](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html); also used in [Chapter 6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html), [Chapter 12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html). Worked examples with parameter studies: [Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html#sphx-glr-auto-examples-book-ch06c-dsm-modules-py), [Cell measures and objectives, weighted and binarised](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09a_metrics.html#sphx-glr-auto-examples-book-ch09a-metrics-py), [One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html#sphx-glr-auto-examples-book-ch12a-views-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
