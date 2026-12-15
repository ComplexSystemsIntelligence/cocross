"""Cells cut from an order: optimal one-dimensional segmentation.

An order is not yet a grouping.  The cells are cut along the order of one
set (``on``) by dynamic programming, which is exact because the order is
fixed: a segmentation into ``K`` consecutive runs is a shortest path over the
``n + 1`` cut positions, found in ``O(n**2 K)`` time from prefix sums.

The elements of a set linked to ``on`` are put, inside the dynamic
programme, into the run that holds the weighted median of their links (so
an element with most of its weight in a run always belongs to it); this
keeps the value of a run independent of the other runs, so the optimum is
exact for that rule.  The reported cells assign every linked element to the
cell where it carries most weight.  A few alternating rounds then refine the
cuts: with these assignments fixed, the value of a run depends only on its
cell index, so a second, exact dynamic programme over (cell, cut) finds the
best cuts for them; the elements are reassigned and the round is kept while
the score improves.  All reported measures (score, grouping efficacy,
exceptional elements, voids) are computed for the final assignment.

Objectives
    ``"efficacy"``
        grouping efficacy of Kumar and Chandrasekharan (1990,
        doi:10.1080/00207549008942706),
        ``(e - e_out) / (e + e_void)`` on the binarised links; a ratio,
        maximised exactly by Dinkelbach's parametric method (Dinkelbach
        1967, doi:10.1287/mnsc.13.7.492).
    ``"density"``
        its weighted form ``W_in / (W + w_bar * voids)``, a void costing one
        link of mean weight.
    ``"modularity"``
        bipartite modularity (Barber 2007, doi:10.1103/physreve.76.066102) of
        the cells; Newman's modularity of the symmetrised matrix for a
        one-mode relation.
    ``"msr"``
        the Cheng-Church mean squared residue of every run of rows taken over
        all columns (additive coherence of a band of rows); minimised.

Number of cells
    ``n_cells="auto"`` takes the ``K <= max_cells`` with the best score for
    the ratio objectives and for modularity (they peak at an interior ``K``);
    for ``"msr"``, which always falls with ``K``, it takes the elbow of the
    residue curve (the point farthest below the chord from ``K = 1`` to
    ``K = max_cells``).

Capacity
    With a capacity relation (product x tool) the number of distinct linked
    columns of every cell may not exceed ``capacity`` (a tool magazine, as in
    Darányi et al. 2023, doi:10.1016/j.cirpj.2023.02.002); :func:`pareto_front`
    gives the trade-off between the number of cells, the magazine size they need and the extra (duplicate)
    tool load.

Cell measures
    :func:`cell_metrics` reports the classical block measures of a given
    assignment (exceptional elements, voids, density, grouping efficiency
    and efficacy, mean squared residue, modularity, bond energy) in an
    unweighted and a weighted version.

Cell-preserving ordering
    :func:`cohesive_order` alternates segmentation, ordering of the cells as
    units and ordering inside the cells, so that the cells stay runs of the
    orders (modules of a design structure matrix are kept whole).

Tool switching
    When the order of ``on`` is a production sequence, :func:`tool_switches`
    counts the tool switches with the KTNS policy (keep tool needed soonest),
    which is optimal for a fixed sequence (Tang and Denardo 1988,
    doi:10.1287/opre.36.5.767), and the
    breaks of the consecutive-ones property of the tool columns.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Mapping, Sequence

import numpy as np
import numpy.typing as npt
import pandas as pd
import scipy.sparse as sp

from ._orders import order_to_pos

if TYPE_CHECKING:  # pragma: no cover
    from .schema import Relation, Schema

__all__ = [
    "Cells",
    "segment",
    "joint_segment",
    "pareto_front",
    "tool_switches",
    "cell_metrics",
    "cohesive_order",
    "CohesiveOrder",
    "OBJECTIVES",
]

OBJECTIVES = ("efficacy", "density", "modularity", "msr")


@dataclass
class Cells:
    """Cells cut along the order of one set.

    Attributes
    ----------
    on : str
        The segmented set.
    objective : str
        The objective used.
    n_cells : int
        Number of cells ``K``.
    boundaries : ndarray of int, shape (K + 1,)
        Cut positions along the order of ``on``: cell ``k`` holds positions
        ``boundaries[k]`` to ``boundaries[k + 1] - 1``.
    order : ndarray of int
        The order of ``on`` (element indices, first to last).
    labels : dict of str to ndarray of int
        Cell of every element (indexed by element), for ``on`` and for every
        linked set; ``-1`` marks an element with no link to ``on``.
    set_labels : dict of str to list of str
        Element names of the labelled sets.
    orders : dict of str to ndarray
        Orders of the labelled sets.
    relations : list of str
        Relations used.
    exceptional : dict of str to pandas.DataFrame
        Links outside the cells per relation (``source``, ``target``,
        ``weight``; element indices of the relation's sets).
    voids : dict of str to int
        Empty entries inside the cells per relation.
    profiles : dict of str to pandas.DataFrame
        Mean link weight of every cell to every element of the other set
        (cells x elements, the other set in its order).
    score : float
        Value of the objective for the reported cells (higher is better,
        except for ``"msr"``, where it is the mean squared residue).
    efficacy : float
        Pooled grouping efficacy over the relations (binarised links).
    relation_efficacy : dict of str to float
        Grouping efficacy of every relation.
    curve : pandas.DataFrame or None
        Score of the best segmentation for every number of cells tried.
    loads : ndarray of int or None
        Distinct linked elements of the capacity relation per cell.
    capacity : int or None
        The capacity limit used.
    table : pandas.DataFrame
        One row per cell: positions, sizes, in-cell weight, voids, load.
    """

    on: str
    objective: str
    n_cells: int
    boundaries: np.ndarray
    order: np.ndarray
    labels: dict[str, np.ndarray]
    set_labels: dict[str, list[str]]
    orders: dict[str, np.ndarray]
    relations: list[str]
    exceptional: dict[str, pd.DataFrame]
    voids: dict[str, int]
    profiles: dict[str, pd.DataFrame]
    score: float
    efficacy: float
    relation_efficacy: dict[str, float]
    curve: pd.DataFrame | None = None
    loads: np.ndarray | None = None
    capacity: int | None = None
    table: pd.DataFrame = field(default_factory=pd.DataFrame)

    def __repr__(self) -> str:
        load = "" if self.loads is None else f", loads={self.loads.tolist()}"
        return (
            f"Cells(on={self.on!r}, objective={self.objective!r}, n_cells={self.n_cells}, "
            f"sizes={self.sizes.tolist()}, score={self.score:.4f}, efficacy={self.efficacy:.4f}{load})"
        )

    @property
    def sizes(self) -> np.ndarray:
        """Number of elements of ``on`` in every cell."""
        return np.diff(self.boundaries)

    def members(self, k: int, set_name: str | None = None) -> np.ndarray:
        """Elements of cell ``k`` of a set (``on`` by default), in order.

        Parameters
        ----------
        k : int
            Cell index, ``0 <= k < n_cells``.
        set_name : str, optional
            A labelled set; default ``on``.

        Returns
        -------
        ndarray of int
        """
        nm = self.on if set_name is None else set_name
        order = self.orders.get(nm)
        lab = self.labels[nm]
        if order is None:
            order = np.arange(len(lab))
        return np.asarray([i for i in order if lab[i] == k], int)

    def to_frame(self) -> pd.DataFrame:
        """Cell of every element as a long table.

        Returns
        -------
        pandas.DataFrame
            Columns ``set``, ``element``, ``label``, ``cell`` (-1 = none), one
            row per element in the found order.
        """
        rows = []
        for nm, lab in self.labels.items():
            names = self.set_labels.get(nm, [str(i) for i in range(len(lab))])
            order = self.orders.get(nm, np.arange(len(lab)))
            for i in order:
                rows.append((nm, int(i), names[i], int(lab[i])))
        return pd.DataFrame(rows, columns=["set", "element", "label", "cell"])


# ----------------------------------------------------------------- inputs
def _resolve(model_or_orders: Any, schema: "Schema | None") -> tuple[dict[str, np.ndarray], "Schema"]:
    from .schema import Schema

    if hasattr(model_or_orders, "orders_"):
        orders = {k: np.asarray(v, int) for k, v in model_or_orders.orders_.items()}
        sch = schema if schema is not None else model_or_orders.schema_
        return orders, sch
    if isinstance(model_or_orders, Mapping):
        if schema is None:
            raise ValueError("a schema is needed with a dict of orders")
        orders = {k: np.asarray(v, int) for k, v in model_or_orders.items()}
        for nm, s in schema.sets.items():
            orders.setdefault(nm, np.arange(s.n))
        return orders, schema
    if schema is None and (sp.issparse(model_or_orders) or np.ndim(model_or_orders) == 2):
        s = Schema()
        mat = model_or_orders
        if not (sp.issparse(mat) or isinstance(mat, pd.DataFrame)):
            mat = np.asarray(mat, float)  # a list has an ``index`` method, not labels
        s.add_relation("rows", "cols", mat, name="matrix")
        return {nm: np.arange(es.n) for nm, es in s.sets.items()}, s
    raise TypeError("give a fitted CoCross, a dict of orders with a schema, or a matrix")


@dataclass
class _Block:
    rel: "Relation"
    other: str | None  # None for one-mode
    mat: np.ndarray  # dense, rows = on (input index), cols = other (input index)
    alpha: float


def _blocks(
    schema: "Schema", on: str, rel_names: Sequence[str], weights: Sequence[float] | None
) -> list[_Block]:
    out = []
    ws = np.ones(len(rel_names)) if weights is None else np.asarray(weights, float)
    for nm, w in zip(rel_names, ws):
        r = schema.relation(nm)
        m = r.matrix.toarray()
        if r.one_mode:
            if r.source != on:
                raise ValueError(f"relation {nm!r} does not touch {on!r}")
            out.append(_Block(r, None, m, float(w)))
        elif r.source == on:
            out.append(_Block(r, r.target, m, float(w)))
        elif r.target == on:
            out.append(_Block(r, r.source, m.T, float(w)))
        else:
            raise ValueError(f"relation {nm!r} does not touch {on!r}")
    return out


def _default_relation(schema: "Schema", on: str) -> str:
    inc = schema.incident(on, active_only=True) or schema.incident(on, active_only=False)
    if not inc:
        raise ValueError(f"set {on!r} has no relation")
    two = [r for r, side in inc if side != "both"]
    return (two or [inc[0][0]])[0].name


# ------------------------------------------------- per-segment statistics
def _sat(a: np.ndarray) -> np.ndarray:
    s = np.zeros((a.shape[0] + 1, a.shape[1] + 1))
    s[1:, 1:] = a.cumsum(0).cumsum(1)
    return s


def _box(sat: np.ndarray, rows: np.ndarray, cols: np.ndarray) -> np.ndarray:
    """Sums of the boxes rows[a]..rows[b], cols[a]..cols[b] for all a, b."""
    x = sat[np.ix_(rows, cols)]
    d = np.diag(x)
    return d[None, :] - x - x.T + d[:, None]


def _column_ranges(block: _Block, pos_order: np.ndarray, grid: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Column permutation and range starts at every grid position (weighted median rule)."""
    w = np.abs(block.mat[pos_order])  # rows in order
    if block.other is None:
        return pos_order, grid.copy()
    tot = w.sum(axis=0)
    cum = w.cumsum(axis=0)
    med = np.argmax(cum >= 0.5 * tot[None, :] - 1e-12, axis=0).astype(float) + 0.5
    bc = np.where(tot > 0, med, np.inf)
    perm = np.lexsort((np.arange(len(bc)), bc))
    lo = np.searchsorted(bc[perm], grid, side="left")
    return perm, lo


def _segment_stats(block: _Block, order: np.ndarray, grid: np.ndarray, objective: str) -> dict[str, Any]:
    """Pairwise (grid x grid) statistics of the runs for one relation."""
    perm, lo = _column_ranges(block, order, grid)
    m = block.mat[order][:, perm]
    out: dict[str, Any] = {}
    if objective == "msr":
        out["ssr"] = _ssr_rows(block.mat[order], grid)
        x = block.mat
        out["ss_total"] = float(((x - x.mean()) ** 2).sum())
        out["n_cols"] = x.shape[1]
        return out
    w = np.abs(m)
    b = (w > 0).astype(float)
    if objective == "modularity":
        if block.other is None:
            w = 0.5 * (w + w.T)
        tot = w.sum()
        r = np.concatenate(([0.0], w.sum(1).cumsum()))[grid]
        c = np.concatenate(([0.0], w.sum(0).cumsum()))[lo]
        win = _box(_sat(w), grid, lo)
        rr = r[None, :] - r[:, None]
        cc = c[None, :] - c[:, None]
        out["value"] = (win / tot - rr * cc / tot**2) if tot > 0 else np.zeros_like(win)
        return out
    nin = _box(_sat(b), grid, lo)
    area = (grid[None, :] - grid[:, None]) * (lo[None, :] - lo[:, None]).astype(float)
    voids = np.maximum(area - nin, 0.0)
    if objective == "efficacy":
        out["num"], out["total"], out["mu"] = nin, float(b.sum()), 1.0
    else:  # density
        out["num"] = _box(_sat(w), grid, lo)
        out["total"] = float(w.sum())
        out["mu"] = float(w.sum() / max(b.sum(), 1.0))
    out["voids"] = voids
    return out


def _ssr_rows(x: np.ndarray, grid: np.ndarray) -> np.ndarray:
    """Sum of squared Cheng-Church residues of rows grid[a]..grid[b] over all columns."""
    n, m = x.shape
    t = len(grid)
    pref = np.vstack([np.zeros(m), x.cumsum(0)])[grid]  # (t, m)
    sq = np.concatenate(([0.0], (x**2).sum(1).cumsum()))[grid]
    rs2 = np.concatenate(([0.0], (x.sum(1) ** 2).cumsum()))[grid] / max(m, 1)
    out = np.full((t, t), np.inf)
    for a in range(t - 1):
        d = pref[a + 1:] - pref[a]
        size = (grid[a + 1:] - grid[a]).astype(float)
        colterm = (d**2).sum(1) / size
        tot = d.sum(1)
        out[a, a + 1:] = (sq[a + 1:] - sq[a]) - (rs2[a + 1:] - rs2[a]) - colterm + tot**2 / (size * m)
    return np.maximum(out, 0.0)


def _distinct_counts(mat: np.ndarray, order: np.ndarray, grid: np.ndarray) -> np.ndarray:
    """Number of distinct columns linked to rows grid[a]..grid[b] (grid x grid)."""
    b = mat[order] != 0
    n, m = b.shape
    nxt = np.full((n + 1, m), n, dtype=np.int64)
    for i in range(n - 1, -1, -1):
        nxt[i] = np.where(b[i], i, nxt[i + 1])
    t = len(grid)
    out = np.zeros((t, t), dtype=np.int64)
    for a in range(t):
        f = np.sort(nxt[grid[a]])
        out[a] = np.searchsorted(f, grid, side="left")
    return out


# --------------------------------------------------------------------- DP
def _dp(value: np.ndarray, k_max: int) -> tuple[np.ndarray, np.ndarray]:
    t = value.shape[0]
    f = np.full((k_max + 1, t), -np.inf)
    f[0, 0] = 0.0
    arg = np.zeros((k_max + 1, t), dtype=int)
    cols = np.arange(t)
    for k in range(1, k_max + 1):
        s = f[k - 1][:, None] + value
        arg[k] = np.argmax(s, axis=0)
        f[k] = s[arg[k], cols]
    return f, arg


def _backtrack(arg: np.ndarray, k: int, end: int) -> list[int]:
    cuts = [end]
    b = end
    for kk in range(k, 0, -1):
        b = int(arg[kk, b])
        cuts.append(b)
    return cuts[::-1]


def _pairs(cuts: Sequence[int]) -> tuple[np.ndarray, np.ndarray]:
    return np.asarray(cuts[:-1], int), np.asarray(cuts[1:], int)


def _valid_mask(
    grid: np.ndarray, min_size: int, cap_counts: np.ndarray | None, capacity: int | None
) -> np.ndarray:
    length = grid[None, :] - grid[:, None]
    ok = length >= max(int(min_size), 1)
    if cap_counts is not None and capacity is not None:
        ok &= cap_counts <= capacity
    return ok


def _solve(
    stats: list[dict[str, Any]],
    alphas: np.ndarray,
    objective: str,
    valid: np.ndarray,
    k_max: int,
    target: int | None,
) -> tuple[list[int], dict[int, float]]:
    """Best cuts (grid indices) for a target K or over K <= k_max; score per K."""
    t = valid.shape[0]
    end = t - 1
    if objective in ("efficacy", "density"):
        num = sum(a * s["num"] / max(s["total"], 1e-300) for a, s in zip(alphas, stats))
        den = sum(a * s["mu"] * s["voids"] / max(s["total"], 1e-300) for a, s in zip(alphas, stats))
        const = float(sum(alphas))
        lam = 0.0
        sols: dict[int, list[int]] = {}
        ratios: dict[int, float] = {}
        for _ in range(60):
            val = np.where(valid, num - lam * den, -np.inf)
            f, arg = _dp(val, k_max)
            sols, ratios = {}, {}
            for k in range(1, k_max + 1):
                if np.isfinite(f[k, end]):
                    cuts = _backtrack(arg, k, end)
                    a, b = _pairs(cuts)
                    sols[k] = cuts
                    ratios[k] = float(num[a, b].sum() / (const + den[a, b].sum()))
            if not ratios:
                raise ValueError(f"no feasible segmentation into at most {k_max} cells "
                                 "(raise max_cells or capacity, or lower min_size)")
            if target is not None:
                if target not in ratios:
                    raise ValueError(f"no feasible segmentation into {target} cells")
                new = ratios[target]
            else:
                new = max(ratios.values())
            if new <= lam + 1e-12:
                break
            lam = new
        k_best = target if target is not None else max(ratios, key=lambda k: (ratios[k], -k))
        return sols[k_best], ratios
    if objective == "modularity":
        val = sum(a * s["value"] for a, s in zip(alphas, stats))
    else:  # msr: maximise minus the normalised residue
        val = -sum(a * s["ssr"] / max(s["ss_total"], 1e-300) for a, s in zip(alphas, stats))
    val = np.where(valid, val, -np.inf)
    f, arg = _dp(val, k_max)
    scores = {k: float(f[k, end]) for k in range(1, k_max + 1) if np.isfinite(f[k, end])}
    if not scores:
        raise ValueError(f"no feasible segmentation into at most {k_max} cells "
                         "(raise max_cells or capacity, or lower min_size)")
    if target is not None:
        if target not in scores:
            raise ValueError(f"no feasible segmentation into {target} cells")
        k_best = target
    elif objective == "modularity":
        k_best = max(scores, key=lambda k: (scores[k], -k))
    else:
        k_best = _elbow(scores)
    if objective == "msr":
        scores = {k: -v for k, v in scores.items()}
    return _backtrack(arg, k_best, end), scores


def _solve_fixed(
    blocks: list[_Block],
    stats: list[dict[str, Any]],
    order: np.ndarray,
    grid: np.ndarray,
    labels: Mapping[str, np.ndarray],
    objective: str,
    valid: np.ndarray,
    k: int,
) -> list[int] | None:
    """Exact cuts into ``k`` runs for fixed cell labels of the linked elements."""
    t = len(grid)
    end = t - 1
    length = (grid[None, :] - grid[:, None]).astype(float)
    parts = []
    for bl, st in zip(blocks, stats):
        if bl.other is None:
            parts.append(("one", bl, st))
            continue
        w = np.abs(bl.mat[order])
        lab = labels[bl.other]
        onehot = (lab[:, None] == np.arange(k)[None, :]).astype(float)
        pw = np.vstack([np.zeros(k), (w @ onehot).cumsum(0)])[grid]
        pn = np.vstack([np.zeros(k), ((w > 0) @ onehot).cumsum(0)])[grid]
        info = {
            "pw": pw,
            "pn": pn,
            "size": onehot.sum(0),
            "cstr": w.sum(0) @ onehot,
            "rstr": np.concatenate(([0.0], w.sum(1).cumsum()))[grid],
            "tot": float(w.sum()),
            "e": float((w > 0).sum()),
        }
        info["mu"] = info["tot"] / max(info["e"], 1.0)
        parts.append(("two", bl, info))
    ratio = objective in ("efficacy", "density")

    def cell_terms(kk: int) -> tuple[np.ndarray, np.ndarray]:
        num = np.zeros((t, t))
        den = np.zeros((t, t))
        for kind, bl, info in parts:
            if kind == "one":
                if ratio:
                    num += bl.alpha * info["num"] / max(info["total"], 1e-300)
                    den += bl.alpha * info["mu"] * info["voids"] / max(info["total"], 1e-300)
                else:
                    num += bl.alpha * info["value"]
                continue
            win = info["pw"][None, :, kk] - info["pw"][:, None, kk]
            if objective == "modularity":
                if info["tot"] > 0:
                    rr = info["rstr"][None, :] - info["rstr"][:, None]
                    num += bl.alpha * (win / info["tot"] - rr * info["cstr"][kk] / info["tot"] ** 2)
                continue
            nin = info["pn"][None, :, kk] - info["pn"][:, None, kk]
            voids = np.maximum(length * info["size"][kk] - nin, 0.0)
            if objective == "efficacy":
                num += bl.alpha * nin / max(info["e"], 1e-300)
                den += bl.alpha * voids / max(info["e"], 1e-300)
            else:
                num += bl.alpha * win / max(info["tot"], 1e-300)
                den += bl.alpha * info["mu"] * voids / max(info["tot"], 1e-300)
        return num, den

    terms = [cell_terms(kk) for kk in range(k)] if t * t * k <= 60_000_000 else None
    lam = 0.0
    cuts: list[int] | None = None
    const = float(sum(bl.alpha for bl in blocks))
    for _ in range(40 if ratio else 1):
        f = np.full((k + 1, t), -np.inf)
        f[0, 0] = 0.0
        arg = np.zeros((k + 1, t), dtype=int)
        cols = np.arange(t)
        for kk in range(1, k + 1):
            num, den = terms[kk - 1] if terms is not None else cell_terms(kk - 1)
            val = np.where(valid, num - lam * den, -np.inf)
            s = f[kk - 1][:, None] + val
            arg[kk] = np.argmax(s, axis=0)
            f[kk] = s[arg[kk], cols]
        if not np.isfinite(f[k, end]):
            return None
        cuts = _backtrack(arg, k, end)
        if not ratio:
            break
        a, b = _pairs(cuts)
        tn = td = 0.0
        for c, (aa, bb) in enumerate(zip(a, b)):
            num, den = terms[c] if terms is not None else cell_terms(c)
            tn += num[aa, bb]
            td += den[aa, bb]
        new = tn / (const + td)
        if new <= lam + 1e-12:
            break
        lam = new
    return cuts


def _elbow(scores: Mapping[int, float]) -> int:
    """K farthest from the chord of the (falling) residue curve."""
    ks = np.array(sorted(scores))
    if len(ks) < 3:
        return int(ks[0])
    y = -np.array([scores[k] for k in ks])  # residue, falling
    x = (ks - ks[0]) / max(ks[-1] - ks[0], 1)
    yy = (y - y.min()) / max(np.ptp(y), 1e-300)
    chord = yy[0] + (yy[-1] - yy[0]) * x
    return int(ks[int(np.argmax(chord - yy))])


# ------------------------------------------------------------- reporting
def _assign_others(blocks: list[_Block], lab_on: np.ndarray, k: int) -> dict[str, np.ndarray]:
    acc: dict[str, np.ndarray] = {}
    onehot = np.zeros((k, len(lab_on)))
    ok = lab_on >= 0  # an element outside every cell (a bus) votes for none
    onehot[lab_on[ok], np.flatnonzero(ok)] = 1.0
    for bl in blocks:
        if bl.other is None:
            continue
        w = onehot @ np.abs(bl.mat)  # k x n_other
        acc[bl.other] = acc.get(bl.other, 0) + bl.alpha * w
    out = {}
    for nm, w in acc.items():
        lab = np.argmax(w, axis=0)
        lab[w.max(axis=0) <= 0] = -1
        out[nm] = lab.astype(int)
    return out


def _report(
    blocks: list[_Block],
    on: str,
    order: np.ndarray,
    cuts_pos: np.ndarray,
    objective: str,
    schema: "Schema",
    orders: Mapping[str, np.ndarray],
) -> dict[str, Any]:
    k = len(cuts_pos) - 1
    n = len(order)
    lab_on = np.empty(n, int)
    for c in range(k):
        lab_on[order[cuts_pos[c]:cuts_pos[c + 1]]] = c
    others = _assign_others(blocks, lab_on, k)
    labels = {on: lab_on, **others}
    exceptional, voids, profiles, rel_eff = {}, {}, {}, {}
    pooled_in = pooled_den = 0.0
    score_num = score_den = 0.0
    alpha_sum = sum(bl.alpha for bl in blocks)
    mod = 0.0
    msr_tot = 0.0
    rows_t = []
    for bl in blocks:
        r = bl.rel
        x = bl.mat
        w = np.abs(x)
        bmask = w > 0
        lab_c = lab_on if bl.other is None else labels[bl.other]
        inside = (lab_on[:, None] == lab_c[None, :]) & (lab_c[None, :] >= 0)
        e = float(bmask.sum())
        e_in = float((bmask & inside).sum())
        area = float(inside.sum())
        v = int(area - e_in)
        voids[r.name] = v
        rel_eff[r.name] = e_in / (e + v) if e + v > 0 else 0.0
        pooled_in += bl.alpha * e_in / max(e, 1e-300)
        pooled_den += bl.alpha * (e + v) / max(e, 1e-300)
        ii, jj = np.nonzero(bmask & ~inside)
        if r.source == on or r.one_mode:
            src, tgt = ii, jj
        else:
            src, tgt = jj, ii
        exceptional[r.name] = pd.DataFrame({"source": src, "target": tgt, "weight": x[ii, jj]})
        tot = float(w.sum())
        if objective == "density":
            mu = tot / max(e, 1.0)
            score_num += bl.alpha * float((w * inside).sum()) / max(tot, 1e-300)
            score_den += bl.alpha * (tot + mu * v) / max(tot, 1e-300)
        elif objective == "modularity" and tot > 0:
            ww = 0.5 * (w + w.T) if bl.other is None else w
            rs, cs = ww.sum(1), ww.sum(0)
            q = 0.0
            for c in range(k):
                ri = lab_on == c
                cj = lab_c == c
                q += ww[np.ix_(ri, cj)].sum() / tot - rs[ri].sum() * cs[cj].sum() / tot**2
            mod += bl.alpha * q
        elif objective == "msr":
            ssr = 0.0
            for c in range(k):
                sub = x[order[cuts_pos[c]:cuts_pos[c + 1]]]
                res = sub - sub.mean(1, keepdims=True) - sub.mean(0, keepdims=True) + sub.mean()
                ssr += float((res**2).sum())
            msr_tot += bl.alpha * ssr / x.size
        # profiles: mean weight of every cell to every element of the other set
        other_name = on if bl.other is None else bl.other
        o_order = np.asarray(orders.get(other_name, np.arange(x.shape[1])), int)
        prof = np.vstack([x[lab_on == c].mean(0) if (lab_on == c).any() else np.zeros(x.shape[1])
                          for c in range(k)])
        names = schema.sets[other_name].labels
        profiles[r.name] = pd.DataFrame(prof[:, o_order], columns=[names[j] for j in o_order],
                                        index=pd.Index(range(k), name="cell"))
        for c in range(k):
            ri = lab_on == c
            cj = lab_c == c
            rows_t.append((c, r.name, int(cj.sum()), float((w[np.ix_(ri, cj)]).sum()),
                           int(ri.sum() * cj.sum() - (bmask[np.ix_(ri, cj)]).sum())))
    eff = pooled_in / pooled_den if pooled_den > 0 else 0.0
    if objective == "efficacy":
        score = eff
    elif objective == "density":
        score = score_num / score_den if score_den > 0 else 0.0
    elif objective == "modularity":
        score = mod / max(alpha_sum, 1e-300)
    else:
        score = msr_tot / max(alpha_sum, 1e-300)
    per = pd.DataFrame(rows_t, columns=["cell", "relation", "n_other", "weight_in", "voids"])
    return {
        "labels": labels,
        "exceptional": exceptional,
        "voids": voids,
        "profiles": profiles,
        "relation_efficacy": rel_eff,
        "efficacy": float(eff),
        "score": float(score),
        "per_relation": per,
    }


# ------------------------------------------------------------------- API
def _grid(n: int, max_positions: int) -> np.ndarray:
    step = max(1, int(np.ceil(n / max(int(max_positions), 1))))
    g = np.arange(0, n, step)
    return np.append(g, n).astype(int)


def _run(
    orders: dict[str, np.ndarray],
    schema: "Schema",
    on: str,
    rel_names: Sequence[str],
    weights: Sequence[float] | None,
    objective: str,
    n_cells: Any,
    capacity: int | None,
    capacity_relation: str | None,
    min_size: int,
    max_cells: int,
    max_positions: int,
    refine_rounds: int = 5,
) -> Cells:
    if objective not in OBJECTIVES:
        raise ValueError(f"objective must be one of {OBJECTIVES}")
    order = np.asarray(orders[on], int)
    n = len(order)
    blocks = _blocks(schema, on, rel_names, weights)
    alphas = np.array([b.alpha for b in blocks], float)
    alphas = alphas / alphas.sum()
    for b, a in zip(blocks, alphas):
        b.alpha = float(a)
    grid = _grid(n, max_positions)
    cap_counts = None
    if capacity is not None:
        cap_name = capacity_relation or rel_names[0]
        cap_block = _blocks(schema, on, [cap_name], None)[0]
        cap_counts = _distinct_counts(cap_block.mat, order, grid)
    valid = _valid_mask(grid, min_size, cap_counts, capacity)
    k_cap = max(1, n // max(int(min_size), 1))
    if n_cells == "auto":
        target = None
        k_max = min(int(max_cells), k_cap, len(grid) - 1)
    else:
        target = int(n_cells)
        if target < 1 or target > min(k_cap, len(grid) - 1):
            raise ValueError(f"n_cells={target} is not possible for {n} elements and min_size={min_size}")
        k_max = target
    stats = [_segment_stats(b, order, grid, objective) for b in blocks]
    cuts, curve = _solve(stats, alphas, objective, valid, k_max, target)
    cuts_pos = grid[np.asarray(cuts, int)]
    rep = _report(blocks, on, order, cuts_pos, objective, schema, orders)
    if objective != "msr" and any(b.other is not None for b in blocks):
        for _ in range(int(refine_rounds)):
            new = _solve_fixed(blocks, stats, order, grid, rep["labels"], objective, valid, len(cuts) - 1)
            if new is None or list(new) == list(cuts):
                break
            new_pos = grid[np.asarray(new, int)]
            new_rep = _report(blocks, on, order, new_pos, objective, schema, orders)
            if new_rep["score"] <= rep["score"] + 1e-12:
                break
            cuts, cuts_pos, rep = list(new), new_pos, new_rep
    loads = None
    if cap_counts is not None:
        a, b = _pairs(cuts)
        loads = cap_counts[a, b].astype(int)
    k = len(cuts_pos) - 1
    labelled = list(rep["labels"])
    tab = pd.DataFrame(
        {
            "cell": np.arange(k),
            "first": cuts_pos[:-1],
            "last": cuts_pos[1:] - 1,
            "size": np.diff(cuts_pos),
        }
    )
    for nm in labelled:
        if nm != on:
            tab[f"n_{nm}"] = [int((rep["labels"][nm] == c).sum()) for c in range(k)]
    per = rep["per_relation"]
    tab["weight_in"] = per.groupby("cell")["weight_in"].sum().reindex(range(k)).to_numpy()
    tab["voids"] = per.groupby("cell")["voids"].sum().reindex(range(k)).to_numpy()
    if loads is not None:
        tab["load"] = loads
    curve_df = pd.DataFrame({"n_cells": list(curve), "score": list(curve.values())}) if curve else None
    return Cells(
        on=on,
        objective=objective,
        n_cells=k,
        boundaries=cuts_pos.astype(int),
        order=order,
        labels=rep["labels"],
        set_labels={nm: list(schema.sets[nm].labels) for nm in labelled},
        orders={nm: np.asarray(orders[nm], int) for nm in labelled if nm in orders},
        relations=list(rel_names),
        exceptional=rep["exceptional"],
        voids=rep["voids"],
        profiles=rep["profiles"],
        score=rep["score"],
        efficacy=rep["efficacy"],
        relation_efficacy=rep["relation_efficacy"],
        curve=curve_df,
        loads=loads,
        capacity=None if capacity is None else int(capacity),
        table=tab,
    )


def segment(
    model_or_orders: Any,
    schema: "Schema | None" = None,
    on: str | None = None,
    objective: str = "efficacy",
    n_cells: int | str = "auto",
    capacity: int | None = None,
    capacity_relation: str | None = None,
    min_size: int = 1,
    relation: str | None = None,
    max_cells: int = 20,
    max_positions: int = 1500,
    refine_rounds: int = 5,
) -> Cells:
    """Cut the order of one set into cells by dynamic programming.

    Parameters
    ----------
    model_or_orders : CoCross, dict of str to ndarray, or 2-D array-like
        A fitted model, a dict of orders (with ``schema``), or a matrix
        already in its order (rows are segmented).
    schema : Schema, optional
        Needed with a dict of orders; defaults to the model's schema.
    on : str, optional
        The set to segment; default the source of the relation used.
    objective : {"efficacy", "density", "modularity", "msr"}, default "efficacy"
        See the module notes.
    n_cells : int or "auto", default "auto"
        Number of cells, or chosen by the objective (``"msr"``: elbow).
    capacity : int, optional
        Largest number of distinct elements of the capacity relation that
        one cell may link to (tool magazine size).
    capacity_relation : str, optional
        The capacity relation; default the relation used.
    min_size : int, default 1
        Smallest number of elements of ``on`` in a cell.
    relation : str, optional
        The relation to segment by; default the first active relation of
        ``on`` (two-mode preferred).  Use :func:`joint_segment` for all.
    max_cells : int, default 20
        Largest ``K`` tried with ``n_cells="auto"``.
    max_positions : int, default 1500
        Cuts are allowed every ``ceil(n / max_positions)`` positions, which
        bounds the work for very long orders (a coarse grid).
    refine_rounds : int, default 5
        Alternating rounds of exact re-cutting for the assigned linked
        elements (0 keeps the first dynamic programme's cuts).

    Returns
    -------
    Cells

    Examples
    --------
    >>> import numpy as np
    >>> m = np.kron(np.eye(3), np.ones((2, 2)))
    >>> segment(m).n_cells
    3
    """
    orders, sch = _resolve(model_or_orders, schema)
    if relation is None:
        if on is None:
            first = next((r for r in sch.relations if r.strength > 0), sch.relations[0])
            on = first.source
            relation = first.name
        else:
            relation = _default_relation(sch, on)
    elif on is None:
        on = sch.relation(relation).source
    return _run(orders, sch, on, [relation], None, objective, n_cells, capacity, capacity_relation,
                min_size, max_cells, max_positions, refine_rounds)


def joint_segment(
    model_or_orders: Any,
    schema: "Schema | None" = None,
    on: str | None = None,
    relations: Sequence[str] | None = None,
    weights: Sequence[float] | None = None,
    objective: str = "efficacy",
    n_cells: int | str = "auto",
    capacity: int | None = None,
    capacity_relation: str | None = None,
    min_size: int = 1,
    include: str = "active",
    max_cells: int = 20,
    max_positions: int = 1500,
    refine_rounds: int = 5,
) -> Cells:
    """Cut the order of one set into cells valid for all its relations.

    The cut positions of ``on`` hold for every relation touching it; the
    objective is the weighted sum of the per-relation objectives (each
    relation normalised by its total), and every linked set is assigned by
    its weight in the cells.

    Parameters
    ----------
    model_or_orders : CoCross or dict of str to ndarray
    schema : Schema, optional
    on : str, optional
        The set to segment; default the set with most relations.
    relations : sequence of str, optional
        Relations to use; default every relation touching ``on``.
    weights : sequence of float, optional
        Relation weights; default the relation strengths (1 for
        supplementary ones when ``include="all"``).
    objective, n_cells, capacity, capacity_relation, min_size, max_cells, max_positions, refine_rounds
        As in :func:`segment`.
    include : {"active", "all"}, default "active"
        Whether supplementary relations take part.

    Returns
    -------
    Cells
    """
    orders, sch = _resolve(model_or_orders, schema)
    if on is None:
        counts = {nm: len(sch.incident(nm, active_only=include == "active")) for nm in sch.sets}
        on = max(counts, key=lambda k: counts[k])
    if relations is None:
        inc = sch.incident(on, active_only=include == "active")
        relations = [r.name for r, _ in inc]
        if weights is None:
            weights = [r.strength if r.strength > 0 else 1.0 for r, _ in inc]
    if not relations:
        raise ValueError(f"set {on!r} has no relation")
    return _run(orders, sch, on, list(relations), weights, objective, n_cells, capacity, capacity_relation,
                min_size, max_cells, max_positions, refine_rounds)


def pareto_front(
    model_or_orders: Any,
    schema: "Schema | None" = None,
    on: str | None = None,
    capacity_relation: str | None = None,
    capacity: int | None = None,
    max_cells: int | None = None,
    min_size: int = 1,
    max_positions: int = 1500,
) -> pd.DataFrame:
    """Trade-off between the number of cells, magazine size and extra load.

    For every number of cells ``K`` two exact dynamic programmes run along
    the order of ``on``: the smallest magazine (largest number of distinct
    linked elements in a cell) that ``K`` cells need, and the smallest total
    load (sum over cells of the distinct linked elements) under the capacity
    limit.  The extra load is the total load minus the number of distinct
    linked elements, i.e. the duplicate tools.  More cells need a smaller
    magazine but load more duplicates; the ``pareto`` column marks the
    numbers of cells that no other ``K`` beats in both.

    Parameters
    ----------
    model_or_orders : CoCross, dict of str to ndarray, or 2-D array-like
    schema : Schema, optional
    on : str, optional
        The set to segment (products); default the source of the relation.
    capacity_relation : str, optional
        The relation whose distinct columns load a cell (product x tool);
        default the first relation of ``on``.
    capacity : int, optional
        Magazine size; ``None`` leaves the load unconstrained.
    max_cells : int, optional
        Largest ``K``; default ``min(n, 30)``.
    min_size : int, default 1
    max_positions : int, default 1500

    Returns
    -------
    pandas.DataFrame
        Columns ``n_cells``, ``min_capacity``, ``total_load``,
        ``extra_load``, ``max_load``, ``feasible`` and ``pareto``.
    """
    orders, sch = _resolve(model_or_orders, schema)
    if capacity_relation is None:
        if on is None:
            capacity_relation = sch.relations[0].name
        else:
            capacity_relation = _default_relation(sch, on)
    if on is None:
        on = sch.relation(capacity_relation).source
    order = np.asarray(orders[on], int)
    n = len(order)
    blk = _blocks(sch, on, [capacity_relation], None)[0]
    grid = _grid(n, max_positions)
    end = len(grid) - 1
    cnt = _distinct_counts(blk.mat, order, grid).astype(float)
    k_max = min(n // max(min_size, 1), end, 30 if max_cells is None else int(max_cells))
    k_max = max(k_max, 1)
    ok = _valid_mask(grid, min_size, None, None)
    distinct_all = float(cnt[0, end])
    # bottleneck: smallest possible largest load with K cells
    big = np.where(ok, cnt, np.inf)
    g = np.full((k_max + 1, len(grid)), np.inf)
    g[0, 0] = 0.0
    for k in range(1, k_max + 1):
        g[k] = np.min(np.maximum(g[k - 1][:, None], big), axis=0)
    okc = _valid_mask(grid, min_size, cnt, capacity)
    val = np.where(okc, -cnt, -np.inf)
    f, arg = _dp(val, k_max)
    rows = []
    for k in range(1, k_max + 1):
        feas = bool(np.isfinite(f[k, end]))
        if feas:
            a, b = _pairs(_backtrack(arg, k, end))
            loads = cnt[a, b]
            tot, mx = float(loads.sum()), float(loads.max())
        else:
            tot = mx = np.nan
        rows.append((k, float(g[k, end]), tot, tot - distinct_all if feas else np.nan, mx, feas))
    df = pd.DataFrame(
        rows, columns=["n_cells", "min_capacity", "total_load", "extra_load", "max_load", "feasible"]
    )
    par = []
    for _, r in df.iterrows():
        if not r["feasible"]:
            par.append(False)
            continue
        le = (df["min_capacity"] <= r["min_capacity"]) & (df["extra_load"] <= r["extra_load"])
        lt = (df["min_capacity"] < r["min_capacity"]) | (df["extra_load"] < r["extra_load"])
        dom = df[df["feasible"] & le & lt]
        par.append(dom.empty)
    df["pareto"] = par
    return df


def tool_switches(
    model_or_orders: Any,
    schema: "Schema | None" = None,
    on: str | None = None,
    relation: str | None = None,
    capacity: int | None = None,
) -> dict[str, int]:
    """Tool switches of a job sequence with a limited magazine (KTNS policy).

    The order of ``on`` is read as a production sequence of jobs and the
    linked elements of ``relation`` as the tools each job needs.  The magazine
    starts with the ``capacity`` tools needed soonest; before every job the
    missing tools are loaded, removing the tools whose next use is farthest
    away (Keep Tool Needed Soonest, optimal for a fixed sequence by Tang and
    Denardo 1988, doi:10.1287/opre.36.5.767).

    Parameters
    ----------
    model_or_orders : CoCross, dict of str to ndarray, or 2-D array-like
        A fitted model, a dict of orders (with ``schema``), or a job x tool
        matrix already in sequence.
    schema : Schema, optional
    on : str, optional
        The job set; default the source of the relation.
    relation : str, optional
        The job x tool relation; default the first relation of ``on``.
    capacity : int, optional
        Magazine size; default the number of distinct tools (no switches).

    Returns
    -------
    dict
        ``switches`` (tool insertions after the initial load), ``initial``
        (tools in the first load), ``breaks`` (sum over tools of the number
        of runs of consecutive jobs using it, minus one: the switches of a
        magazine that only keeps the tools of the current job) and
        ``capacity``.

    Examples
    --------
    >>> tool_switches([[1, 1, 0, 0], [0, 0, 1, 1], [1, 1, 0, 0]], capacity=3)["switches"]
    2
    """
    orders, sch = _resolve(model_or_orders, schema)
    if relation is None:
        if on is None:
            first = next((r for r in sch.relations if r.strength > 0), sch.relations[0])
            on, relation = first.source, first.name
        else:
            relation = _default_relation(sch, on)
    elif on is None:
        on = sch.relation(relation).source
    blk = _blocks(sch, on, [relation], None)[0]
    need = blk.mat[np.asarray(orders[on], int)] != 0
    n, m = need.shape
    used = need.any(axis=0)
    cap = int(used.sum()) if capacity is None else int(capacity)
    if n and need.sum(axis=1).max() > cap:
        raise ValueError("a job needs more tools than the magazine holds")
    nxt = np.full((n + 1, m), n + 1, dtype=np.int64)
    for i in range(n - 1, -1, -1):
        nxt[i] = np.where(need[i], i, nxt[i + 1])
    # initial load: the cap tools needed soonest
    first_use = nxt[0]
    cand = np.nonzero(used)[0]
    cand = cand[np.argsort(first_use[cand], kind="stable")][:cap]
    mag = set(int(j) for j in cand)
    switches = 0
    for i in range(n):
        req = set(int(j) for j in np.nonzero(need[i])[0])
        missing = req - mag
        if not missing:
            continue
        switches += len(missing)
        free = cap - len(mag)
        k = len(missing) - free
        if k > 0:
            removable = [j for j in mag if j not in req]
            removable.sort(key=lambda j: (-nxt[i + 1, j], j))
            for j in removable[:k]:
                mag.discard(j)
        mag |= missing
    runs = int((need[0].sum() if n else 0) + (need[1:] & ~need[:-1]).sum()) if n else 0
    breaks = runs - int(used.sum())
    return {"switches": int(switches), "initial": int(len(cand)), "breaks": int(breaks), "capacity": cap}



# ---------------------------------------------------- cohesive ordering
def _onehot(lab: np.ndarray, k: int) -> np.ndarray:
    h = np.zeros((len(lab), k))
    ok = lab >= 0
    h[np.flatnonzero(ok), lab[ok]] = 1.0
    return h


def _normalised_blocks(schema: "Schema", on: str, rel_names: Sequence[str]) -> list[_Block]:
    inc = {r.name: r for r, _ in schema.incident(on, active_only=False)}
    ws = [inc[x].strength if x in inc and inc[x].strength > 0 else 1.0 for x in rel_names]
    blocks = _blocks(schema, on, rel_names, ws)
    tot = sum(b.alpha for b in blocks)
    for b in blocks:
        b.alpha = float(b.alpha / tot)
        if b.rel.signed:  # repulsive links never hold a cell together
            b.mat = np.clip(b.mat, 0.0, None)
    return blocks


def _labels_score(
    blocks: list[_Block],
    lab_on: np.ndarray,
    others: Mapping[str, np.ndarray],
    objective: str,
    keep: np.ndarray | None = None,
) -> float:
    """Pooled cell objective of a labelling (the measure :func:`segment` reports).

    ``keep`` (a mask over the elements of ``on``) drops the other elements
    (buses) from the computation: their rows, and their columns in a
    one-mode relation.
    """
    num = den = mod = 0.0
    kr = np.ones(len(lab_on), bool) if keep is None else np.asarray(keep, bool)
    for bl in blocks:
        w = np.abs(bl.mat)[kr]
        lr = lab_on[kr]
        if bl.other is None:
            w = w[:, kr]
            lab_c = lr
        else:
            lab_c = others.get(bl.other, np.full(w.shape[1], -1))
        b = w > 0
        inside = (lr[:, None] == lab_c[None, :]) & (lab_c[None, :] >= 0)
        e, tot = float(b.sum()), float(w.sum())
        if e <= 0:
            continue
        voids = float(inside.sum() - (b & inside).sum())
        if objective == "efficacy":
            num += bl.alpha * float((b & inside).sum()) / e
            den += bl.alpha * (e + voids) / e
        elif objective == "density":
            mu = tot / e
            num += bl.alpha * float((w * inside).sum()) / tot
            den += bl.alpha * (tot + mu * voids) / tot
        else:  # modularity (Newman's for one-mode, Barber's for two-mode)
            ww = 0.5 * (w + w.T) if bl.other is None else w
            k = int(max(lr.max(initial=-1), lab_c.max(initial=-1))) + 1
            rk = ww.sum(1) @ _onehot(lr, k)
            ck = ww.sum(0) @ _onehot(lab_c, k)
            mod += bl.alpha * (float((ww * inside).sum()) / tot - float(rk @ ck) / tot**2)
    if objective == "modularity":
        return float(mod)
    return float(num / den) if den > 0 else 0.0


def _move_gains(
    blocks: list[_Block],
    lab: np.ndarray,
    others: Mapping[str, np.ndarray],
    k: int,
    objective: str,
    lam: float,
) -> np.ndarray:
    """Linearised gain of putting every element of ``on`` into every cell.

    For the ratio objectives (efficacy, density) the gain of element ``i`` in
    cell ``c`` is ``num_ic - lam * den_ic``, Dinkelbach's linearisation at the
    current value ``lam``; for modularity it is the modularity term of the
    element's links into the cell.
    """
    n = len(lab)
    gain = np.zeros((n, k))
    h = _onehot(lab, k)
    for bl in blocks:
        w = np.abs(bl.mat)
        b = (w > 0).astype(float)
        e, tot = float(b.sum()), float(w.sum())
        if e <= 0:
            continue
        if bl.other is None:
            if objective == "modularity":
                ww = 0.5 * (w + w.T)
                deg = ww.sum(1)
                links = ww @ h - np.diag(ww)[:, None] * h
                dk_ex = (deg @ h)[None, :] - deg[:, None] * h
                g = 2.0 * (links / tot - deg[:, None] * dk_ex / tot**2)
            else:
                x = b if objective == "efficacy" else w
                mu = 1.0 if objective == "efficacy" else tot / e
                links = (x + x.T) @ h - 2.0 * np.diag(x)[:, None] * h
                cnt = (b + b.T) @ h - 2.0 * np.diag(b)[:, None] * h
                size = h.sum(0)[None, :] - h
                g = (links - lam * mu * (2.0 * size - cnt)) / tot
        else:
            ht = _onehot(others.get(bl.other, np.full(w.shape[1], -1)), k)
            if objective == "modularity":
                ck = w.sum(0) @ ht
                g = (w @ ht) / tot - w.sum(1)[:, None] * ck[None, :] / tot**2
            else:
                x = b if objective == "efficacy" else w
                mu = 1.0 if objective == "efficacy" else tot / e
                g = (x @ ht - lam * mu * (ht.sum(0)[None, :] - b @ ht)) / tot
        gain += bl.alpha * g
    return gain


def _reassign(
    blocks: list[_Block], lab: np.ndarray, k: int, objective: str, passes: int = 30
) -> tuple[np.ndarray, float]:
    """Move single elements between cells while the cell objective improves."""
    best = lab.copy()
    others = _assign_others(blocks, best, k)
    cur = _labels_score(blocks, best, others, objective)
    for _ in range(passes):
        gain = _move_gains(blocks, best, others, k, objective, cur)
        idx = np.arange(len(best))
        adv = gain.max(axis=1) - gain[idx, best]
        movers = adv > 1e-12
        if not movers.any():
            break
        new = best.copy()
        new[movers] = np.argmax(gain[movers], axis=1)
        new_others = _assign_others(blocks, new, k)
        sc = _labels_score(blocks, new, new_others, objective)
        if sc > cur + 1e-12:
            best, others, cur = new, new_others, sc
            continue
        # the joint move overshoots: take the best single move that helps
        improved = False
        for i in np.argsort(-adv)[: min(25, int(movers.sum()))]:
            trial = best.copy()
            trial[i] = int(np.argmax(gain[i]))
            t_others = _assign_others(blocks, trial, k)
            ts = _labels_score(blocks, trial, t_others, objective)
            if ts > cur + 1e-12:
                best, others, cur, improved = trial, t_others, ts, True
                break
        if not improved:
            break
    return best, cur


def _merge_cells(blocks: list[_Block], lab: np.ndarray, objective: str) -> np.ndarray:
    """Merge pairs of cells greedily while the cell objective improves."""
    best = lab.copy()
    k = int(best.max()) + 1
    cur = _labels_score(blocks, best, _assign_others(blocks, best, k), objective)
    while k > 1:
        top = (cur + 1e-12, None)
        for a in range(k):
            for b in range(a + 1, k):
                trial = np.where(best == b, a, best)
                trial = np.where(trial > b, trial - 1, trial)
                sc = _labels_score(blocks, trial, _assign_others(blocks, trial, k - 1), objective)
                if sc > top[0]:
                    top = (sc, trial)
        if top[1] is None:
            break
        cur, best, k = top[0], top[1], k - 1
    return best


def _split_cells(blocks: list[_Block], lab: np.ndarray, objective: str, max_cells: int) -> np.ndarray:
    """Split cells in two greedily while the cell objective improves.

    A cell is cut along the Fiedler vector of the similarity of its members
    (their shared links over all relations); every cut point is tried.
    """
    best = lab.copy()
    k = int(best.max()) + 1
    cur = _labels_score(blocks, best, _assign_others(blocks, best, k), objective)
    while k < max_cells:
        top = (cur + 1e-12, None)
        for c in range(k):
            idx = np.flatnonzero(best == c)
            if len(idx) < 4:
                continue
            sim = np.zeros((len(idx), len(idx)))
            for bl in blocks:
                b = (np.abs(bl.mat) > 0).astype(float)
                rows = b[idx]
                sim += bl.alpha * (rows @ rows.T)
                if bl.other is None:
                    sim += bl.alpha * (b[:, idx].T @ b[:, idx] + b[np.ix_(idx, idx)] + b[np.ix_(idx, idx)].T)
            np.fill_diagonal(sim, 0.0)
            lap = np.diag(sim.sum(1)) - sim
            vec = np.linalg.eigh(lap)[1][:, 1]
            seq = idx[np.argsort(vec, kind="stable")]
            for t in range(2, len(seq) - 1):
                trial = best.copy()
                trial[seq[t:]] = k
                sc = _labels_score(blocks, trial, _assign_others(blocks, trial, k + 1), objective)
                if sc > top[0]:
                    top = (sc, trial)
        if top[1] is None:
            break
        cur, best, k = top[0], top[1], k + 1
    return best


def _bus_elements(blocks: list[_Block], lab: np.ndarray, others: Mapping[str, np.ndarray]) -> np.ndarray:
    """Elements densely linked to more than half of the cells (buses).

    The link density of element ``i`` to cell ``c`` is its number of links to
    the members of ``c`` over the size of ``c``; it counts as dense when it is
    at least half the mean density inside the cells.
    """
    k = int(lab.max()) + 1
    n = len(lab)
    if k < 2:
        return np.zeros(n, bool)
    dens = np.zeros((n, k))
    e_in = area = 0.0
    h = _onehot(lab, k)
    for bl in blocks:
        b = (np.abs(bl.mat) > 0).astype(float)
        if bl.other is None:
            links = (b + b.T) @ h - 2.0 * np.diag(b)[:, None] * h
            size = 2.0 * (h.sum(0)[None, :] - h)
            inside = h @ h.T
        else:
            ht = _onehot(others.get(bl.other, np.full(b.shape[1], -1)), k)
            links = b @ ht
            size = np.broadcast_to(ht.sum(0)[None, :], links.shape)
            inside = h @ ht.T
        dens += bl.alpha * np.where(size > 0, links / np.where(size > 0, size, 1.0), 0.0)
        e_in += bl.alpha * float((b * inside).sum())
        area += bl.alpha * float(inside.sum())
    rho = e_in / area if area > 0 else 0.0
    if rho <= 0:
        return np.zeros(n, bool)
    return (dens >= 0.5 * rho).sum(axis=1) > k / 2.0


def _compact(lab: np.ndarray, order: np.ndarray) -> np.ndarray:
    """Renumber cells 0..K-1 by first appearance along ``order``; -1 stays."""
    out = np.full(len(lab), -1, dtype=int)
    seen: dict[int, int] = {}
    for i in order:
        c = int(lab[i])
        if c < 0:
            continue
        if c not in seen:
            seen[c] = len(seen)
        out[i] = seen[c]
    return out


def _run_sequence(lab: np.ndarray, order: np.ndarray) -> np.ndarray:
    """Cells in the sequence of their first appearance along ``order``."""
    z = lab[order]
    return z[np.sort(np.unique(z, return_index=True)[1])]


def _cell_barycentres(
    schema: "Schema", name: str, lab: np.ndarray, orders: Mapping[str, np.ndarray], weighting: str
) -> np.ndarray:
    """Barycentre of every cell as a unit, over all relations of the set."""
    from ._orders import scaled_positions
    from .order import relation_scale

    k = int(lab.max()) + 1
    h = _onehot(lab, k)
    x = {nm: scaled_positions(o) for nm, o in orders.items()}
    size = h.sum(0)
    xc = (h.T @ x[name]) / np.where(size > 0, size, 1.0)
    num = np.zeros(k)
    den = np.zeros(k)
    for rel, side in schema.incident(name):
        lam = rel.strength * relation_scale(rel, schema, weighting)
        if lam <= 0:
            continue
        w = sp.csr_matrix(rel.matrix, dtype=float)
        w = w.maximum(0) if rel.signed else abs(w)
        if side == "both":
            q = np.asarray(h.T @ np.asarray((w + w.T) @ h))
            np.fill_diagonal(q, 0.0)
            num += lam * (q @ xc)
            den += lam * q.sum(1)
        else:
            mm = w if side == "row" else w.T.tocsr()
            other = x[rel.target] if side == "row" else x[rel.source]
            num += lam * (h.T @ np.asarray(mm @ other).ravel())
            den += lam * (h.T @ np.asarray(mm.sum(axis=1)).ravel())
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, num / np.where(den > 0, den, 1.0), xc)


def _arrange_set(
    schema: "Schema",
    name: str,
    lab: np.ndarray,
    orders: Mapping[str, np.ndarray],
    weighting: str,
    evaluate: Any,
    sweeps: int,
) -> np.ndarray:
    """Order the cells as units, then the members inside every cell (cells stay runs)."""
    from ._orders import scaled_positions
    from .order import set_pull

    k = int(lab.max()) + 1
    trial = dict(orders)

    def build(seq: Sequence[int] | np.ndarray, key: np.ndarray) -> np.ndarray:
        rank = np.empty(k, int)
        rank[np.asarray(seq, int)] = np.arange(k)
        return np.lexsort((key, rank[lab]))

    def value(o: np.ndarray) -> float:
        trial[name] = o
        return float(evaluate(trial))

    pos = order_to_pos(orders[name]).astype(float)
    h = _onehot(lab, k)
    start_seq = np.argsort((h.T @ pos) / np.maximum(h.sum(0), 1.0), kind="stable")
    best_o = build(start_seq, pos)
    best_v = value(best_o)
    # (2) the cells as units: block-level barycentre sweeps ...
    for _ in range(sweeps):
        trial[name] = best_o
        bc = _cell_barycentres(schema, name, lab, trial, weighting)
        seq = _run_sequence(lab, best_o)
        cur_rank = np.empty(k, int)
        cur_rank[seq] = np.arange(k)
        new_seq = np.lexsort((cur_rank, bc))
        if np.array_equal(new_seq, seq):
            break
        cand = build(new_seq, order_to_pos(best_o))
        v = value(cand)
        if v >= best_v - 1e-12:
            break
        best_o, best_v = cand, v
    # ... and adjacent swaps of whole cells while the crossings fall
    improved = k > 1
    while improved:
        improved = False
        seq = list(_run_sequence(lab, best_o))
        for t in range(k - 1):
            s2 = seq.copy()
            s2[t], s2[t + 1] = s2[t + 1], s2[t]
            cand = build(s2, order_to_pos(best_o))
            v = value(cand)
            if v < best_v - 1e-12:
                best_o, best_v, seq, improved = cand, v, s2, True
    # (3) the members inside every cell by their local barycentre
    seq = _run_sequence(lab, best_o)
    for _ in range(sweeps):
        trial[name] = best_o
        x = {nm: scaled_positions(o) for nm, o in trial.items()}
        num, den = set_pull(schema, name, x, weighting)
        cur = x[name]
        with np.errstate(invalid="ignore", divide="ignore"):
            bary = np.where(den > 0, num / np.where(den > 0, den, 1.0), cur)
        rank = np.empty(k, int)
        rank[seq] = np.arange(k)
        cand = np.lexsort((cur, bary, rank[lab]))
        if np.array_equal(cand, best_o):
            break
        v = value(cand)
        if v >= best_v - 1e-12:
            break
        best_o, best_v = cand, v
    return best_o


def _cells_from_runs(
    schema: "Schema",
    orders: Mapping[str, np.ndarray],
    on: str,
    rel_names: Sequence[str],
    weights: Sequence[float] | None,
    objective: str,
    lab: np.ndarray,
) -> Cells:
    """A :class:`Cells` result for cells that are runs of the order of ``on``."""
    order = np.asarray(orders[on], int)
    z = lab[order]
    cuts = np.concatenate(([0], np.flatnonzero(z[1:] != z[:-1]) + 1, [len(order)])).astype(int)
    blocks = _blocks(schema, on, rel_names, weights)
    alphas = np.array([b.alpha for b in blocks], float)
    for b, a in zip(blocks, alphas / alphas.sum()):
        b.alpha = float(a)
    rep = _report(blocks, on, order, cuts, objective, schema, orders)
    k = len(cuts) - 1
    tab = pd.DataFrame(
        {"cell": np.arange(k), "first": cuts[:-1], "last": cuts[1:] - 1, "size": np.diff(cuts)}
    )
    for nm in rep["labels"]:
        if nm != on:
            tab[f"n_{nm}"] = [int((rep["labels"][nm] == c).sum()) for c in range(k)]
    per = rep["per_relation"]
    tab["weight_in"] = per.groupby("cell")["weight_in"].sum().reindex(range(k)).to_numpy()
    tab["voids"] = per.groupby("cell")["voids"].sum().reindex(range(k)).to_numpy()
    labelled = list(rep["labels"])
    return Cells(
        on=on, objective=objective, n_cells=k, boundaries=cuts, order=order, labels=rep["labels"],
        set_labels={nm: list(schema.sets[nm].labels) for nm in labelled},
        orders={nm: np.asarray(orders[nm], int) for nm in labelled if nm in orders},
        relations=list(rel_names), exceptional=rep["exceptional"], voids=rep["voids"],
        profiles=rep["profiles"], score=rep["score"], efficacy=rep["efficacy"],
        relation_efficacy=rep["relation_efficacy"], table=tab,
    )


@dataclass
class CohesiveOrder:
    """Result of :func:`cohesive_order`: orders in which every cell is a run.

    It behaves like a fitted :class:`~cocross.CoCross` (``orders_`` and
    ``schema_``), so :func:`segment`, the views and the ranking functions
    accept it.

    Attributes
    ----------
    orders_ : dict of str to ndarray
        Order of every set (element indices, first to last).
    positions_ : dict of str to ndarray
        Position of every element.
    cells_ : dict of str to Cells
        The cells of every segmented set (runs of the returned order; a run
        of bus elements is a cell of its own).
    buses_ : dict of str to ndarray
        Indices of the bus elements of every segmented set (empty when none).
    history_ : pandas.DataFrame
        One row per round (round 0 is the start): ``objective`` (crossing
        objective), ``score`` (mean cell objective without the buses),
        ``n_cells``, ``n_buses`` and ``accepted`` (best so far within the
        crossing tolerance).
    schema_ : Schema
        The schema.
    objective : str
        The cell objective.
    objective_ : float
        Crossing objective of the returned orders, as CoCross minimises it.
    score_ : float
        Mean cell objective of the returned cells, buses left out.
    crossings_, crossing_ratios_ : dict of str to float
        Weighted crossings and crossing ratio of every relation.
    n_iter_ : int
        Number of rounds run.
    """

    orders_: dict[str, np.ndarray]
    positions_: dict[str, np.ndarray]
    cells_: dict[str, Cells]
    buses_: dict[str, np.ndarray]
    history_: pd.DataFrame
    schema_: "Schema"
    objective: str
    objective_: float
    score_: float
    crossings_: dict[str, float]
    crossing_ratios_: dict[str, float]
    n_iter_: int

    def __repr__(self) -> str:
        cells = {k: v.n_cells for k, v in self.cells_.items()}
        return (f"CohesiveOrder(objective={self.objective!r}, cells={cells}, score={self.score_:.4f}, "
                f"crossing_objective={self.objective_:.4f})")

    def reordered(self, relation: str, dense: bool = True) -> Any:
        """The matrix of a relation with rows and columns in the found orders.

        Parameters
        ----------
        relation : str
            Name of the relation.
        dense : bool, default True
            Return a dense array; with False, the sparse matrix.

        Returns
        -------
        ndarray or scipy.sparse.csr_matrix
        """
        r = self.schema_.relation(relation)
        m = r.matrix[self.orders_[r.source]][:, self.orders_[r.target]]
        return m.toarray() if dense else m

    def labels(self, set_name: str) -> list[str]:
        """Element labels of a set in the found order.

        Parameters
        ----------
        set_name : str
            Name of the set.

        Returns
        -------
        list of str
        """
        lab = self.schema_.sets[set_name].labels
        return [lab[i] for i in self.orders_[set_name]]


def cohesive_order(
    model: Any,
    *,
    on: str | Sequence[str] | None = None,
    n_cells: int | str | Mapping[str, Any] | None = None,
    rounds: int = 5,
    objective: str = "modularity",
    buses: bool = True,
    max_cells: int = 20,
    min_size: int = 1,
    relation_weighting: str = "equal_mass",
    sweeps: int = 5,
    tolerance: float | None = 0.05,
    random_state: int | None = None,
) -> CohesiveOrder:
    """Cell-preserving co-ordering: orders in which every cell stays whole.

    Crossing minimisation alone may split a dense module of a design
    structure matrix into pieces, because interleaving two modules saves a
    few crossings.  This procedure gives up a few crossings for cells that
    are runs of the order.  Starting from the orders of a fitted model,
    every round does, for every segmented set ``S``:

    1. cut the current order of ``S`` into cells by the exact dynamic
       programme of :func:`joint_segment` (all relations of ``S``); then move
       single elements to the cell where the linearised cell objective gains
       most, and merge pairs of cells, while the objective improves (an
       element that the order left among the wrong neighbours joins its own
       module).  With ``buses=True`` the elements densely linked to more than
       half of the cells (link density at least half the mean density inside
       the cells) are taken out as a bus cell of their own, as is usual for
       design structure matrices;
    2. order the cells as units by block-level barycentres: the barycentre of
       a cell is the weighted mean position of the neighbours of all its
       members over every relation (one-mode links between cells use the
       cell centres); then adjacent swaps of whole cells while the crossing
       objective falls;
    3. order the members inside every cell by their local barycentres and by
       sifting restricted to the cell, so that every cell remains a run.

    Sets that are not segmented follow by barycentre updates.  Among the
    rounds whose crossing objective exceeds that of the start by at most
    ``tolerance``, the one with the best cell objective is returned (ties:
    fewer crossings); round 0 is the start itself.  Repulsive (negative)
    links of signed relations are ignored when cells are formed.

    Parameters
    ----------
    model : CoCross or Schema
        A fitted model (its orders are the start) or a schema, which is
        first fitted by ``CoCross(random_state=random_state)``.
    on : str or sequence of str, optional
        The sets to segment; default every set with an active relation
        (fixed anchors excluded).
    n_cells : int, "auto", or dict of str to int or "auto", optional
        Number of cells per segmented set; default ``"auto"`` (chosen by the
        objective, see :func:`segment`).  With a number, cells are not merged.
    rounds : int, default 5
        Number of rounds.
    objective : {"efficacy", "density", "modularity"}, default "modularity"
        The cell objective of the segmentation and of the element moves.
    buses : bool, default True
        Take out bus elements (see step 1).
    max_cells : int, default 20
        Largest number of cells tried with ``"auto"``.
    min_size : int, default 1
        Smallest cell.
    relation_weighting : {"equal_mass", "inverse_size", "none"}, default "equal_mass"
        Balancing of the relations in the barycentres.
    sweeps : int, default 5
        Barycentre sweeps per step.
    tolerance : float or None, default 0.05
        Largest relative increase of the crossing objective over the start
        that a returned round may have (0.05 = 5 %); None for no limit.
    random_state : int, optional
        Seed of the CoCross fit when ``model`` is a schema.

    Returns
    -------
    CohesiveOrder

    Notes
    -----
    Grouping efficacy rewards small dense cells, so on sparse data
    (``density`` 0.5) ``objective="efficacy"`` may cut a module into a few
    adjacent cells; the module is still a run of the order.  On design
    structure matrices ``objective="modularity"`` keeps one cell per module.
    On ``datasets.make_dsm`` (defaults, ten seeds) the block contiguity of
    plain CoCross is 0.55; it rises to 0.78 with efficacy and to 0.91 with
    modularity, while the mean crossing objective stays within 0.3 % of
    CoCross.

    Examples
    --------
    A design structure matrix with four modules and two bus components:
    plain crossing minimisation interleaves the modules, the cohesive order
    keeps every module and the buses as runs.

    >>> from cocross import CoCross, datasets
    >>> s, truth = datasets.make_dsm(40, 4, random_state=0)
    >>> base = CoCross(random_state=0).fit(s)
    >>> res = cohesive_order(base, objective="modularity")
    >>> lab = truth["labels"]["component"]
    >>> round(datasets.block_contiguity(base.orders_["component"], lab), 2)
    0.44
    >>> round(datasets.block_contiguity(res.orders_["component"], lab), 2)
    1.0
    >>> sorted(res.buses_["component"].tolist()) == sorted(truth["buses"].tolist())
    True
    """
    from .estimator import CoCross
    from .metrics import relation_crossings, total_objective
    from .order import barycenter_update
    from .refine import refine_orders
    from .schema import Schema

    if objective not in ("efficacy", "density", "modularity"):
        raise ValueError("objective must be 'efficacy', 'density' or 'modularity'")
    if tolerance is not None and tolerance < 0:
        raise ValueError("tolerance must be non-negative or None")
    if isinstance(model, Schema):
        model = CoCross(random_state=random_state).fit(model)
    if not hasattr(model, "orders_") or not hasattr(model, "schema_"):
        raise TypeError("give a fitted CoCross (or any object with orders_ and schema_) or a Schema")
    schema = model.schema_
    work = schema
    weighted_sets = any(st.weights is not None for st in schema.sets.values())
    if getattr(model, "element_weights", False) and weighted_sets:
        from .weights import apply_element_weights

        work = apply_element_weights(schema, normalize=True)
    normalized = getattr(model, "objective", "normalized") != "weighted"

    def evaluate(orders: Mapping[str, np.ndarray]) -> float:
        return total_objective(work, orders, normalized=normalized)

    fixed = {nm for nm, a in schema.anchors.items() if a.fixed}
    if on is None:
        on_sets = [nm for nm in schema.sets if schema.incident(nm) and nm not in fixed]
    else:
        on_sets = [on] if isinstance(on, str) else list(on)
    rest = [nm for nm in schema.sets if nm not in on_sets and nm not in fixed and schema.incident(nm)]
    if isinstance(n_cells, Mapping):
        target = {nm: n_cells.get(nm, "auto") for nm in on_sets}
    else:
        target = {nm: ("auto" if n_cells is None else n_cells) for nm in on_sets}
    rel_names = {nm: [r.name for r, _ in work.incident(nm)] for nm in on_sets}
    blocks = {nm: _normalised_blocks(work, nm, rel_names[nm]) for nm in on_sets}

    def labelling(nm: str, orders: Mapping[str, np.ndarray], move: bool) -> tuple[np.ndarray, np.ndarray]:
        """Cell of every element of ``nm`` (buses: their own last cell) and the bus mask."""
        c = joint_segment(dict(orders), work, on=nm, relations=rel_names[nm], objective=objective,
                          n_cells=target[nm], max_cells=max_cells, min_size=min_size)
        lab = np.asarray(c.labels[nm], int).copy()
        bl = blocks[nm]
        if move:
            lab, _ = _reassign(bl, lab, int(lab.max()) + 1, objective)
            lab = _compact(lab, orders[nm])
            if target[nm] == "auto":
                lab = _compact(_merge_cells(bl, lab, objective), orders[nm])
                lab = _split_cells(bl, lab, objective, max_cells)
                lab, _ = _reassign(bl, lab, int(lab.max()) + 1, objective)
                lab = _compact(lab, orders[nm])
        bus = np.zeros(len(lab), bool)
        if buses:
            bus = _bus_elements(bl, lab, _assign_others(bl, lab, int(lab.max()) + 1))
            if bus.all():
                bus[:] = False
        if bus.any() and move:
            core = _compact(np.where(bus, -1, lab), orders[nm])
            lab = np.where(bus, int(core.max()) + 1, core)
        return lab, bus

    def score(nm: str, lab: np.ndarray, bus: np.ndarray) -> float:
        core = np.where(bus, -1, lab)
        k = int(core.max()) + 1
        others = _assign_others(blocks[nm], core, max(k, 1))
        return _labels_score(blocks[nm], core, others, objective, keep=~bus)

    orders = {k: np.asarray(v, int).copy() for k, v in model.orders_.items()}
    labs = {nm: labelling(nm, orders, move=False) for nm in on_sets}
    sc = float(np.mean([score(nm, *labs[nm]) for nm in on_sets]))
    rows = [(0, evaluate(orders), sc, int(sum(int(lb.max()) + 1 for lb, _ in labs.values())),
             int(sum(int(b.sum()) for _, b in labs.values())), True)]
    best = (sc, -rows[0][1], {k: v.copy() for k, v in orders.items()}, dict(labs))
    limit = np.inf if tolerance is None else rows[0][1] * (1.0 + float(tolerance)) + 1e-12
    for r in range(1, int(rounds) + 1):
        for nm in on_sets:
            lab, bus = labelling(nm, orders, move=True)
            orders[nm] = _arrange_set(work, nm, lab, orders, relation_weighting, evaluate, sweeps)
            orders = refine_orders(work, orders, method="sifting", sets=[nm], normalized=normalized,
                                   groups={nm: lab})
            labs[nm] = (lab, bus)
        for _ in range(sweeps if rest else 0):
            moved = False
            for nm in rest:
                cand = dict(orders)
                cand[nm] = barycenter_update(work, nm, orders, relation_weighting)
                if evaluate(cand) < evaluate(orders) - 1e-12:
                    orders, moved = cand, True
            if not moved:
                break
        if rest:
            orders = refine_orders(work, orders, method="sifting", sets=rest, normalized=normalized)
        sc = float(np.mean([score(nm, *labs[nm]) for nm in on_sets]))
        obj = evaluate(orders)
        accepted = obj <= limit and (sc, -obj) > best[:2]
        rows.append((r, obj, sc, int(sum(int(lb.max()) + 1 for lb, _ in labs.values())),
                     int(sum(int(b.sum()) for _, b in labs.values())), bool(accepted)))
        if accepted:
            best = (sc, -obj, {k: v.copy() for k, v in orders.items()}, dict(labs))
    best_sc, _, best_orders, best_labs = best
    cells = {nm: _cells_from_runs(work, best_orders, nm, rel_names[nm],
                                  [b.alpha for b in blocks[nm]], objective, best_labs[nm][0])
             for nm in on_sets}
    hist = pd.DataFrame(rows, columns=["round", "objective", "score", "n_cells", "n_buses", "accepted"])
    return CohesiveOrder(
        orders_=best_orders,
        positions_={k: order_to_pos(v) for k, v in best_orders.items()},
        cells_=cells,
        buses_={nm: np.flatnonzero(best_labs[nm][1]) for nm in on_sets},
        history_=hist,
        schema_=schema,
        objective=objective,
        objective_=float(evaluate(best_orders)),
        score_=float(best_sc),
        crossings_={rr.name: relation_crossings(rr, best_orders) for rr in schema.relations},
        crossing_ratios_={rr.name: relation_crossings(rr, best_orders, normalized=True)
                          for rr in schema.relations},
        n_iter_=int(rounds),
    )


# ---------------------------------------------------------- cell metrics
def _cell_labels(cells: Any, n: int) -> np.ndarray:
    """Cell labels from labels or from lists of members (-1 for no cell)."""
    if cells is None:
        raise ValueError("give the cells of the rows (and of the columns)")
    items = list(cells) if not isinstance(cells, np.ndarray) else None
    if items is not None and items and all(np.ndim(x) == 1 and not isinstance(x, str) for x in items):
        lab = np.full(n, -1, dtype=int)
        for k, members in enumerate(items):
            lab[np.asarray(members, int)] = k
        return lab
    lab = np.asarray(cells).astype(int).ravel()
    if len(lab) != n:
        raise ValueError(f"expected {n} cell labels, got {len(lab)}")
    return lab


def _metrics_inputs(
    obj: Any, row_cells: Any, col_cells: Any, relation: str | None
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray | None, np.ndarray | None]:
    from .schema import Relation, Schema

    if isinstance(row_cells, Cells):
        cells = row_cells
        if isinstance(obj, Relation):
            rel = obj
        elif isinstance(obj, Schema) or hasattr(obj, "schema_"):
            sch = obj if isinstance(obj, Schema) else obj.schema_
            rel = sch.relation(relation or cells.relations[0])
        else:
            a = sp.csr_matrix(obj).toarray() if sp.issparse(obj) else np.asarray(obj, float)
            others = [nm for nm in cells.labels if nm != cells.on]
            rl = np.asarray(cells.labels[cells.on], int)
            cl = rl if not others else np.asarray(cells.labels[others[0]], int)
            ro = cells.orders.get(cells.on)
            co = ro if not others else cells.orders.get(others[0])
            return a, rl, cl, ro, co
        if rel.source not in cells.labels or rel.target not in cells.labels:
            raise ValueError(f"the cells do not label both sets of relation {rel.name!r}")
        return (rel.matrix.toarray(), np.asarray(cells.labels[rel.source], int),
                np.asarray(cells.labels[rel.target], int), cells.orders.get(rel.source),
                cells.orders.get(rel.target))
    if isinstance(obj, Relation):
        a = obj.matrix.toarray()
    elif isinstance(obj, pd.DataFrame):
        a = obj.to_numpy(float)
    elif sp.issparse(obj):
        a = sp.csr_matrix(obj).toarray()
    else:
        a = np.asarray(obj, float)
    if a.ndim != 2:
        raise ValueError("a matrix is needed")
    rl = _cell_labels(row_cells, a.shape[0])
    if col_cells is None:
        if a.shape[0] != a.shape[1]:
            raise ValueError("give col_cells for a rectangular matrix")
        cl = rl
    else:
        cl = _cell_labels(col_cells, a.shape[1])
    return np.nan_to_num(a), rl, cl, None, None


def cell_metrics(
    matrix_or_relation: Any,
    row_cells: Any = None,
    col_cells: Any = None,
    *,
    weighted: bool | None = None,
    q: float = 0.5,
    relation: str | None = None,
    row_order: npt.ArrayLike | None = None,
    col_order: npt.ArrayLike | None = None,
) -> dict[str, Any]:
    """Catalogue of cell (block) measures, unweighted and weighted.

    Notation.  ``A`` is the matrix (``n`` rows, ``m`` columns), a link is a
    non-zero entry, ``w_ij = |a_ij|`` its weight.  Every row and column has a
    cell label; an entry is *inside* when its row and its column carry the
    same label (``-1`` means no cell, never inside).  ``e`` is the number of
    links and ``W`` their total weight, ``w_bar = W / e`` the mean link
    weight.  ``e_in`` and ``W_in`` count the links (weight) inside;
    ``e_out = e - e_in`` and ``W_out = W - W_in`` are the *exceptional
    elements*, links outside the cells.  A *void* is an empty entry inside a
    cell; ``v`` is their number and ``N_in`` the number of inside entries.

    Unweighted measures (links counted as ones):

    * density of a cell: links inside it over its entries, and overall
      ``e_in / N_in``;
    * grouping efficiency (Chandrasekharan and Rajagopalan 1986,
      doi:10.1080/00207548608919741)
      ``q * eta_1 + (1 - q) * eta_2`` with ``eta_1 = e_in / N_in`` the share
      of ones inside and ``eta_2`` the share of zeros among the entries
      outside, ``q = 0.5`` by default;
    * grouping efficacy (Kumar and Chandrasekharan 1990,
      doi:10.1080/00207549008942706) ``(e - e_out) / (e + v)``: one when the
      cells hold every link and no void;
    * mean squared residue (Cheng and Church 2000): the squared residues
      ``a_ij - a_iJ - a_Ij + a_IJ`` of every cell (row, column and cell
      means) summed over all cells and divided by ``N_in``; zero for
      additive (coherent) cells;
    * bipartite modularity (Barber 2007, doi:10.1103/physreve.76.066102)
      ``Q = (1 / E) sum_ij (a_ij - k_i d_j / E) [cell_i = cell_j]`` with row
      sums ``k``, column sums ``d`` and total ``E``; for a symmetric one-mode
      matrix it equals Newman's modularity (Newman 2006,
      doi:10.1073/pnas.0601602103);
    * bond energy (McCormick et al. 1972, :func:`cocross.metrics.bond_energy`)
      of the matrix in the order.

    The weighted version measures every link in units of the mean link
    weight: a link of weight ``w`` counts ``w / w_bar`` ones, a void still
    counts one.  So ``e_in``, ``e_out`` become ``W_in / w_bar`` and
    ``W_out / w_bar``, the cell density is ``e*_in / (e*_in + v)``,
    ``eta_1 = e*_in / (e*_in + v)``, ``eta_2 = z_out / (z_out + e*_out)``
    with ``z_out`` the empty entries outside, the residues, the modularity
    and the bond energy use the weights instead of ones, and the *weighted
    grouping efficacy* is ``(W - W_out) / (W + w_bar * v)``: a heavy
    exceptional link costs more than a light one and a void costs one mean
    link.  For binary data both versions agree.

    Parameters
    ----------
    matrix_or_relation : array-like, sparse matrix, DataFrame, Relation, Schema or fitted model
        The matrix; with a :class:`Cells` result in ``row_cells`` a schema or
        model gives the relation (``relation``, default the first relation of
        the cells).
    row_cells, col_cells : array of int, list of lists of int, or Cells
        Cell label of every row and column (or the members of every cell).
        ``col_cells`` defaults to ``row_cells`` for a square (one-mode)
        matrix.  A :class:`Cells` result in ``row_cells`` gives both.
    weighted : bool, optional
        Use the weighted versions; default: weighted when the links do not
        all have the same absolute value.
    q : float, default 0.5
        Weight of ``eta_1`` in the grouping efficiency.
    relation : str, optional
        Relation name when the cells come from a :class:`Cells` result.
    row_order, col_order : array of int, optional
        Orders for the bond energy; default the orders of a :class:`Cells`
        result, otherwise the cells as runs in label order (input order
        inside, unassigned last).

    Returns
    -------
    dict
        ``weighted``, ``n_cells``, ``links``, ``links_inside``,
        ``exceptional``, ``weight``, ``weight_inside``,
        ``exceptional_weight``, ``voids``, ``density``,
        ``grouping_efficiency``, ``grouping_efficacy`` (always the
        unweighted one), ``weighted_grouping_efficacy`` (always the weighted
        one), ``msr``, ``modularity``, ``bond_energy`` and ``cells`` (a
        DataFrame with one row per cell: rows, columns, entries, links,
        weight, voids, density, msr).  ``density``, the grouping
        efficiency, ``msr``, ``modularity`` and ``bond_energy`` follow
        ``weighted``.

    References
    ----------
    Chandrasekharan, M. P. and Rajagopalan, R. (1986). An ideal seed
    non-hierarchical clustering algorithm for cellular manufacturing.
    *Int. J. Production Research* 24(2), 451-463.
    doi:10.1080/00207548608919741 (grouping efficiency).

    Kumar, C. S. and Chandrasekharan, M. P. (1990). Grouping efficacy.
    *Int. J. Production Research*. doi:10.1080/00207549008942706

    Barber, M. J. (2007). Modularity and community detection in bipartite
    networks. *Physical Review E* 76, 066102. doi:10.1103/physreve.76.066102

    Newman, M. E. J. (2006). Modularity and community structure in networks.
    *Proceedings of the National Academy of Sciences*. doi:10.1073/pnas.0601602103

    Cheng, Y. and Church, G. M. (2000). Biclustering of expression data.
    Proc. ISMB 2000, 93-103.

    Examples
    --------
    Two cells in a 3 x 4 table: rows 0-1 with columns 0-1, row 2 with
    columns 2-3.  Six links, five inside, one exceptional (row 1, column
    3), one void (row 1, column 1).

    >>> import numpy as np
    >>> a = np.array([[1, 1, 0, 0], [1, 0, 0, 1], [0, 0, 1, 1]])
    >>> r = cell_metrics(a, [0, 0, 1], [0, 0, 1, 1])
    >>> r["exceptional"], r["voids"]
    (1, 1)
    >>> round(r["grouping_efficacy"], 4)  # (6 - 1) / (6 + 1)
    0.7143
    >>> round(r["grouping_efficiency"], 4)  # 0.5 * 5/6 + 0.5 * 5/6
    0.8333
    >>> round(r["modularity"], 4)  # (5 - 18 / 6) / 6
    0.3333
    >>> r["bond_energy"]
    4.0

    A weight of 3 on the first link: W = 8, w_bar = 4/3, and the weighted
    efficacy is (8 - 1) / (8 + 4/3).

    >>> a_w = np.array([[3, 1, 0, 0], [1, 0, 0, 1], [0, 0, 1, 1]])
    >>> r = cell_metrics(a_w, [0, 0, 1], [0, 0, 1, 1])
    >>> r["weighted"], round(r["weighted_grouping_efficacy"], 4)
    (True, 0.75)
    """
    from .metrics import bond_energy

    a, rl, cl, ro, co = _metrics_inputs(matrix_or_relation, row_cells, col_cells, relation)
    n, m = a.shape
    w = np.abs(a)
    b = w > 0
    e = int(b.sum())
    tot = float(w.sum())
    if weighted is None:
        weighted = bool(e and np.ptp(w[b]) > 1e-12 * max(1.0, float(w[b].max())))
    wbar = tot / e if e else 1.0
    inside = (rl[:, None] == cl[None, :]) & (rl[:, None] >= 0)
    e_in = int((b & inside).sum())
    w_in = float(w[inside].sum())
    n_in = int(inside.sum())
    voids = n_in - e_in
    e_out, w_out = e - e_in, tot - w_in
    z_out = int((~b & ~inside).sum())
    ein_s = w_in / wbar if weighted else float(e_in)
    eout_s = w_out / wbar if weighted else float(e_out)
    eta1 = ein_s / (ein_s + voids) if ein_s + voids > 0 else 0.0
    eta2 = z_out / (z_out + eout_s) if z_out + eout_s > 0 else 0.0
    vals = (a if weighted else b.astype(float))
    xw = w if weighted else b.astype(float)
    labels = np.unique(np.concatenate([rl[rl >= 0], cl[cl >= 0]]))
    rows = []
    ssr = 0.0
    for k in labels:
        ri, cj = np.flatnonzero(rl == k), np.flatnonzero(cl == k)
        area = len(ri) * len(cj)
        sub = vals[np.ix_(ri, cj)]
        if area:
            res = sub - sub.mean(1, keepdims=True) - sub.mean(0, keepdims=True) + sub.mean()
            s_k = float((res**2).sum())
        else:
            s_k = 0.0
        ssr += s_k
        lk = int(b[np.ix_(ri, cj)].sum())
        wk = float(w[np.ix_(ri, cj)].sum())
        vk = area - lk
        ek = wk / wbar if weighted else float(lk)
        rows.append((int(k), len(ri), len(cj), area, lk, wk, vk, ek / (ek + vk) if ek + vk > 0 else 0.0,
                     s_k / area if area else 0.0))
    table = pd.DataFrame(rows, columns=["cell", "n_rows", "n_cols", "entries", "links", "weight", "voids",
                                        "density", "msr"])
    big = float(xw.sum())
    if big > 0:
        kk = int(max(rl.max(initial=-1), cl.max(initial=-1))) + 1
        rk = xw.sum(1) @ _onehot(rl, kk)
        ck = xw.sum(0) @ _onehot(cl, kk)
        modq = float((xw * inside).sum()) / big - float(rk @ ck) / big**2
    else:
        modq = 0.0
    if row_order is None:
        row_order = ro if ro is not None else np.lexsort((np.arange(n), np.where(rl < 0, np.inf, rl)))
    if col_order is None:
        col_order = co if co is not None else np.lexsort((np.arange(m), np.where(cl < 0, np.inf, cl)))
    return {
        "weighted": bool(weighted),
        "n_cells": int(len(labels)),
        "links": e,
        "links_inside": e_in,
        "exceptional": e_out,
        "weight": tot,
        "weight_inside": w_in,
        "exceptional_weight": w_out,
        "voids": int(voids),
        "density": float(eta1),
        "grouping_efficiency": float(q * eta1 + (1.0 - q) * eta2),
        "grouping_efficacy": float((e - e_out) / (e + voids)) if e + voids > 0 else 0.0,
        "weighted_grouping_efficacy": float(w_in / (tot + wbar * voids)) if tot + wbar * voids > 0 else 0.0,
        "msr": float(ssr / n_in) if n_in else 0.0,
        "modularity": modq,
        "bond_energy": float(bond_energy(xw, np.asarray(row_order, int), np.asarray(col_order, int))),
        "cells": table,
    }
