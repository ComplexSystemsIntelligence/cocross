"""
A benchmark of your own
=======================

The benchmark reports of the package answer general questions on
generated data. Before trusting co-ordering on a new kind of data it is
worth running a small benchmark that looks like that data: the same
schema shape, similar sizes and a plausible amount of noise. This
example builds such a benchmark for chains of four sets, applies the
three yardsticks of the chapter (chance, the planted truth and the
blocks), compares four settings of the estimator, repairs the blocks
with the cell-preserving order, studies the number of restarts, and
ends with the settings to use.

.. admonition:: In the book

   This page is a worked example of `Chapter 15 of the book <../../book/15-evaluation-limits-and-software-design.html>`__, *Evaluation, limits and software design*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the `web edition <../../book/15-evaluation-limits-and-software-design.html#worked-ch15a>`__ and in the `PDF <../../cocross-book.pdf>`__. Every function used below links to its page in the API reference.
"""

# %%
# Instances that look like the data
# ---------------------------------
# Suppose the real data are a chain of four sets with a few dozen
# elements each and an unknown, moderate amount of noise.
# ``datasets.make_chain`` plants four aligned blocks in such a chain;
# three noise levels and three seeds give nine instances, each with its
# planted orders and block labels.
import time

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from cocross import CoCross, anomaly, cells, datasets, metrics, seriate

instances = []
for noise in (0.02, 0.05, 0.10):
    for seed in range(3):
        s, truth = datasets.make_chain(
            (40, 50, 30, 40), noise=noise, random_state=seed
        )
        instances.append((noise, seed, s, truth))
s0 = instances[0][2]
print(s0)
print(
    "links per instance:",
    [
        sum(r.matrix.nnz for r in inst[2].relations)
        for inst in instances
    ],
)

# %%
# The first yardstick: chance
# ---------------------------
# A crossing ratio means something only against random tables of the
# same size and density. ``anomaly.structure_test`` shuffles the entries
# of every row and refits; ``seriate.seriate`` on a random table of the
# same density gives a second reference. Both are computed for the first
# relation of the noisiest instance.
noise, seed, s, truth = instances[-1]
rel = s.relations[0]
test = anomaly.structure_test(rel, n_perm=19, random_state=0)
print(test)
a = rel.matrix.toarray()
rng = np.random.default_rng(0)
rand = (rng.random(a.shape) < (a != 0).mean()).astype(float)
ref = seriate.seriate(rand, "barycenter", random_state=0)
print(
    "random table of the same density: ratio",
    round(ref.crossing_ratio, 3),
)

# %%
# Four settings of the estimator
# ------------------------------
# The settings differ in the update rule, the number of starts and the
# local search after the sweeps. Every fit is scored by its objective
# relative to the planted orders (below 1 means fewer crossings than the
# truth), by the mean block contiguity over the four sets and by its
# time.
settings = {
    "default": {},
    "median": {"method": "median"},
    "one random start": {"init": "random", "n_init": 1},
    "sifting": {"refine": "sifting"},
}


def contiguity(orders, truth):
    return np.mean(
        [
            datasets.block_contiguity(orders[k], truth["labels"][k])
            for k in orders
        ]
    )


rows, models = [], {}
for noise, seed, s, truth in instances:
    planted = metrics.total_objective(s, truth["orders"])
    for name, kw in settings.items():
        t0 = time.perf_counter()
        m = CoCross(random_state=seed, **kw).fit(s)
        dt = time.perf_counter() - t0
        obj = metrics.total_objective(s, m.orders_)
        rows.append(
            dict(
                noise=noise,
                seed=seed,
                setting=name,
                rel=obj / planted,
                contiguity=contiguity(m.orders_, truth),
                seconds=dt,
            )
        )
        models[(noise, seed, name)] = m
res = pd.DataFrame(rows)
table = res.pivot_table(
    index="setting", columns="noise", values=["rel", "contiguity"]
).round(3)
print(table)
print(res.groupby("setting").seconds.mean().round(3))

# %%
# Reading the table
# -----------------
# Every setting reaches fewer crossings than the planted orders, and
# sifting reaches the fewest at every noise level. The contiguity
# columns tell the other half of the story: with the default barycentre
# the blocks stay one run only at low noise and break up as the noise
# grows. The median update, whose positions a stray link moves less,
# keeps the blocks best at almost the same objective, and sifting also
# helps. The single random start is the cheapest and the worst on both
# counts.
best = res.groupby(["noise", "setting"]).rel.mean().unstack()
print("lowest objective per noise:", best.idxmin(axis=1).to_dict())
cont = res.groupby(["noise", "setting"]).contiguity.mean().unstack()
print("best contiguity per noise:", cont.idxmax(axis=1).to_dict())

# %%
# The third yardstick: the blocks
# -------------------------------
# ``cells.cohesive_order`` makes the blocks part of the search: it cuts
# every set into cells, orders the cells as units and the members within
# them, and keeps a round only if the crossings stay within five per
# cent of the start. It is applied to the default fit of every instance.
rows = []
for noise, seed, s, truth in instances:
    m = models[(noise, seed, "default")]
    planted = metrics.total_objective(s, truth["orders"])
    coh = cells.cohesive_order(m, random_state=0)
    rows.append(
        dict(
            noise=noise,
            seed=seed,
            rel_before=m.objective_ / planted,
            rel_after=coh.objective_ / planted,
            contiguity_before=contiguity(m.orders_, truth),
            contiguity_after=contiguity(coh.orders_, truth),
        )
    )
coh_res = pd.DataFrame(rows)
print(coh_res.groupby("noise").mean().drop(columns="seed").round(3))

# %%
# How many restarts
# -----------------
# The default of eight starts is a compromise. On the noisiest instance
# the objective and the time are recorded for one to sixteen starts. The
# first start is the spectral one, and on this instance it is already as
# good as the best of many: the time grows with the starts and the
# objective hardly moves. The restarts are insurance against the rare
# instance on which the spectral start is poor.
noise, seed, s, truth = instances[-1]
planted = metrics.total_objective(s, truth["orders"])
for n_init in (1, 2, 4, 8, 16):
    t0 = time.perf_counter()
    m = CoCross(n_init=n_init, random_state=0).fit(s)
    dt = time.perf_counter() - t0
    print(
        f"n_init={n_init:2d}  rel={m.objective_ / planted:.4f}"
        f"  seconds={dt:.2f}"
    )

# %%
# The trade-off in one picture
# ----------------------------
# Each point is one setting at one noise level: its objective relative
# to the truth against its block contiguity. The cohesive order is added
# as a fifth setting; it moves up, towards whole blocks, and slightly to
# the left, towards fewer crossings, at every noise level.
#
# Objective relative to the planted orders against block
# contiguity for four settings of the estimator and the cohesive order,
# at noise 0.02 (circles), 0.05 (squares) and 0.10 (triangles).
fig, ax = plt.subplots(figsize=(7.2, 4.2))
colours = dict(
    zip(
        list(settings) + ["cohesive order"],
        ["#0072B2", "#E69F00", "#6B7785", "#009E73", "#D55E00"],
    )
)
marks = {0.02: "o", 0.05: "s", 0.10: "^"}
g = res.groupby(["setting", "noise"])[["rel", "contiguity"]].mean()
for (name, noise), row in g.iterrows():
    ax.scatter(
        row.rel,
        row.contiguity,
        color=colours[name],
        marker=marks[noise],
        s=60,
    )
c = coh_res.groupby("noise")[["rel_after", "contiguity_after"]].mean()
for noise, row in c.iterrows():
    ax.scatter(
        row.rel_after,
        row.contiguity_after,
        color=colours["cohesive order"],
        marker=marks[noise],
        s=60,
    )
for name, col in colours.items():
    ax.scatter([], [], color=col, label=name, s=50)
ax.set_xlabel("objective / planted objective", fontsize=11)
ax.set_ylabel("mean block contiguity", fontsize=11)
ax.tick_params(labelsize=10)
ax.legend(frameon=False, fontsize=10, loc="lower left", ncol=2)
fig.tight_layout()

# %%
# What to do next
# ---------------
# For data like these the default fit followed by the cohesive order is
# the setting to use: its crossings are close to those of sifting and
# its blocks are nearly whole at every noise level. Where the cohesive
# order is too slow, the median update is the next best choice. The
# structure test says that the structure is real, so the cells may be
# read. On the real data the same script is run with the generator
# replaced by the data and the planted orders dropped; the chance
# yardstick and the cohesive order still apply.
summary = pd.DataFrame(
    {
        "default": cont["default"],
        "cohesive": coh_res.groupby("noise").contiguity_after.mean(),
    }
).round(3)
print(summary)
