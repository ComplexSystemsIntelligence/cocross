> Crossings carried by every element: the weighted crossings of its links. For element u of a set, the count is the sum over the active relations of the set of lambda_m times the weight of the crossings in which a link of u takes…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.element_crossings.html

# cocross.refine.element_crossings

cocross.refine.element_crossings(*schema*, *orders*, *normalized=False*, *sets=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/refine.html#element_crossings)

Crossings carried by every element: the weighted crossings of its links.

For element `u` of a set, the count is the sum over the active relations of the set of `lambda_m` times the weight of the crossings in which a link of `u` takes part (a crossing of the links `(a,b)` and `(c,d)` costs `w_abw_cd` and is counted once for each of `a`, `b`, `c` and `d`). Summed over one side of a two-mode relation the counts give twice its crossings. In a one-mode relation an element is counted on its row side and on its column side.

Parameters:

**schema**Schema

**orders**dict of str to ndarray

Order of every set.

**normalized**bool, default False

Divide every relation by its expected crossings (the scale of the normalised objective).

**sets**list of str, optional

Sets to report; all by default.

Returns:

dict of str to ndarray

Count per element (indexed by element) of every reported set.

Examples

```
>>> import numpy as np
>>> from cocross import Schema
>>> s = Schema()
>>> _ = s.add_relation("a", "b", np.array([[0, 1], [1, 0]]))
>>> element_crossings(s, {"a": np.arange(2), "b": np.arange(2)})["a"].tolist()
[1.0, 1.0]

```

In the book

Explained in [Chapter 14, Case studies](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html); also used in [Chapter 6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html). Worked examples with parameter studies: [Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html#sphx-glr-auto-examples-book-ch06b-chain-cycle-py), [Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html#sphx-glr-auto-examples-book-ch06c-dsm-modules-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use element_crossings

!

[Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html)

Co-ordering chains and cycles

!

[Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html)

Keeping the modules of a DSM whole
