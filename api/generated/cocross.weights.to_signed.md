> Turn a non-negative matrix into a signed one by centring. Above-average entries become attractive, below-average ones repulsive. Subtract row means, column means, both (double centring) or the grand mean.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.to_signed.html

# cocross.weights.to_signed

cocross.weights.to_signed(*matrix*, *center='row'*, *scale=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/weights.html#to_signed)

Turn a non-negative matrix into a signed one by centring.

Above-average entries become attractive, below-average ones repulsive.

Parameters:

**matrix**array-like or sparse

**center**{“row”, “col”, “both”, “global”}, default “row”

Subtract row means, column means, both (double centring) or the grand mean.

**scale**bool, default False

Divide by the standard deviation of the centred values.

Returns:

ndarray

In the book

Explained in [Chapter 7, Weights, signs and uncertainty in multipartite networks](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
