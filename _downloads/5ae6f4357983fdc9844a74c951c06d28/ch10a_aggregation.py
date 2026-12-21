"""
Aggregating rankings: six rules compared
========================================

`Chapter 10 of the book <../../book/10-orders-as-rankings.html>`__ aggregates the rankings of several judges into one. This
example plants a true ranking, lets noisy judges rank the items, and
compares the six rules of ``rank.aggregate`` as the noise grows. It then
builds the classical Condorcet profile where Borda disagrees with the
pairwise rules, studies the effect of judge weights, and checks the
co-ordering consensus against the exact Kemeny ranking.

.. admonition:: In the book

   This page is a worked example of `Chapter 10 of the book <../../book/10-orders-as-rankings.html>`__, *Orders as rankings*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/10-orders-as-rankings.html#worked-ch10a>`__ and in the `PDF <../../cocross-book.pdf>`__. The chapter's other worked example: :ref:`sphx_glr_auto_examples_book_ch10b_intervals_srd.py`. Every function used below links to its page in the API reference.
"""

# %%
# Noisy judges
# ------------
# Twelve items with true scores 11, 10, ..., 0 and nine judges who see
# the scores plus Gaussian noise. ``compare_aggregations`` runs every
# rule and reports its Kemeny cost (disagreements with the judges), the
# mean and largest Kendall distance to a judge and the distance to the
# Kemeny ranking.
import numpy as np

from cocross import CoCross, Schema
from cocross.rank import (
    AGGREGATION_METHODS,
    aggregate,
    compare_aggregations,
    kendall_tau_distance,
    kemeny_exact,
    kemeny_refine,
    linear_ordering_cost,
)

n, judges = 12, 9
truth = np.arange(n)


def profile(noise, seed):
    rng = np.random.default_rng(seed)
    return [
        np.argsort(-(-truth + noise * rng.standard_normal(n)))
        for _ in range(judges)
    ]


prof = profile(2.0, 0)
df = compare_aggregations(prof)
print(
    df[
        [
            "kemeny_cost",
            "kendall_mean",
            "kendall_max",
            "top",
            "to_kemeny",
        ]
    ]
    .round(2)
    .to_string()
)

# %%
# Disagreement of every judge with the consensus
# -----------------------------------------------
# The Kendall distance of a judge to the Kemeny ranking counts the pairs
# the judge orders the other way, the crossings of the judge's links in
# the co-ordering view. Their sum is the Kemeny cost of the consensus.
kem = aggregate(prof, "kemeny").order
d = [int(kendall_tau_distance(o, kem)) for o in prof]
print("distance of each judge:", d, " sum:", sum(d))

# %%
# Distance to the truth as the noise grows
# ----------------------------------------
# Mean normalised Kendall distance to the true ranking over ten
# profiles per noise level. Every rule is much closer to the truth than
# a single judge; with score noise the positional rules (Borda, median)
# are as good as the pairwise ones.
print(
    "noise  judge  "
    + "  ".join(f"{m:>10s}" for m in AGGREGATION_METHODS)
)
for noise in (1.0, 2.0, 4.0):
    dist = {m: [] for m in AGGREGATION_METHODS}
    single = []
    for seed in range(10):
        p = profile(noise, seed)
        single.append(
            np.mean([kendall_tau_distance(o, truth, True) for o in p])
        )
        for m in AGGREGATION_METHODS:
            o = aggregate(p, m).order
            dist[m].append(kendall_tau_distance(o, truth, True))
    print(
        f"{noise:5.1f}  {np.mean(single):5.3f}  "
        + "  ".join(
            f"{np.mean(dist[m]):10.3f}" for m in AGGREGATION_METHODS
        )
    )

# %%
# A Condorcet profile
# -------------------
# Three judges rank A > B > C and two judges B > C > A. A beats B and C
# in pairwise majorities, so A is the Condorcet winner; Borda prefers B,
# whose places are never bad. Every pairwise rule puts A first.
cond = [[0, 1, 2]] * 3 + [[1, 2, 0]] * 2
for m in AGGREGATION_METHODS:
    a = aggregate(cond, m)
    print(
        f"{m:10s} order {''.join('ABC'[i] for i in a.order)}"
        f"  scores {np.round(a.scores, 3)}"
    )

# %%
# Judge weights
# -------------
# A weight of two counts a judge twice. Giving the two B > C > A judges
# weight two each turns the majority between A and B, and every rule
# now puts B first.
w = [1, 1, 1, 2, 2]
for m in ("borda", "copeland", "kemeny"):
    a = aggregate(cond, m, weights=w)
    print(
        f"{m:10s} weighted order {''.join('ABC'[i] for i in a.order)}"
    )

# %%
# Scores instead of orders
# ------------------------
# The judges may give scores instead of orders: a judges x items matrix,
# higher is better, ties allowed. A tie never counts as a preference.
scores = np.array([[3, 2, 1, 1], [3, 3, 2, 1], [1, 3, 2, 0]])
for m in ("borda", "median", "kemeny"):
    a = aggregate(scores, m)
    print(f"{m:8s} {a.order.tolist()}  {np.round(a.scores, 2)}")

# %%
# The co-ordering consensus
# -------------------------
# Items and places are two sets, every judge a relation from the items
# to the places, and the places are fixed by an anchor. The crossings of
# the judge relations are the Kemeny disagreements. Plain barycentre
# sweeps give Borda-level orders; sifting refinement reaches the Kemeny
# ranking or comes close.
pos = np.array([np.argsort(o) for o in prof])
cost = (pos[:, :, None] > pos[:, None, :]).sum(0).astype(float)
s = Schema()
s.add_set("item", labels=[f"i{k}" for k in range(n)])
s.add_set("place", labels=[str(k + 1) for k in range(n)])
for j, o in enumerate(prof):
    m = np.zeros((n, n))
    m[o, np.arange(n)] = 1
    s.add_relation("item", "place", m, name=f"judge{j}")
s.anchor("place", order=np.arange(n), fixed=True)
print("method             Kemeny cost")
for refine in (None, "adjacent", "sifting"):
    o = CoCross(random_state=0, refine=refine).fit(s).orders_["item"]
    print(
        f"co-ordering {str(refine):8s} {linear_ordering_cost(o, cost):5.0f}"
    )
for m in ("borda", "kemeny"):
    o = aggregate(prof, m).order
    print(f"{m:18s} {linear_ordering_cost(o, cost):5.0f}")

# %%
# Exact Kemeny and local search
# -----------------------------
# The Kemeny rule is a linear ordering problem on the cost matrix of the
# profile. ``kemeny_exact`` solves it by dynamic programming over
# subsets; ``kemeny_refine`` improves a given order by adjacent swaps
# and insertions, the method used above twelve items. Started from the
# Borda order it reaches the exact optimum here.
borda = aggregate(prof, "borda").order
ref = kemeny_refine(borda, cost)
exact = kemeny_exact(cost)
for name, o in (("Borda", borda), ("refined", ref), ("exact", exact)):
    print(f"{name:8s} cost {linear_ordering_cost(o, cost):5.0f}")

# %%
# What next
# ---------
# Choose the rule by the question: Borda when the judges are noisy
# measurements of one truth, Kemeny (or Copeland, MC4) when the
# consensus must respect pairwise majorities. Then ask how certain the
# places are, which the second worked example does with rank intervals.
