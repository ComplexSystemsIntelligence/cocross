> Heat map of criterion-pair conflicts (crossings), seriated. Conflict of every criterion pair, e.g. the number of alternative pairs ranked oppositely by the two criteria.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.conflict_map.html

# cocross.viz.conflict_map

cocross.viz.conflict_map(*conflict_matrix*, *labels=None*, *order=None*, ***, *annotate='auto'*, *title=None*, *ax=None*, *figsize=None*, *theme=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/static.html#conflict_map)

Heat map of criterion-pair conflicts (crossings), seriated.

Parameters:

**conflict_matrix**array-like or DataFrame of shape (k, k)

Conflict of every criterion pair, e.g. the number of alternative pairs ranked oppositely by the two criteria.

**labels**sequence of str, optional

Criterion names (default the DataFrame index).

**order**sequence of int, optional

Order of the criteria; default a seriation that puts criteria with little conflict next to each other.

**annotate**bool or “auto”, default “auto”

Write the values; “auto” up to 14 criteria (and when they fit at 5 points or more).

**title**str, optional

Figure title.

**ax**matplotlib Axes, optional

Draw into this axes instead of a new figure.

**figsize**(float, float), optional

Figure size in inches (new figure only); fonts follow the space.

**theme**{“default”, “pe”} or Theme, optional

Colour theme.

Returns:

matplotlib.figure.Figure

In the book

Explained in [Chapter 12, A catalogue of views](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html); also used in [Chapter 11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [Conflicts, decision chains and the least contradictory ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html#sphx-glr-auto-examples-book-ch11b-conflicts-py), [A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html#sphx-glr-auto-examples-book-ch14c-ranking-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use conflict_map

!

[Crossings as conflicts: a decision chain and its conflict map](https://complexsystemsintelligence.github.io/cocross/auto_examples/09_mcdm_conflict_map.html)

Crossings as conflicts: a decision chain and its conflict map

!

[Conflicts, decision chains and the least contradictory ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html)

Conflicts, decision chains and the least contradictory ranking

!

[A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html)

A university ranking: conflicts, consensus and leagues
