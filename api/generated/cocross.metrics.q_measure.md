> Block-diagonality of an ordered matrix (after Pigler et al. 2016, doi:10.12700/aph.13.2.2016.2.12). The measure combines two scores, each 0 for a random order and 1 for a perfect pattern:

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.q_measure.html

# cocross.metrics.q_measure

cocross.metrics.q_measure(*matrix*, *row_order=None*, *col_order=None*, *alpha=0.5*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/metrics.html#q_measure)

Block-diagonality of an ordered matrix (after Pigler et al. 2016, doi:10.12700/aph.13.2.2016.2.12).

The measure combines two scores, each 0 for a random order and 1 for a perfect pattern:

- *diagonal concentration*`D=1-d/d_rand`, where `d` is the weighted mean distance `|x_i-y_j|` of the links from the diagonal (positions scaled to `(k+0.5)/n`) and `d_rand` is its expectation under random orders;

- *neighbour coherence*`H=(h-h_rand)/(1-h_rand)`, where `h` is the mean cosine similarity of consecutive rows and of consecutive columns, and `h_rand` the mean over all pairs (what a random order gives).

`q=alpha*D+(1-alpha)*H`. Absolute weights are used.

Parameters:

**matrix**array-like or sparse matrix

**row_order, col_order**array of int, optional

Orders (identity when omitted).

**alpha**float, default 0.5

Weight of the diagonal component.

Returns:

float

At most 1; about 0 for a random order; negative when worse than random.

In the book

Explained in [Chapter 14, Case studies](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
