> Expected crossings when every link exists only with a probability. Links appear independently, link e with probability p_e;

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.probabilistic_crossings.html

# cocross.metrics.probabilistic_crossings

cocross.metrics.probabilistic_crossings(*probabilities*, *row_order=None*, *col_order=None*, *weights=None*, *signed=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/metrics.html#probabilistic_crossings)

Expected crossings when every link exists only with a probability.

Links appear independently, link `e` with probability `p_e`; two links cross at cost `w_ew_f`, so the expectation is the crossing number of the matrix `P*W` (`E[X_eX_f]=p_ep_f` for distinct links).

Parameters:

**probabilities**array-like or sparse

Link probabilities in `[0,1]`.

**row_order, col_order**array of int, optional

**weights**array-like or sparse, optional

Link weights (ones when omitted); signs are used when `signed`.

**signed**bool, default False

Returns:

float

The expected (weighted) crossing number.

In the book

Explained in [Chapter 4, Crossings and barycentric coordinates](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html). Worked examples with parameter studies: [Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html#sphx-glr-auto-examples-book-ch04b-beyond-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use probabilistic_crossings

!

[Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html)

Crossings of chains, records and uncertain links
