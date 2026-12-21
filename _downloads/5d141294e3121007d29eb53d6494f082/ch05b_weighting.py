"""
Weighting a count table before ordering
=======================================

Count tables often have a long tail: a few links carry most of the weight.
This example builds such a table with four planted groups, orders it under
the transforms of ``weights.transform_matrix``, measures each order on the
original values, on the binary pattern and against the planted groups,
studies the threshold of the binary transform, and checks whether the
choice of transform matters equally for every ordering method.

.. admonition:: In the book

   This page is a worked example of `Chapter 5 of the book <../../book/05-ordering-a-single-table.html>`__, *Ordering a single table*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/05-ordering-a-single-table.html#worked-ch05b>`__ and in the `PDF <../../cocross-book.pdf>`__. The chapter's other worked example: :ref:`sphx_glr_auto_examples_book_ch05a_methods.py`. Every function used below links to its page in the API reference.
"""

# %%
# A table with a long tail
# ------------------------
# The generator plants four blocks with log-normal link values and flips
# eight per cent of the entries; cubing the values makes the tail long. The
# largest links are thousands of times the median.
import matplotlib.pyplot as plt
import numpy as np

from cocross import datasets, metrics, seriate, viz, weights

W, truth = datasets.bipartite_pattern(
    "blocks",
    24,
    32,
    k=4,
    weights="lognormal",
    noise=0.08,
    random_state=1,
)
W = W**3
vals = np.sort(W[W > 0])[::-1]
print(
    "links:",
    vals.size,
    " median:",
    round(float(np.median(vals)), 2),
    " max:",
    round(float(vals[0]), 1),
)
top = vals[: vals.size // 20].sum() / vals.sum()
print(f"share of the weight in the top 5% of links: {top:.2f}")
lab_r = np.asarray(truth["labels"]["row"])
lab_c = np.asarray(truth["labels"]["col"])

# %%
# One method, eight transforms
# ----------------------------
# ``seriate.compare`` accepts a dictionary of settings, so the transforms
# can be compared as if they were methods. The reported crossings and
# ratio are always those of the original values.
spec = {
    w: {"method": "barycenter", "weighting": w}
    for w in [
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
tab = seriate.compare(W, spec, n_repeats=1)
print(tab[["crossings", "ratio", "bond_energy"]].round(3).to_string())

# %%
# Three ways to judge an order
# ----------------------------
# The weighted ratio is what the default reports; the unit ratio counts
# every crossing once, as on the binary pattern; block contiguity says
# whether the planted groups stay whole (1 = every group one run). The
# untransformed values win the weighted count, the binary pattern wins the
# unit count and loses the groups, and the compressing transforms keep the
# groups with good values on both counts.
B = (W > 0).astype(float)


def judge(rows, cols):
    wr = metrics.crossing_ratio(W, rows, cols)
    ur = metrics.crossing_ratio(B, rows, cols)
    cont = 0.5 * (
        datasets.block_contiguity(rows, lab_r)
        + datasets.block_contiguity(cols, lab_c)
    )
    return wr, ur, cont


print("weighting  weighted   unit  contiguity")
points = {}
for w in spec:
    r = seriate.seriate(W, "barycenter", weighting=w, random_state=0)
    points[w] = judge(r.row_order, r.col_order)
    print(
        f"{w:9s}  {points[w][0]:8.3f}  {points[w][1]:5.3f}"
        f"  {points[w][2]:10.2f}"
    )

# %%
# The threshold of the binary transform
# -------------------------------------
# ``transform_matrix(W, "binary", threshold=t)`` drops the links of at most
# ``t`` before binarising. Dropping the lightest quarter of the links,
# mostly noise in this generator, brings part of the groups back and
# lowers the weighted ratio; higher thresholds remove pattern links as
# well and every measure gets worse. No threshold matches the compressing
# transforms.
print("threshold  links  weighted   unit  contiguity")
for q in [0, 10, 25, 40, 60, 80]:
    t = float(np.percentile(vals, q)) if q else 0.0
    Wt = weights.transform_matrix(W, "binary", threshold=t)
    r = seriate.seriate(Wt, "barycenter", random_state=0)
    wr, ur, cont = judge(r.row_order, r.col_order)
    print(
        f"{t:9.2f}  {int((Wt > 0).sum()):5d}  {wr:8.3f}  {ur:5.3f}"
        f"  {cont:10.2f}"
    )

# %%
# Seeing the difference
# ---------------------
# Three of the orders as heat maps, with the cells shaded on a logarithmic
# scale: the plain binary transform, the binary transform after dropping
# the lightest quarter of the links, and ``log1p``. Only the last shows the
# four planted blocks as four clean squares along the diagonal.
#
# The heavy-tailed table ordered by the barycentre on its binary
# pattern, on its binary pattern without the lightest quarter of the
# links, and on log-compressed values.
t25 = float(np.percentile(vals, 25))
cases = {
    "binary": weights.transform_matrix(W, "binary"),
    "binary, threshold": weights.transform_matrix(
        W, "binary", threshold=t25
    ),
    "log1p": weights.transform_matrix(W, "log1p"),
}
with plt.rc_context({"font.size": 11, "axes.titlesize": 11}):
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.8))
    for ax, (name, Wt) in zip(axes, cases.items()):
        r = seriate.seriate(Wt, "barycenter", random_state=0)
        wr, ur, cont = judge(r.row_order, r.col_order)
        viz.heatmap(
            np.log1p(W),
            r.row_order,
            r.col_order,
            ax=ax,
            colorbar=False,
            labels=False,
            highlight_exceptions=False,
            title=f"{name}\ncontiguity {cont:.2f}",
        )
        print(f"{name:18s} weighted {wr:.3f}  contiguity {cont:.2f}")
    fig.tight_layout()

# %%
# Does the transform matter for every method?
# -------------------------------------------
# Three transforms for five methods, judged by the weighted ratio on the
# original values. Rank order clustering looks only at the binary
# pattern, so the transform cannot change it. Reciprocal averaging and
# spectral seriation need the values: on the binary pattern their ratios
# rise several-fold. The bond energy algorithm behaves the other way
# round: with the raw values its products are dominated by a few heavy
# links and it misplaces whole blocks, while on the binary pattern it does
# far better.
print("method      none   log1p  binary")
for m in ["barycenter", "ra", "spectral", "bea", "roc"]:
    row = [
        seriate.seriate(
            W, m, weighting=w, random_state=0
        ).crossing_ratio
        for w in ["none", "log1p", "binary"]
    ]
    print(f"{m:10s} " + "  ".join(f"{v:5.3f}" for v in row))

# %%
# One side fixed
# --------------
# ``one_sided`` accepts the same transforms. With the columns fixed in the
# planted order, the rows are ordered under three transforms and the
# result is compared with the planted row order (1 = the same order or
# its reverse) and by the weighted crossings.
cols = np.asarray(truth["col_order"])
for w in ["none", "log1p", "binary"]:
    rows = seriate.one_sided(W, cols, "sifting", weighting=w)
    agree = datasets.order_agreement(
        rows, np.asarray(truth["row_order"])
    )
    cr = metrics.crossing_ratio(W, rows, cols)
    print(f"{w:7s} agreement {agree:.3f}  weighted ratio {cr:.3f}")

# %%
# Reading the result
# ------------------
# The transform decides which links the order serves. Without one, the
# order is built around the heaviest links, which is right when the values
# are on a meaningful scale and the heavy links are what matters (flows,
# costs). For counts with a long tail ``log1p`` or ``rank`` keep the
# groups and serve light and heavy links alike. Binarising is right only
# when presence is all that matters, and then preferably with a threshold
# that removes the noise floor. `Chapter 7 of the book <../../book/07-weights-signs-and-uncertainty-in.html>`__ carries the same choice over to
# schemas of several tables, where the weight of whole tables enters too.
