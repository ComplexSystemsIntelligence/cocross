"""The :class:`CoCross` estimator: co-ordering of many linked matrices."""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.base import BaseEstimator
from sklearn.utils.validation import check_is_fitted

from ._orders import order_to_pos
from .metrics import anchor_cost, relation_crossings, total_objective
from .order import barycenter_update, median_update, random_orders, spectral_orders, sweep_schedule
from .schema import Schema

__all__ = ["CoCross"]


def _first_seen(seq: np.ndarray) -> np.ndarray:
    """Distinct values of ``seq`` in order of first appearance."""
    _, idx = np.unique(seq, return_index=True)
    return seq[np.sort(idx)]


class CoCross(BaseEstimator):
    """Order every entity set of a schema so that all relations show blocks.

    The estimator generalises the co-crossing minimisation of Pigler,
    Fogarassy-Vathy and Abonyi (2016, doi:10.12700/aph.13.2.2016.2.12) from a star to any
    relational schema:
    sweeps of weighted barycentre (or median) updates, a joint spectral start,
    several restarts, and the best result by the weighted crossing objective.

    Parameters
    ----------
    method : {"barycenter", "median"}, default "barycenter"
        Update rule of one set.
    init : {"spectral", "random", "identity"} or dict, default "spectral"
        Start of the first run; later runs start at random.  A dict gives
        start orders by set name.
    n_init : int, default 8
        Number of runs; the best is kept.
    max_iter : int, default 30
        Maximum number of sweeps per run.
    patience : int, default 3
        Stop a run after this many sweeps without improvement.
    damping : float or "auto", default "auto"
        Weight of the current position in each update; "auto" uses 0.3 on
        cyclic or general schemas and 0 otherwise.
    relation_weighting : {"equal_mass", "inverse_size", "none"}, default "equal_mass"
        How relations of different size are balanced.
    objective : {"normalized", "weighted"}, default "normalized"
        Sum of crossing ratios or of raw weighted crossings.
    refine : {None, "adjacent", "sifting", "max"}, default None
        Local search after the sweeps (see :mod:`cocross.refine`): ``"adjacent"`` and
        ``"sifting"`` lower the total objective; ``"max"`` first sifts, then lowers the largest
        per-element crossing count without raising the total by more than 2 %.
    multilevel : bool or int, default False
        For big sets: cut every set with more than ``multilevel`` elements
        (2000 when True) into runs of its spectral order, order the coarse
        schema, expand and finish with sweeps on the full schema (see
        :func:`cocross.order.coarsen`).
    element_weights : bool, default True
        Use the element weights of the sets (:attr:`EntitySet.weights`,
        e.g. volumes or importance) when any are given: every link ``(i, j)``
        counts ``w_ij * v_i * u_j`` with ``v`` and ``u`` the element weights of
        its two sets normalised to mean 1 (unweighted sets count 1), see
        :func:`cocross.weights.apply_element_weights`.  In the barycentre
        (and median) of an element its own weight cancels, so a link to a
        heavy neighbour pulls harder; in the objective a crossing touching a
        heavy element costs more.  False reproduces the unweighted fit.
    random_state : int or None, default None
        Seed of the random restarts.

    Attributes
    ----------
    orders_ : dict of str to ndarray
        Order of every set (element indices first to last).
    positions_ : dict of str to ndarray
        Position of every element.
    crossings_ : dict of str to float
        Weighted crossings of every relation (supplementary ones included).
    crossing_ratios_ : dict of str to float
        Crossings over their random-order expectation.
    objective_ : float
        Value of the objective for the returned orders: the weighted
        crossings of the active relations (element weighted when
        ``element_weights`` applies) plus the cost of the soft anchors
        (:func:`cocross.metrics.anchor_cost`).
    history_ : list of float
        Objective after every sweep of the best run.
    n_iter_ : int
        Number of sweeps of the best run.
    schema_ : Schema
        The fitted schema.
    """

    def __init__(
        self,
        method: str = "barycenter",
        init: Any = "spectral",
        n_init: int = 8,
        max_iter: int = 30,
        patience: int = 3,
        damping: Any = "auto",
        relation_weighting: str = "equal_mass",
        objective: str = "normalized",
        refine: str | None = None,
        multilevel: bool | int = False,
        element_weights: bool = True,
        random_state: int | None = None,
    ) -> None:
        self.method = method
        self.init = init
        self.n_init = n_init
        self.max_iter = max_iter
        self.patience = patience
        self.damping = damping
        self.relation_weighting = relation_weighting
        self.objective = objective
        self.refine = refine
        self.multilevel = multilevel
        self.element_weights = element_weights
        self.random_state = random_state

    # ------------------------------------------------------------------ fit
    def _objective(self, schema: Schema, orders: dict[str, np.ndarray]) -> float:
        norm = self.objective == "normalized"
        return total_objective(schema, orders, normalized=norm) + anchor_cost(schema, orders, normalized=norm)

    def _start(self, schema: Schema, run: int, rng: np.random.Generator) -> dict[str, np.ndarray]:
        if run == 0:
            if isinstance(self.init, dict):
                base = {nm: np.arange(s.n) for nm, s in schema.sets.items()}
                base.update({k: np.asarray(v, int) for k, v in self.init.items()})
                orders = base
            elif self.init == "spectral":
                orders = spectral_orders(schema, self.relation_weighting, seed=int(rng.integers(1 << 31)))
            elif self.init == "identity":
                orders = {nm: np.arange(s.n) for nm, s in schema.sets.items()}
            else:
                orders = random_orders(schema, rng)
        else:
            orders = random_orders(schema, rng)
        for nm, a in schema.anchors.items():
            if a.fixed:
                orders[nm] = np.argsort(a.positions, kind="stable")
        return orders

    def _one_run(
        self, schema: Schema, orders: dict[str, np.ndarray]
    ) -> tuple[dict[str, np.ndarray], list[float]]:
        damping = self.damping
        if damping == "auto":
            damping = 0.3 if schema.kind() in ("cycle", "general") else 0.0
        sched = sweep_schedule(schema)
        best = {k: v.copy() for k, v in orders.items()}
        best_obj = self._objective(schema, best)
        hist = [best_obj]
        stall = 0
        for _ in range(self.max_iter):
            for nm in sched:
                if self.method == "median":
                    orders[nm] = median_update(schema, nm, orders, self.relation_weighting)
                else:
                    orders[nm] = barycenter_update(
                        schema, nm, orders, self.relation_weighting, float(damping)
                    )
            obj = self._objective(schema, orders)
            hist.append(obj)
            if obj < best_obj - 1e-12:
                best_obj = obj
                best = {k: v.copy() for k, v in orders.items()}
                stall = 0
            else:
                stall += 1
                if stall >= self.patience:
                    break
        return best, hist

    def _fit_runs(
        self, schema: Schema, rng: np.random.Generator
    ) -> tuple[dict[str, np.ndarray], float, list[float]]:
        best_orders: dict[str, np.ndarray] | None = None
        best_obj = np.inf
        best_hist: list[float] = []
        for run in range(max(int(self.n_init), 1)):
            orders, hist = self._one_run(schema, self._start(schema, run, rng))
            obj = self._objective(schema, orders)
            if best_orders is None or obj < best_obj - 1e-12:
                best_obj, best_orders, best_hist = obj, orders, hist
        assert best_orders is not None
        return best_orders, best_obj, best_hist

    def _multilevel_limit(self) -> int:
        if self.multilevel is True:
            return 2000
        if not self.multilevel:
            return 0
        return max(int(self.multilevel), 2)

    def _fit_multilevel(
        self, schema: Schema, limit: int, rng: np.random.Generator
    ) -> tuple[dict[str, np.ndarray], list[float]]:
        from .order import coarsen, expand_orders

        start = spectral_orders(schema, self.relation_weighting, seed=int(rng.integers(1 << 31)))
        for nm, a in schema.anchors.items():
            if a.fixed:
                start[nm] = np.argsort(a.positions, kind="stable")
        coarse, groups = coarsen(schema, start, max_size=limit)
        params = {
            **self.get_params(),
            "element_weights": False,
            "multilevel": False,
            "refine": None,
            "random_state": int(rng.integers(1 << 31)),
        }
        params["init"] = {nm: _first_seen(groups[nm][start[nm]]) for nm in schema.sets}
        cm = CoCross(**params).fit(coarse)
        orders = expand_orders(cm.orders_, groups, start)
        for nm, a in schema.anchors.items():
            if a.fixed:
                orders[nm] = np.argsort(a.positions, kind="stable")
        return self._one_run(schema, orders)

    def _place_supplementary(self, schema: Schema, orders: dict[str, np.ndarray]) -> None:
        """Order sets reached only through supplementary relations."""
        passive = [nm for nm in schema.sets if not schema.incident(nm)]
        if not passive:
            return
        full = schema.copy()
        full.relations = []
        for r in schema.relations:
            if r.role == "supplementary":
                full.relations.append(type(r)(**{**r.__dict__, "role": "core", "coupling": 1.0}))
            else:
                full.relations.append(r)
        for nm in passive:
            if full.incident(nm):
                orders[nm] = barycenter_update(full, nm, orders, self.relation_weighting)

    def fit(self, schema: Schema, y: Any = None) -> "CoCross":
        """Find the orders of every set of ``schema``.

        Parameters
        ----------
        schema : Schema
            Entity sets, relations, roles and anchors.
        y : ignored

        Returns
        -------
        self
        """
        if not isinstance(schema, Schema):
            raise TypeError("CoCross.fit expects a cocross.Schema")
        if self.method not in ("barycenter", "median"):
            raise ValueError("method must be 'barycenter' or 'median'")
        if self.refine not in (None, "adjacent", "sifting", "max"):
            raise ValueError("refine must be None, 'adjacent', 'sifting' or 'max'")
        if self.objective not in ("normalized", "weighted"):
            raise ValueError("objective must be 'normalized' or 'weighted'")
        if self.relation_weighting not in ("equal_mass", "inverse_size", "none"):
            raise ValueError("relation_weighting must be 'equal_mass', 'inverse_size' or 'none'")
        if not isinstance(self.init, dict) and self.init not in ("spectral", "random", "identity"):
            raise ValueError("init must be 'spectral', 'random', 'identity' or a dict of orders")
        for pname in ("n_init", "max_iter", "patience"):
            pval = getattr(self, pname)
            if not isinstance(pval, (int, np.integer)) or pval < 1:
                raise ValueError(f"{pname} must be a positive integer")
        if self.damping != "auto" and not (
            isinstance(self.damping, (int, float, np.floating)) and 0.0 <= float(self.damping) < 1.0
        ):
            raise ValueError("damping must be 'auto' or a number in [0, 1)")
        rng =np.random.default_rng(self.random_state)
        work = schema
        if self.element_weights and any(st.weights is not None for st in schema.sets.values()):
            from .weights import apply_element_weights

            work = apply_element_weights(schema, normalize=True)
        limit = self._multilevel_limit()
        if limit and any(st.n > limit for st in work.sets.values()):
            best_orders, best_hist = self._fit_multilevel(work, limit, rng)
            best_obj = self._objective(work, best_orders)
        else:
            best_orders, best_obj, best_hist = self._fit_runs(work, rng)
        if self.refine:
            from . import refine as _refine

            if self.refine == "max":
                best_orders = _refine.refine_orders(
                    work, best_orders, method="sifting", normalized=self.objective == "normalized"
                )
                best_orders = _refine.refine_orders(
                    work, best_orders, method="sifting", normalized=self.objective == "normalized",
                    objective="max",
                )
            else:
                best_orders = _refine.refine_orders(
                    work, best_orders, method=self.refine, normalized=self.objective == "normalized"
                )
            best_obj = self._objective(work, best_orders)
        self._place_supplementary(work, best_orders)
        self.schema_ = schema
        self.orders_ = best_orders
        self.positions_ = {k: order_to_pos(v) for k, v in best_orders.items()}
        self.crossings_ = {r.name: relation_crossings(r, best_orders) for r in schema.relations}
        self.crossing_ratios_ = {
            r.name: relation_crossings(r, best_orders, normalized=True) for r in schema.relations
        }
        self.objective_ = float(best_obj)
        self.history_ = best_hist
        self.n_iter_ = max(len(best_hist) - 1, 0)
        return self

    # ------------------------------------------------------------- results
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
        check_is_fitted(self)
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
        check_is_fitted(self)
        lab = self.schema_.sets[set_name].labels
        return [lab[i] for i in self.orders_[set_name]]

    def summary(self) -> str:
        """A short text report: crossings and ratios per relation.

        Returns
        -------
        str
        """
        check_is_fitted(self)
        lines = [
            f"CoCross: schema {self.schema_.kind()}, objective {self.objective_:.4f}, sweeps {self.n_iter_}"
        ]
        for r in self.schema_.relations:
            lines.append(
                f"  {r.name:<28s} {r.role:<13s} crossings {self.crossings_[r.name]:>12.1f}"
                f"  ratio {self.crossing_ratios_[r.name]:.3f}"
            )
        return "\n".join(lines)
