"""
Auditing a supplier-part table
==============================

`Chapter 13 of the book <../../book/13-anomalies-and-statistical-tests.html>`__ turns crossings into evidence: a structure test first, then
crossing scores for links and elements. This example audits a table of
order volumes between 24 suppliers and 40 parts, into which mis-keyed
orders and one corrupted supplier record were planted. It asks whether
the table has a structure, which links and suppliers do not fit it, how
the answer depends on the number and the size of the errors, and how
the crossing scores compare with a residual against the cells.

.. admonition:: In the book

   This page is a worked example of `Chapter 13 of the book <../../book/13-anomalies-and-statistical-tests.html>`__, *Anomalies and statistical tests*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/13-anomalies-and-statistical-tests.html#worked-ch13a>`__ and in the `PDF <../../cocross-book.pdf>`__. Every function used below links to its page in the API reference.
"""

# %%
# A clean table and planted errors
# --------------------------------
# ``supplier_timeline`` draws supplier x part order volumes (counts from
# 1 to 10) in four families; its first period without noise is the clean
# table. Twelve mis-keyed orders are planted between suppliers and parts
# of different families, with volumes drawn like the real ones, and the
# record of supplier 0 is replaced by orders for random parts.
import numpy as np

from cocross import CoCross, Schema, anomaly, cells, datasets

schemas, truth = datasets.supplier_timeline(
    n_periods=2, noise=0.0, random_state=3
)
A = schemas[0].relations[0].matrix.toarray()
fam_s = np.asarray(truth["labels"][0]["supplier"])
fam_p = np.asarray(truth["labels"][0]["part"])


def plant(A, n_err, scale, seed):
    rng = np.random.default_rng(seed)
    B = A.copy()
    cand = np.argwhere((fam_s[:, None] != fam_p[None, :]) & (B == 0))
    cand = cand[cand[:, 0] != 0]
    pick = cand[rng.choice(len(cand), n_err, replace=False)]
    vals = rng.choice(A[A > 0], n_err) * scale
    B[pick[:, 0], pick[:, 1]] = np.maximum(1, np.round(vals))
    k = int((B[0] > 0).sum())
    B[0] = 0
    B[0, rng.choice(B.shape[1], k, replace=False)] = rng.integers(
        1, 8, k
    )
    s = Schema()
    s.add_set("supplier", [f"S{i:02d}" for i in range(B.shape[0])])
    s.add_set("part", [f"P{j:02d}" for j in range(B.shape[1])])
    s.add_relation("supplier", "part", B, name="orders")
    return s, {(int(i), int(j)) for i, j in pick}


s, errors = plant(A, 12, 1.0, 0)
W = s.relation("orders").matrix.toarray()
print(
    f"{W.shape[0]} suppliers, {W.shape[1]} parts, {int((W > 0).sum())}"
    f" links, {len(errors)} planted errors"
)

# %%
# Is there a structure at all?
# ----------------------------
# The structure test co-orders the table and 49 row-shuffled copies. A
# small p-value and an effect clearly below 1 say that the families are
# real and worth reading; only then do the scores below mean anything.
res = anomaly.structure_test(
    s.relation("orders"), n_perm=49, random_state=0
)
print(res)
print(
    "null ratios: mean",
    res.null.mean().round(3),
    " min",
    res.null.min().round(3),
)

# %%
# Co-ordering and the most suspicious links
# -----------------------------------------
# ``link_scores`` ranks every link by its crossing ratio. The table
# marks the planted errors: seven of the first twelve links are planted,
# and a link of the corrupted supplier S00 also appears, because its
# random orders run against the families.
model = CoCross(random_state=0).fit(s)
sc = anomaly.link_scores(s, model)
sc["planted"] = [(a, b) in errors for a, b in zip(sc.source, sc.target)]
cols = [
    "source_label",
    "target_label",
    "weight",
    "crossings",
    "expected",
    "ratio",
    "planted",
]
print(sc[cols].head(12).round(2).to_string())

# %%
# The scores from the matrix alone
# --------------------------------
# ``link_crossings`` computes the same contributions from the matrix and
# the two orders; their sum is twice the weighted number of crossings,
# and the contribution of the top link agrees with ``link_scores``.
o_s, o_p = model.orders_["supplier"], model.orders_["part"]
r, c, w, contrib = anomaly.link_crossings(W, o_s, o_p)
top = sc.iloc[0]
k = np.flatnonzero((r == top.source) & (c == top.target))[0]
print("weighted crossings:", contrib.sum() / 2)
print("top link:", contrib[k], "=", top.crossings)

# %%
# Suppliers that do not fit
# -------------------------
# ``element_scores`` adds the contributions of every supplier's links.
# The corrupted record S00 has no place in any family and comes first;
# some suppliers with a planted error follow, their one wrong order
# diluted by their correct ones.
es = anomaly.element_scores(s, model, "supplier")
with_err = {a for a, _ in errors}
es["has error"] = [e in with_err for e in es.element]
print(es.head(6).round(2).to_string())

# %%
# How many errors can be found?
# -----------------------------
# A parameter study: 4 to 40 planted errors, five tables each. The
# precision at k (k = number of errors, the links of S00 excluded) is
# given for the crossing ratio and for the block residual, which scores
# a link by one minus the density of its block among the cells found by
# ``cells.segment``. Here the families are clear cells, and the block
# residual is the better detector at every level, as in `Chapter 13 of the book <../../book/13-anomalies-and-statistical-tests.html>`__. The
# crossing ratio improves as errors become common: with few errors,
# links at the edges of the families compete with them for the top
# places; with many, the errors fill the top of the list.


def block_residual(s, model):
    """One minus the link density of the block of every link."""
    cl = cells.segment(model, s)
    B = s.relation("orders").matrix.toarray() > 0
    lr, lc = cl.labels["supplier"], cl.labels["part"]
    out = {}
    for a, b in zip(*np.nonzero(B)):
        block = B[np.ix_(lr == lr[a], lc == lc[b])]
        out[(a, b)] = 1 - block.mean()
    return out


def precision(s, errors, model):
    sc = anomaly.link_scores(s, model)
    sc = sc[sc.source != 0]
    k = len(errors)
    keys = list(zip(sc.source, sc.target))
    p_cross = np.mean([x in errors for x in keys[:k]])
    br = block_residual(s, model)
    br = {x: v for x, v in br.items() if x[0] != 0}
    best = sorted(br, key=lambda x: -br[x])[:k]
    return p_cross, np.mean([x in errors for x in best])


print("errors  crossing ratio  block residual")
for n_err in (4, 12, 24, 40):
    vals = []
    for seed in range(5):
        si, ei = plant(A, n_err, 1.0, seed)
        mi = CoCross(random_state=0).fit(si)
        vals.append(precision(si, ei, mi))
    pc, pb = np.mean(vals, axis=0)
    print(f"{n_err:6d}  {pc:14.2f}  {pb:14.2f}")

# %%
# Small and large errors, weighted and unweighted
# -----------------------------------------------
# A second study: the planted volumes are scaled from a tenth to three
# times the typical volume. The two scores react in opposite ways. The
# weighted barycentre pulls the ends of a heavy link together, so the
# order bends towards heavy errors and they cross less: their ratio
# falls. The raw contribution multiplies by the weight and still
# favours them. Light errors are ignored by the order, stay long and
# have high ratios but small contributions. The unweighted ratio
# (``weighted=False``) counts crossings only and follows the ratio,
# because the orders are the same.
print("scale  contribution  ratio  unweighted ratio")
for scale in (0.1, 0.5, 1.0, 3.0):
    out = []
    for seed in range(5):
        si, ei = plant(A, 12, scale, seed)
        mi = CoCross(random_state=0).fit(si)
        row = []
        for key, wtd in (
            ("crossings", True),
            ("ratio", True),
            ("ratio", False),
        ):
            t = anomaly.link_scores(si, mi, weighted=wtd, sort=False)
            t = t[t.source != 0].sort_values(key, ascending=False)
            keys = list(zip(t.source, t.target))[:12]
            row.append(np.mean([x in ei for x in keys]))
        out.append(row)
    a, b, c = np.mean(out, axis=0)
    print(f"{scale:5.1f}  {a:12.2f}  {b:5.2f}  {c:16.2f}")

# %%
# Reading the results
# -------------------
# The audit runs in three steps. The structure test confirms that the
# supplier families are real. The link scores then rank the mis-keyed
# orders that cross families, together with the orders of the corrupted
# supplier record, which the element scores single out on their own.
# With clear families, the residual against the cells is the stronger
# detector; the crossing scores need no segmentation and stay useful
# when the families are less crisp. The choice between ratios and raw
# contributions decides whether small or large errors come first, so
# an audit should look at both lists.
# In a real audit the next step is to look at the flagged orders in the
# co-ordered heat map (`Chapter 12 of the book <../../book/12-a-catalogue-of-views.html>`__) and to check the corresponding
# records.
