"""Long tables and a spreadsheet round trip
==========================================

Operational data usually arrive as long tables, one record per line:
which part was routed to which machine and for how many minutes, which
operator is qualified on which machine. This example builds a schema from
such records with ``Schema.from_long``, co-orders it, writes it to an
Excel workbook with one sheet per matrix in the found orders, reads the
workbook back, and checks that nothing was lost.

.. admonition:: In the book

   This page is a worked example of `Chapter 2 of the book <../../book/02-linked-tables-labelled-graphs-and.html>`__, *Linked tables, labelled graphs and schemas*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/02-linked-tables-labelled-graphs-and.html#worked-ch02b>`__ and in the `PDF <../../cocross-book.pdf>`__. The chapter's other worked example: :ref:`sphx_glr_auto_examples_book_ch02a_knowledge_graph.py`. Every function used below links to its page in the API reference.
"""

# %%
# Records of a small machine shop
# -------------------------------
# A routing table with one line per operation and a qualification table
# with one line per operator and machine. The routings are generated from
# two planted groups of machines and parts so that the result can be
# checked; in practice they would come from ``pd.read_csv``.
import pathlib
import tempfile

import numpy as np
import pandas as pd

from cocross import CoCross, Schema, io

rng = np.random.default_rng(7)
machines = [f"M{k:02d}" for k in range(1, 11)]
parts = [f"P{k:02d}" for k in range(1, 16)]
group_m = np.array([0] * 5 + [1] * 5)
group_p = np.array([0] * 8 + [1] * 7)
rows = []
for j, p in enumerate(parts):
    for i, m in enumerate(machines):
        same = group_m[i] == group_p[j]
        if rng.random() < (0.55 if same else 0.05):
            for _ in range(rng.integers(1, 3)):
                rows.append((p, m, int(rng.integers(5, 40))))
routes = pd.DataFrame(rows, columns=["part", "machine", "minutes"])
routes = routes.sample(frac=1.0, random_state=1)  # recorded order
print(routes.head())
print(len(routes), "operations")

# %%
# A long table becomes a relation
# -------------------------------
# ``from_long`` uses the two named columns as sets, with the labels
# sorted, and sums the value column over repeated pairs. Without
# ``value`` it would count the records instead.
s = Schema.from_long(
    routes, source="part", target="machine", value="minutes"
)
r = s.relations[0]
print(s.kind(), {k: v.n for k, v in s.sets.items()})
print("links:", r.matrix.nnz, " total minutes:", r.matrix.sum())
print("first parts:", s.sets["part"].labels[:5])

# %%
# Adding a second long table
# --------------------------
# ``schema=`` adds the qualification table to the same schema; the
# machines are shared because the column holds the same labels.
quals = []
for i, m in enumerate(machines):
    for o in range(4):
        if rng.random() < (
            0.8 if (o < 2) == (group_m[i] == 0) else 0.1
        ):
            quals.append((f"O{o + 1}", m))
qual = pd.DataFrame(quals, columns=["operator", "machine"])
s = Schema.from_long(
    qual, source="operator", target="machine", schema=s
)
print(s.kind(), [r.name for r in s.relations])

# %%
# Counting records or summing values
# ----------------------------------
# The choice of the link value matters. The study fits the routing table
# alone with three link values: the number of records, the summed minutes,
# and a binary table, and prints the crossing ratio of each and whether the
# two machine groups come out as two runs.
variants = {
    "records": Schema.from_long(
        routes, source="part", target="machine"
    ),
    "minutes": Schema.from_long(
        routes, source="part", target="machine", value="minutes"
    ),
}
b = variants["records"].relations[0].matrix.copy()
b.data[:] = 1.0
binary = Schema()
binary.add_set("part", labels=variants["records"].sets["part"].labels)
binary.add_set(
    "machine", labels=variants["records"].sets["machine"].labels
)
binary.add_relation("part", "machine", b)
variants["binary"] = binary
print(f"{'link value':>10s} {'ratio':>6s} {'machine runs':>13s}")
for name, sch in variants.items():
    m = CoCross(random_state=0).fit(sch)
    labels = sch.sets["machine"].labels
    g = [
        group_m[machines.index(labels[i])] for i in m.orders_["machine"]
    ]
    runs = 1 + int(np.sum(np.diff(g) != 0))
    ratio = list(m.crossing_ratios_.values())[0]
    print(f"{name:>10s} {ratio:6.3f} {runs:13d}")

# %%
# Co-ordering the two tables
# --------------------------
# All three link values of the study find the two machine groups as two
# runs. The summed minutes give the lowest crossing ratio, because long
# operations pull their machines and parts together most strongly, and
# the binary table, which treats a short visit like a long one, the
# highest. Both tables are now fitted together, so that one machine order
# serves the routings and the qualifications at once. The summary reports
# a lower ratio for the qualification table than for the routings: the
# operators follow the machine groups more closely than the parts do,
# because every operator is qualified mostly within one group.
model = CoCross(random_state=0).fit(s)
print(model.summary())
print("machines:", model.labels("machine"))

# %%
# Writing the workbook
# --------------------
# ``to_excel_mdm`` writes one sheet per relation, rows and columns in the
# found orders, so that the blocks are visible when the file is opened,
# and a few sheets whose names start with an underscore that describe the
# sets, the relations and the orders.
tmp = pathlib.Path(tempfile.mkdtemp())
path = io.to_excel_mdm(model, tmp / "shop.xlsx")
book = pd.read_excel(path, sheet_name=None, index_col=0)
print(list(book))
routing = book["part-machine"]
print(routing.shape)
print(routing.iloc[:6, :6])

# %%
# Reading it back
# ---------------
# The workbook holds the routing matrix with machines and parts in their
# found orders, so the two blocks of minutes are visible as soon as the
# file is opened. ``from_excel_mdm`` rebuilds a schema from the workbook.
# The sets and links are the same; the elements now come in the found
# orders, which is what a colleague who receives the file sees.
back = io.from_excel_mdm(path)
print(back.kind(), {k: v.n for k, v in back.sets.items()})
print("parts as read back:", back.sets["part"].labels[:6])
for r0 in s.relations:
    r1 = [
        x
        for x in back.relations
        if {x.source, x.target} == {r0.source, r0.target}
    ][0]
    print(r0.name, r0.matrix.sum(), r1.matrix.sum())

# %%
# What to do next
# ---------------
# The reordered matrix of a relation is also available directly, for a
# report or a further analysis; `Chapter 9 of the book <../../book/09-from-orders-to-cells.html>`__ turns the orders into cells.
w = model.reordered("part-machine")
print(w.shape)
print((w[:6, :5] > 0).astype(int))
