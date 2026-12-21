"""
Orders as rankings: leagues, intervals and consensus
====================================================

A university x indicator table ordered by crossing minimisation gives an
order of the universities in which similar profiles sit together. Turned in
the direction of a reference it reads as a ranking that uses *all*
indicators, without choosing weights for them. The example reads the order
of a synthetic bibliometric ranking (shaped like the CWTS Leiden Ranking)
as a ranking, compares it with the indicator rankings by the sum of ranking
differences, cuts it into leagues, attaches bootstrap rank intervals, and
builds a consensus over five periods.

Run:  python examples/08_ranking_and_consensus.py [--plot]

.. admonition:: In the book

   `Chapter 10 of the book <../book/10-orders-as-rankings.html>`__, *Orders as rankings*, explains the method. Its worked examples, :ref:`sphx_glr_auto_examples_book_ch10a_aggregation.py`, :ref:`sphx_glr_auto_examples_book_ch10b_intervals_srd.py`, go through the functions and their parameters step by step.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from cocross import CoCross, order_to_pos
from cocross.cells import segment
from cocross.datasets import university_ranking
from cocross.rank import consensus, kendall_tau_distance, leagues, oriented, rank_intervals, srd

OUT = Path(__file__).resolve().parent / "output" if "__file__" in globals() else Path("output")

# %%
# The data
# --------
# Sixty universities, nine indicators (size, impact, collaboration, open
# access), five fields and five four-year periods. No number comes from the
# real ranking. The performance relation holds every indicator rescaled to
# 0-1 by its rank; the field profile enters as context.
schema, truth = university_ranking(random_state=0)
perf = truth["performance"][truth["periods"][-1]]
print(schema)
print(perf.head(3).round(3).to_string())

# %%
# The crossing-based ranking
# --------------------------
# The fitted order has no direction. ``oriented`` turns it so that it agrees
# with a reference, here the mean indicator rank, and the sum of ranking
# differences (SRD, 0 = identical to the reference, 100 = reversed) compares
# it with the ranking by every single indicator. The plain crossing order is
# far from the mean: it follows the axis along which the profiles change
# most, which here is the hidden impact of the universities, not their mean.
model = CoCross(random_state=0).fit(schema)
score = schema.relation("performance").matrix.toarray().mean(axis=1)
impact = truth["impact"][-1]


def srd_table(order: np.ndarray) -> pd.DataFrame:
    scores = perf.copy()
    scores["cocross"] = -order_to_pos(order).astype(float)
    return srd(scores.to_numpy(), reference=score, names=list(scores.columns))


order = oriented(model.orders_["university"], reference=score)
print("\nSRD to the mean-rank reference")
print(srd_table(order)["srd_normalized"].round(1).to_frame().T.to_string(index=False))
print(
    f"Spearman correlation with the mean {spearmanr(-order_to_pos(order), score).statistic:.2f}, "
    f"with the hidden impact {spearmanr(-order_to_pos(order), impact).statistic:.2f}"
)

# %%
# A goal-oriented ranking
# -----------------------
# An anchor pulls the university order towards the mean score with a chosen
# strength. The table is the trade-off: agreement with the goal against the
# crossings of the performance table, and the width of the bootstrap rank
# intervals (median over the universities, 5th to 95th percentile, 20
# resamples with 20 per cent multiplicative noise on every link). Without an
# anchor the order is unstable as a ranking: it has no reason to put the
# best at one end. A weak anchor (0.3) turns it towards the goal and agrees
# best with the hidden impact, but the intervals stay wide; from strength 1
# the ranks are fixed to within a few places, and the order becomes the mean
# ranking with the profile blocks as tie-breakers. The analysis below uses
# strength 1.
print("\nanchor  Spearman with mean  with impact  performance ratio  stability  interval width")
anchored = {}
for strength in (0.0, 0.3, 1.0, 3.0):
    s = schema.copy()
    if strength:
        s.anchor("university", target=-score, strength=strength)
    m = CoCross(random_state=0).fit(s)
    o = oriented(m.orders_["university"], reference=score)
    anchored[strength] = (s, o)
    iv = rank_intervals(s, "university", n_boot=20, scale=0.2, reference=score, random_state=0)
    print(
        f"{strength:6.1f}  {spearmanr(-order_to_pos(o), score).statistic:18.2f}"
        f"  {spearmanr(-order_to_pos(o), impact).statistic:11.2f}  {m.crossing_ratios_['performance']:17.3f}"
        f"  {iv.attrs['stability']:9.2f}  {iv['width'].median():14.1f}"
    )
s1, order = anchored[1.0]
iv = rank_intervals(s1, "university", n_boot=20, scale=0.2, reference=score, random_state=0)
print("\nanchor 1, the first eight with their rank intervals:")
print(iv.head(8)[["label", "rank", "lower", "upper"]].to_string(index=False))

# %%
# Leagues
# -------
# Cutting the anchored order into contiguous cells (by the mean squared
# residue of the performance table) gives leagues: universities in one
# league share a profile, and the rank inside a league is the position in
# the order.
cells = segment(
    {"university": order, "indicator": model.orders_["indicator"]},
    schema,
    on="university",
    relation="performance",
    objective="msr",
    n_cells=4,
)
lg = leagues(cells, reference=score)
print("\nleague  size  mean PP_top10  mean P")
for k, grp in lg.groupby("league"):
    idx = grp["element"].to_numpy()
    print(
        f"{k:6d}  {len(idx):4d}  {perf['PP_top10'].iloc[idx].mean():13.3f}  {perf['P'].iloc[idx].mean():6.0f}"
    )

# %%
# Consensus over the periods
# --------------------------
# Every period gives its own anchored order; the Kemeny consensus is the
# order that disagrees least with all of them. The normalised Kendall
# distance of each period to the consensus shows how far each period strays.
period_orders = []
for s in truth["schemas"]:
    sc = s.relation("performance").matrix.toarray().mean(axis=1)
    s = s.copy()
    s.anchor("university", target=-sc, strength=1.0)
    m = CoCross(random_state=0).fit(s)
    period_orders.append(oriented(m.orders_["university"], reference=sc))
cons = consensus(period_orders)
print("\nperiod      distance to the consensus")
for per, o in zip(truth["periods"], period_orders):
    print(f"{per}  {kendall_tau_distance(o, cons, normalized=True):24.3f}")

if "--plot" in sys.argv:
    import matplotlib.pyplot as plt

    from cocross import viz

    OUT.mkdir(exist_ok=True)
    viz.rank_intervals(iv, labels=list(iv["label"])).savefig(OUT / "08_intervals.png", dpi=150)
    viz.rank_bump(period_orders, labels=list(perf.index), names=truth["periods"]).savefig(
        OUT / "08_bump.png", dpi=150
    )
    print("\nSaved 08_intervals.png and 08_bump.png")
