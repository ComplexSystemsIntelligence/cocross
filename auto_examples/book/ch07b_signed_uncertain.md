> The traceability chain of an electric bicycle links customer requirements to engineering characteristics (the house of quality, with importance ratings from 1 to 9), the characteristics to each other (the roof, with synergies and…

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07b_signed_uncertain.html

# A signed roof and uncertain ratings in a QFD chain

The traceability chain of an electric bicycle links customer requirements to engineering characteristics (the house of quality, with importance ratings from 1 to 9), the characteristics to each other (the roof, with synergies and conflicts from -3 to +3), and further to functions, components and tests. This example co-orders the chain with the signed roof, studies how strongly the roof should pull, and then asks how much of the characteristic order survives when the ratings of the house are treated as uncertain, as [Chapter 7 of the book](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html) recommends.

In the book

This page is a worked example of [Chapter 7 of the book](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html), *Weights, signs and uncertainty in multipartite networks*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#worked-ch07b) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). The chapter’s other worked example: [Relation weights in a star with a dominant table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07a_relation_weights.html#sphx-glr-auto-examples-book-ch07a-relation-weights-py). Every function used below links to its page in the API reference.

## The chain and its signed roof

The roof is a one-mode relation of the characteristics with negative entries, so the schema marks it as signed; it enters as a context relation with coupling 0.5.

```Python
import numpy as np

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), datasets, metrics, rank, weights

[s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [datasets.traceability_qfd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.traceability_qfd.html#cocross.datasets.traceability_qfd)(random_state=0)
for [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) in [s.relations](https://docs.python.org/3/builtins/stdtypes.html#list):
    print(
        f"{[r.name](https://docs.python.org/3/builtins/stdtypes.html#str):12s} {[r.source](https://docs.python.org/3/builtins/stdtypes.html#str):>14s} - {[r.target](https://docs.python.org/3/builtins/stdtypes.html#str):<14s}"
        f" role {[r.role](https://docs.python.org/3/builtins/stdtypes.html#str):8s} signed {[r.signed](https://docs.python.org/3/builtins/functions.html#bool)}"
    )
[roof](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix) = [s.relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.relation)("roof").matrix
[pos](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix), [neg](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix) = [weights.split_signed](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.split_signed.html#cocross.weights.split_signed)([roof](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix))
print(
    "roof: synergy links",
    [pos.nnz](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.nnz.html#scipy.sparse.csr_matrix.nnz),
    " conflict links",
    [neg.nnz](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.nnz.html#scipy.sparse.csr_matrix.nnz),
    " negative share",
    round([weights.negative_share](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.negative_share.html#cocross.weights.negative_share)([roof](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix)), 2),
)

```

```
qfd             requirement - characteristic role core     signed False
roof         characteristic - characteristic role context  signed True
allocation      requirement - function       role core     signed False
realisation        function - component      role core     signed False
interfaces        component - component      role core     signed False
verification      component - test           role core     signed False
roof: synergy links 8  conflict links 12  negative share 0.62

```

## Co-ordering the chain

One fit orders all five sets. The characteristic order is printed with the labels; conflicting characteristics should end up far apart and synergies close together.

```Python
[model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
for [k](https://docs.python.org/3/builtins/stdtypes.html#str), [v](https://docs.python.org/3/builtins/functions.html#float) in [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross).crossing_ratios_.items():
    print(f"{[k](https://docs.python.org/3/builtins/stdtypes.html#str):12s} crossing ratio {[v](https://docs.python.org/3/builtins/functions.html#float):.2f}")
[lab](https://docs.python.org/3/builtins/stdtypes.html#list) = [s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["characteristic"].labels
[order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["characteristic"]
print([[lab](https://docs.python.org/3/builtins/stdtypes.html#list)[i][:3] for i in [order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)])

def gaps([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)):
    """Mean distance of synergy and conflict pairs in the order."""
    p = [np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)([model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["characteristic"])
    w = [np.triu](https://numpy.org/doc/stable/reference/generated/numpy.triu.html#numpy.triu)([roof.toarray](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.toarray.html#scipy.sparse.csr_matrix.toarray)())
    d = {
        sign: [abs(p[i] - p[j]) for i, j in [np.argwhere](https://numpy.org/doc/stable/reference/generated/numpy.argwhere.html#numpy.argwhere)(sel)]
        for sign, sel in (("+", w > 0), ("-", w < 0))
    }
    return [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(d["+"]), [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(d["-"])

print("mean gap of synergies %.2f, of conflicts %.2f" % gaps([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)))

```

```
qfd          crossing ratio 0.20
roof         crossing ratio 0.57
allocation   crossing ratio 0.29
realisation  crossing ratio 0.09
interfaces   crossing ratio 0.47
verification crossing ratio 0.08
['C09', 'C11', 'C07', 'C02', 'C01', 'C04', 'C03', 'C08', 'C10', 'C05', 'C06']
mean gap of synergies 1.25, of conflicts 2.50

```

## How strongly should the roof pull?

The coupling of the roof is swept from 0 (supplementary: only drawn) to 1 (core). The house becomes less clean as the roof gains influence, and the conflicts are pushed apart. The helper changes the role of the roof in a copy of the schema; the original keeps its roof as context.

```Python
def with_roof([c](https://docs.python.org/3/builtins/functions.html#float)):
    """A copy of the chain with the roof at coupling c (0: supplementary)."""
    [sc](https://docs.python.org/3/builtins/functions.html#float) = [s.copy](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.copy)()
    roof_rel = [sc.relation](https://docs.python.org/3/builtins/functions.html#float)("roof")
    if [c](https://docs.python.org/3/builtins/functions.html#float) == 0:
        roof_rel.role = "supplementary"
    elif [c](https://docs.python.org/3/builtins/functions.html#float) == 1:
        roof_rel.role, roof_rel.coupling = "core", 1.0
    else:
        roof_rel.role, roof_rel.coupling = "context", [c](https://docs.python.org/3/builtins/functions.html#float)
    return [sc](https://docs.python.org/3/builtins/functions.html#float)

print("coupling  house  roof   gap+  gap-")
for [c](https://docs.python.org/3/builtins/functions.html#float) in (0.0, 0.25, 0.5, 0.75, 1.0):
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit(with_roof([c](https://docs.python.org/3/builtins/functions.html#float)))
    [g](https://docs.python.org/3/builtins/stdtypes.html#tuple) = gaps([m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross))
    print(
        f"{[c](https://docs.python.org/3/builtins/functions.html#float):8.2f}  {[m.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict)['qfd']:.2f}"
        f"   {[m.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict)['roof']:.2f}   {[g](https://docs.python.org/3/builtins/stdtypes.html#tuple)[0]:.2f}  {[g](https://docs.python.org/3/builtins/stdtypes.html#tuple)[1]:.2f}"
    )

```

```
coupling  house  roof   gap+  gap-
    0.00  0.12   0.63   1.75  3.00
    0.25  0.14   0.60   1.50  2.83
    0.50  0.20   0.57   1.25  2.50
    0.75  0.21   0.49   1.25  2.83
    1.00  0.23   0.38   1.25  3.00

```

## Uncertain importance ratings

The ratings of the house of quality are judgements: a 9 might be a 7. `sample_weights` draws perturbed copies of the schema; only the house is perturbed, as triangular fuzzy numbers around each rating with a relative half-width of 30 per cent.

```Python
[samples](https://docs.python.org/3/builtins/stdtypes.html#list) = [weights.sample_weights](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.sample_weights.html#cocross.weights.sample_weights)(
    [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), n=30, scale=0.3, how="fuzzy", rng=0, relations=["qfd"]
)
[orders](https://docs.python.org/3/builtins/stdtypes.html#list) = [
    [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0, n_init=2).fit(x).orders_ for x in [samples](https://docs.python.org/3/builtins/stdtypes.html#list)
]
[stab](https://docs.python.org/3/builtins/stdtypes.html#dict) = [metrics.stability](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.stability.html#cocross.metrics.stability)([orders](https://docs.python.org/3/builtins/stdtypes.html#list), undirected=True)
for [k](https://docs.python.org/3/builtins/stdtypes.html#str), [v](https://docs.python.org/3/builtins/functions.html#float) in [stab](https://docs.python.org/3/builtins/stdtypes.html#dict).items():
    print(f"{[k](https://docs.python.org/3/builtins/stdtypes.html#str):14s} stability {[v](https://docs.python.org/3/builtins/functions.html#float):.3f}")

```

```
requirement    stability 0.988
characteristic stability 0.970
function       stability 0.995
component      stability 0.989
test           stability 0.935

```

## Parameter study: how uncertain may the ratings be?

The stability of the characteristic and requirement orders for growing half-widths of the fuzzy ratings, and for the bootstrap of links, which also doubts whether a link exists at all.

```Python
print("noise          characteristic  requirement")
for [sc](https://docs.python.org/3/builtins/functions.html#float) in (0.1, 0.3, 0.6):
    [xs](https://docs.python.org/3/builtins/stdtypes.html#list) = [weights.sample_weights](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.sample_weights.html#cocross.weights.sample_weights)(
        [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), n=20, scale=[sc](https://docs.python.org/3/builtins/functions.html#float), how="fuzzy", rng=0, relations=["qfd"]
    )
    [st](https://docs.python.org/3/builtins/stdtypes.html#dict) = [metrics.stability](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.stability.html#cocross.metrics.stability)(
        [[CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0, n_init=2).fit(x).orders_ for x in [xs](https://docs.python.org/3/builtins/stdtypes.html#list)],
        undirected=True,
    )
    print(
        f"fuzzy {[sc](https://docs.python.org/3/builtins/functions.html#float):.1f}      {[st](https://docs.python.org/3/builtins/stdtypes.html#dict)['characteristic']:14.3f}"
        f"  {[st](https://docs.python.org/3/builtins/stdtypes.html#dict)['requirement']:11.3f}"
    )
[xs](https://docs.python.org/3/builtins/stdtypes.html#list) = [weights.sample_weights](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.sample_weights.html#cocross.weights.sample_weights)(
    [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), n=20, how="bootstrap", rng=0, relations=["qfd"]
)
[st](https://docs.python.org/3/builtins/stdtypes.html#dict) = [metrics.stability](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.stability.html#cocross.metrics.stability)(
    [[CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0, n_init=2).fit(x).orders_ for x in [xs](https://docs.python.org/3/builtins/stdtypes.html#list)],
    undirected=True,
)
print(
    f"bootstrap      {[st](https://docs.python.org/3/builtins/stdtypes.html#dict)['characteristic']:14.3f}"
    f"  {[st](https://docs.python.org/3/builtins/stdtypes.html#dict)['requirement']:11.3f}"
)

```

```
noise          characteristic  requirement
fuzzy 0.1               0.998        1.000
fuzzy 0.3               0.970        0.989
fuzzy 0.6               0.962        0.983
bootstrap               0.705        0.822

```

## Rank intervals of the characteristics

`rank_intervals` repeats the perturbation and fit for one set and returns the median position and a 90 per cent interval per element. With fuzzy noise on every relation it shows which characteristics have a firm place in the chain.

```Python
[df](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [rank.rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html#cocross.rank.rank_intervals)(
    [s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema),
    "characteristic",
    n_boot=40,
    noise="fuzzy",
    scale=0.3,
    random_state=0,
    n_init=2,
)
[df](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["label"] = [str(x)[:22] for x in [df](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["label"]]
print(
    [df](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)[["label", "median", "lower", "upper", "width"]].to_string(
        index=False
    )
)

```

```
                 label  median  lower  upper  width
  C09 Braking distance     1.0   1.00    5.2   4.20
   C11 Lock resistance     2.0   1.00    3.0   2.00
        C07 Total mass     3.0   3.00    6.1   3.10
    C02 Charging power     4.5   4.00    6.1   2.10
  C01 Battery capacity     5.0   4.00    5.1   1.10
       C04 Motor noise     6.0   4.00    6.0   2.00
      C03 Motor torque     7.0   7.00    9.0   2.00
C08 Ingress protection     8.0   2.95    9.0   6.05
  C10 Service interval     9.0   2.00   10.0   8.00
C05 Control response t    10.0   9.00   10.0   1.00
  C06 Display contrast    11.0  11.00   11.0   0.00

```

## The picture

Rank intervals of the eleven engineering characteristics of the QFD chain under fuzzy ratings: median position (dot) and 90 per cent interval (bar).

```Python
from cocross import viz

[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.rank_intervals.html#cocross.viz.rank_intervals)([df](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), labels=list([df](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)["label"]), title="")

```

![ch07b signed uncertain](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch07b_signed_uncertain_001.png)

## What to do next

Characteristics with narrow intervals have a firm place between the requirements they serve and the conflicts they are part of; those with wide intervals sit between two groups and could be discussed with either. If the order of a pair matters for a decision, check whether their intervals overlap before acting on it. [Chapter 10 of the book](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html) turns the same intervals into leagues of a ranking.

**Total running time of the script:** (0 minutes 25.594 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
