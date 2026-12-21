> Fit a sequence of schemas with orders that stay stable over time. One schema per period; sets are matched by name and elements by label.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.fit_sequence.html

# cocross.dynamic.fit_sequence

cocross.dynamic.fit_sequence(*schemas*, *temporal_coupling=0.5*, *coupling=None*, *sets=None*, ***cocross_kw*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/dynamic.html#fit_sequence)

Fit a sequence of schemas with orders that stay stable over time.

Parameters:

**schemas**list of Schema

One schema per period; sets are matched by name and elements by label.

**temporal_coupling**float, default 0.5

Strength of the soft anchor to the previous period’s order (relative to the average pull of the set; 0 fits every period alone). New elements get a neutral middle target.

**coupling**float, optional

Alias of `temporal_coupling`.

**sets**list of str, optional

Sets to stabilise (all shared sets by default). Sets with a user anchor keep it.

****cocross_kw**

Passed to `CoCross`.

Returns:

list of CoCross

One fitted model per period.

Examples

```
>>> import numpy as np
>>> from cocross import Schema
>>> ss = 
>>> for t in range(3):
...     s = Schema()
...     _ = s.add_relation("a", "b", np.eye(5) + 0.1 * t)
...     ss.append(s)
>>> models = fit_sequence(ss, temporal_coupling=1.0, random_state=0)
>>> len(models)
3

```

In the book

Explained in [Chapter 8, Context, anchors and time](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html); also used in [Chapter 12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html#sphx-glr-auto-examples-book-ch08a-context-anchor-py), [Finding the elements that move](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08b_time.html#sphx-glr-auto-examples-book-ch08b-time-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use fit_sequence

!

[Orders over time: stable pictures of drifting blocks](https://complexsystemsintelligence.github.io/cocross/auto_examples/12_temporal_orders.html)

Orders over time: stable pictures of drifting blocks

!

[Finding the elements that move](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08b_time.html)

Finding the elements that move
