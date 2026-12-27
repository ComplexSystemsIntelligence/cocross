> Per-element rank intervals as horizontal bars, best first. Lower and upper rank (or percentile) of every element, optionally a point value (median) as third column.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.rank_intervals.html

# cocross.viz.rank_intervals

cocross.viz.rank_intervals(*intervals*, *labels=None*, ***, *point=None*, *leagues=None*, *percent=None*, *title=None*, *ax=None*, *figsize=None*, *theme=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/static.html#rank_intervals)

Per-element rank intervals as horizontal bars, best first.

Parameters:

**intervals**DataFrame, array of shape (n, 2) or (n, 3), or dict

Lower and upper rank (or percentile) of every element, optionally a point value (median) as third column. DataFrame columns are matched by name (`lower`/`low`/`lo`, `upper`/`high`/`hi`, `median`/`point`/`rank`/`mean`), and its index gives labels.

**labels**sequence of str, optional

Element names.

**point**sequence of float, optional

Point value per element (overrides the one found in `intervals`).

**leagues**sequence, optional

League (cell) of every element: bars coloured by league.

**percent**bool, optional

Axis in percentiles; default when every value lies in `[0,1]`.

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

Explained in [Chapter 12, A catalogue of views](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html); also used in [Chapter 7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html), [Chapter 10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [A signed roof and uncertain ratings in a QFD chain](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07b_signed_uncertain.html#sphx-glr-auto-examples-book-ch07b-signed-uncertain-py), [Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html#sphx-glr-auto-examples-book-ch10b-intervals-srd-py), [A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html#sphx-glr-auto-examples-book-ch14c-ranking-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use rank_intervals

!

[Orders as rankings: leagues, intervals and consensus](https://complexsystemsintelligence.github.io/cocross/auto_examples/08_ranking_and_consensus.html)

Orders as rankings: leagues, intervals and consensus

!

[A signed roof and uncertain ratings in a QFD chain](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07b_signed_uncertain.html)

A signed roof and uncertain ratings in a QFD chain

!

[Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html)

Rank intervals, leagues and SRD for a university ranking

!

[A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html)

A university ranking: conflicts, consensus and leagues
