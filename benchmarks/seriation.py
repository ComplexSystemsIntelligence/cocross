"""Benchmark of the single-table ordering methods; writes ``benchmarks/results/seriation.md``.

Run from the repository root::

    python benchmarks/seriation.py            # full run (about 10 minutes on 2 CPUs)
    python benchmarks/seriation.py --quick    # smoke run (one seed, small tables)
    python benchmarks/seriation.py --from-csv # rewrite the report from the saved CSV files

Every method of :data:`cocross.seriate.METHODS` orders the tables of
:func:`cocross.datasets.bipartite_pattern` (eight two-mode kinds, 5% of the
entries flipped, rows and columns shuffled) at 30 x 40 and 200 x 300 with
three seeds, and two real tables, Davis' Southern Women (two-mode, shuffled)
and the co-appearances of Les Misérables (one-mode, shuffled).  Reported:
the crossing ratio (crossings over their random-order expectation; lower is
better), the bond energy relative to the best method on the same table
(higher is better), the time, and the share of tables on which a method
found fewer crossings than the planted order.  The findings at the end of
the report are computed from the numbers, so they stay true when the
benchmark is rerun.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cocross import datasets  # noqa: E402
from cocross import seriate as S  # noqa: E402
from cocross.metrics import bond_energy, crossings, expected_crossings, morans_i  # noqa: E402

OUT = ROOT / "benchmarks" / "results"
KINDS = ("blocks", "biclique", "checkerboard", "nested", "banded", "staircase", "powerlaw", "random")
STRUCTURED = ("blocks", "biclique", "checkerboard", "nested", "banded", "staircase")
NOISE = 0.05


def run_table(matrix: np.ndarray, label: dict, methods: list[str], seed: int) -> list[dict]:
    """Every method on one table; one record per method."""
    rows = []
    absm = np.abs(matrix)
    for m in methods:
        rec = dict(label, method=m)
        try:
            t0 = time.perf_counter()
            res = S.seriate(matrix, m, random_state=seed)
            rec["wall_s"] = time.perf_counter() - t0
        except ValueError as err:
            nan = np.nan
            rec.update(crossings=nan, ratio=nan, bond=nan, moran=nan, time_s=nan, note=str(err))
            rows.append(rec)
            continue
        rec.update(
            crossings=res.crossings,
            ratio=res.crossing_ratio,
            bond=bond_energy(absm, res.row_order, res.col_order),
            moran=morans_i(matrix, res.row_order, res.col_order),
            time_s=res.time,
            note="",
        )
        rows.append(rec)
    return rows


def patterns(sizes: list[tuple[int, int]], seeds: list[int], methods: list[str]) -> pd.DataFrame:
    recs = []
    for n_r, n_c in sizes:
        for kind in KINDS:
            for seed in seeds:
                m, truth = datasets.bipartite_pattern(kind, n_r, n_c, k=4, noise=NOISE, random_state=seed)
                e = expected_crossings(m)
                planted = crossings(m, truth["row_order"], truth["col_order"])
                label = {"size": f"{n_r}x{n_c}", "kind": kind, "seed": seed, "planted_ratio": planted / e}
                for r in run_table(m, label, methods, seed):
                    found = r["crossings"]
                    r["beats_planted"] = float(found < planted - 1e-9) if np.isfinite(found) else np.nan
                    recs.append(r)
                print(f"  {n_r}x{n_c} {kind:12s} seed {seed} done", flush=True)
    return pd.DataFrame(recs)


def real_tables(seeds: list[int], methods: list[str]) -> pd.DataFrame:
    recs = []
    tables = (
        ("Davis (18 x 14)", datasets.davis_southern_women),
        ("Les Misérables (77)", datasets.les_miserables),
    )
    for name, loader in tables:
        for seed in seeds:
            schema = loader(shuffle=True, random_state=seed)
            m = schema.relations[0].matrix.toarray()
            recs += run_table(m, {"table": name, "seed": seed}, methods, seed)
        print(f"  {name} done", flush=True)
    return pd.DataFrame(recs)


# --------------------------------------------------------------------------- report
def _fmt(x: float, digits: int = 3) -> str:
    return "n/a" if not np.isfinite(x) else f"{x:.{digits}f}"


def md_table(df: pd.DataFrame, digits: int = 3, index_name: str = "method") -> str:
    cols = list(df.columns)
    out = ["| " + " | ".join([index_name] + [str(c) for c in cols]) + " |"]
    out.append("|" + "---|" * (len(cols) + 1))
    for idx, row in df.iterrows():
        cells = [_fmt(float(v), digits) if isinstance(v, (int, float, np.floating)) else str(v) for v in row]
        out.append("| " + " | ".join([str(idx)] + cells) + " |")
    return "\n".join(out)


def add_relative_bond(df: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    best = df.groupby(keys)["bond"].transform("max")
    df = df.copy()
    df["bond_rel"] = df["bond"] / best
    best_c = df.groupby(keys)["crossings"].transform("min")
    df["gap"] = df["crossings"] / best_c - 1.0
    return df


def findings(pat: pd.DataFrame, real: pd.DataFrame, methods: list[str]) -> list[str]:
    lines = []
    for size, sub in pat.groupby("size", sort=False):
        struct = sub[sub.kind.isin(STRUCTURED)]
        mean_ratio = struct.groupby("method")["ratio"].mean().reindex(methods)
        ok = mean_ratio.dropna().sort_values()
        best = ok.index[0]
        near = [m for m in ok.index if ok[m] <= ok.iloc[0] * 1.01]
        lines.append(
            f"- **{size}, structured kinds:** lowest mean crossing ratio {ok.iloc[0]:.3f} by `{best}`; "
            f"within 1% of it: {', '.join(f'`{m}`' for m in near)}."
        )
        planted = struct.groupby("kind")["planted_ratio"].mean()
        beat = struct.groupby("method")["beats_planted"].mean().reindex(methods)
        beat = beat.drop([m for m in ("identity", "random", "degree") if m in beat.index]).dropna()
        always = [m for m in beat.index if beat[m] >= 0.999]
        rarely = [m for m in beat.index if beat[m] < 0.5]
        lines.append(
            f"- **{size}:** the planted orders have mean ratio {planted.mean():.3f} on the structured kinds; "
            f"fewer crossings than the planted order on every structured table: "
            f"{', '.join(f'`{m}`' for m in always) or 'no method'}; on fewer than half of them: "
            f"{', '.join(f'`{m}` ({100 * beat[m]:.0f}%)' for m in rarely) or 'no method'}."
        )
        rand = sub[sub.kind == "random"].groupby("method")["ratio"].mean()
        lines.append(
            f"- **{size}, random tables:** nothing to find; the best method only reaches ratio "
            f"{rand.min():.3f} (`{rand.idxmin()}`), so a ratio near that value on real data means "
            "no structure beyond chance."
        )
        losers = []
        for m in ("spectral", "ra", "roc", "bea", "olo", "degree"):
            if m not in mean_ratio:
                continue
            per_kind = struct[struct.method == m].groupby("kind")["ratio"].mean()
            bad = per_kind[per_kind > 0.9]
            if len(bad):
                losers.append(f"`{m}` ({', '.join(f'{k} {v:.2f}' for k, v in bad.items())})")
        if losers:
            lines.append(
                f"- **{size}, losers:** methods whose order is barely better than random (mean ratio > 0.9) "
                f"on some structured kind: {'; '.join(losers)}."
            )
        times = sub.groupby("method")["time_s"].mean().reindex(methods).dropna()
        lines.append(
            f"- **{size}, time:** slowest `{times.idxmax()}` ({times.max():.2f} s per table), fastest "
            f"`{times.idxmin()}` ({times.min() * 1000:.1f} ms)."
        )
    struct_all = pat[pat.kind.isin(STRUCTURED)]
    complete = [m for m in methods if struct_all[struct_all.method == m]["ratio"].notna().all()]
    sub_c = struct_all[struct_all.method.isin(complete)]
    bond = sub_c.groupby("method")["bond_rel"].mean()
    cross_rank = sub_c.groupby("method")["gap"].mean()
    lines.append(
        f"- **Two criteria disagree** (structured tables, methods that ran on all of them): by bond "
        f"energy the best method is `{bond.idxmax()}` ({bond.max():.3f} of the per-table best on "
        f"average), by crossings `{cross_rank.idxmin()}`; `{bond.idxmax()}` ranks "
        f"{int(cross_rank.rank(method='min')[bond.idxmax()])} of {len(cross_rank)} by crossings and "
        f"`{cross_rank.idxmin()}` reaches {bond[cross_rank.idxmin()]:.3f} of the best bond energy."
    )
    if "exact" in methods:
        for size, sub in pat.groupby("size", sort=False):
            ex = sub[sub.method == "exact"].set_index(["kind", "seed"])["crossings"]
            if ex.notna().any():
                best_other = sub[sub.method != "exact"].groupby(["kind", "seed"])["crossings"].min()
                both = pd.concat([ex, best_other], axis=1, keys=["exact", "other"]).dropna()
                beaten = int((both["other"] < both["exact"] - 1e-9).sum())
                lines.append(
                    f"- **{size}, `exact`:** both sides exceed 8 elements, so `exact` alternates optimal "
                    f"one-sided steps; another method found fewer crossings on {beaten} of {len(both)} "
                    "tables (by small margins, see the gap column)."
                )
            else:
                lines.append(f"- **{size}, `exact`:** not run (a side exceeds 60 elements).")
    for name, sub in real.groupby("table", sort=False):
        r = sub.groupby("method")["ratio"].mean().reindex(methods).dropna().sort_values()
        lines.append(
            f"- **{name}:** best crossing ratio {r.iloc[0]:.3f} (`{r.index[0]}`), worst non-baseline "
            f"{r.drop([m for m in ('identity', 'random', 'degree') if m in r.index]).iloc[-1]:.3f} "
            f"(`{r.drop([m for m in ('identity', 'random', 'degree') if m in r.index]).index[-1]}`)."
        )
    return lines


def report(
    pat: pd.DataFrame, real: pd.DataFrame, methods: list[str], seeds: list[int], elapsed: float
) -> str:
    pat = add_relative_bond(pat, ["size", "kind", "seed"])
    real = add_relative_bond(real, ["table", "seed"])
    parts = [
        "# Single-table ordering methods (`cocross.seriate`)",
        "",
        "Generated by `benchmarks/seriation.py`; do not edit by hand.  "
        f"{len(seeds)} seed(s), noise {NOISE:.0%} (entries flipped), `k = 4` groups, binary links, "
        f"rows and columns shuffled.  Total run time {elapsed / 60:.1f} min on this machine.",
        "",
        "The crossing ratio is the weighted crossings of the found order divided by their expectation "
        "under random orders (1 = no better than chance, lower is better).  The bond energy "
        "(McCormick et al. 1972) is shown relative to the best method on the same table (1 = best).  "
        "`planted` is the order the generator used; with noise it is not crossing-optimal, so a good "
        "method can beat it.  `exact` alternates exact one-sided steps (the global optimum is only "
        "proved for tables with a side of at most 8 elements) and refuses tables with a side over 60 "
        "elements (`n/a`).",
        "",
        "## Findings",
        "",
        *findings(pat, real, methods),
        "",
    ]
    for size, sub in pat.groupby("size", sort=False):
        ratio = sub.pivot_table(index="method", columns="kind", values="ratio", aggfunc="mean")
        ratio = ratio.reindex(index=methods, columns=list(KINDS))
        ratio["mean (structured)"] = ratio[list(STRUCTURED)].mean(axis=1)
        planted = sub.groupby("kind")["planted_ratio"].mean().reindex(list(KINDS))
        ratio.loc["planted order"] = list(planted.values) + [planted[list(STRUCTURED)].mean()]
        parts += [f"## Crossing ratio, {size} (mean over seeds)", "", md_table(ratio), ""]
        bond = sub.pivot_table(index="method", columns="kind", values="bond_rel", aggfunc="mean")
        bond = bond.reindex(index=methods, columns=list(KINDS))
        parts += [f"## Relative bond energy, {size} (1 = best on the table)", "", md_table(bond), ""]
        summary = pd.DataFrame(
            {
                "mean gap to best": sub[sub.kind.isin(STRUCTURED)].groupby("method")["gap"].mean(),
                "beats planted": sub[sub.kind.isin(STRUCTURED)].groupby("method")["beats_planted"].mean(),
                "mean Moran's I": sub.groupby("method")["moran"].mean(),
                "time (s)": sub.groupby("method")["time_s"].mean(),
            }
        ).reindex(methods)
        parts += [
            f"## Summary, {size}",
            "",
            "Gap to best: crossings over the fewest crossings any method found on the same table, minus 1 "
            "(structured kinds).  Beats planted: share of structured tables with fewer crossings than the "
            "planted order.",
            "",
            md_table(summary),
            "",
        ]
    for name, sub in real.groupby("table", sort=False):
        tab = pd.DataFrame(
            {
                "crossing ratio": sub.groupby("method")["ratio"].mean(),
                "relative bond energy": sub.groupby("method")["bond_rel"].mean(),
                "Moran's I": sub.groupby("method")["moran"].mean(),
                "time (s)": sub.groupby("method")["time_s"].mean(),
            }
        ).reindex(methods)
        parts += [f"## {name}, shuffled (mean over seeds)", "", md_table(tab), ""]
    parts += [
        "## How to read the losers",
        "",
        "- `bea` and `olo` order the rows and the columns separately (bond energy and leaf order only "
        "look at neighbouring rows or neighbouring columns).  They put each block together on each side "
        "but nothing makes the row blocks follow the column blocks in the same sequence; the reversal "
        "applied by `seriate` fixes only the direction.  A misaligned block sequence costs many "
        "crossings while the bond energy does not change, which is why these two methods score well "
        "on bond energy and badly on crossings.",
        "- `spectral` (Atkins et al. 1998) recovers noise-free consecutive-ones (banded, staircase), "
        "Robinson and block orders exactly (see `tests/test_seriate_v2.py`), but it sorts one "
        "eigenvector of a similarity matrix: with 5% of the entries flipped the similarities of "
        "distant rows are no longer zero, and one eigenvector cannot separate more than two noisy "
        "groups, so it falls behind the crossing minimisers on noisy staircases, blocks and "
        "bicliques.",
        "- The planted order of `nested` (and the `degree` order) puts the staircase in the upper-left "
        "corner, which maximises crossings (ratio above 1); crossing minimisers turn it to the other "
        "diagonal by reversing one side.  Ecologists draw nested tables in the upper-left form, so "
        "the crossing ratio is the wrong yardstick for that convention.",
        "- `roc` (King 1980) works on the binary pattern and sorts by binary words, so one stray entry "
        "in a leading column moves a row far away; it is fragile under noise.",
        "- Crossing minimisers can beat the planted order by interleaving the rows at block borders; "
        "fewer crossings do not always mean cleaner blocks (see `cells.cohesive_order` for a "
        "block-preserving alternative).",
        "",
    ]
    return "\n".join(parts)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--quick", action="store_true", help="one seed, 30 x 40 only")
    ap.add_argument("--from-csv", action="store_true", help="rewrite the report from the saved CSV files")
    args = ap.parse_args()
    methods = list(S.METHODS)
    seeds = [0] if args.quick else [0, 1, 2]
    sizes = [(30, 40)] if args.quick else [(30, 40), (200, 300)]
    suffix = "_quick" if args.quick else ""
    meta_path = OUT / f"seriation{suffix}_meta.json"
    if args.from_csv:
        pat = pd.read_csv(OUT / f"seriation{suffix}_patterns.csv", keep_default_na=False, na_values=[""])
        real = pd.read_csv(OUT / f"seriation{suffix}_real.csv", keep_default_na=False, na_values=[""])
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        seeds, elapsed = meta["seeds"], meta["elapsed_s"]
    else:
        t0 = time.perf_counter()
        print("patterns", flush=True)
        pat = patterns(sizes, seeds, methods)
        print("real tables", flush=True)
        real = real_tables(seeds, methods)
        elapsed = time.perf_counter() - t0
        OUT.mkdir(parents=True, exist_ok=True)
        pat.to_csv(OUT / f"seriation{suffix}_patterns.csv", index=False)
        real.to_csv(OUT / f"seriation{suffix}_real.csv", index=False)
        meta_path.write_text(json.dumps({"seeds": seeds, "elapsed_s": elapsed}), encoding="utf-8")
    name = f"seriation{suffix}.md"
    (OUT / name).write_text(report(pat, real, methods, seeds, elapsed), encoding="utf-8")
    print(f"wrote {OUT / name} in {elapsed / 60:.1f} min")


if __name__ == "__main__":
    main()
