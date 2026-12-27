"""
Conflicts, decision chains and the least contradictory ranking
==============================================================

`Chapter 11 of the book <../../book/11-crossings-as-conflicts-in-decisions.html>`__ reads decision tables through crossings: crossings between
criterion axes are trade-offs, crossings between a ranking and the
criteria are disagreements, and the ranking with the fewest of them is a
linear ordering problem whose row-sum heuristic is the PROMETHEE net
flow. This example takes a regional council's choice among fourteen
public investment projects, scored on seven criteria, and walks through
the conflict analysis, a stakeholder chain and the comparison of the two
rankings, with two parameter studies.

.. admonition:: In the book

   This page is a worked example of `Chapter 11 of the book <../../book/11-crossings-as-conflicts-in-decisions.html>`__, *Crossings as conflicts in decisions*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/11-crossings-as-conflicts-in-decisions.html#worked-ch11b>`__ and in the `PDF <../../cocross-book.pdf>`__. The chapter's other worked example: :ref:`sphx_glr_auto_examples_book_ch11a_methods.py`. Every function used below links to its page in the API reference.
"""

# %%
# The decision matrix
# -------------------
# Fourteen projects, seven criteria. Cost and land use (land) are
# costs; jobs, tax revenue (tax), emissions saved (emissions),
# accessibility (access) and social inclusion are benefits. Two hidden
# factors make the problem realistic: an economic factor drives jobs and
# tax revenue but also cost and land use, and a social factor drives
# accessibility, inclusion and emissions saved.
import numpy as np
import pandas as pd

from cocross import CoCross, mcdm, rank, viz

rng = np.random.default_rng(12)
eco, soc = rng.standard_normal(14), rng.standard_normal(14)
e = rng.standard_normal((14, 7))
X = pd.DataFrame(
    {
        "cost": 50 + 15 * (0.85 * eco + 0.53 * e[:, 0]),
        "land": 20 + 6 * (0.8 * eco + 0.6 * e[:, 1]),
        "jobs": 300 + 90 * (0.85 * eco + 0.53 * e[:, 2]),
        "tax": 4 + 1.2 * (0.85 * eco + 0.53 * e[:, 3]),
        "emissions": 10 + 4 * (0.8 * soc + 0.6 * e[:, 4]),
        "access": 5 + 2 * (0.85 * soc + 0.53 * e[:, 5]),
        "inclusion": 5 + 2 * (0.85 * soc + 0.53 * e[:, 6]),
    },
    index=[f"P{i + 1:02d}" for i in range(14)],
).round(1)
mx = [False, False, True, True, True, True, True]
print(X.to_string())

# %%
# The conflict matrix and the conflict index
# ------------------------------------------
# ``conflict_matrix`` counts, for every pair of criteria, the pairs of
# projects that the two criteria order in opposite directions (91 pairs
# of projects in all). ``conflict_index`` divides the total by its
# expectation for criteria that rank independently: about 1 means
# unrelated criteria.
K = mcdm.conflict_matrix(X, maximise=mx)
print(K.astype(int).to_string())
print("conflict index:", round(mcdm.conflict_index(X, maximise=mx), 3))

# %%
# A conflict map and the axis order
# ---------------------------------
# ``axis_order`` finds the order of the criterion axes with the fewest
# crossings between neighbours (a shortest Hamiltonian path through the
# conflict matrix). The map in that order shows the trade-off of the
# economic factor: its benefits (jobs, tax) stand at one end, its
# costs (cost, land) at the other, with strong conflict between
# them, and the social criteria lie in between, agreeing with each other
# and unrelated to both.
#
# Conflict map of the fourteen projects: the share of the 91
# project pairs that each pair of criteria orders in opposite
# directions, in the axis order with the fewest crossings between
# neighbours.
order, cost = mcdm.axis_order(K)
rec = sum(K.iloc[k, k + 1] for k in range(6))
print("recorded order, crossings between neighbours:", int(rec))
print("best order:", ", ".join(X.columns[order]))
print("crossings between neighbours:", int(cost))
fig = viz.conflict_map(
    mcdm.conflict_matrix(X, maximise=mx, normalized=True), order=order
)
fig.axes[0].set_title("", loc="left")
fig.set_size_inches(4.0, 3.3)

# %%
# The pairs in the strongest trade-off
# ------------------------------------
# ``trade_off_pairs`` lists the project pairs where neither project
# dominates and the criteria favouring each side weigh most equally
# (equal weights here). These are the pairs a council debate will be
# about.
tp = mcdm.trade_off_pairs(X, maximise=mx, top=5)
print(tp[["a", "b", "a_better", "b_better", "crossings"]].round(3))

# %%
# How the conflict index depends on the problem size
# --------------------------------------------------
# A parameter study on random problems with unrelated criteria: the
# conflict index stays near 1 whatever the number of alternatives and
# criteria, while the raw number of crossings grows with both. This is
# what makes the index comparable across problems.
print("alternatives  criteria  mean crossings  mean index")
for n in (6, 12, 24):
    for m in (4, 8):
        cr, ci = [], []
        for seed in range(20):
            g = np.random.default_rng(seed).standard_normal((n, m))
            k = mcdm.conflict_matrix(g).to_numpy()
            cr.append(np.triu(k, 1).sum())
            ci.append(mcdm.conflict_index(g))
        print(
            f"{n:12d}  {m:8d}  {np.mean(cr):14.1f}  {np.mean(ci):10.3f}"
        )

# %%
# Stakeholders as a decision chain
# --------------------------------
# Four groups weigh the criteria differently. ``decision_chain`` links
# them to the criteria (weights) and the criteria to the projects
# (min-max normalised performance); co-ordering the chain places every
# group next to the criteria it weighs and every criterion next to the
# projects that are strong on it.
W = pd.DataFrame(
    [
        [0.30, 0.10, 0.25, 0.25, 0.05, 0.05, 0.00],
        [0.05, 0.25, 0.00, 0.00, 0.40, 0.15, 0.15],
        [0.10, 0.05, 0.20, 0.05, 0.05, 0.25, 0.30],
        [0.20, 0.10, 0.20, 0.20, 0.10, 0.10, 0.10],
    ],
    index=["business", "environment", "residents", "treasury"],
    columns=X.columns,
)
chain = mcdm.decision_chain(W, X, maximise=mx)
model = CoCross(random_state=0).fit(chain)
for s in ("stakeholder", "criterion", "alternative"):
    print(f"{s}:", ", ".join(model.labels(s)))
print({k: round(v, 3) for k, v in model.crossing_ratios_.items()})
R = chain.relation("performance").matrix.toarray()
best = (W.to_numpy() @ R).argmax(axis=1)
for g, b in zip(W.index, X.index[best]):
    print(f"weighted-sum winner of {g}: {b}")

# %%
# Net flow against the fewest disagreements
# -----------------------------------------
# With the weights of the treasury, the function
# ``promethee_vs_crossing`` compares the
# PROMETHEE II ranking (usual criterion) with the ranking that minimises
# the weighted disagreements of the criteria; fourteen projects are
# solved exactly with ``exact_max_n=14``. ``table`` gives both ranks.
w = W.loc["treasury"].to_numpy()
cmp = mcdm.promethee_vs_crossing(X, w, maximise=mx, exact_max_n=14)
print("Kendall distance:", cmp.kendall_distance, " exact:", cmp.exact)
c1, c2 = cmp.net_flow_cost, cmp.crossing_cost
print(f"costs: {c1:.2f} (net flow), {c2:.2f} (best)")
t = cmp.table()
print(t[t["net_flow_rank"] != t["crossing_rank"]].T.to_string())

# %%
# How often is the net flow optimal?
# ----------------------------------
# A parameter study: random problems with unrelated criteria and random
# weights, 30 per size. With few alternatives the net-flow ranking is
# often the least contradictory one; as the number of alternatives
# grows, cycles in the weighted majorities become common and it almost
# never is, although its excess cost stays small.
print("alternatives  same ranking  mean Kendall  cost gap (%)")
for n in (4, 6, 8, 10):
    same, dist, gap = 0, [], []
    for seed in range(30):
        r = np.random.default_rng(1000 + seed)
        g = r.standard_normal((n, 5))
        c = mcdm.promethee_vs_crossing(g, r.dirichlet(np.ones(5)))
        same += c.kendall_distance == 0
        dist.append(c.kendall_distance)
        gap.append(100 * (c.net_flow_cost / c.crossing_cost - 1))
    print(
        f"{n:12d}  {same / 30:12.2f}  {np.mean(dist):12.2f}"
        f"  {np.mean(gap):12.2f}"
    )

# %%
# The cycles behind the disagreement
# ----------------------------------
# Even the least contradictory ranking overrules a few weighted
# majorities, and it does so only where the majorities form cycles. The
# net preference matrix, ordered by that ranking, shows them: entries
# below zero above the diagonal are majorities that the ranking has to
# overrule.
o = cmp.crossing_order
a = -cmp.net_preference[np.ix_(o, o)]
iu = np.triu_indices(len(o), 1)
bad = [
    (X.index[o[i]], X.index[o[j]]) for i, j in zip(*iu) if a[i, j] < 0
]
print("overruled majorities:", len(bad), "of", len(iu[0]), "pairs")
print(bad[:6])
print(
    "Kendall distance between the two rankings:", cmp.kendall_distance
)
d = rank.kendall_tau_distance(cmp.net_flow_order, cmp.crossing_order)
print("check with rank.kendall_tau_distance:", d)

# %%
# Reading the results
# -------------------
# The council's decision is dominated by one trade-off, the benefits of
# the economic projects against their cost and land use, and the
# conflict map shows it at a glance; the conflict index alone, an
# average over all pairs of criteria, says less. The stakeholder chain
# shows which groups stand behind which side, and the groups' own
# winners differ. Even within one group's
# weights the net-flow ranking and the least contradictory ranking
# differ in six pairs, among them the first place, because the weighted
# preferences are far from additive there. Those pairs, together with the
# trade-off
# pairs above, are the agenda of the debate. `Chapter 14 of the book <../../book/14-case-studies.html>`__ applies the
# same tools to a university ranking.
