> Perturbed copies of a schema for uncertainty analysis. Noise level: the log-standard deviation for "lognormal" (mean preserving), the relative half-width for "interval" and "fuzzy" when no bounds are given;

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.sample_weights.html

# cocross.weights.sample_weights

cocross.weights.sample_weights(*schema*, *n=20*, *scale=0.3*, *how='lognormal'*, *rng=None*, *relations=None*, *bounds=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/weights.html#sample_weights)

Perturbed copies of a schema for uncertainty analysis.

Parameters:

**schema**Schema

**n**int, default 20

Number of copies.

**scale**float, default 0.3

Noise level: the log-standard deviation for `"lognormal"` (mean preserving), the relative half-width for `"interval"` and `"fuzzy"` when no `bounds` are given; unused by the bootstrap.

**how**{“lognormal”, “bootstrap”, “interval”, “fuzzy”}, default “lognormal”

`"bootstrap"` resamples the links of every relation with replacement (a link drawn k times gets k times its weight; links not drawn vanish). `"interval"` draws every weight uniformly from its interval. `"fuzzy"` treats every weight as a triangular fuzzy number (bounds and the observed weight as the mode), draws an alpha level per copy and samples uniformly within the alpha-cut.

**rng**int, numpy Generator or None

Seed or generator.

**relations**list of str, optional

Relations to perturb (all by default).

**bounds**dict of str to (low, high), optional

Interval or fuzzy support per relation name (matrices of the relation’s shape).

Returns:

list of Schema

Examples

```
>>> import numpy as np
>>> from cocross import Schema
>>> s = Schema()
>>> _ = s.add_relation("a", "b", np.ones((3, 3)))
>>> len(sample_weights(s, n=4, rng=0))
4

```

In the book

Explained in [Chapter 7, Weights, signs and uncertainty in multipartite networks](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html). Worked examples with parameter studies: [A signed roof and uncertain ratings in a QFD chain](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07b_signed_uncertain.html#sphx-glr-auto-examples-book-ch07b-signed-uncertain-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use sample_weights

!

[A signed roof and uncertain ratings in a QFD chain](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07b_signed_uncertain.html)

A signed roof and uncertain ratings in a QFD chain
