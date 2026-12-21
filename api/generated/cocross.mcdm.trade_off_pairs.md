> Alternative pairs in the strongest trade-off. For a pair (a, b) the criteria favouring a and those favouring b are weighed; the trade-off strength is the smaller of the two (0 when one dominates the other).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.trade_off_pairs.html

# cocross.mcdm.trade_off_pairs

cocross.mcdm.trade_off_pairs(*performance*, *weights=None*, *maximise=None*, *top=10*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/mcdm.html#trade_off_pairs)

Alternative pairs in the strongest trade-off.

For a pair `(a,b)` the criteria favouring `a` and those favouring `b` are weighed; the trade-off strength is the smaller of the two (0 when one dominates the other). A strong pair is one whose polylines cross between heavy criteria.

Parameters:

**performance**array-like of shape (n_alternatives, n_criteria)

**weights**array-like of shape (n_criteria,), optional

**maximise**bool or sequence of bool, optional

**top**int or None, default 10

Number of pairs returned (all non-dominated pairs with None).

Returns:

pandas.DataFrame

`a`, `b` (names), `a_better`, `b_better` (criterion weight favouring each), `strength`, `crossings` (criterion pairs on which the two cross) and `criteria_a` / `criteria_b`.

In the book

Explained in [Chapter 11, Crossings as conflicts in decisions](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html). Worked examples with parameter studies: [Conflicts, decision chains and the least contradictory ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html#sphx-glr-auto-examples-book-ch11b-conflicts-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use trade_off_pairs

!

[Crossings as conflicts: a decision chain and its conflict map](https://complexsystemsintelligence.github.io/cocross/auto_examples/09_mcdm_conflict_map.html)

Crossings as conflicts: a decision chain and its conflict map

!

[Conflicts, decision chains and the least contradictory ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html)

Conflicts, decision chains and the least contradictory ranking
