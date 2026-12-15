"""Benchmarks of the co-ordering methods; writes ``benchmarks/results/benchmark.md``.

Run from the repository root::

    python benchmarks/run.py            # full run (a few minutes)
    python benchmarks/run.py --quick    # smoke run

Three parts:

1. Planted star, chain, cycle and DSM instances at three noise levels: the
   objective (sum of crossing ratios) of every method relative to the planted
   truth, and the runtime.
2. One-sided crossing minimisation on small instances: barycentre, median,
   adjacent exchange and sifting against the exact linear-ordering optimum.
3. Runtime scaling of crossing counting and of a fit on sparse chains and
   stars up to about 1e6 links.
4. Multilevel fitting against full-size restarts.
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path
from typing import Any, Callable

import numpy as np
import pandas as pd
import scipy.sparse as sp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cocross import CoCross, Schema, crossings  # noqa: E402
from cocross.exact import crossing_matrix, one_sided_exact  # noqa: E402
from cocross.metrics import total_objective  # noqa: E402
from cocross.order import spectral_orders  # noqa: E402
from cocross.refine import adjacent_exchange, sift_order  # noqa: E402

OUT = ROOT / "benchmarks" / "results"


# --------------------------------------------------------------------------- instances
def _own_planted(sizes: dict[str, int], edges: list[tuple[str, str]], noise: float, rng: np.random.Generator):
    k = 4
    lab = {nm: np.arange(n) * k // n for nm, n in sizes.items()}
    perm = {nm: rng.permutation(n) for nm, n in sizes.items()}
    s = Schema()
    for a, b in edges:
        p = np.where(lab[a][:, None] == lab[b][None, :], 0.6, noise)
        m = (rng.random(p.shape) < p).astype(float)
        if a == b:
            m = np.triu(m, 1)
            m = m + m.T
        s.add_relation(a, b, m[perm[a]][:, perm[b]])
    return s, {"orders": {nm: np.argsort(p) for nm, p in perm.items()}}


def instance(kind: str, noise: float, seed: int) -> tuple[Schema, dict[str, np.ndarray]]:
    """A planted instance from :mod:`cocross.datasets` (own generator as fallback)."""
    try:
        from cocross import datasets as ds

        if kind == "star":
            s, t = ds.make_star(60, (30, 20, 25), noise=noise, random_state=seed)
        elif kind == "chain":
            s, t = ds.make_chain((40, 50, 30, 40), noise=noise, random_state=seed)
        elif kind == "cycle":
            s, t = ds.make_cycle((30, 40, 30, 40), noise=noise, random_state=seed)
        elif kind == "twisted cycle":
            s, t = ds.make_cycle((30, 40, 30, 40), noise=noise, twist=True, random_state=seed)
        else:
            s, t = ds.make_dsm(60, noise=noise, random_state=seed)
        return s, t["orders"]
    except Exception:  # pragma: no cover - datasets module absent or changed
        rng = np.random.default_rng(seed)
        kind = kind.replace("twisted ", "")
        sizes = {
            "star": {"o": 60, "a": 30, "b": 20, "c": 25},
            "chain": {"a": 40, "b": 50, "c": 30, "d": 40},
            "cycle": {"a": 30, "b": 40, "c": 30, "d": 40},
            "dsm": {"x": 60},
        }[kind]
        edges = {
            "star": [("o", "a"), ("o", "b"), ("o", "c")],
            "chain": [("a", "b"), ("b", "c"), ("c", "d")],
            "cycle": [("a", "b"), ("b", "c"), ("c", "d"), ("d", "a")],
            "dsm": [("x", "x")],
        }[kind]
        s, t = _own_planted(sizes, edges, noise, rng)
        return s, t["orders"]


# --------------------------------------------------------------------------- methods
def _union_seriation(schema: Schema, seed: int) -> dict[str, np.ndarray]:
    """One spectral seriation of the union graph with raw, unbalanced weights."""
    return spectral_orders(schema, relation_weighting="none", seed=seed)


def _random(schema: Schema, seed: int) -> dict[str, np.ndarray]:
    rng = np.random.default_rng(seed)
    return {nm: rng.permutation(st.n) for nm, st in schema.sets.items()}


METHODS: dict[str, Callable[[Schema, int], dict[str, np.ndarray]]] = {
    "random order": _random,
    "union-graph seriation": _union_seriation,
    "spectral only (balanced)": lambda s, seed: spectral_orders(s, seed=seed),
    "barycentre, random start, 1 run": lambda s, seed: (
        CoCross(init="random", n_init=1, random_state=seed).fit(s).orders_
    ),
    "median (8 runs)": lambda s, seed: CoCross(method="median", random_state=seed).fit(s).orders_,
    "barycentre (8 runs)": lambda s, seed: CoCross(random_state=seed).fit(s).orders_,
    "barycentre + sifting": lambda s, seed: CoCross(refine="sifting", random_state=seed).fit(s).orders_,
}


def part_planted(quick: bool) -> pd.DataFrame:
    rows = []
    kinds = ("star", "chain", "cycle", "twisted cycle", "dsm")
    noises = (0.02, 0.1) if quick else (0.02, 0.05, 0.1)
    seeds = (0,) if quick else (0, 1)
    for kind in kinds:
        for noise in noises:
            for seed in seeds:
                s, truth = instance(kind, noise, seed)
                ref = total_objective(s, truth)
                for name, fn in METHODS.items():
                    t0 = time.perf_counter()
                    orders = fn(s, seed)
                    dt = time.perf_counter() - t0
                    obj = total_objective(s, orders)
                    rows.append(
                        dict(
                            kind=kind,
                            noise=noise,
                            seed=seed,
                            method=name,
                            objective=obj,
                            truth=ref,
                            rel=obj / ref if ref > 0 else np.nan,
                            seconds=dt,
                        )
                    )
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- one-sided
def _bary_order(m: np.ndarray, fixed: np.ndarray) -> np.ndarray:
    pos = np.empty(len(fixed))
    pos[fixed] = np.arange(len(fixed))
    w = m.sum(axis=1)
    b = np.where(w > 0, (m @ pos) / np.where(w > 0, w, 1), 0)
    return np.argsort(b, kind="stable")


def _median_order(m: np.ndarray, fixed: np.ndarray) -> np.ndarray:
    pos = np.empty(len(fixed))
    pos[fixed] = np.arange(len(fixed))
    med = [np.median(pos[np.flatnonzero(r)]) if r.any() else 0.0 for r in m]
    return np.argsort(med, kind="stable")


def part_one_sided(quick: bool) -> pd.DataFrame:
    rows = []
    sizes = (10, 20) if quick else (10, 15, 20, 25)
    for n in sizes:
        for noise in (0.05, 0.2):
            for seed in range(3 if quick else 5):
                rng = np.random.default_rng(1000 * n + seed)
                lab_r = np.arange(n) * 4 // n
                lab_c = np.arange(n + 5) * 4 // (n + 5)
                p = np.where(lab_r[:, None] == lab_c[None, :], 0.5, noise)
                m = (rng.random(p.shape) < p).astype(float)
                fixed = np.arange(n + 5)
                t0 = time.perf_counter()
                _, opt, ok = one_sided_exact(m, fixed, time_limit=30, return_status=True)
                t_exact = time.perf_counter() - t0
                c = crossing_matrix(m, fixed)
                start = rng.permutation(n)
                res = {
                    "barycentre": _bary_order(m, fixed),
                    "median": _median_order(m, fixed),
                    "barycentre + adjacent": adjacent_exchange(_bary_order(m, fixed), c)[0],
                    "barycentre + sifting": sift_order(_bary_order(m, fixed), c)[0],
                    "random + sifting": sift_order(start, c)[0],
                }
                for name, o in res.items():
                    val = crossings(m, o, fixed)
                    rows.append(
                        dict(
                            n=n,
                            noise=noise,
                            seed=seed,
                            method=name,
                            crossings=val,
                            optimum=opt,
                            gap=(val - opt) / opt if opt > 0 else 0.0,
                            proved=ok,
                            exact_seconds=t_exact,
                        )
                    )
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- scaling
def sparse_planted(
    n1: int, n2: int, links: int, rng: np.random.Generator, noise: float = 0.1
) -> sp.csr_matrix:
    k = 20
    la, lb = rng.integers(0, k, n1), rng.integers(0, k, n2)
    rows = rng.integers(0, n1, links)
    same = rng.random(links) >= noise
    cols = rng.integers(0, n2, links)
    by_block = [np.flatnonzero(lb == j) for j in range(k)]
    for j in range(k):
        sel = same & (la[rows] == j)
        if by_block[j].size:
            cols[sel] = rng.choice(by_block[j], int(sel.sum()))
    m = sp.csr_matrix((np.ones(links), (rows, cols)), shape=(n1, n2))
    m.data[:] = 1.0
    return m


def part_scaling(quick: bool, budget: float = 60.0) -> pd.DataFrame:
    rows = []
    rng = np.random.default_rng(7)
    levels = (1e3, 1e4, 1e5) if quick else (1e3, 1e4, 1e5, 3e5, 1e6, 1.6e6)
    for shape in ("chain", "star"):
        for links in levels:
            links = int(links)
            n = max(int(np.sqrt(links) * 3), 20)
            s = Schema()
            if shape == "chain":
                s.add_relation("a", "b", sparse_planted(n, n, links // 2, rng))
                s.add_relation("b", "c", sparse_planted(n, n, links // 2, rng))
            else:
                for leaf in ("b", "c", "d"):
                    s.add_relation("a", leaf, sparse_planted(n, n // 2, links // 3, rng))
            nnz = sum(r.matrix.nnz for r in s.relations)
            r0 = s.relations[0]
            t0 = time.perf_counter()
            crossings(r0.matrix, rng.permutation(r0.matrix.shape[0]), rng.permutation(r0.matrix.shape[1]))
            t_count = time.perf_counter() - t0
            t0 = time.perf_counter()
            m = CoCross(n_init=1, max_iter=8, patience=2, random_state=0).fit(s)
            t_fit = time.perf_counter() - t0
            row = dict(
                shape=shape,
                links=nnz,
                elements=sum(st.n for st in s.sets.values()),
                count_s=t_count,
                fit_s=t_fit,
                ratio=float(np.mean(list(m.crossing_ratios_.values()))),
            )
            rows.append(row)
            print(f"  scaling {shape} {nnz} links: count {t_count:.2f}s fit {t_fit:.1f}s", flush=True)
            if t_fit > budget:
                break
    return pd.DataFrame(rows)


def part_multilevel(quick: bool) -> pd.DataFrame:
    """Default restarts on the full data against restarts on the coarse schema."""
    rows = []
    rng = np.random.default_rng(11)
    links = 30_000 if quick else 200_000
    n = int(np.sqrt(links) * 3)
    for shape in ("chain", "star"):
        s = Schema()
        if shape == "chain":
            s.add_relation("a", "b", sparse_planted(n, n, links // 2, rng))
            s.add_relation("b", "c", sparse_planted(n, n, links // 2, rng))
        else:
            for leaf in ("b", "c", "d"):
                s.add_relation("a", leaf, sparse_planted(n, n // 2, links // 3, rng))
        row: dict[str, Any] = dict(shape=shape, links=sum(r.matrix.nnz for r in s.relations), n_init=8)
        for label, ml in (("plain", False), ("multilevel", 500)):
            t0 = time.perf_counter()
            m = CoCross(n_init=8, multilevel=ml, random_state=0).fit(s)
            row[f"{label}_s"] = time.perf_counter() - t0
            row[f"{label}_objective"] = m.objective_
        rows.append(row)
        print(
            f"  multilevel {shape}: plain {row['plain_s']:.1f}s, multilevel {row['multilevel_s']:.1f}s",
            flush=True,
        )
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- report
def _md(df: pd.DataFrame, floatfmt: str = ".3f") -> str:
    cols = list(df.columns)
    out = ["| " + " | ".join(str(c) for c in cols) + " |", "|" + "---|" * len(cols)]
    for r in df.itertuples(index=False):
        cells = [
            ("-" if np.isnan(v) else format(v, floatfmt)) if isinstance(v, (float, np.floating)) else str(v)
            for v in r
        ]
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def _findings(piv: pd.DataFrame, one: pd.DataFrame, scale: pd.DataFrame, mlev: pd.DataFrame) -> list[str]:
    """Plain statements computed from the tables (no hand-typed claims)."""
    out = []
    m = piv.mean()
    bary, sift, med = m["barycentre (8 runs)"], m["barycentre + sifting"], m["median (8 runs)"]
    spec, union = m["spectral only (balanced)"], m["union-graph seriation"]
    single = m["barycentre, random start, 1 run"]
    out.append(
        f"* Mean `rel` over all instances: spectral only {spec:.2f}, union-graph seriation {union:.2f}, "
        f"one random-start run {single:.2f}, median {med:.2f}, barycentre {bary:.2f}, "
        f"barycentre + sifting {sift:.2f}."
    )
    rows = list(piv.iterrows())
    losses = [
        f"{k} (noise {n})" for (k, n), r in rows if r["barycentre (8 runs)"] > r["union-graph seriation"]
    ]
    if losses:
        out.append(
            "* A single spectral seriation of the union graph beats the barycentre sweeps on: "
            + ", ".join(losses)
            + "."
        )
    else:
        out.append("* The barycentre sweeps never lose to a single seriation of the union graph here.")
    med_wins = [f"{k} (noise {n})" for (k, n), r in rows if r["median (8 runs)"] < r["barycentre (8 runs)"]]
    out.append("* The median update beats the barycentre on: " + (", ".join(med_wins) or "none") + ".")
    single_loss = [
        f"{k} (noise {n})"
        for (k, n), r in rows
        if r["barycentre, random start, 1 run"] > r["spectral only (balanced)"]
    ]
    if single_loss:
        out.append(
            "* One barycentre run from a random start ends worse than the spectral start alone on: "
            + ", ".join(single_loss)
            + " (restarts and the spectral start matter)."
        )
    out.append(
        f"* Sifting after the sweeps lowers the mean `rel` by {bary - sift:.3f}; by construction it never "
        "increases the objective."
    )
    gap = one.groupby("method")["gap"].agg(["mean", "max"])
    out.append(
        f"* One-sided: the plain barycentre is on average {100 * gap.loc['barycentre', 'mean']:.1f} % above "
        f"the optimum (worst {100 * gap.loc['barycentre', 'max']:.1f} %), the median "
        f"{100 * gap.loc['median', 'mean']:.1f} %, barycentre + sifting "
        f"{100 * gap.loc['barycentre + sifting', 'mean']:.2f} % (worst "
        f"{100 * gap.loc['barycentre + sifting', 'max']:.2f} %)."
    )
    big = scale.loc[scale["links"].idxmax()]
    out.append(
        f"* Largest instance: {int(big['links'])} links ({big['shape']}); one crossing count took "
        f"{big['count_s']:.2f} s and one fit {big['fit_s']:.1f} s."
    )
    for r in mlev.itertuples(index=False):
        out.append(
            f"* Multilevel on the {r.shape} ({r.links} links): {r.multilevel_s:.1f} s against "
            f"{r.plain_s:.1f} s for eight full-size restarts; objective {r.multilevel_objective:.4f} "
            f"against {r.plain_objective:.4f}."
        )
    out.append("* `rel` below 1 is expected: within a block the planted order is arbitrary, and noise links")
    out.append("  make the planted orders sub-optimal for the observed matrix.")
    return out


def report(
    planted: pd.DataFrame, one: pd.DataFrame, scale: pd.DataFrame, mlev: pd.DataFrame, seconds: float
) -> str:
    lines = [
        "# cocross benchmarks",
        "",
        f"Generated by `benchmarks/run.py` in {seconds:.0f} s on a shared 2-CPU machine "
        "(timings are indicative).",
        "",
    ]
    lines += [
        "## 1. Planted instances",
        "",
        "Objective = sum of crossing ratios of the core relations (lower is better), shown relative to the",
        "planted orders (`rel` < 1 means the method found orders with fewer crossings than the truth).",
        "Mean over seeds.",
        "",
    ]
    piv = planted.groupby(["kind", "noise", "method"], sort=False)["rel"].mean().unstack("method")
    piv = piv[list(METHODS)]
    tab = piv.reset_index()
    lines += [_md(tab, ".2f"), ""]
    tt = planted.groupby("method", sort=False)["seconds"].mean().reindex(list(METHODS)).reset_index()
    tt.columns = ["method", "mean seconds per instance"]
    lines += ["Mean runtime per instance:", "", _md(tt, ".3f"), ""]
    best = piv.drop(columns=["random order"]).idxmin(axis=1)
    wins = best.value_counts()
    lines += ["Best method per (kind, noise): " + ", ".join(f"{k} ({v})" for k, v in wins.items()) + ".", ""]
    lines += [
        "## 2. One-sided crossing minimisation against the exact optimum",
        "",
        "Columns fixed in their planted order, rows free; `gap` = relative excess over the exact",
        "linear-ordering optimum (HiGHS via `scipy.optimize.milp`), mean over seeds.",
        "",
    ]
    g = one.groupby(["n", "noise", "method"], sort=False)["gap"].mean().unstack("method").reset_index()
    lines += [_md(g, ".3f"), ""]
    et = one.groupby("n")["exact_seconds"].mean().reset_index()
    et.columns = ["n free", "mean exact seconds"]
    lines += [
        _md(et, ".3f"),
        "",
        f"Optimality proved in {int(one['proved'].mean() * 100)} % of the runs.",
        "",
    ]
    lines += [
        "## 3. Runtime scaling",
        "",
        "Sparse planted chains (two relations) and stars (three relations); `count` is one crossing",
        "count of the first relation, `fit` one CoCross run (`n_init=1`, `max_iter=8`), `ratio` the mean",
        "crossing ratio reached.",
        "",
    ]
    lines += [_md(scale, ".2f"), ""]
    lines += [
        "## 4. Multilevel",
        "",
        "Default settings (`n_init=8`) on the full data against `multilevel=500`: the restarts run on the",
        "coarse schema (sets cut into at most 500 runs of their spectral order), then one run of sweeps",
        "on the full schema.",
        "",
        _md(mlev, ".3f"),
        "",
    ]
    lines += ["## Reading the results honestly", ""] + _findings(piv, one, scale, mlev) + [""]
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    print("planted instances ...", flush=True)
    planted = part_planted(args.quick)
    print("one-sided ...", flush=True)
    one = part_one_sided(args.quick)
    print("scaling ...", flush=True)
    scale = part_scaling(args.quick)
    print("multilevel ...", flush=True)
    mlev = part_multilevel(args.quick)
    secs = time.perf_counter() - t0
    planted.to_csv(OUT / "planted.csv", index=False)
    one.to_csv(OUT / "one_sided.csv", index=False)
    scale.to_csv(OUT / "scaling.csv", index=False)
    mlev.to_csv(OUT / "multilevel.csv", index=False)
    text = report(planted, one, scale, mlev, secs)
    (OUT / "benchmark.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()


__all__: list[Any] = []
