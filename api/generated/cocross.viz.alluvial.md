> Rank flows across periods: every element is a band from its rank in one period to the next. Each period is a column of boxes, one per element in its order (first at the top);

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.alluvial.html

# cocross.viz.alluvial

cocross.viz.alluvial(*orders_by_time*, *labels=None*, *highlight=None*, ***, *names=None*, *groups=None*, *weights=None*, *title=None*, *ax=None*, *figsize=None*, *theme=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/layered.html#alluvial)

Rank flows across periods: every element is a band from its rank in one period to the next.

Each period is a column of boxes, one per element in its order (first at the top); a band joins an element’s boxes in consecutive periods, so a stable order gives straight bands and a reordering shows as bands that cross. Elements may enter or leave when the orders are given as lists of labels. The margin gives the number of swapped pairs between consecutive periods.

Parameters:

**orders_by_time**list or dict of sequences

One order per period: element indices (with `labels`) or element labels (elements may differ between periods); a dict gives the period names.

**labels**sequence of str, optional

Element names when the orders hold indices.

**highlight**int or sequence, optional

Elements drawn in colour (labels or indices), or the number of elements with the largest rank changes; default all coloured by `groups` or by their first rank.

**names**sequence of str, optional

Period names (override the dict keys).

**groups**sequence, optional

Group of every element (indices mode) for the band colours.

**weights**sequence of float, optional

Element weights: box height and band width.

**title**str, optional

Axes title.

**ax**matplotlib Axes, optional

Draw into this axes instead of a new figure.

**figsize**(float, float), optional

Figure size in inches (new figure only); the label font follows the box height (at least 5 points; below that only highlighted elements are named).

**theme**{“default”, “pe”} or Theme, optional

Colour theme.

Returns:

matplotlib.figure.Figure

In the book

Explained in [Chapter 12, A catalogue of views](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html); also used in [Chapter 8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
