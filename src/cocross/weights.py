"""Weight transforms, signed helpers and resampling of uncertain weights.

Heavy-tailed weights let one or two links decide an order, so a relation can
be rescaled before the fit: ``log1p``, ranks, thresholding to a binary
pattern, row or column normalisation, or the chi-square scaling of
correspondence analysis (iterating the weighted barycentre without rank
normalisation is reciprocal averaging, Hill 1973, doi:10.2307/2258931).  Transforms keep the sign
of every entry so signed relations stay signed.

Uncertain weights are handled by resampling: :func:`sample_weights` returns
perturbed copies of a schema (bootstrap of links, multiplicative lognormal
noise, intervals, triangular fuzzy numbers through random alpha-cuts); fitting
each copy gives an ensemble of orders, rank intervals and a stability index.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING, Any, Mapping, Sequence

import numpy as np
import scipy.sparse as sp

if TYPE_CHECKING:  # pragma: no cover
    from .schema import Schema

__all__ = [
    "TRANSFORMS",
    "transform_matrix",
    "apply_transform",
    "apply_element_weights",
    "split_signed",
    "to_signed",
    "negative_share",
    "alpha_cut",
    "sample_weights",
]

TRANSFORMS = ("none", "log1p", "sqrt", "rank", "binary", "row", "col", "chi2", "residual")


def _sparse(matrix: Any) -> sp.csr_matrix:
    if sp.issparse(matrix):
        m = sp.csr_matrix(matrix, dtype=float, copy=True)
    else:
        m = sp.csr_matrix(np.nan_to_num(np.asarray(matrix, dtype=float)))
    m.eliminate_zeros()
    return m


def transform_matrix(matrix: Any, how: str = "log1p", threshold: float | None = None) -> Any:
    """Rescale the weights of one matrix, keeping signs.

    Parameters
    ----------
    matrix : array-like or sparse matrix
        Link weights.  The output has the same kind (dense or sparse).
    how : str, default "log1p"
        ``"none"``; ``"log1p"`` (``sign * log(1 + |w|)``); ``"sqrt"``;
        ``"rank"`` (rank of ``|w|`` among the links, scaled to ``(0, 1]``);
        ``"binary"`` (``sign(w)``); ``"row"`` / ``"col"`` (divide by the
        absolute row / column sums); ``"chi2"`` (``w / sqrt(r_i c_j)``
        rescaled to the original total, the correspondence-analysis
        scaling); ``"residual"`` (standardised chi-square residuals
        ``(p_ij - r_i c_j) / sqrt(r_i c_j)``, a dense signed matrix).
    threshold : float, optional
        Entries with ``|w| <= threshold`` are dropped first.

    Returns
    -------
    ndarray or scipy.sparse.csr_matrix

    Examples
    --------
    >>> transform_matrix(np.array([[0.0, 3.0], [-1.0, 0.0]]), "binary")
    array([[ 0.,  1.],
           [-1.,  0.]])
    """
    if how not in TRANSFORMS:
        raise ValueError(f"how must be one of {TRANSFORMS}")
    dense_in = not sp.issparse(matrix)
    m = _sparse(matrix)
    if threshold is not None:
        m.data[np.abs(m.data) <= threshold] = 0.0
        m.eliminate_zeros()
    a, s = np.abs(m.data), np.sign(m.data)
    if how == "log1p":
        m.data = s * np.log1p(a)
    elif how == "sqrt":
        m.data = s * np.sqrt(a)
    elif how == "rank":
        if len(a):
            from scipy.stats import rankdata

            m.data = s * rankdata(a) / len(a)
    elif how == "binary":
        m.data = s.astype(float)
    elif how in ("row", "col", "chi2"):
        absm = abs(m)
        r = np.asarray(absm.sum(axis=1)).ravel()
        c = np.asarray(absm.sum(axis=0)).ravel()
        coo = m.tocoo()
        if how == "row":
            div = r[coo.row]
        elif how == "col":
            div = c[coo.col]
        else:
            div = np.sqrt(r[coo.row] * c[coo.col])
        data = coo.data / np.where(div > 0, div, 1.0)
        if how == "chi2" and np.abs(data).sum() > 0:
            data *= a.sum() / np.abs(data).sum()
        m = sp.csr_matrix((data, (coo.row, coo.col)), shape=m.shape)
    elif how == "residual":
        p = np.abs(m.toarray())
        tot = p.sum()
        if tot <= 0:
            return np.zeros(m.shape) if dense_in else m
        p = p / tot
        r = p.sum(axis=1, keepdims=True)
        c = p.sum(axis=0, keepdims=True)
        e = r * c
        res = np.where(e > 0, (p - e) / np.sqrt(np.where(e > 0, e, 1.0)), 0.0)
        return res if dense_in else sp.csr_matrix(res)
    m.eliminate_zeros()
    return m.toarray() if dense_in else m


def apply_transform(
    schema: "Schema",
    how: str = "log1p",
    relations: Sequence[str] | None = None,
    threshold: float | None = None,
) -> "Schema":
    """A copy of a schema with transformed relation weights.

    Parameters
    ----------
    schema : Schema
    how : str, default "log1p"
        See :func:`transform_matrix`.
    relations : list of str, optional
        Relations to transform (all by default).
    threshold : float, optional

    Returns
    -------
    Schema
        New schema; sets and anchors are shared, matrices are new.
    """
    out = schema.copy()
    out.relations = []
    for r in schema.relations:
        if relations is None or r.name in relations:
            mat = sp.csr_matrix(transform_matrix(r.matrix, how, threshold))
            signed = r.signed or bool(mat.nnz and mat.data.min() < 0)
            out.relations.append(replace(r, matrix=mat, signed=signed))
        else:
            out.relations.append(r)
    return out


def apply_element_weights(
    schema: "Schema",
    sets: Sequence[str] | None = None,
    power: float = 1.0,
    normalize: bool = False,
) -> "Schema":
    """A copy of a schema whose link weights carry the element weights.

    Every link ``(i, j)`` of a relation between sets with element weights
    ``v`` and ``u`` gets the weight ``w_ij * v_i**power * u_j**power``.  A heavy
    element then pulls its neighbours harder in the barycentre updates (its
    own weight cancels from its own barycentre) and every crossing that
    touches it costs more.  Sets without weights count as unit weights.

    Parameters
    ----------
    schema : Schema
    sets : list of str, optional
        Sets whose weights are used (all weighted sets by default).
    power : float, default 1.0
        Exponent of the element weights (0.5 splits the effect between the
        two ends of a link).
    normalize : bool, default False
        Divide the (powered) weights of every set by their mean, so the
        total link mass stays comparable; this is what
        ``CoCross(element_weights=True)`` uses.

    Returns
    -------
    Schema
    """

    def factor(name: str) -> np.ndarray | None:
        es = schema.sets[name]
        if es.weights is None or (sets is not None and name not in sets):
            return None
        w = np.asarray(es.weights, float)
        if (w < 0).any():
            raise ValueError(f"element weights of {name!r} must be non-negative")
        w = w**power
        if normalize:
            mean = float(w.mean()) if w.size else 0.0
            w = w / mean if mean > 0 else np.ones_like(w)
        return w

    out = schema.copy()
    out.relations = []
    for r in schema.relations:
        fr, fc = factor(r.source), factor(r.target)
        if fr is None and fc is None:
            out.relations.append(r)
            continue
        m = sp.csr_matrix(r.matrix, dtype=float)
        if fr is not None:
            m = sp.diags(fr) @ m
        if fc is not None:
            m = m @ sp.diags(fc)
        m = sp.csr_matrix(m)
        m.eliminate_zeros()
        out.relations.append(replace(r, matrix=m))
    return out


# --------------------------------------------------------------------------- signed helpers
def split_signed(matrix: Any) -> tuple[sp.csr_matrix, sp.csr_matrix]:
    """Split a signed matrix into its attractive and repulsive parts.

    Parameters
    ----------
    matrix : array-like or sparse
        Signed link weights.

    Returns
    -------
    positive, negative : scipy.sparse.csr_matrix
        Both non-negative; ``matrix = positive - negative``.
    """
    m = _sparse(matrix)
    pos, neg = m.copy(), m.copy()
    pos.data = np.clip(pos.data, 0, None)
    neg.data = np.clip(-neg.data, 0, None)
    pos.eliminate_zeros()
    neg.eliminate_zeros()
    return pos, neg


def to_signed(matrix: Any, center: str = "row", scale: bool = False) -> np.ndarray:
    """Turn a non-negative matrix into a signed one by centring.

    Above-average entries become attractive, below-average ones repulsive.

    Parameters
    ----------
    matrix : array-like or sparse
    center : {"row", "col", "both", "global"}, default "row"
        Subtract row means, column means, both (double centring) or the
        grand mean.
    scale : bool, default False
        Divide by the standard deviation of the centred values.

    Returns
    -------
    ndarray
    """
    a = matrix.toarray() if sp.issparse(matrix) else np.asarray(matrix, float)
    a = np.nan_to_num(a.astype(float))
    if center == "row":
        z = a - a.mean(axis=1, keepdims=True)
    elif center == "col":
        z = a - a.mean(axis=0, keepdims=True)
    elif center == "both":
        z = a - a.mean(axis=1, keepdims=True) - a.mean(axis=0, keepdims=True) + a.mean()
    elif center == "global":
        z = a - a.mean()
    else:
        raise ValueError("center must be 'row', 'col', 'both' or 'global'")
    if scale:
        sd = z.std()
        if sd > 0:
            z = z / sd
    return z


def negative_share(matrix: Any) -> float:
    """Share of the absolute weight carried by negative links.

    Parameters
    ----------
    matrix : array-like or sparse
        Signed link weights.

    Returns
    -------
    float
        In ``[0, 1]``.
    """
    m = _sparse(matrix)
    tot = np.abs(m.data).sum()
    return float(np.clip(-m.data, 0, None).sum() / tot) if tot > 0 else 0.0


# --------------------------------------------------------------------------- uncertainty
def alpha_cut(low: Any, mode: Any, high: Any, alpha: float) -> tuple[np.ndarray, np.ndarray]:
    """Alpha-cut of triangular fuzzy numbers ``(low, mode, high)``.

    Parameters
    ----------
    low, mode, high : array-like
        The three points of every triangular number.
    alpha : float
        Membership level in ``[0, 1]``.

    Returns
    -------
    lower, upper : ndarray
        ``low + alpha (mode - low)`` and ``high - alpha (high - mode)``.
    """
    lo, md, hi = (np.asarray(v, float) for v in (low, mode, high))
    if not 0 <= alpha <= 1:
        raise ValueError("alpha must be in [0, 1]")
    return lo + alpha * (md - lo), hi - alpha * (hi - md)


def _entries(matrix: Any, rows: np.ndarray, cols: np.ndarray) -> np.ndarray:
    if sp.issparse(matrix):
        return np.asarray(sp.csr_matrix(matrix, dtype=float)[rows, cols]).ravel()
    return np.asarray(matrix, float)[rows, cols]


def _perturb(
    m: sp.csr_matrix,
    how: str,
    scale: float,
    rng: np.random.Generator,
    bounds: tuple[Any, Any] | None,
) -> sp.csr_matrix:
    out = m.copy()
    k = out.nnz
    if k == 0:
        return out
    if how == "bootstrap":
        counts = rng.multinomial(k, np.full(k, 1.0 / k))
        out.data = out.data * counts
    elif how == "lognormal":
        out.data = out.data * np.exp(scale * rng.standard_normal(k) - 0.5 * scale**2)
    elif how in ("interval", "fuzzy"):
        if bounds is not None:
            coo = out.tocoo()
            lo, hi = (_entries(b, coo.row, coo.col) for b in bounds)
            mode = out.data
        else:
            mode = out.data
            lo = mode * (1.0 - scale)
            hi = mode * (1.0 + scale)
        lo, hi = np.minimum(lo, hi), np.maximum(lo, hi)
        if how == "fuzzy":
            alpha = rng.random()
            mode_c = np.clip(mode, lo, hi)
            lo, hi = lo + alpha * (mode_c - lo), hi - alpha * (hi - mode_c)
        out.data = lo + rng.random(k) * (hi - lo)
    else:
        raise ValueError("how must be 'bootstrap', 'lognormal', 'interval' or 'fuzzy'")
    out.eliminate_zeros()
    return out


def sample_weights(
    schema: "Schema",
    n: int = 20,
    scale: float = 0.3,
    how: str = "lognormal",
    rng: Any = None,
    relations: Sequence[str] | None = None,
    bounds: Mapping[str, tuple[Any, Any]] | None = None,
) -> list["Schema"]:
    """Perturbed copies of a schema for uncertainty analysis.

    Parameters
    ----------
    schema : Schema
    n : int, default 20
        Number of copies.
    scale : float, default 0.3
        Noise level: the log-standard deviation for ``"lognormal"`` (mean
        preserving), the relative half-width for ``"interval"`` and
        ``"fuzzy"`` when no ``bounds`` are given; unused by the bootstrap.
    how : {"lognormal", "bootstrap", "interval", "fuzzy"}, default "lognormal"
        ``"bootstrap"`` resamples the links of every relation with
        replacement (a link drawn k times gets k times its weight; links not
        drawn vanish).  ``"interval"`` draws every weight uniformly from its
        interval.  ``"fuzzy"`` treats every weight as a triangular fuzzy number
        (bounds and the observed weight as the mode), draws an alpha level per
        copy and samples uniformly within the alpha-cut.
    rng : int, numpy Generator or None
        Seed or generator.
    relations : list of str, optional
        Relations to perturb (all by default).
    bounds : dict of str to (low, high), optional
        Interval or fuzzy support per relation name (matrices of the
        relation's shape).

    Returns
    -------
    list of Schema

    Examples
    --------
    >>> import numpy as np
    >>> from cocross import Schema
    >>> s = Schema()
    >>> _ = s.add_relation("a", "b", np.ones((3, 3)))
    >>> len(sample_weights(s, n=4, rng=0))
    4
    """
    gen = rng if isinstance(rng, np.random.Generator) else np.random.default_rng(rng)
    out = []
    for _ in range(int(n)):
        s = schema.copy()
        s.relations = []
        for r in schema.relations:
            if relations is None or r.name in relations:
                b = None if bounds is None else bounds.get(r.name)
                s.relations.append(replace(r, matrix=_perturb(r.matrix, how, scale, gen, b)))
            else:
                s.relations.append(r)
        out.append(s)
    return out
