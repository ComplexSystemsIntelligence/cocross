> Bump chart: the rank of every element across several orders. Orders (element indices, first to last), one per table, method or period; a dict gives the column names.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.rank_bump.html

# cocross.viz.rank_bump

cocross.viz.rank_bump(*orders_list*, *labels=None*, ***, *names=None*, *highlight=6*, *title=None*, *ax=None*, *figsize=None*, *theme=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/static.html#rank_bump)

Bump chart: the rank of every element across several orders.

Parameters:

**orders_list**list or dict of array-like

Orders (element indices, first to last), one per table, method or period; a dict gives the column names.

**labels**sequence of str, optional

Element names.

**names**sequence of str, optional

Column names (override the dict keys).

**highlight**int or sequence of int, default 6

Elements drawn in colour: a list of element indices, or the number of elements with the largest rank changes; the others are grey.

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

Explained in [Chapter 12, A catalogue of views](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use rank_bump

!

[Orders as rankings: leagues, intervals and consensus](https://complexsystemsintelligence.github.io/cocross/auto_examples/08_ranking_and_consensus.html)

Orders as rankings: leagues, intervals and consensus

!

[Orders over time: stable pictures of drifting blocks](https://complexsystemsintelligence.github.io/cocross/auto_examples/12_temporal_orders.html)

Orders over time: stable pictures of drifting blocks
