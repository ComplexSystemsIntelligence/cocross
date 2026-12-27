> A sequence of schemas whose row blocks drift over time. The same rows and columns appear in every period.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_temporal.html

# cocross.datasets.make_temporal

cocross.datasets.make_temporal(*n_periods=5*, *n_rows=50*, *n_cols=30*, *n_blocks=4*, *drift=0.1*, *density=0.6*, *noise=0.05*, *weights='binary'*, *shuffle=True*, *random_state=None*, *names=('unit','feature')*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/datasets.html#make_temporal)

A sequence of schemas whose row blocks drift over time.

The same rows and columns appear in every period. From one period to the next a share `drift` of the rows moves to a neighbouring block, so a good sequence of orders changes a little, not completely.

Parameters:

**n_periods**int, default 5

**n_rows, n_cols**int

Set sizes.

**n_blocks**int, default 4

**drift**float, default 0.1

Share of rows that change block between consecutive periods.

**density, noise**float

**weights**{“binary”, “counts”, “lognormal”}, default “binary”

**shuffle**bool, default True

One random presentation order, the same in every period.

**random_state**int, optional

**names**(str, str), default (“unit”, “feature”)

Returns:

**schemas**list of Schema

One pair schema per period.

**truth**dict

`labels` and `orders` are lists with one dict per period; `moved` lists the rows that changed block at every step.

Examples

```
>>> schemas, truth = make_temporal(3, 20, 10, 2, random_state=0)
>>> len(schemas), len(truth["moved"])
(3, 2)

```

In the book

Explained in [Chapter 8, Context, anchors and time](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html). Worked examples with parameter studies: [Finding the elements that move](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08b_time.html#sphx-glr-auto-examples-book-ch08b-time-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use make_temporal

!

[Orders over time: stable pictures of drifting blocks](https://complexsystemsintelligence.github.io/cocross/auto_examples/12_temporal_orders.html)

Orders over time: stable pictures of drifting blocks

!

[Finding the elements that move](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08b_time.html)

Finding the elements that move
