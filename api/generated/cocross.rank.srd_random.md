> Normalised SRD values (0-100) of random rankings of n objects. Number of random rankings. Reference ranks (ties allowed); default 1..n. The distribution against which an observed SRD is judged.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.srd_random.html

# cocross.rank.srd_random

cocross.rank.srd_random(*n*, *n_random=10000*, *random_state=None*, *reference=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/rank.html#srd_random)

Normalised SRD values (0-100) of random rankings of `n` objects.

Parameters:

**n**int

Number of objects.

**n_random**int, default 10000

Number of random rankings.

**random_state**int or None

**reference**sequence of float, optional

Reference ranks (ties allowed); default `1..n`.

Returns:

ndarray of shape (n_random,)

The distribution against which an observed SRD is judged.

In the book

Explained in [Chapter 10, Orders as rankings](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html). Worked examples with parameter studies: [Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html#sphx-glr-auto-examples-book-ch10b-intervals-srd-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use srd_random

!

[Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html)

Rank intervals, leagues and SRD for a university ranking
