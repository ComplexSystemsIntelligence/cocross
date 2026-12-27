"""
Six decision methods on one supplier selection
==============================================

`Chapter 11 of the book <../../book/11-crossings-as-conflicts-in-decisions.html>`__ introduces the classical methods of multi-criteria decision
making one by one on four machine-tool offers. This example applies all
of them to a larger problem, the choice among ten suppliers of a cast
part judged on six criteria, and asks the practical questions: how
consistent must pairwise judgements be, how far do the methods agree,
and how much do the PROMETHEE thresholds matter?

.. admonition:: In the book

   This page is a worked example of `Chapter 11 of the book <../../book/11-crossings-as-conflicts-in-decisions.html>`__, *Crossings as conflicts in decisions*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/11-crossings-as-conflicts-in-decisions.html#worked-ch11a>`__ and in the `PDF <../../cocross-book.pdf>`__. The chapter's other worked example: :ref:`sphx_glr_auto_examples_book_ch11b_conflicts.py`. Every function used below links to its page in the API reference.
"""

# %%
# The decision matrix
# -------------------
# Ten suppliers, six criteria. Unit cost, defect rate (parts per
# million) and lead time are costs; delivery reliability, flexibility
# and sustainability are benefits. The data are generated from one
# hidden factor: suppliers with a low unit cost also tend to have few
# defects and short lead times, but score lower on sustainability.
# ``decision_chain`` normalises every criterion to [0, 1] with the
# costs reversed, so that 1 is always best.
import numpy as np
import pandas as pd

from cocross import mcdm, rank

rng = np.random.default_rng(11)
z = rng.standard_normal(10)
e = rng.standard_normal((10, 6))
X = pd.DataFrame(
    {
        "unit cost": 20 + 3 * (0.8 * z + 0.6 * e[:, 0]),
        "defects": 400 - 120 * (-0.7 * z + 0.7 * e[:, 1]),
        "lead time": 30 - 6 * (-0.6 * z + 0.8 * e[:, 2]),
        "reliability": 92 + 3 * e[:, 3],
        "flexibility": 6 + 1.5 * e[:, 4],
        "sustainability": 5 + 2 * (0.5 * z + 0.87 * e[:, 5]),
    },
    index=[f"S{i + 1:02d}" for i in range(10)],
).round(1)
mx = [False, False, False, True, True, True]
print(X.to_string())
chain = mcdm.decision_chain(np.ones((1, 6)), X, maximise=mx)
R = chain.relation("performance").matrix.toarray().T
print("normalised, first three suppliers:")
print(
    pd.DataFrame(R, index=X.index, columns=X.columns).head(3).round(2)
)

# %%
# Criterion weights from pairwise comparisons
# -------------------------------------------
# The purchasing team compares the six criteria on Saaty's scale. The
# eigenvector and the geometric-mean priorities agree to two decimals,
# and the consistency ratio is well below Saaty's limit of 0.1.
# ``RANDOM_INDEX`` holds the random index used for six items.
A = np.array(
    [
        [1, 2, 3, 4, 5, 5],
        [1 / 2, 1, 2, 3, 4, 4],
        [1 / 3, 1 / 2, 1, 2, 3, 3],
        [1 / 4, 1 / 3, 1 / 2, 1, 2, 2],
        [1 / 5, 1 / 4, 1 / 3, 1 / 2, 1, 1],
        [1 / 5, 1 / 4, 1 / 3, 1 / 2, 1, 1],
    ]
)
w, cr = mcdm.ahp_priorities(A)
wg, _ = mcdm.ahp_priorities(A, method="geometric")
print("eigenvector:", w.round(3))
print("geometric:  ", wg.round(3))
print(f"CR = {cr:.3f} (RI(6) = {mcdm.RANDOM_INDEX[6]})")

# %%
# How consistent are noisy judgements?
# ------------------------------------
# A parameter study: every judgement above the diagonal is multiplied by
# a random factor exp(sigma * N(0, 1)), rounded to the nearest value of
# the Saaty scale, and the consistency ratio and the largest change of a
# priority are recorded over 200 perturbed matrices per noise level.
# Judgements off by about one step of the scale (sigma near 0.3) keep
# the ratio acceptable most of the time; at sigma = 0.8, roughly a
# factor of two in either direction, most matrices would be sent back.
scale = np.array([1 / 9, 1 / 7, 1 / 5, 1 / 3, 1, 3, 5, 7, 9])
scale = np.r_[scale, 2, 4, 6, 8, 1 / 2, 1 / 4, 1 / 6, 1 / 8]


def perturb(a, sigma, rng):
    b = np.ones_like(a)
    n = len(a)
    for i in range(n):
        for j in range(i + 1, n):
            v = a[i, j] * np.exp(sigma * rng.standard_normal())
            v = scale[np.argmin(np.abs(np.log(scale) - np.log(v)))]
            b[i, j], b[j, i] = v, 1 / v
    return b


rng = np.random.default_rng(0)
print("sigma  mean CR  share CR > 0.1  max priority change")
for sigma in (0.0, 0.15, 0.3, 0.5, 0.8):
    crs, dw = [], []
    for _ in range(200):
        b = perturb(A, sigma, rng)
        crs.append(mcdm.consistency_ratio(b))
        dw.append(np.abs(mcdm.ahp_priorities(b)[0] - w).max())
    print(
        f"{sigma:5.2f}  {np.mean(crs):7.3f}"
        f"  {np.mean(np.array(crs) > 0.1):14.2f}"
        f"  {np.mean(dw):19.3f}"
    )

# %%
# A hierarchy with local priorities
# ---------------------------------
# For measured criteria the local priorities of the suppliers are the
# measurements divided by their sum (reciprocals for the costs): the
# priorities of a consistent ratio matrix. ``ahp_tree`` returns the
# hierarchy as a chain schema and ``ahp_global_priorities`` multiplies
# the levels.
local = []
for k, c in enumerate(X.columns):
    g = X[c].to_numpy(float)
    g = g if mx[k] else 1 / g
    local.append(mcdm.ahp_priorities(g[:, None] / g[None, :])[0])
levels = [w[None, :], np.array(local)]
glob = mcdm.ahp_global_priorities(levels)
tree = mcdm.ahp_tree(
    levels,
    labels={"criterion": list(X.columns), "alternative": list(X.index)},
)
print(tree.kind(), list(tree.sets), [r.name for r in tree.relations])
best = pd.Series(glob, index=X.index).sort_values(ascending=False)
print(best.head().round(3).to_dict())

# %%
# Feedback: the network version
# -----------------------------
# In the network the importance of the criteria also depends on the
# supplier: the team looks harder at the criterion on which a supplier
# is weakest, so the feedback block adds 0.2 to that criterion before
# every column is rescaled. ``anp_supermatrix`` gives
# the schema, ``anp_limit_priorities`` the Cesaro limit.
weak = np.argmin(R, axis=1)
F = np.tile(w[:, None], (1, 10))
F[weak, np.arange(10)] += 0.2
F = F / F.sum(axis=0)
clusters = {"criterion": list(X.columns), "alternative": list(X.index)}
blocks = {
    ("alternative", "criterion"): np.array(local).T,
    ("criterion", "alternative"): F,
}
net = mcdm.anp_supermatrix(clusters, blocks)
lim = mcdm.anp_limit_priorities(clusters, blocks)
print(net.kind(), [r.name for r in net.relations])
print("criterion weights in the network:", lim["criterion"].round(3))
anp = lim["alternative"]

# %%
# Outranking with the six preference functions
# --------------------------------------------
# PROMETHEE II with each generalised criterion. The thresholds are in
# criterion units: q is a quarter and p one standard deviation of the
# criterion, the Gaussian spread half of it. The table lists the first
# three suppliers of each ranking. ``preference_matrix`` gives the
# aggregated preferences behind the flows.
sd = X.std().to_numpy()
q, p, sg = 0.25 * sd, sd, 0.5 * sd
pi = mcdm.preference_matrix(X, w, "v-shape", p=p, maximise=mx)
print("largest preference:", pi.max().round(3))
orders = {}
for kind in mcdm.PREFERENCE_FUNCTIONS:
    f = mcdm.promethee_flows(X, w, kind, q=q, p=p, s=sg, maximise=mx)
    o = np.lexsort((np.arange(10), -f["phi"].to_numpy()))
    orders[kind] = o
    print(f"{kind:9s}", " ".join(X.index[o[:3]]))

# %%
# All methods side by side
# ------------------------
# The weighted sum, the AHP hierarchy, the network, PROMETHEE II with
# the usual and the linear criterion, and TOPSIS. The table gives the
# Kendall distance of every ranking to every other (pairs ranked
# differently, of 45). Five of the six methods put the same supplier
# first; TOPSIS prefers the runner-up, whose single weakness is small.
# The largest distances, five pairs, separate TOPSIS from the weighted
# sum and the network from PROMETHEE with the usual criterion: the
# network takes its criterion weights from the feedback, and the usual
# criterion ignores the size of the differences.
saw = R @ w
top = mcdm.topsis(X, w, maximise=mx)["closeness"].to_numpy()
rankings = {
    "SAW": np.argsort(-saw, kind="stable"),
    "AHP": np.argsort(-glob, kind="stable"),
    "ANP": np.argsort(-anp, kind="stable"),
    "PROM usual": orders["usual"],
    "PROM linear": orders["linear"],
    "TOPSIS": np.argsort(-top, kind="stable"),
}
names = list(rankings)
D = pd.DataFrame(0, index=names, columns=names)
for a in names:
    for b in names:
        D.loc[a, b] = rank.kendall_tau_distance(
            rankings[a], rankings[b]
        )
print(D.to_string())
for k, v in rankings.items():
    print(f"{k:12s} first: {X.index[v[0]]}")

# %%
# How much do the PROMETHEE thresholds matter?
# --------------------------------------------
# A second parameter study: the preference threshold p of the linear
# criterion is scaled from a quarter to three standard deviations (q is
# a quarter of p). The winner, the Kendall distance to the ranking with
# the usual criterion and to the weighted sum, and the spread of the net
# flows are printed. The winner never changes. As p grows, every
# difference counts only in proportion to its size, the flows shrink and
# the ranking moves from that of the usual criterion to that of the
# weighted sum, which it reaches at two standard deviations.
print("p / sd  winner  Kendall to usual  Kendall to SAW  flow range")
for m in (0.25, 0.5, 1.0, 2.0, 3.0):
    f = mcdm.promethee_flows(
        X, w, "linear", q=m * q, p=m * p, maximise=mx
    )
    o = np.lexsort((np.arange(10), -f["phi"].to_numpy()))
    d1 = rank.kendall_tau_distance(o, orders["usual"])
    d2 = rank.kendall_tau_distance(o, rankings["SAW"])
    rng_phi = np.ptp(f["phi"])
    print(
        f"{m:6.2f}  {X.index[o[0]]:6s}  {d1:16.0f}  {d2:14.0f}"
        f"  {rng_phi:10.3f}"
    )

# %%
# Influence among the criteria: DEMATEL
# -------------------------------------
# The team also rates how the criteria influence each other in the
# supplier's operation: a low defect rate needs process discipline that
# also shortens lead times, flexibility costs money, and so on. DEMATEL
# separates the drivers from the outcomes.
direct = np.array(
    [
        [0, 1, 0, 0, 0, 1],
        [2, 0, 2, 3, 0, 1],
        [1, 0, 0, 3, 1, 0],
        [0, 0, 1, 0, 0, 0],
        [2, 0, 2, 2, 0, 0],
        [2, 1, 0, 0, 0, 0],
    ]
)
schema, table = mcdm.dematel(
    direct, labels=list(X.columns), name="criterion"
)
print(table.round(3).to_string())

# %%
# From the needs of the buyer to the criteria: QFD
# ------------------------------------------------
# A house of quality links three needs of the buying plant to the six
# criteria; ``qfd_propagate`` turns the importance of the needs into an
# importance of the criteria, a check on the pairwise weights above, and
# ``qfd_houses`` gives the schema with a signed roof (unit cost
# conflicts with defects and sustainability).
house = np.array(
    [
        [9, 3, 1, 0, 0, 0],  # low total cost
        [0, 9, 3, 9, 3, 0],  # stable supply
        [0, 1, 0, 0, 1, 9],  # responsible sourcing
    ]
)
roof = np.zeros((6, 6))
roof[0, 1] = roof[1, 0] = -1
roof[0, 5] = roof[5, 0] = -1
roof[1, 3] = roof[3, 1] = 1
imp = mcdm.qfd_propagate([5, 4, 2], [house])
print("criterion importance from QFD:", imp[1].round(3))
print("criterion weights from AHP:   ", w.round(3))
qfd = mcdm.qfd_houses([house], roof=roof, names=["need", "criterion"])
print(qfd.kind(), [(r.name, r.source, r.target) for r in qfd.relations])

# %%
# Reading the results
# -------------------
# Every method puts the same few suppliers at the top, and their
# disagreements concern suppliers in the middle that trade cost against
# quality. Where a method differs, the reason is its assumption: the
# network takes its criterion weights from the feedback, PROMETHEE with
# the usual criterion ignores the size of the differences, TOPSIS
# penalises one large deficit. The natural next step is to look at the
# trade-offs themselves, which `Chapter 11 of the book <../../book/11-crossings-as-conflicts-in-decisions.html>`__ does with conflict maps and the
# worked example that follows.
