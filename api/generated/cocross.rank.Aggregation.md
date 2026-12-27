> Items from best to worst. Score of every item (indexed by item); higher is better. Explained in Chapter 10, Orders as rankings. All parameters are tabulated in Appendix D, Parameter reference, of the PDF.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.Aggregation.html

# cocross.rank.Aggregation

classcocross.rank.Aggregation(*order*, *scores*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/rank.html#Aggregation)

Bases: [`NamedTuple`](https://docs.python.org/3/library/typing.html#typing.NamedTuple)

Result of [`aggregate()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.aggregate.html#cocross.rank.aggregate).

Attributes:

**order**ndarray of int

Items from best to worst.

**scores**ndarray of float

Score of every item (indexed by item); higher is better.

order

Alias for field number 0

scores

Alias for field number 1

In the book

Explained in [Chapter 10, Orders as rankings](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use Aggregation

!

[Aggregating rankings: six rules compared](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10a_aggregation.html)

Aggregating rankings: six rules compared
