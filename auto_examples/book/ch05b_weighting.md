> Count tables often have a long tail: a few links carry most of the weight. This example builds such a table with four planted groups, orders it under the transforms of weights.transform_matrix, measures each order on the original…

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html

# Weighting a count table before ordering

Count tables often have a long tail: a few links carry most of the weight. This example builds such a table with four planted groups, orders it under the transforms of `weights.transform_matrix`, measures each order on the original values, on the binary pattern and against the planted groups, studies the threshold of the binary transform, and checks whether the choice of transform matters equally for every ordering method.

In the book

This page is a worked example of [Chapter 5 of the book](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html), *Ordering a single table*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#worked-ch05b) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). The chapter’s other worked example: [Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html#sphx-glr-auto-examples-book-ch05a-methods-py). Every function used below links to its page in the API reference.

## A table with a long tail

The generator plants four blocks with log-normal link values and flips eight per cent of the entries; cubing the values makes the tail long. The largest links are thousands of times the median.

```Python
import matplotlib.pyplot as plt
import numpy as np

from cocross import datasets, metrics, seriate, viz, weights

[W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [datasets.bipartite_pattern](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.bipartite_pattern.html#cocross.datasets.bipartite_pattern)(
    "blocks",
    24,
    32,
    k=4,
    weights="lognormal",
    noise=0.08,
    random_state=1,
)
[W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)**3
[vals](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.sort](https://numpy.org/doc/stable/reference/generated/numpy.sort.html#numpy.sort)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[[W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) > 0])[::-1]
print(
    "links:",
    [vals.size](https://docs.python.org/3/builtins/functions.html#int),
    " median:",
    round(float([np.median](https://numpy.org/doc/stable/reference/generated/numpy.median.html#numpy.median)([vals](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))), 2),
    " max:",
    round(float([vals](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[0]), 1),
)
[top](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64) = [vals](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[: [vals.size](https://docs.python.org/3/builtins/functions.html#int) // 20].sum() / [vals](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray).sum()
print(f"share of the weight in the top 5% of links: {[top](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.float64):.2f}")
[lab_r](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.asarray](https://numpy.org/doc/stable/reference/generated/numpy.asarray.html#numpy.asarray)([truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"]["row"])
[lab_c](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.asarray](https://numpy.org/doc/stable/reference/generated/numpy.asarray.html#numpy.asarray)([truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["labels"]["col"])

```

```
links: 165  median: 9.66  max: 5582.8
share of the weight in the top 5% of links: 0.68

```

## One method, eight transforms

`seriate.compare` accepts a dictionary of settings, so the transforms can be compared as if they were methods. The reported crossings and ratio are always those of the original values.

```Python
[spec](https://docs.python.org/3/builtins/stdtypes.html#dict) = {
    [w](https://docs.python.org/3/builtins/stdtypes.html#str): {"method": "barycenter", "weighting": [w](https://docs.python.org/3/builtins/stdtypes.html#str)}
    for [w](https://docs.python.org/3/builtins/stdtypes.html#str) in [
        "none",
        "binary",
        "log1p",
        "sqrt",
        "rank",
        "chi2",
        "row",
        "col",
    ]
}
[tab](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [seriate.compare](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.compare.html#cocross.seriate.compare)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [spec](https://docs.python.org/3/builtins/stdtypes.html#dict), n_repeats=1)
print([tab](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)[["crossings", "ratio", "bond_energy"]].round(3).to_string())

```

```
          crossings  ratio  bond_energy
method
none     552396.768  0.033  2215444.999
binary  3784160.603  0.224  2035887.884
log1p   1265688.809  0.075  1394565.702
sqrt    1187330.552  0.070  3076390.621
rank    1358823.378  0.080  1515492.714
chi2    1117692.070  0.066  1363255.080
row      851763.263  0.050  3137569.180
col      795716.201  0.047  2400007.122

```

## Three ways to judge an order

The weighted ratio is what the default reports; the unit ratio counts every crossing once, as on the binary pattern; block contiguity says whether the planted groups stay whole (1 = every group one run). The untransformed values win the weighted count, the binary pattern wins the unit count and loses the groups, and the compressing transforms keep the groups with good values on both counts.

```Python
[B](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = ([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) > 0).astype(float)

def judge([rows](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [cols](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)):
    [wr](https://docs.python.org/3/builtins/functions.html#float) = [metrics.crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html#cocross.metrics.crossing_ratio)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [rows](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [cols](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
    [ur](https://docs.python.org/3/builtins/functions.html#float) = [metrics.crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html#cocross.metrics.crossing_ratio)([B](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [rows](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [cols](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
    [cont](https://docs.python.org/3/builtins/functions.html#float) = 0.5 * (
        [datasets.block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)([rows](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [lab_r](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
        + [datasets.block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)([cols](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [lab_c](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
    )
    return [wr](https://docs.python.org/3/builtins/functions.html#float), [ur](https://docs.python.org/3/builtins/functions.html#float), [cont](https://docs.python.org/3/builtins/functions.html#float)

print("weighting  weighted   unit  contiguity")
[points](https://docs.python.org/3/builtins/stdtypes.html#dict) = {}
for [w](https://docs.python.org/3/builtins/stdtypes.html#str) in [spec](https://docs.python.org/3/builtins/stdtypes.html#dict):
    [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.SeriationResult.html#cocross.seriate.SeriationResult) = [seriate.seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html#cocross.seriate.seriate)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), "barycenter", weighting=[w](https://docs.python.org/3/builtins/stdtypes.html#str), random_state=0)
    [points](https://docs.python.org/3/builtins/stdtypes.html#dict)[[w](https://docs.python.org/3/builtins/stdtypes.html#str)] = judge([r.row_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [r.col_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
    print(
        f"{[w](https://docs.python.org/3/builtins/stdtypes.html#str):9s}  {[points](https://docs.python.org/3/builtins/stdtypes.html#dict)[[w](https://docs.python.org/3/builtins/stdtypes.html#str)][0]:8.3f}  {[points](https://docs.python.org/3/builtins/stdtypes.html#dict)[[w](https://docs.python.org/3/builtins/stdtypes.html#str)][1]:5.3f}"
        f"  {[points](https://docs.python.org/3/builtins/stdtypes.html#dict)[[w](https://docs.python.org/3/builtins/stdtypes.html#str)][2]:10.2f}"
    )

```

```
weighting  weighted   unit  contiguity
none          0.033  0.482        1.00
binary        0.224  0.397        0.25
log1p         0.075  0.429        1.00
sqrt          0.070  0.433        1.00
rank          0.080  0.415        1.00
chi2          0.066  0.491        0.88
row           0.050  0.501        0.80
col           0.047  0.466        1.00

```

## The threshold of the binary transform

`transform_matrix(W,"binary",threshold=t)` drops the links of at most `t` before binarising. Dropping the lightest quarter of the links, mostly noise in this generator, brings part of the groups back and lowers the weighted ratio; higher thresholds remove pattern links as well and every measure gets worse. No threshold matches the compressing transforms.

```Python
print("threshold  links  weighted   unit  contiguity")
for [q](https://docs.python.org/3/builtins/functions.html#int) in [0, 10, 25, 40, 60, 80]:
    [t](https://docs.python.org/3/builtins/functions.html#float) = float([np.percentile](https://numpy.org/doc/stable/reference/generated/numpy.percentile.html#numpy.percentile)([vals](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [q](https://docs.python.org/3/builtins/functions.html#int))) if [q](https://docs.python.org/3/builtins/functions.html#int) else 0.0
    [Wt](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [weights.transform_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.transform_matrix.html#cocross.weights.transform_matrix)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), "binary", threshold=[t](https://docs.python.org/3/builtins/functions.html#float))
    [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.SeriationResult.html#cocross.seriate.SeriationResult) = [seriate.seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html#cocross.seriate.seriate)([Wt](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), "barycenter", random_state=0)
    [wr](https://docs.python.org/3/builtins/functions.html#float), [ur](https://docs.python.org/3/builtins/functions.html#float), [cont](https://docs.python.org/3/builtins/functions.html#float) = judge([r.row_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [r.col_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
    print(
        f"{[t](https://docs.python.org/3/builtins/functions.html#float):9.2f}  {int(([Wt](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) > 0).sum()):5d}  {[wr](https://docs.python.org/3/builtins/functions.html#float):8.3f}  {[ur](https://docs.python.org/3/builtins/functions.html#float):5.3f}"
        f"  {[cont](https://docs.python.org/3/builtins/functions.html#float):10.2f}"
    )

```

```
threshold  links  weighted   unit  contiguity
     0.00    165     0.224  0.397        0.25
     0.45    148     0.207  0.418        0.29
     1.70    123     0.075  0.470        0.68
     5.25     99     0.108  0.519        0.55
    14.87     66     0.208  0.752        0.62
    38.35     33     0.203  0.926        0.26

```

## Seeing the difference

Three of the orders as heat maps, with the cells shaded on a logarithmic scale: the plain binary transform, the binary transform after dropping the lightest quarter of the links, and `log1p`. Only the last shows the four planted blocks as four clean squares along the diagonal.

The heavy-tailed table ordered by the barycentre on its binary pattern, on its binary pattern without the lightest quarter of the links, and on log-compressed values.

```Python
[t25](https://docs.python.org/3/builtins/functions.html#float) = float([np.percentile](https://numpy.org/doc/stable/reference/generated/numpy.percentile.html#numpy.percentile)([vals](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), 25))
[cases](https://docs.python.org/3/builtins/stdtypes.html#dict) = {
    "binary": [weights.transform_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.transform_matrix.html#cocross.weights.transform_matrix)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), "binary"),
    "binary, threshold": [weights.transform_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.transform_matrix.html#cocross.weights.transform_matrix)(
        [W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), "binary", threshold=[t25](https://docs.python.org/3/builtins/functions.html#float)
    ),
    "log1p": [weights.transform_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.transform_matrix.html#cocross.weights.transform_matrix)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), "log1p"),
}
with [plt.rc_context](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.rc_context.html#matplotlib.pyplot.rc_context)({"font.size": 11, "axes.titlesize": 11}):
    [fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure), [axes](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 3, figsize=(7.2, 2.8))
    for [ax](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.html#matplotlib.axes.Axes), ([name](https://docs.python.org/3/builtins/stdtypes.html#str), [Wt](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)) in zip([axes](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [cases](https://docs.python.org/3/builtins/stdtypes.html#dict).items()):
        [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.SeriationResult.html#cocross.seriate.SeriationResult) = [seriate.seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html#cocross.seriate.seriate)([Wt](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), "barycenter", random_state=0)
        [wr](https://docs.python.org/3/builtins/functions.html#float), [ur](https://docs.python.org/3/builtins/functions.html#float), [cont](https://docs.python.org/3/builtins/functions.html#float) = judge([r.row_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [r.col_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
        [viz.heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html#cocross.viz.heatmap)(
            [np.log1p](https://numpy.org/doc/stable/reference/generated/numpy.ufunc.html#numpy.ufunc)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)),
            [r.row_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray),
            [r.col_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray),
            [ax](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.html#matplotlib.axes.Axes)=[ax](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.html#matplotlib.axes.Axes),
            colorbar=False,
            labels=False,
            highlight_exceptions=False,
            title=f"{[name](https://docs.python.org/3/builtins/stdtypes.html#str)}\ncontiguity {[cont](https://docs.python.org/3/builtins/functions.html#float):.2f}",
        )
        print(f"{[name](https://docs.python.org/3/builtins/stdtypes.html#str):18s} weighted {[wr](https://docs.python.org/3/builtins/functions.html#float):.3f}  contiguity {[cont](https://docs.python.org/3/builtins/functions.html#float):.2f}")
    [fig.tight_layout](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.tight_layout.html#matplotlib.figure.Figure.tight_layout)()

```

![binary contiguity 0.25, binary, threshold contiguity 0.68, log1p contiguity 1.00](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch05b_weighting_001.png)

```
binary             weighted 0.224  contiguity 0.25
binary, threshold  weighted 0.075  contiguity 0.68
log1p              weighted 0.075  contiguity 1.00

```

## Does the transform matter for every method?

Three transforms for five methods, judged by the weighted ratio on the original values. Rank order clustering looks only at the binary pattern, so the transform cannot change it. Reciprocal averaging and spectral seriation need the values: on the binary pattern their ratios rise several-fold. The bond energy algorithm behaves the other way round: with the raw values its products are dominated by a few heavy links and it misplaces whole blocks, while on the binary pattern it does far better.

```Python
print("method      none   log1p  binary")
for [m](https://docs.python.org/3/builtins/stdtypes.html#str) in ["barycenter", "ra", "spectral", "bea", "roc"]:
    [row](https://docs.python.org/3/builtins/stdtypes.html#list) = [
        [seriate.seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html#cocross.seriate.seriate)(
            [W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [m](https://docs.python.org/3/builtins/stdtypes.html#str), weighting=[w](https://docs.python.org/3/builtins/stdtypes.html#str), random_state=0
        ).crossing_ratio
        for [w](https://docs.python.org/3/builtins/stdtypes.html#str) in ["none", "log1p", "binary"]
    ]
    print(f"{[m](https://docs.python.org/3/builtins/stdtypes.html#str):10s} " + "  ".join(f"{v:5.3f}" for v in [row](https://docs.python.org/3/builtins/stdtypes.html#list)))

```

```
method      none   log1p  binary
barycenter 0.033  0.075  0.224
ra         0.041  0.233  0.341
spectral   0.082  0.134  0.568
bea        0.835  0.730  0.321
roc        0.786  0.786  0.786

```

## One side fixed

`one_sided` accepts the same transforms. With the columns fixed in the planted order, the rows are ordered under three transforms and the result is compared with the planted row order (1 = the same order or its reverse) and by the weighted crossings.

```Python
[cols](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [np.asarray](https://numpy.org/doc/stable/reference/generated/numpy.asarray.html#numpy.asarray)([truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["col_order"])
for [w](https://docs.python.org/3/builtins/stdtypes.html#str) in ["none", "log1p", "binary"]:
    [rows](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [seriate.one_sided](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.one_sided.html#cocross.seriate.one_sided)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [cols](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), "sifting", weighting=[w](https://docs.python.org/3/builtins/stdtypes.html#str))
    [agree](https://docs.python.org/3/builtins/functions.html#float) = [datasets.order_agreement](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.order_agreement.html#cocross.datasets.order_agreement)(
        [rows](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [np.asarray](https://numpy.org/doc/stable/reference/generated/numpy.asarray.html#numpy.asarray)([truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["row_order"])
    )
    [cr](https://docs.python.org/3/builtins/functions.html#float) = [metrics.crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html#cocross.metrics.crossing_ratio)([W](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [rows](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [cols](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))
    print(f"{[w](https://docs.python.org/3/builtins/stdtypes.html#str):7s} agreement {[agree](https://docs.python.org/3/builtins/functions.html#float):.3f}  weighted ratio {[cr](https://docs.python.org/3/builtins/functions.html#float):.3f}")

```

```
none    agreement 0.754  weighted ratio 0.071
log1p   agreement 0.754  weighted ratio 0.114
binary  agreement 0.761  weighted ratio 0.284

```

## Reading the result

The transform decides which links the order serves. Without one, the order is built around the heaviest links, which is right when the values are on a meaningful scale and the heavy links are what matters (flows, costs). For counts with a long tail `log1p` or `rank` keep the groups and serve light and heavy links alike. Binarising is right only when presence is all that matters, and then preferably with a threshold that removes the noise floor. [Chapter 7 of the book](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html) carries the same choice over to schemas of several tables, where the weight of whole tables enters too.

**Total running time of the script:** (0 minutes 1.865 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
