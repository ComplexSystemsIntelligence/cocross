"""
A signed roof and uncertain ratings in a QFD chain
==================================================

The traceability chain of an electric bicycle links customer
requirements to engineering characteristics (the house of quality, with
importance ratings from 1 to 9), the characteristics to each other (the
roof, with synergies and conflicts from -3 to +3), and further to
functions, components and tests. This example co-orders the chain with
the signed roof, studies how strongly the roof should pull, and then asks
how much of the characteristic order survives when the ratings of the
house are treated as uncertain, as `Chapter 7 of the book <../../book/07-weights-signs-and-uncertainty-in.html>`__ recommends.

.. admonition:: In the book

   This page is a worked example of `Chapter 7 of the book <../../book/07-weights-signs-and-uncertainty-in.html>`__, *Weights, signs and uncertainty in multipartite networks*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/07-weights-signs-and-uncertainty-in.html#worked-ch07b>`__ and in the `PDF <../../cocross-book.pdf>`__. The chapter's other worked example: :ref:`sphx_glr_auto_examples_book_ch07a_relation_weights.py`. Every function used below links to its page in the API reference.
"""

# %%
# The chain and its signed roof
# -----------------------------
# The roof is a one-mode relation of the characteristics with negative
# entries, so the schema marks it as signed; it enters as a context
# relation with coupling 0.5.
import numpy as np

from cocross import CoCross, datasets, metrics, rank, weights

s, truth = datasets.traceability_qfd(random_state=0)
for r in s.relations:
    print(
        f"{r.name:12s} {r.source:>14s} - {r.target:<14s}"
        f" role {r.role:8s} signed {r.signed}"
    )
roof = s.relation("roof").matrix
pos, neg = weights.split_signed(roof)
print(
    "roof: synergy links",
    pos.nnz,
    " conflict links",
    neg.nnz,
    " negative share",
    round(weights.negative_share(roof), 2),
)

# %%
# Co-ordering the chain
# ---------------------
# One fit orders all five sets. The characteristic order is printed with
# the labels; conflicting characteristics should end up far apart and
# synergies close together.
model = CoCross(random_state=0).fit(s)
for k, v in model.crossing_ratios_.items():
    print(f"{k:12s} crossing ratio {v:.2f}")
lab = s.sets["characteristic"].labels
order = model.orders_["characteristic"]
print([lab[i][:3] for i in order])


def gaps(model):
    """Mean distance of synergy and conflict pairs in the order."""
    p = np.argsort(model.orders_["characteristic"])
    w = np.triu(roof.toarray())
    d = {
        sign: [abs(p[i] - p[j]) for i, j in np.argwhere(sel)]
        for sign, sel in (("+", w > 0), ("-", w < 0))
    }
    return np.mean(d["+"]), np.mean(d["-"])


print("mean gap of synergies %.2f, of conflicts %.2f" % gaps(model))


# %%
# How strongly should the roof pull?
# ----------------------------------
# The coupling of the roof is swept from 0 (supplementary: only drawn)
# to 1 (core). The house becomes less clean as the roof gains influence,
# and the conflicts are pushed apart. The helper changes the role of the
# roof in a copy of the schema; the original keeps its roof as context.
def with_roof(c):
    """A copy of the chain with the roof at coupling c (0: supplementary)."""
    sc = s.copy()
    roof_rel = sc.relation("roof")
    if c == 0:
        roof_rel.role = "supplementary"
    elif c == 1:
        roof_rel.role, roof_rel.coupling = "core", 1.0
    else:
        roof_rel.role, roof_rel.coupling = "context", c
    return sc


print("coupling  house  roof   gap+  gap-")
for c in (0.0, 0.25, 0.5, 0.75, 1.0):
    m = CoCross(random_state=0).fit(with_roof(c))
    g = gaps(m)
    print(
        f"{c:8.2f}  {m.crossing_ratios_['qfd']:.2f}"
        f"   {m.crossing_ratios_['roof']:.2f}   {g[0]:.2f}  {g[1]:.2f}"
    )

# %%
# Uncertain importance ratings
# ----------------------------
# The ratings of the house of quality are judgements: a 9 might be a 7.
# ``sample_weights`` draws perturbed copies of the schema; only the house
# is perturbed, as triangular fuzzy numbers around each rating with a
# relative half-width of 30 per cent.
samples = weights.sample_weights(
    s, n=30, scale=0.3, how="fuzzy", rng=0, relations=["qfd"]
)
orders = [
    CoCross(random_state=0, n_init=2).fit(x).orders_ for x in samples
]
stab = metrics.stability(orders, undirected=True)
for k, v in stab.items():
    print(f"{k:14s} stability {v:.3f}")

# %%
# Parameter study: how uncertain may the ratings be?
# --------------------------------------------------
# The stability of the characteristic and requirement orders for growing
# half-widths of the fuzzy ratings, and for the bootstrap of links, which
# also doubts whether a link exists at all.
print("noise          characteristic  requirement")
for sc in (0.1, 0.3, 0.6):
    xs = weights.sample_weights(
        s, n=20, scale=sc, how="fuzzy", rng=0, relations=["qfd"]
    )
    st = metrics.stability(
        [CoCross(random_state=0, n_init=2).fit(x).orders_ for x in xs],
        undirected=True,
    )
    print(
        f"fuzzy {sc:.1f}      {st['characteristic']:14.3f}"
        f"  {st['requirement']:11.3f}"
    )
xs = weights.sample_weights(
    s, n=20, how="bootstrap", rng=0, relations=["qfd"]
)
st = metrics.stability(
    [CoCross(random_state=0, n_init=2).fit(x).orders_ for x in xs],
    undirected=True,
)
print(
    f"bootstrap      {st['characteristic']:14.3f}"
    f"  {st['requirement']:11.3f}"
)

# %%
# Rank intervals of the characteristics
# -------------------------------------
# ``rank_intervals`` repeats the perturbation and fit for one set and
# returns the median position and a 90 per cent interval per element.
# With fuzzy noise on every relation it shows which characteristics have
# a firm place in the chain.
df = rank.rank_intervals(
    s,
    "characteristic",
    n_boot=40,
    noise="fuzzy",
    scale=0.3,
    random_state=0,
    n_init=2,
)
df["label"] = [str(x)[:22] for x in df["label"]]
print(
    df[["label", "median", "lower", "upper", "width"]].to_string(
        index=False
    )
)

# %%
# The picture
# -----------
# Rank intervals of the eleven engineering characteristics of the
# QFD chain under fuzzy ratings: median position (dot) and 90 per cent
# interval (bar).
from cocross import viz

fig = viz.rank_intervals(df, labels=list(df["label"]), title="")

# %%
# What to do next
# ---------------
# Characteristics with narrow intervals have a firm place between the
# requirements they serve and the conflicts they are part of; those with
# wide intervals sit between two groups and could be discussed with
# either. If the order of a pair matters for a decision, check whether
# their intervals overlap before acting on it. `Chapter 10 of the book <../../book/10-orders-as-rankings.html>`__ turns the
# same intervals into leagues of a ranking.
