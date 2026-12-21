"""
Finding the elements that move
==============================

A table of fifty units and thirty features is recorded in five periods.
Between two periods five units change their group; everything else stays,
apart from noise. This example co-orders the periods as a sequence, as
`Chapter 8 of the book <../../book/08-context-anchors-and-time.html>`__ explains, and asks a question with a known answer: do the
largest jumps in the linked orders point at the units that really
moved? The temporal coupling is chosen by that criterion, and a unit
that arrives late is placed without a refit.

.. admonition:: In the book

   This page is a worked example of `Chapter 8 of the book <../../book/08-context-anchors-and-time.html>`__, *Context, anchors and time*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/08-context-anchors-and-time.html#worked-ch08b>`__ and in the `PDF <../../cocross-book.pdf>`__. The chapter's other worked example: :ref:`sphx_glr_auto_examples_book_ch08a_context_anchor.py`. Every function used below links to its page in the API reference.
"""

# %%
# The data
# --------
# ``datasets.make_temporal`` plants four groups of units and features and
# moves a share of 0.1 of the units to a neighbouring group between
# consecutive periods. The truth records which units moved.
import numpy as np

from cocross import CoCross, Schema, datasets, dynamic

schemas, truth = datasets.make_temporal(random_state=0)
labels = schemas[0].sets["unit"].labels
print(len(schemas), "periods;", schemas[0])
for t, moved in enumerate(truth["moved"]):
    print(
        f"periods {t + 1}-{t + 2}: moved units {sorted(moved.tolist())}"
    )

# %%
# Alone or linked
# ---------------
# Every period is co-ordered on its own, and the five periods are fitted
# as a sequence with a temporal coupling of 0.25. The drift is the
# normalised Kendall distance between consecutive unit orders, ignoring
# their direction.
alone = [CoCross(random_state=0).fit(s) for s in schemas]
linked = dynamic.fit_sequence(
    schemas, temporal_coupling=0.25, random_state=0
)
for name, ms in (("alone", alone), ("linked", linked)):
    d = dynamic.temporal_drift(ms, "unit", undirected=True)
    r = np.mean([m.crossing_ratios_["unit-feature"] for m in ms])
    print(f"{name:6s} drift {np.round(d, 3)}  mean ratio {r:.3f}")

# %%
# Jumps and their precision
# -------------------------
# The positions of every period are turned to agree with the previous
# period. The jump of a unit between two periods is the number of
# positions it moves; the five largest jumps of a transition are the
# suspects, and their precision is the share of suspects that really
# moved.


def positions(models):
    out, prev = [], None
    for m in models:
        pos = np.argsort(m.orders_["unit"]).astype(float)
        if prev is not None and np.corrcoef(pos, prev)[0, 1] < 0:
            pos = len(pos) - 1 - pos
        out.append(pos)
        prev = pos
    return np.array(out)


def precision(P, k=5):
    J = np.abs(np.diff(P, axis=0))
    hits = [
        len(set(np.argsort(-J[t])[:k]) & set(truth["moved"][t]))
        for t in range(len(J))
    ]
    return np.mean(hits) / k


# %%
# Parameter study: the temporal coupling
# --------------------------------------
# For six couplings the table gives the swaps of the unit order over the
# four transitions, the mean crossing ratio within the periods and the
# precision of the five largest jumps.
print("coupling  swaps  ratio  precision")
fits = {}
for mu in (0.0, 0.1, 0.25, 0.5, 1.0, 2.0):
    ms = (
        alone
        if mu == 0
        else dynamic.fit_sequence(
            schemas, temporal_coupling=mu, random_state=0
        )
    )
    fits[mu] = ms
    P = positions(ms)
    swaps = sum(
        dynamic.temporal_crossings(
            np.argsort(P[t]), np.argsort(P[t + 1])
        )
        for t in range(len(ms) - 1)
    )
    ratio = np.mean([m.crossing_ratios_["unit-feature"] for m in ms])
    print(f"{mu:8.2f}  {swaps:5d}  {ratio:.3f}  {precision(P):9.2f}")

# %%
# Reading the study
# -----------------
# Independent orders swap thousands of pairs, and the movers drown in the
# noise: only one suspect in five is a true mover. A coupling between 0.1
# and 0.25 removes half of the swaps and lets the true movers stand out.
# Stronger couplings hold the movers in place as well, the precision
# collapses, and from coupling 1 on the orders are frozen. The criterion
# picks 0.25.

# %%
# The suspects of every transition
# --------------------------------
# With the chosen coupling the five largest jumps of every transition are
# listed, with a star for a true mover.
P = positions(fits[0.25])
J = np.abs(np.diff(P, axis=0))
for t in range(len(J)):
    top = np.argsort(-J[t])[:5]
    marks = [
        f"{labels[i]}({int(J[t, i])}){'*' if i in truth['moved'][t] else ''}"
        for i in top
    ]
    print(f"periods {t + 1}-{t + 2}: " + "  ".join(marks))

# %%
# The picture
# -----------
# The linked tables look alike from period to period; the movers are the
# few rows that leave one block and appear in the neighbouring one.
#
# The unit-feature table of five periods linked by a temporal
# coupling of 0.25, as small multiples.
from cocross import viz

fig = viz.small_multiples(
    fits[0.25],
    relation="unit-feature",
    names=[f"period {t + 1}" for t in range(5)],
    ncols=3,
    title="",
)
fig.set_size_inches(4.98, 3.4)
for ax in fig.axes:  # shorter notes under the panels
    ax.set_xlabel(
        ax.get_xlabel().replace("order change of unit: ", "change ")
    )

# %%
# Units that arrive late
# ----------------------
# Suppose a unit is recorded only from the last period on. The last
# period is fitted without it and its row is inserted at its barycentre.
# Repeating this for every unit in turn (leave one out) measures how
# often a unit lands next to a unit of its own planted group, compared
# with the full refit of the last period.
last = schemas[-1]
W = last.relations[0].matrix.toarray()
group = np.asarray(truth["labels"][-1]["unit"])


def same_group_neighbour(seq, k):
    """Is a neighbour of element k in the sequence from k's group?"""
    p = list(seq).index(k)
    nb = [seq[q] for q in (p - 1, p + 1) if 0 <= q < len(seq)]
    return any(group[j] == group[k] for j in nb)


hits = 0
for k in range(len(labels)):
    keep = [i for i in range(len(labels)) if i != k]
    old = Schema()
    old.add_set("unit", labels=[labels[i] for i in keep])
    old.add_set("feature", labels=last.sets["feature"].labels)
    old.add_relation("unit", "feature", W[keep], name="unit-feature")
    model = CoCross(random_state=0, n_init=2).fit(old)
    order = dynamic.insert_elements(
        model, "unit", {"unit-feature": W[[k]]}
    )
    seq = [keep[i] if i < len(keep) else k for i in order]
    hits += same_group_neighbour(seq, k)
full = CoCross(random_state=0).fit(last).orders_["unit"]
ref = sum(
    same_group_neighbour(list(full), k) for k in range(len(labels))
)
print(f"inserted: {hits}/{len(labels)} units next to their own group")
print(f"refit:    {ref}/{len(labels)} units next to their own group")

# %%
# What to do next
# ---------------
# A precision of 0.9 means that the largest jumps of a well linked
# sequence are worth a look, one by one. A late unit placed at its
# barycentre lands next to its own group almost as often as in a full
# refit, so single arrivals can wait for the next refit of the sequence. On real data the truth is not
# known; the same study can be run on a copy of the data with planted
# moves (move a few rows to another group and refit) to choose the
# coupling before the real movers are read.
