> Aggregate the rankings of several judges into one ranking. Every judge ranks the same n items, by an order (best first) or by scores (higher is better, ties allowed).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.aggregate.html

# cocross.rank.aggregate

cocross.rank.aggregate(*rankings*, *method='borda'*, *weights=None*, ***, *from_orders=None*, *damping=0.05*, *exact_max_n=12*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/rank.html#aggregate)

Aggregate the rankings of several judges into one ranking.

Every judge ranks the same `n` items, by an order (best first) or by scores (higher is better, ties allowed). The *Borda points* of an item for a judge are the number of items it beats plus half the items it ties with (`n-1` for the best of a strict order). `P[i,j]` is the weighted share of judges that strictly prefer `i` to `j`.

`"borda"`

score = weighted mean Borda points.

`"copeland"`

score = number of items that `i` beats in the weighted pairwise majority (`P[i,j]>P[j,i]`) minus the number that beat it (Copeland’s method; Saari and Merlin 1996, doi:10.1007/bf01212012).

`"median"`

score = `n-1` minus the weighted median position (0 = first).

`"mc4"`

the Markov chain MC4 of Dwork, Kumar, Naor and Sivakumar (2001, doi:10.1145/371920.372165): from item `i` pick an item `j` uniformly; move to `j` when a majority of the judges that separate the two prefer `j`, else stay. The score is the stationary probability. A uniform jump with probability `damping` (as in PageRank) makes the chain ergodic, so every item gets a positive score.

`"kemeny"`

the order minimising the weighted number of judge-pair disagreements (the Kemeny-Young consensus, Young and Levenglick 1978, doi:10.1137/0135023): exact by dynamic programming over subsets up to `exact_max_n` items ([`kemeny_exact()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kemeny_exact.html#cocross.rank.kemeny_exact)), else insertion local search from Borda ([`kemeny_refine()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kemeny_refine.html#cocross.rank.kemeny_refine)); score = `n-1-position`.

`"serialrank"`

spectral seriation of the comparison matrix `C=P-P^T` (Fogel, d’Aspremont and Vojnovic 2014, NeurIPS 27; [`serialrank()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.serialrank.html#cocross.rank.serialrank)): the similarity `(n+CC^T)/2` keeps the size of the majorities; score = the oriented Fiedler vector of its Laplacian.

Ties in the score are broken by the Borda score, then by item index.

Parameters:

**rankings**list of orders, array-like or DataFrame of shape (n_judges, n_items)

Orders (item indices, best first) or a judges x items score matrix.

**method**{“borda”, “copeland”, “median”, “mc4”, “kemeny”, “serialrank”}, default “borda”

**weights**array-like of shape (n_judges,), optional

Weight of every judge; equal when omitted.

**from_orders**bool, optional

Read `rankings` as orders; guessed when omitted (a list of permutations is read as orders, an array or DataFrame as scores).

**damping**float, default 0.05

Probability of the uniform jump of MC4.

**exact_max_n**int, default 12

Largest number of items solved exactly by `"kemeny"`.

Returns:

Aggregation

`order` (best first) and `scores` (per item, higher is better).

References

Dwork, C., Kumar, R., Naor, M. and Sivakumar, D. (2001). Rank aggregation methods for the Web. *Proceedings of the 10th International Conference on World Wide Web*. doi:10.1145/371920.372165

Young, H. P. and Levenglick, A. (1978). A consistent extension of Condorcet’s election principle. *SIAM J. Applied Mathematics*. doi:10.1137/0135023

Saari, D. G. and Merlin, V. R. (1996). The Copeland method I. *Economic Theory*. doi:10.1007/bf01212012

Examples

Three judges rank four items. Borda points are 3, 2, 1, 0 by position; item 0 collects 3 + 3 + 2 = 8 points, item 1 gets 2 + 1 + 3 = 6.

```
>>> judges = [[0, 1, 2, 3], [0, 2, 1, 3], [1, 0, 3, 2]]
>>> res = aggregate(judges, "borda")
>>> res.order.tolist(), (3 * res.scores).round(6).tolist()
([0, 1, 2, 3], [8.0, 6.0, 3.0, 1.0])
>>> aggregate(judges, "copeland").scores.tolist()
[3.0, 1.0, -1.0, -3.0]
>>> aggregate(judges, "kemeny").order.tolist()
[0, 1, 2, 3]

```

In the book

Explained in [Chapter 10, Orders as rankings](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html); also used in [Chapter 12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html). Worked examples with parameter studies: [Aggregating rankings: six rules compared](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10a_aggregation.html#sphx-glr-auto-examples-book-ch10a-aggregation-py), [Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html#sphx-glr-auto-examples-book-ch10b-intervals-srd-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use aggregate

!

[Aggregating rankings: six rules compared](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10a_aggregation.html)

Aggregating rankings: six rules compared

!

[Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html)

Rank intervals, leagues and SRD for a university ranking
