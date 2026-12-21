"""
Crossings as conflicts: a decision chain and its conflict map
=============================================================

In a multi-criteria decision every crossing has a meaning. Two criteria
whose axes cross for a pair of alternatives rank that pair in opposite
directions: a trade-off. Two stakeholders whose weight profiles cross value
the criteria differently: a disagreement. The example takes twelve
universities of the synthetic ranking as alternatives, the nine indicators
as criteria and four stakeholder groups with their weights, orders the
stakeholder - criterion - alternative chain, draws the conflict map of the
criteria, and compares the crossing-optimal ranking of every stakeholder
with the PROMETHEE II ranking.

Run:  python examples/09_mcdm_conflict_map.py [--plot]

.. admonition:: In the book

   `Chapter 11 of the book <../book/11-crossings-as-conflicts-in-decisions.html>`__, *Crossings as conflicts in decisions*, explains the method. Its worked examples, :ref:`sphx_glr_auto_examples_book_ch11a_methods.py`, :ref:`sphx_glr_auto_examples_book_ch11b_conflicts.py`, go through the functions and their parameters step by step.
"""

from __future__ import annotations

import sys
from pathlib import Path


from cocross import CoCross
from cocross.datasets import university_ranking
from cocross.mcdm import (
    axis_order,
    conflict_index,
    conflict_matrix,
    decision_chain,
    promethee_vs_crossing,
    trade_off_pairs,
)

OUT = Path(__file__).resolve().parent / "output" if "__file__" in globals() else Path("output")

# %%
# The decision problem
# --------------------
# Twelve alternatives (every fifth university), nine benefit criteria and the
# stakeholder weight table that comes with the data set.
_, truth = university_ranking(random_state=0)
perf = truth["performance"][truth["periods"][-1]].iloc[::5]
weights = truth["stakeholder_weights"]
print(weights.round(2).to_string())

# %%
# The decision chain
# ------------------
# ``decision_chain`` builds the stakeholder x criterion and criterion x
# alternative relations (criteria rescaled to 0-1). One fit orders all three
# sets: stakeholders with similar weights sit together, criteria that agree
# sit together, and alternatives follow the criteria they are good at.
chain = decision_chain(weights, perf)
model = CoCross(random_state=0).fit(chain)
print("\n" + model.summary())
for name in chain.sets:
    print(f"{name:12s}: {', '.join(model.labels(name))}")

# %%
# The conflict map
# ----------------
# Entry (k, l) of the conflict matrix counts the alternative pairs that
# criteria k and l rank in opposite directions: the crossings between their
# axes in a parallel-coordinates plot. The best axis order puts agreeing
# criteria side by side. The three size indicators agree almost perfectly,
# the two impact shares agree, the collaboration and open access shares form
# a third group, and the industry share is the odd one out, in conflict with
# size above all. The conflict index of the whole problem is close to 1: the
# criteria are nearly as discordant as unrelated ones would be.
cm = conflict_matrix(perf, normalized=True)
order, total = axis_order(cm)
print("\nconflict between criteria (share of discordant pairs):")
print(cm.iloc[order, order].round(2).to_string())
print(f"axis order with the fewest adjacent crossings: {[cm.columns[i] for i in order]}")
print(f"conflict index (0 = criteria agree, 1 = unrelated): {conflict_index(perf):.2f}")

# %%
# Stakeholders: PROMETHEE II against the crossing-optimal ranking
# ----------------------------------------------------------------
# For every stakeholder the PROMETHEE II net-flow ranking is the row-sum
# heuristic of a linear ordering problem whose exact solution is the
# crossing-optimal ranking. The two agree on all but a few of the 66 pairs,
# and where they differ the exact solution has fewer weighted disagreements.
# The conflict index under each weight vector says how hard the
# stakeholder's problem is: the industry partner, who weighs the odd
# criterion most, has the hardest one and the largest gap between the two
# rankings.
print("\nstakeholder          conflict  Kendall distance  net-flow cost  crossing cost  top three (crossing)")
for st, w in weights.iterrows():
    cmp = promethee_vs_crossing(perf, w.to_numpy())
    top = ", ".join(perf.index[cmp.crossing_order[:3]])
    print(
        f"{st:19s}  {conflict_index(perf, w.to_numpy()):8.2f}  {cmp.kendall_distance:16.0f}"
        f"  {cmp.net_flow_cost:13.2f}  {cmp.crossing_cost:13.2f}  {top}"
    )

# %%
# The strongest trade-offs
# ------------------------
# A pair of alternatives is in a strong trade-off when heavy criteria favour
# each of them; with the policy maker's weights these are the pairs to
# discuss first. One university is strong on exactly half of the weight and
# weak on the other half, so it is in a balanced trade-off with most others.
w = weights.loc["policy maker"].to_numpy()
pairs = trade_off_pairs(perf, w, top=5)
print("\n" + pairs[["a", "b", "a_better", "b_better", "strength"]].round(2).to_string(index=False))

if "--plot" in sys.argv:
    import matplotlib.pyplot as plt

    from cocross import viz

    OUT.mkdir(exist_ok=True)
    viz.conflict_map(cm, order=order).savefig(OUT / "09_conflict_map.png", dpi=150)
    viz.chain(model, path=["stakeholder", "criterion", "alternative"]).savefig(OUT / "09_chain.png", dpi=150)
    print("\nSaved 09_conflict_map.png and 09_chain.png")
