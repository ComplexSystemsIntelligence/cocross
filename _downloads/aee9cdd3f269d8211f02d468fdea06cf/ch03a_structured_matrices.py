"""Structured block matrices of generated schemas
===============================================

This example generates multipartite graphs of three shapes, a star, a
chain and a cycle, writes each as a supra-adjacency (block) matrix, checks
that the pattern of non-zero blocks is the adjacency matrix of the schema
graph, co-orders the schemas and measures how well the planted groups are
recovered as the noise grows. It ends with the permutation by groups that
turns a co-ordered block matrix into a block-diagonal one.

.. admonition:: In the book

   This page is a worked example of `Chapter 3 of the book <../../book/03-bipartite-and-multipartite-graphs.html>`__, *Bipartite and multipartite graphs*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/03-bipartite-and-multipartite-graphs.html#worked-ch03a>`__ and in the `PDF <../../cocross-book.pdf>`__. Every function used below links to its page in the API reference.
"""

# %%
# Three schemas from one generator
# --------------------------------
# ``make_multipartite`` takes the schema as a list of edges between set
# names and plants ``k`` groups that are aligned across all sets. The same
# call gives a star, a chain or a cycle; a loop would add a one-mode table.
import numpy as np

from cocross import CoCross, datasets, viz
from cocross.datasets import block_contiguity

SPECS = {
    "star": [("A", "B"), ("A", "C"), ("A", "D")],
    "chain": [("A", "B"), ("B", "C"), ("C", "D")],
    "cycle": [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A")],
}
schemas = {}
for name, spec in SPECS.items():
    s, truth = datasets.make_multipartite(
        spec, k=3, sizes=15, density=0.6, noise=0.03, random_state=1
    )
    schemas[name] = (s, truth)
    print(
        f"{name:6s} kind={s.kind():6s}",
        {k: v.n for k, v in s.sets.items()},
    )

# %%
# The block pattern is the schema graph
# -------------------------------------
# ``Schema.block_matrix`` returns the sparse supra-adjacency matrix and the
# offsets of the sets. Summing the links of every block gives a small
# matrix, one entry per pair of sets: its non-zero pattern is the adjacency
# matrix of the schema graph, an arrowhead for the star, a tridiagonal
# matrix for the chain and a band with two corners for the cycle.
for name, (s, truth) in schemas.items():
    B, off = s.block_matrix()
    sets = list(off)
    pattern = np.zeros((len(sets), len(sets)), dtype=int)
    for p, a in enumerate(sets):
        for q, b in enumerate(sets):
            block = B[off[a][0] : off[a][1], off[b][0] : off[b][1]]
            pattern[p, q] = int(block.nnz > 0)
    print(name, B.shape, "non-zeros:", B.nnz)
    print(pattern)

# %%
# Co-ordering is a block-diagonal permutation
# -------------------------------------------
# A fitted model gives one order per set. Passing it to ``block_matrix``
# permutes every block by the orders of its two sets; the number of links
# and the block pattern do not change, only the positions inside blocks.
s, truth = schemas["chain"]
model = CoCross(random_state=0).fit(s)
B0, off = s.block_matrix()
B1, _ = s.block_matrix(orders=model)
print(
    "same links:",
    B0.nnz == B1.nnz,
    " same total:",
    B0.sum() == B1.sum(),
)
for name in s.sets:
    contig = block_contiguity(
        model.orders_[name], truth["labels"][name]
    )
    print(f"  {name}: contiguity {contig:.2f}")

# %%
# The co-ordered chain as a picture
# ---------------------------------
# ``viz.block_matrix`` draws the matrix with every set on both axes. The
# planted groups appear as a staircase in every filled block.
#
# Block matrix of the co-ordered chain schema; every set is in its
# found order on both axes and the empty blocks are grey.
fig = viz.block_matrix(model, title=" ", figsize=(4.4, 4.3))


# %%
# A parameter study: noise
# ------------------------
# The generator adds a share of flipped entries. For each shape and noise
# level the table gives the mean block contiguity over the four sets (1
# means every planted group is one run) and the total crossing ratio of
# the found orders, averaged over three data sets.
def study(spec, noise, seed):
    """Mean contiguity and crossing ratio of one generated schema."""
    s, truth = datasets.make_multipartite(
        spec, k=3, sizes=15, density=0.6, noise=noise, random_state=seed
    )
    m = CoCross(random_state=seed).fit(s)
    lab = truth["labels"]
    con = [block_contiguity(m.orders_[k], lab[k]) for k in s.sets]
    return np.mean(con), np.mean(list(m.crossing_ratios_.values()))


print(f"{'noise':>5s} " + " ".join(f"{n:>13s}" for n in SPECS))
for noise in (0.0, 0.03, 0.06, 0.1, 0.15):
    row = []
    for spec in SPECS.values():
        res = np.array([study(spec, noise, seed) for seed in range(3)])
        con, ratio = res.mean(axis=0)
        row.append(f"{con:5.2f} / {ratio:4.2f}")
    print(f"{noise:5.2f} " + " ".join(f"{x:>13s}" for x in row))

# %%
# Without noise every group is recovered in all three shapes. With noise
# the contiguity falls faster than the crossing ratio rises: the orders
# stay good in the sense of crossings, but groups are split at their
# borders. `Chapter 6 of the book <../../book/06-co-ordering-many-tables.html>`__ returns to this with a cell-preserving variant.

# %%
# Sorting by group instead of by set
# ----------------------------------
# A permutation that ignores the sets and sorts all rows and columns by
# planted group turns the block matrix into a block-diagonal one: each
# diagonal square holds the elements of one group from every set. The
# share of links inside the squares measures how separate the groups are.
s, truth = schemas["cycle"]
m = CoCross(random_state=0).fit(s)
B, off = s.block_matrix(orders=m)
labels = np.concatenate(
    [np.asarray(truth["labels"][k])[m.orders_[k]] for k in off]
)
perm = np.argsort(labels, kind="stable")
D = B[perm][:, perm].toarray()
same = labels[perm][:, None] == labels[perm][None, :]
inside = D[same].sum() / D.sum()
print(f"links inside the group squares: {inside:.3f}")
sizes = np.bincount(labels)
print("group sizes across all sets:", sizes.tolist())

# %%
# When the order inside the groups matters
# ----------------------------------------
# Contiguity is the right yardstick for blocks, whose inner order is
# arbitrary. For a band the whole order is the structure, and
# ``order_agreement`` compares a found order with the planted one by the
# absolute Kendall correlation (1 means equal or reversed).
from cocross import Schema
from cocross.datasets import order_agreement

for noise in (0.0, 0.05, 0.1):
    w, t = datasets.bipartite_pattern("banded", 30, 40, noise=noise)
    band = Schema()
    band.add_relation("rows", "cols", w)
    m = CoCross(random_state=0).fit(band)
    agree = order_agreement(m.orders_["rows"], t["row_order"])
    print(f"noise {noise:4.2f}: row order agreement {agree:.3f}")

# %%
# What to do next
# ---------------
# The planted labels are unknown in real data; `Chapter 9 of the book <../../book/09-from-orders-to-cells.html>`__ cuts the orders
# into cells and recovers such groups from the co-ordered matrix alone.
print("sets:", list(off), " elements:", B.shape[0])
