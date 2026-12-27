> Ranking from pairwise comparisons by spectral seriation (SerialRank). Following Fogel, d’Aspremont and Vojnovic (NIPS 2014), the comparisons C[i, j] = +1 (i beats j), -1 (j beats i) or 0 (tie or missing) give the similarity S =…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.serialrank.html

# cocross.rank.serialrank

cocross.rank.serialrank(*pairwise*, *return_scores=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/rank.html#serialrank)

Ranking from pairwise comparisons by spectral seriation (SerialRank).

Following Fogel, d’Aspremont and Vojnovic (NIPS 2014), the comparisons `C[i,j]=+1` (`i` beats `j`), `-1` (`j` beats `i`) or `0` (tie or missing) give the similarity `S=(n11^T+CC^T)/2`, the number of agreeing comparisons of two items with all others. The Fiedler vector of the Laplacian of `S` orders the items.

Parameters:

**pairwise**array-like of shape (n, n)

Either a comparison matrix with entries in `{-1,0,1}`, an AHP reciprocal matrix (`a_ij>1` means `i` preferred) or any non-negative win matrix; `sign(P-P^T)` is used. NaN means missing.

**return_scores**bool, default False

Also return the Fiedler vector (oriented so that high is better).

Returns:

**order**ndarray of int

Items from best to worst.

**scores**ndarray, optional

The oriented Fiedler vector.

In the book

Explained in [Chapter 10, Orders as rankings](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
