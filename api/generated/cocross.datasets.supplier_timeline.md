> Supplier x part tables over time: slow drift and one structural break. Suppliers and parts belong to n_families part families (castings, machined parts, …) that lie on a line of related technologies: a supplier delivers most…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.supplier_timeline.html

# cocross.datasets.supplier_timeline

cocross.datasets.supplier_timeline(*n_periods=6*, *n_suppliers=24*, *n_parts=40*, *n_families=4*, ***, *drift=0.05*, *break_period=None*, *n_switch=1*, *density=0.6*, *noise=0.04*, *weights='counts'*, *shuffle=True*, *random_state=0*, *names=('supplier','part')*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/datasets.html#supplier_timeline)

Supplier x part tables over time: slow drift and one structural break.

Suppliers and parts belong to `n_families` part families (castings, machined parts, …) that lie on a line of related technologies: a supplier delivers most parts of its family, now and then a part of a neighbouring family and rarely anything else. From one period to the next a share `drift` of the parts moves to a neighbouring family (redesigns, slow drift), and the delivery volumes change a little. In `break_period``n_switch` suppliers of one family switch to the family two steps away (an acquisition, a new plant): a structural break that a sequence of orders shows as a jump over a whole block. Links are kept between periods unless the families change, so consecutive tables differ only where the story says they do.

Parameters:

**n_periods**int, default 6

**n_suppliers, n_parts**int, default 24, 40

**n_families**int, default 4

At least three, so that the switch skips a family.

**drift**float, default 0.05

Share of parts that change family between consecutive periods.

**break_period**int, optional

Period of the switch (0-based, at least 1); default the middle, `n_periods//2`.

**n_switch**int, default 1

Number of suppliers that switch.

**density, noise**float, default 0.6, 0.04

Link probability inside a family, and the base probability outside: `2*noise` to a neighbouring family, `noise/4` further away.

**weights**{“binary”, “counts”, “lognormal”}, default “counts”

Delivery volumes; counts are deliveries per period.

**shuffle**bool, default True

One random presentation order, the same in every period.

**random_state**int, optional, default 0

**names**(str, str), default (“supplier”, “part”)

Returns:

**schemas**list of Schema

One pair schema per period with the relation `"supplies"`; `meta["period"]` is its index.

**truth**dict

`labels` and `orders` (lists with one dict per period), `moved` (parts that changed family at every step), `break_period`, `switched` (indices of the switching suppliers), `from_family`, `to_family`, `n_families` and `params`.

Examples

```
>>> schemas, truth = supplier_timeline(random_state=0)
>>> len(schemas), truth["break_period"], len(truth["switched"])
(6, 3, 1)

```

In the book

Explained in [Chapter 8, Context, anchors and time](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html); also used in [Chapter 13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [Auditing a supplier-part table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch13a_anomalies.html#sphx-glr-auto-examples-book-ch13a-anomalies-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use supplier_timeline

!

[Auditing a supplier-part table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch13a_anomalies.html)

Auditing a supplier-part table
