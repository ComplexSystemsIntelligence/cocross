"""From a Turtle file to a co-ordered knowledge graph
=====================================================

This example takes the product knowledge graph shipped with the package
from its Turtle file to a co-ordered schema, and reads the result: which
products form families, which components and suppliers belong to them,
and which elements bridge two families. It uses the built-in Turtle
reader, so no RDF library is needed; with ``rdflib`` installed,
``io.from_rdf`` gives the same schema from any RDF syntax.

.. admonition:: In the book

   This page is a worked example of `Chapter 2 of the book <../../book/02-linked-tables-labelled-graphs-and.html>`__, *Linked tables, labelled graphs and schemas*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/02-linked-tables-labelled-graphs-and.html#worked-ch02a>`__ and in the `PDF <../../cocross-book.pdf>`__. The chapter's other worked example: :ref:`sphx_glr_auto_examples_book_ch02b_long_tables.py`. Every function used below links to its page in the API reference.
"""

# %%
# Reading the triples
# -------------------
# The data set keeps the path of its Turtle file in ``meta``; reading the
# file with ``io.read_turtle`` is what one would do with a file of one's
# own. The reader returns the triples, each a tuple of three strings
# (subject, predicate, object), and the declared prefixes.
from collections import Counter

import numpy as np

from cocross import CoCross, datasets, io, viz
from cocross.datasets import block_contiguity

reference = datasets.product_knowledge_graph()
triples, prefixes = io.read_turtle(reference.meta["path"])
print(len(triples), "triples; prefixes:", sorted(prefixes))
predicates = Counter(p for _, p, _ in triples)
for p, n in predicates.most_common():
    print(f"  {p:18s} {n:3d}")

# %%
# Classes and literals
# --------------------
# The type triples decide the entity sets. Counting the objects of
# ``rdf:type`` gives the classes and their sizes before any conversion;
# the numeric literals of ``ex:annualVolume`` and ``ex:unitCost`` will
# become element weights.
classes = Counter(o for _, p, o in triples if p == "rdf:type")
for c, n in classes.items():
    print(f"  {c:14s} {n:3d}")
volumes = [o for _, p, o in triples if p == "ex:annualVolume"]
print(len(volumes), "volume literals, e.g.", volumes[0])

# %%
# From triples to a schema
# ------------------------
# ``io.from_triples`` applies the rule of `Chapter 2 of the book <../../book/02-linked-tables-labelled-graphs-and.html>`__: classes become sets,
# every (class, predicate, class) combination a relation named after the
# predicate, and the listed literals element weights. ``rdfs:label``
# literals become element labels where they exist.
kg = io.from_triples(
    triples,
    literal_weights=["ex:annualVolume", "ex:unitCost"],
    label="rdfs:label",
    prefixes=prefixes,
)
print(kg.kind(), {k: v.n for k, v in kg.sets.items()})
for r in kg.relations:
    print(f"  {r.name:13s} {r.source:9s} x {r.target:9s}", r.matrix.nnz)
same = all(
    kg.sets[k].labels == reference.sets[k].labels for k in kg.sets
)
print("same elements as the data set:", same)

# %%
# Co-ordering the whole graph
# ---------------------------
# One call orders all six sets so that the six tables are drawn with few
# crossings together. The summary lists the crossings and the crossing
# ratio of every relation: zero means clean blocks, one means no better
# than a random order.
model = CoCross(random_state=0).fit(kg)
print(model.summary())

# %%
# A parameter study: different random starts
# -------------------------------------------
# The estimator keeps the best of several starts, and the starts depend on
# ``random_state``. A result worth reading should not hinge on it. The
# table fits the graph with six seeds and prints the objective, the total
# crossings and the contiguity of three families (1 means that every
# family of the set is one run in the order).
fam = reference.meta["families"]
names = reference.meta["family_names"]
print(
    f"{'seed':>4s} {'objective':>9s} {'crossings':>9s}  contiguity P/C/S"
)
for seed in range(6):
    m = CoCross(random_state=seed).fit(kg)
    contig = [
        block_contiguity(m.orders_[k], fam[k])
        for k in ("Product", "Component", "Supplier")
    ]
    total = sum(m.crossings_.values())
    print(
        f"{seed:4d} {m.objective_:9.4f} {total:9.0f}  "
        + " ".join(f"{c:.2f}" for c in contig)
    )

# %%
# Five of the six seeds give the same orders, with every family in one
# block. The fourth reaches a slightly lower objective by splitting a
# component family: fewer crossings do not always mean cleaner families,
# a point that `Chapter 6 of the book <../../book/06-co-ordering-many-tables.html>`__ and `Chapter 9 of the book <../../book/09-from-orders-to-cells.html>`__ take up. The model fitted with seed 0
# is read below.

# %%
# Reading the product order
# -------------------------
# The data set records the family of every element in its ``meta``; the
# method never sees it. Printing the products in their found order with
# their families shows whether the families came out as blocks, and
# ``block_contiguity`` measures it (1 means every family is one run).
order = model.orders_["Product"]
for i in order:
    print(
        f"  {kg.sets['Product'].labels[i]:16s} {names[fam['Product'][i]]}"
    )
print("contiguity:", block_contiguity(order, fam["Product"]))

# %%
# Components and suppliers
# ------------------------
# The same reading for the components shows the shared elements: they are
# marked with family -1 and should stand next to the families that use
# them. The supplier order follows the component order.
for set_name in ("Component", "Supplier"):
    o = model.orders_[set_name]
    print(set_name)
    for i in o:
        f = fam[set_name][i]
        tag = names[f] if f >= 0 else "SHARED"
        print(f"  {kg.sets[set_name].labels[i]:16s} {tag}")
    contig = block_contiguity(o, fam[set_name])
    print("  contiguity:", round(contig, 2))

# %%
# Which elements bridge families
# ------------------------------
# A product that uses a component of another family is a bridge. The
# links of ``hasComponent`` whose two ends belong to different families
# list them; together with the shared
# components they cause most of the crossings that remain.
w = kg.relation("hasComponent").matrix.toarray()
for i, j in zip(*np.nonzero(w)):
    fp, fc = fam["Product"][i], fam["Component"][j]
    if fc >= 0 and fp != fc:
        print(
            f"  {kg.sets['Product'].labels[i]} uses "
            f"{kg.sets['Component'].labels[j]} ({names[fc]})"
        )

# %%
# Markets and standards
# ---------------------
# The chapter drew products, components and suppliers as layers. The
# other side of the products is shown by a second multipartite drawing:
# markets, products and standards, each in its found order. Node size
# follows the annual volume of a product.
#
# Markets, products and standards of the co-ordered knowledge
# graph as a three-layer drawing; the numbers above the gaps count the
# crossings of the sales and compliance tables.
fig = viz.multipartite(
    model,
    layers=["Market", "Product", "Standard"],
    title=" ",
    figsize=(4.9, 4.2),
)
for text in fig.axes[0].texts:  # keep only "N crossings" above the gaps
    if text.get_text().endswith("crossings"):
        text.set_text(text.get_text().split(": ")[-1])

# %%
# Writing the orders back to RDF
# ------------------------------
# ``io.to_triples`` returns the graph with one ``ex:position`` literal per
# element; written with the original prefixes, the file can be loaded
# into the source knowledge graph and queried, for example to list the
# products in their found order.
out = io.to_triples(model)
pos = [t for t in out if t[1] == "ex:position"]
print(len(out), "triples, of which", len(pos), "positions")
text = io.write_turtle(out, prefixes=prefixes)
print("\n".join(text.splitlines()[5:9]))
