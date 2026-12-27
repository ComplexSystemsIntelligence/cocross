> Crossings between every pair of criterion axes. Entry (k, l) is the number of alternative pairs that criteria k and l rank in opposite directions (discordant pairs);

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_matrix.html

# cocross.mcdm.conflict_matrix

cocross.mcdm.conflict_matrix(*performance*, *maximise=None*, *normalized=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/mcdm.html#conflict_matrix)

Crossings between every pair of criterion axes.

Entry `(k,l)` is the number of alternative pairs that criteria `k` and `l` rank in opposite directions (discordant pairs); drawn as parallel coordinates these are the crossings between the two axes. Ties on either criterion are not conflicts.

Parameters:

**performance**array-like of shape (n_alternatives, n_criteria)

**maximise**bool or sequence of bool, optional

Cost criteria are reversed first.

**normalized**bool, default False

Divide by the number of alternative pairs.

Returns:

pandas.DataFrame of shape (n_criteria, n_criteria)

In the book

Explained in [Chapter 12, A catalogue of views](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html); also used in [Chapter 11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [Conflicts, decision chains and the least contradictory ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html#sphx-glr-auto-examples-book-ch11b-conflicts-py), [A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html#sphx-glr-auto-examples-book-ch14c-ranking-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use conflict_matrix

!

[Crossings as conflicts: a decision chain and its conflict map](https://complexsystemsintelligence.github.io/cocross/auto_examples/09_mcdm_conflict_map.html)

Crossings as conflicts: a decision chain and its conflict map

!

[Conflicts, decision chains and the least contradictory ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html)

Conflicts, decision chains and the least contradictory ranking

!

[A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html)

A university ranking: conflicts, consensus and leagues
