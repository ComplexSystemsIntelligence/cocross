> Normalised conflict of a decision problem. The weighted crossings of all criterion pairs divided by their expectation when the criteria ranked the alternatives independently at random: 0 when all criteria agree, about 1 for…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_index.html

# cocross.mcdm.conflict_index

cocross.mcdm.conflict_index(*performance*, *weights=None*, *maximise=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/mcdm.html#conflict_index)

Normalised conflict of a decision problem.

The weighted crossings of all criterion pairs divided by their expectation when the criteria ranked the alternatives independently at random: 0 when all criteria agree, about 1 for unrelated criteria, above 1 for systematically opposed criteria.

Parameters:

**performance**array-like of shape (n_alternatives, n_criteria)

**weights**array-like of shape (n_criteria,), optional

**maximise**bool or sequence of bool, optional

Returns:

float

In the book

Explained in [Chapter 11, Crossings as conflicts in decisions](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html); also used in [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [Conflicts, decision chains and the least contradictory ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html#sphx-glr-auto-examples-book-ch11b-conflicts-py), [A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html#sphx-glr-auto-examples-book-ch14c-ranking-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use conflict_index

!

[Crossings as conflicts: a decision chain and its conflict map](https://complexsystemsintelligence.github.io/cocross/auto_examples/09_mcdm_conflict_map.html)

Crossings as conflicts: a decision chain and its conflict map

!

[Conflicts, decision chains and the least contradictory ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html)

Conflicts, decision chains and the least contradictory ranking

!

[A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html)

A university ranking: conflicts, consensus and leagues
