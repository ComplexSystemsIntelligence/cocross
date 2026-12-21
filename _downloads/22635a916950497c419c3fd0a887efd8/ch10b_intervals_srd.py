"""
Rank intervals, leagues and SRD for a university ranking
========================================================

`Chapter 10 of the book <../../book/10-orders-as-rankings.html>`__ asks how certain the places of a ranking are, which elements
are comparable, and how far a ranking lies from a reference. This
example takes the synthetic university data, orients the co-ordered
order, computes rank intervals under growing noise, cuts the ranking
into leagues and compares the indicators and two aggregations by the
sum of ranking differences with its randomisation test.

.. admonition:: In the book

   This page is a worked example of `Chapter 10 of the book <../../book/10-orders-as-rankings.html>`__, *Orders as rankings*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/10-orders-as-rankings.html#worked-ch10b>`__ and in the `PDF <../../cocross-book.pdf>`__. The chapter's other worked example: :ref:`sphx_glr_auto_examples_book_ch10a_aggregation.py`. Every function used below links to its page in the API reference.
"""

# %%
# The data and the orientation
# ----------------------------
# Sixty universities, nine indicators, five fields and four stakeholder
# groups in a star. Co-ordering gives an order without a direction;
# ``oriented`` turns it so that the mean indicator value falls along it.
import numpy as np

from cocross import CoCross, viz
from cocross.cells import segment
from cocross.datasets import university_ranking
from cocross.rank import (
    aggregate,
    leagues,
    oriented,
    rank_intervals,
    srd,
    srd_random,
)

s, truth = university_ranking(random_state=0)
perf = s.relation("performance").matrix.toarray()
names = s.sets["university"].labels
model = CoCross(random_state=0).fit(s)
mean = perf.mean(axis=1)
order = oriented(model.orders_["university"], reference=mean)
print(s)
print("first five:", [names[i] for i in order[:5]])
print("last five: ", [names[i] for i in order[-5:]])

# %%
# Rank intervals
# --------------
# Thirty resamples with ten per cent multiplicative noise on the
# link values; for every university its baseline place, the median and
# the fifth and ninety-fifth percentile of its places.
ri = rank_intervals(
    s,
    "university",
    n_boot=30,
    scale=0.1,
    reference=mean,
    random_state=0,
)
print(ri.head(8).round(1).to_string(index=False))
print(f"stability {ri.attrs.get('stability', float('nan')):.3f}")

# %%
# How the noise widens the intervals
# ----------------------------------
# The mean width of the intervals of the ten best and of all
# universities for growing noise. Up to ten per cent noise the top of
# the ranking is far more certain than its middle. At twenty per cent
# the intervals of the top suddenly span most of the ranking: in some
# resamples the co-ordered order changes character, and the oriented
# order then puts other universities first. A ranking read from a
# seriation is stable only while the dominant gradient of the table
# stays dominant.
print("scale  width top 10  width all  stability")
for scale in (0.05, 0.1, 0.2, 0.4):
    r = rank_intervals(
        s,
        "university",
        n_boot=20,
        scale=scale,
        reference=mean,
        random_state=0,
    )
    print(
        f"{scale:5.2f}  {r.head(10)['width'].mean():12.1f}"
        f"  {r['width'].mean():9.1f}"
        f"  {r.attrs.get('stability', float('nan')):9.3f}"
    )

# %%
# Leagues
# -------
# The universities ranked by their mean value are cut by the residue
# objective into leagues of at least four. The table gives the league,
# the place within the league and the overall place.
ranking = {
    "university": np.argsort(-mean, kind="stable"),
    "indicator": model.orders_["indicator"],
}
c = segment(
    ranking,
    s,
    on="university",
    relation="performance",
    objective="msr",
    min_size=4,
)
lg = leagues(c, ranking, reference=mean)
print(lg.head(10).to_string(index=False))
print("league sizes:", lg.groupby("league").size().tolist())

# %%
# League means
# ------------
# The mean indicator value of every league falls from the first league
# to the last, so the leagues are ordered groups of comparable
# universities.
for L, grp in lg.groupby("league"):
    print(
        f"league {L}: {len(grp):2d} universities, "
        f"mean {mean[grp['element']].mean():.3f}"
    )

# %%
# The sum of ranking differences
# ------------------------------
# Every indicator ranks the universities; Borda and Kemeny aggregate
# the indicators. The reference is the mean value. ``p_random`` is the
# share of random rankings that come at least as close to the reference.
X = np.column_stack(
    [
        perf,
        aggregate(perf.T, "borda").scores,
        aggregate(perf.T, "kemeny").scores,
    ]
)
labels = list(s.sets["indicator"].labels) + ["Borda", "Kemeny"]
tab = srd(
    X, reference="mean", names=labels, n_random=2000, random_state=0
)
print(tab.sort_values("srd_normalized").round(3).to_string())

# %%
# The random reference
# --------------------
# The distribution of the normalised SRD of random rankings of sixty
# items: a ranking beyond its fifth percentile is no closer to the
# reference than chance.
rnd = srd_random(60, n_random=5000, random_state=0)
print(
    f"random SRD: mean {rnd.mean():.1f}, "
    f"5th percentile {np.percentile(rnd, 5):.1f}"
)

# %%
# The intervals drawn
# -------------------
# Rank intervals of the twenty best universities: bars from the
# fifth to the ninety-fifth percentile of the places, dots at the
# median place.
top = ri.head(20).set_index("label")
fig = viz.rank_intervals(
    top[["lower", "upper", "median"]],
    title="The twenty best universities",
)

# %%
# What next
# ---------
# Report a ranking with its intervals or its leagues, never as bare
# places, and check every single indicator against the consensus with
# SRD before using it alone. `Chapter 11 of the book <../../book/11-crossings-as-conflicts-in-decisions.html>`__ turns the conflicts between
# indicators into a decision problem.
