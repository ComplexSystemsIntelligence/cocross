> Thirty machines share three tables: a large, dense machine-part table of operation counts and two small binary tables, machine-operator and machine-tool.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07a_relation_weights.html

# Relation weights in a star with a dominant table

Thirty machines share three tables: a large, dense machine-part table of operation counts and two small binary tables, machine-operator and machine-tool. The large table groups the machines one way, the two small tables another way. This example asks which table should decide the machine order, compares the four relation weightings of [Chapter 7 of the book](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html), studies the parameters of the tension balancing and ends with a recommendation.

In the book

This page is a worked example of [Chapter 7 of the book](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html), *Weights, signs and uncertainty in multipartite networks*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#worked-ch07a) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). The chapter’s other worked example: [A signed roof and uncertain ratings in a QFD chain](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07b_signed_uncertain.html#sphx-glr-auto-examples-book-ch07b-signed-uncertain-py). Every function used below links to its page in the API reference.

## The data

The three tables are generated with a fixed seed. The part table holds counts from 1 to 29 with a density of 0.75 inside its three machine blocks and 0.2 outside; the two small tables are binary with a clear block structure of their own: every third machine together.

```Python
import numpy as np

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), context, metrics

[rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.Generator) = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(3)
[g_a](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)([np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(3), 10)
[g_b](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.tile](https://numpy.org/doc/stable/reference/generated/numpy.tile.html#numpy.tile)([np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(3), 10)

def table(groups, ncol, dens_in, dens_out, counts):
    colg = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)([np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(3), int([np.ceil](https://numpy.org/doc/stable/reference/generated/numpy.ufunc.html#numpy.ufunc)(ncol / 3)))[:ncol]
    p = [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)(groups[:, None] == colg[None, :], dens_in, dens_out)
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = ([rng.random](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.random.html#numpy.random.Generator.random)((len(groups), ncol)) < p).astype(float)
    if counts:
        [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) *= [rng.integers](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.integers.html#numpy.random.Generator.integers)(1, 30, size=[m.shape](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross))
    return [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)

[w_parts](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = table([g_a](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), 90, 0.75, 0.2, True)
[w_ops](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = table([g_b](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), 9, 0.9, 0.05, False)
[w_tools](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = table([g_b](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), 12, 0.8, 0.05, False)
[perm](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [rng.permutation](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.permutation.html#numpy.random.Generator.permutation)(30)
[s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)()
[s.add_set](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_set)("machine", labels=[f"M{i + 1}" for i in range(30)])
[s.add_relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_relation)("machine", "part", [w_parts](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[perm](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)], name="uses")
[s.add_relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_relation)("machine", "operator", [w_ops](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[perm](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)], name="runs")
[s.add_relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_relation)("machine", "tool", [w_tools](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[perm](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)], name="needs")
for [r](https://docs.python.org/3/builtins/stdtypes.html#dict) in [s.relations](https://docs.python.org/3/builtins/stdtypes.html#list):
    print(
        f"{[r.name](https://docs.python.org/3/builtins/stdtypes.html#dict):6s} {[r.matrix.shape](https://docs.python.org/3/builtins/stdtypes.html#dict)}  links {[r.matrix.nnz](https://docs.python.org/3/builtins/stdtypes.html#dict):5d}"
        f"  total weight {[r.matrix.sum](https://docs.python.org/3/builtins/stdtypes.html#dict)():8.0f}"
    )

```

```
uses   (30, 90)  links  1071  total weight    16128
runs   (30, 9)  links    92  total weight       92
needs  (30, 12)  links   105  total weight      105

```

## Each table alone

The reference for every comparison is the order each table gives when it is ordered alone. Its crossing ratio is the best the table can hope for in the star, and its machine order is what it would like the shared order to be.

```Python
[alone](https://docs.python.org/3/builtins/stdtypes.html#dict) = {}
for [r](https://docs.python.org/3/builtins/stdtypes.html#dict) in [s.relations](https://docs.python.org/3/builtins/stdtypes.html#list):
    [s1](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)()
    [s1.add_set](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_set)("machine", labels=[s.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)["machine"].labels)
    [s1.add_relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.add_relation)(
        "machine", [r.target](https://docs.python.org/3/builtins/stdtypes.html#dict), [r.matrix.toarray](https://docs.python.org/3/builtins/stdtypes.html#dict)(), name=[r.name](https://docs.python.org/3/builtins/stdtypes.html#dict)
    )
    [alone](https://docs.python.org/3/builtins/stdtypes.html#dict)[[r.name](https://docs.python.org/3/builtins/stdtypes.html#dict)] = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([s1](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    print(
        f"{[r.name](https://docs.python.org/3/builtins/stdtypes.html#dict):6s} alone: ratio "
        f"{[alone](https://docs.python.org/3/builtins/stdtypes.html#dict)[[r.name](https://docs.python.org/3/builtins/stdtypes.html#dict)].crossing_ratios_[[r.name](https://docs.python.org/3/builtins/stdtypes.html#dict)]:.3f}"
    )

```

```
uses   alone: ratio 0.609
runs   alone: ratio 0.273
needs  alone: ratio 0.242

```

## Four relation weightings

No scaling and the inverse size are paired with the raw weighted objective, equal mass and balanced tension with the default objective (the sum of crossing ratios). The table gives the ratio of every table and the agreement of the machine order with the order each table gives alone (one minus the undirected Kendall distance).

```Python
[schemes](https://docs.python.org/3/builtins/stdtypes.html#dict) = {
    "none": dict(relation_weighting="none", objective="weighted"),
    "inverse size": dict(
        relation_weighting="inverse_size", objective="weighted"
    ),
    "equal mass": dict(),
}
[models](https://docs.python.org/3/builtins/stdtypes.html#dict) = {
    [k](https://docs.python.org/3/builtins/stdtypes.html#str): [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0, **kw).fit([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)) for [k](https://docs.python.org/3/builtins/stdtypes.html#str), kw in [schemes](https://docs.python.org/3/builtins/stdtypes.html#dict).items()
}
[balanced](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [context.balance_weights](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.balance_weights.html#cocross.context.balance_weights)([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), n_iter=3, random_state=0)
[models](https://docs.python.org/3/builtins/stdtypes.html#dict)["balanced"] = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([balanced](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))

def agree(a, [b](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)):
    return 1 - [metrics.kendall_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.kendall_distance.html#cocross.metrics.kendall_distance)(a, [b](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), undirected=True)

print("scheme         uses  runs needs | agreement uses runs needs")
for [k](https://docs.python.org/3/builtins/stdtypes.html#str), [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) in [models](https://docs.python.org/3/builtins/stdtypes.html#dict).items():
    [r](https://docs.python.org/3/builtins/stdtypes.html#dict) = [m.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict)
    [ag](https://docs.python.org/3/builtins/stdtypes.html#list) = [
        agree([m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["machine"], [alone](https://docs.python.org/3/builtins/stdtypes.html#dict)[n].orders_["machine"])
        for n in ("uses", "runs", "needs")
    ]
    print(
        f"{[k](https://docs.python.org/3/builtins/stdtypes.html#str):13s} {[r](https://docs.python.org/3/builtins/stdtypes.html#dict)['uses']:.2f}  {[r](https://docs.python.org/3/builtins/stdtypes.html#dict)['runs']:.2f}  {[r](https://docs.python.org/3/builtins/stdtypes.html#dict)['needs']:.2f}"
        f" |           {[ag](https://docs.python.org/3/builtins/stdtypes.html#list)[0]:.2f} {[ag](https://docs.python.org/3/builtins/stdtypes.html#list)[1]:.2f}  {[ag](https://docs.python.org/3/builtins/stdtypes.html#list)[2]:.2f}"
    )

```

```
scheme         uses  runs needs | agreement uses runs needs
none          0.61  0.86  0.86 |           0.99 0.54  0.50
inverse size  0.61  0.80  0.84 |           0.96 0.57  0.52
equal mass    0.78  0.35  0.32 |           0.57 0.66  0.83
balanced      0.66  0.61  0.59 |           0.60 0.61  0.68

```

## Reading the comparison

Without scaling, and with the inverse size, the part table decides: its ratio equals its ratio alone and the machine order agrees with its own order, while the small tables are close to random. Equal mass hands the order to the two small tables, which agree with each other. Balanced tension ends in between. The tension (`context.tension`) shows the same in one number per table: above one the table suffers from the compromise.

```Python
for [k](https://docs.python.org/3/builtins/stdtypes.html#str) in ("none", "equal mass"):
    [t](https://docs.python.org/3/builtins/stdtypes.html#dict) = [context.tension](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.tension.html#cocross.context.tension)([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [models](https://docs.python.org/3/builtins/stdtypes.html#dict)[[k](https://docs.python.org/3/builtins/stdtypes.html#str)].orders_)
    print([k](https://docs.python.org/3/builtins/stdtypes.html#str), {n: round(v, 2) for n, v in [t](https://docs.python.org/3/builtins/stdtypes.html#dict).items()})
[t](https://docs.python.org/3/builtins/stdtypes.html#dict) = [context.tension](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.tension.html#cocross.context.tension)([balanced](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [models](https://docs.python.org/3/builtins/stdtypes.html#dict)["balanced"].orders_)
print("balanced", {n: round(v, 2) for n, v in [t](https://docs.python.org/3/builtins/stdtypes.html#dict).items()})

```

```
none {'uses': 0.79, 'runs': 1.1, 'needs': 1.11}
equal mass {'uses': 1.61, 'runs': 0.73, 'needs': 0.66}
balanced {'uses': 1.04, 'runs': 0.95, 'needs': 0.93}

```

## Parameter study: the balancing exponent

`balance_weights` multiplies every weight by the tension to the power `eta` and rescales. The table gives the final weights, the spread of the tensions (largest minus smallest) and the sum of the ratios after three steps. A larger exponent equalises the tensions further, but the sum of the ratios grows: fairness between the tables has a price in total clutter, and the default exponent of one is a middle way.

```Python
print("eta   w_uses w_runs w_needs  spread  sum of ratios")
for [eta](https://docs.python.org/3/builtins/functions.html#float) in (0.5, 1.0, 2.0):
    [b](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [context.balance_weights](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.balance_weights.html#cocross.context.balance_weights)([s](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), n_iter=3, [eta](https://docs.python.org/3/builtins/functions.html#float)=[eta](https://docs.python.org/3/builtins/functions.html#float), random_state=0)
    [mb](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([b](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    [tb](https://docs.python.org/3/builtins/stdtypes.html#dict) = [context.tension](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.tension.html#cocross.context.tension)([b](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [mb.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict))
    [w](https://docs.python.org/3/builtins/stdtypes.html#dict) = {[r.name](https://docs.python.org/3/builtins/stdtypes.html#dict): [r.weight](https://docs.python.org/3/builtins/stdtypes.html#dict) for [r](https://docs.python.org/3/builtins/stdtypes.html#dict) in [b.relations](https://docs.python.org/3/builtins/stdtypes.html#list)}
    print(
        f"{[eta](https://docs.python.org/3/builtins/functions.html#float):3.1f}   {[w](https://docs.python.org/3/builtins/stdtypes.html#dict)['uses']:6.2f} {[w](https://docs.python.org/3/builtins/stdtypes.html#dict)['runs']:6.2f} {[w](https://docs.python.org/3/builtins/stdtypes.html#dict)['needs']:7.2f}"
        f"  {max([tb](https://docs.python.org/3/builtins/stdtypes.html#dict).values()) - min([tb](https://docs.python.org/3/builtins/stdtypes.html#dict).values()):6.2f}"
        f"  {sum([mb](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross).crossing_ratios_.values()):13.3f}"
    )

```

```
eta   w_uses w_runs w_needs  spread  sum of ratios
0.5     1.62   0.72    0.66    0.40          1.714
1.0     1.76   0.66    0.57    0.12          1.863
2.0     1.94   0.63    0.44    0.03          1.952

```

## Parameter study: a relation weight by hand

Instead of balancing, a modeller can set the weight of the part table directly. The sweep shows the trade-off curve between the part table and the small tables under equal mass; every weight is a point on it.

```Python
print("weight  uses  runs  needs")
for [wt](https://docs.python.org/3/builtins/functions.html#float) in (0.5, 1.0, 2.0, 4.0, 8.0):
    [sw](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [s.copy](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.copy)()
    [sw.relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.relation)("uses").weight = [wt](https://docs.python.org/3/builtins/functions.html#float)
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([sw](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    [r](https://docs.python.org/3/builtins/stdtypes.html#dict) = [m.crossing_ratios_](https://docs.python.org/3/builtins/stdtypes.html#dict)
    print(
        f"{[wt](https://docs.python.org/3/builtins/functions.html#float):6.1f}  {[r](https://docs.python.org/3/builtins/stdtypes.html#dict)['uses']:.2f}  {[r](https://docs.python.org/3/builtins/stdtypes.html#dict)['runs']:.2f}  {[r](https://docs.python.org/3/builtins/stdtypes.html#dict)['needs']:.2f}"
    )

```

```
weight  uses  runs  needs
   0.5  0.81  0.33  0.29
   1.0  0.78  0.35  0.32
   2.0  0.74  0.46  0.43
   4.0  0.64  0.70  0.67
   8.0  0.62  0.81  0.77

```

## The picture

The mosaic of the balanced fit shows the three tables in one row of blocks that share the machine order. The part table keeps a visible diagonal and the small tables keep most of their staircases.

The dominant-table star after balancing the relation weights: the machine-part, machine-operator and machine-tool tables share the machine order (rows).

```Python
from cocross import viz

[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.mosaic](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html#cocross.viz.mosaic)(
    [models](https://docs.python.org/3/builtins/stdtypes.html#dict)["balanced"], labels=False, figsize=(4.98, 2.6), title=""
)

```

![ch07a relation weights](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch07a_relation_weights_001.png)

## What to do next

The choice is a modelling decision, not a tuning problem. If every table is one piece of evidence, keep the default equal mass. If the part table is the subject and the others are background, give the small tables the role of context ([Chapter 8 of the book](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html)) instead of changing the scaling. Report the tensions in either case: they show which table would have liked a different picture.

**Total running time of the script:** (0 minutes 6.964 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
