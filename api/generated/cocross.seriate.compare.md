> Run several seriation methods on one table and tabulate their quality. Method names (all of METHODS by default), or a dict from a row label to keyword arguments of seriate() (including method), e.g.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.compare.html

# cocross.seriate.compare

cocross.seriate.compare(*matrix*, *methods=None*, ***, *one_mode=None*, *n_repeats=3*, *random_state=0*, *weighting=None*, *signed=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/seriate.html#compare)

Run several seriation methods on one table and tabulate their quality.

Parameters:

**matrix**array-like, sparse matrix or pandas.DataFrame

The table.

**methods**list of str or dict, optional

Method names (all of `METHODS` by default), or a dict from a row label to keyword arguments of [`seriate()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html#cocross.seriate.seriate) (including `method`), e.g. `{"barycenter(log1p)":{"method":"barycenter","weighting":"log1p"}}`.

**one_mode**bool, optional

See [`seriate()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html#cocross.seriate.seriate).

**n_repeats**int, default 3

Runs per method with seeds `random_state+r`; deterministic methods (`identity`, `degree`, `spectral`, `ra`, `roc`, `olo`) run once.

**random_state**int or None, default 0

Base seed.

**weighting**str, optional

Default weighting of every method (see [`seriate()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html#cocross.seriate.seriate)).

**signed**bool, optional

See [`seriate()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html#cocross.seriate.seriate).

Returns:

pandas.DataFrame

One row per method: `crossings` and `ratio` (mean over the runs; always counted on the input table), `bond_energy` (of the absolute input), `morans_i`, `time_s` (mean seconds), `runs` and `note` (why a method gave no result, e.g. `exact` on a large table).

Examples

```
>>> import numpy as np
>>> a = np.kron(np.eye(2), np.ones((2, 3)))[[0, 2, 1, 3]]
>>> tab = compare(a, ["identity", "barycenter"], n_repeats=1)
>>> float(tab.loc["identity", "crossings"]), float(tab.loc["barycenter", "crossings"])
(15.0, 6.0)

```

In the book

Explained in [Chapter 5, Ordering a single table](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html); also used in [Chapter 1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html), [Chapter 4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html), [Chapter 6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html), [Chapter 7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html), [Chapter 8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html), [Chapter 9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html), [Chapter 10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html), [Chapter 11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html), [Chapter 12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html), [Chapter 13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html), [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). Worked examples with parameter studies: [A first look at the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch01a_first_look.html#sphx-glr-auto-examples-book-ch01a-first-look-py), [Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html#sphx-glr-auto-examples-book-ch04b-beyond-py), [Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html#sphx-glr-auto-examples-book-ch05a-methods-py), [Weighting a count table before ordering](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html#sphx-glr-auto-examples-book-ch05b-weighting-py), [Auditing a supplier-part table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch13a_anomalies.html#sphx-glr-auto-examples-book-ch13a-anomalies-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use compare

!

[A first look at the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch01a_first_look.html)

A first look at the Southern Women

!

[Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html)

Comparing ordering methods on the Southern Women

!

[Weighting a count table before ordering](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html)

Weighting a count table before ordering
