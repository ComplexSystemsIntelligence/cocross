> Alpha-cut of triangular fuzzy numbers (low, mode, high). The three points of every triangular number. Membership level in [0, 1]. low + alpha (mode - low) and high - alpha (high - mode).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.alpha_cut.html

# cocross.weights.alpha_cut

cocross.weights.alpha_cut(*low*, *mode*, *high*, *alpha*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/weights.html#alpha_cut)

Alpha-cut of triangular fuzzy numbers `(low,mode,high)`.

Parameters:

**low, mode, high**array-like

The three points of every triangular number.

**alpha**float

Membership level in `[0,1]`.

Returns:

**lower, upper**ndarray

`low+alpha(mode-low)` and `high-alpha(high-mode)`.

In the book

Explained in [Chapter 7, Weights, signs and uncertainty in multipartite networks](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
