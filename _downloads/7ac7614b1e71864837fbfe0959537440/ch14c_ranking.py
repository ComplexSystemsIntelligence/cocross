"""
A university ranking: conflicts, consensus and leagues
======================================================

The third case of `Chapter 14 of the book <../../book/14-case-studies.html>`__ reads a synthetic bibliometric ranking of 60
universities on nine indicators. This example computes the conflicts
between the indicators, the rankings of four stakeholders and their
consensus, the uncertainty of the places, and leagues of comparable
universities, with a parameter study of the number of leagues and of
the size of the perturbation.

.. admonition:: In the book

   This page is a worked example of `Chapter 14 of the book <../../book/14-case-studies.html>`__, *Case studies*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/14-case-studies.html#worked-ch14c>`__ and in the `PDF <../../cocross-book.pdf>`__. The chapter's other worked examples: :ref:`sphx_glr_auto_examples_book_ch14a_tools.py`, :ref:`sphx_glr_auto_examples_book_ch14b_traceability.py`. Every function used below links to its page in the API reference.
"""

# %%
# The data and the model
# ----------------------
# A star around the universities: the performance table as the core,
# the publication profile by field as context, the stakeholder weights
# of the indicators as a supplementary table.
import numpy as np
import pandas as pd

from cocross import CoCross, cells, datasets, mcdm, rank, viz

s, truth = datasets.university_ranking(random_state=0)
model = CoCross(random_state=0).fit(s)
for r in s.relations:
    print(
        f"{r.name:20s} {r.role:13s} "
        f"ratio {model.crossing_ratios_[r.name]:.3f}"
    )

# %%
# Conflicts between indicators
# ----------------------------
# The conflict matrix of `Chapter 11 of the book <../../book/11-crossings-as-conflicts-in-decisions.html>`__ is the share of pairs of universities
# that two indicators order differently. The three pairs of indicators
# with the largest conflict are printed.
ind = list(s.sets["indicator"].labels)
perf = pd.DataFrame(s.relations[0].matrix.toarray(), columns=ind)
cm = mcdm.conflict_matrix(perf, normalized=True)
print(f"conflict index {mcdm.conflict_index(perf):.3f}")
pairs = cm.where(np.triu(np.ones(cm.shape, bool), 1)).stack()
for (a, b), v in pairs.sort_values(ascending=False).head(3).items():
    print(f"{a:13s} {b:13s} {v:.2f}")

# %%
# The conflict map of the nine indicators, seriated so that
# compatible indicators are neighbours.
fig = viz.conflict_map(cm, title="")
fig.set_size_inches(4.4, 4.0)

# %%
# Stakeholders and their consensus
# --------------------------------
# Every stakeholder weights the indicators; the weighted sums give four
# rankings. ``compare_aggregations`` computes six consensus rankings and
# their Kemeny cost (pairwise disagreements with the four rankings).
W = np.asarray(truth["stakeholder_weights"], float)
X = perf.to_numpy()
orders = [np.argsort(-(X @ w), kind="stable") for w in W]
comp = rank.compare_aggregations(orders)
uni = s.sets["university"].labels
comp["first"] = [uni[int(k)] for k in comp["top"]]
print(comp[["kemeny_cost", "kendall_mean", "first"]].round(1))

# %%
# Uncertain places
# ----------------
# ``rank_intervals`` perturbs the performance values and re-fits the
# model; the width of the interval of places says how much a place is
# supported. The parameter study varies the perturbation scale.
print("scale  median width  top-10 median width")
for scale in (0.1, 0.2, 0.3):
    iv = rank.rank_intervals(
        s,
        "university",
        n_boot=20,
        scale=scale,
        random_state=0,
        n_init=2,
    )
    top = iv.sort_values("rank").head(10)
    print(
        f"{scale:5.1f} {iv['width'].median():13.1f}"
        f" {top['width'].median():20.1f}"
    )

# %%
# Leagues
# -------
# Leagues are cells of the university order. On a dense value table the
# grouping efficacy of binary blocks fails and the mean squared residue
# (MSR) is the objective to use. The parameter study varies the number
# of leagues and prints their sizes and the MSR of the cut.
print("objective  leagues  sizes                     msr")
for obj in ("efficacy", "msr"):
    for k in (3, 4, 5, 6):
        c = cells.segment(
            model,
            on="university",
            relation="performance",
            n_cells=k,
            objective=obj,
        )
        sizes = [len(c.members(g)) for g in range(c.n_cells)]
        met = cells.cell_metrics(model, c, relation="performance")
        print(f"{obj:9s} {k:7d}  {str(sizes):25s} {met['msr']:.4f}")

# %%
# Efficacy cuts single universities off the ends of the order, whatever
# the number of leagues; MSR gives leagues of comparable size and a much
# lower residue than the efficacy cuts for every number of leagues.
# Five MSR leagues are a reasonable summary. With the mean indicator value as reference, ``leagues``
# numbers them from the strongest.
#
# Rank intervals of the universities (scale 0.2), coloured by
# their MSR league.
c5 = cells.segment(
    model,
    on="university",
    relation="performance",
    n_cells=5,
    objective="msr",
)
lg = rank.leagues(c5, model, reference=X.mean(1))
iv = rank.rank_intervals(
    s, "university", n_boot=20, random_state=0, n_init=2
)
league = dict(zip(lg["element"], lg["league"]))
top = iv.sort_values("rank").head(25).reset_index(drop=True)
fig = viz.rank_intervals(
    top, leagues=[league[e] for e in top["element"]], title=""
)
fig.set_size_inches(4.9, 3.4)
print(lg.groupby("league").size().to_dict())

# %%
# What next
# ---------
# A report on the ranking shows the conflict map before any league
# table, says which indicators it combines, and publishes leagues with
# their rank intervals instead of single places. A stakeholder who
# insists on a single ranking gets the Kemeny consensus with the
# warning that the middle of it is not supported by the data.
