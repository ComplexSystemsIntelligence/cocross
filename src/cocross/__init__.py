"""cocross: co-ordering many linked matrices by crossing minimisation.

Entity sets (machines, parts, criteria, ...) and the weighted relations
between them form a relational schema: a star, a chain, a cycle or any graph.
:class:`CoCross` orders every set at once so that every relation shows its
block structure; the orders can then be cut into cells, read as rankings,
interpreted as the conflicts of a decision problem, and drawn.

Core
    :class:`Schema`, :class:`CoCross`.
Algorithms
    :mod:`cocross.order`, :mod:`cocross.seriate` (one table), :mod:`cocross.refine` (local search),
    :mod:`cocross.exact` (one-sided optimum), :mod:`cocross.weights`,
    :mod:`cocross.context`, :mod:`cocross.dynamic`.
Measures
    :mod:`cocross.metrics`.
Analysis and output (imported on first use)
    :mod:`cocross.cells`, :mod:`cocross.rank`, :mod:`cocross.mcdm`,
    :mod:`cocross.anomaly`, :mod:`cocross.datasets`, :mod:`cocross.io`,
    :mod:`cocross.viz` (needs matplotlib).
"""

from __future__ import annotations

import importlib
import importlib.util
from typing import Any

from . import context, dynamic, exact, metrics, order, refine, seriate, weights
from ._orders import order_to_pos, pos_to_order
from .context import add_derived, contextual_orders, derived_relation, tension
from .dynamic import fit_sequence, insert_elements, temporal_drift
from .estimator import CoCross
from .exact import crossing_matrix, one_sided_exact
from .metrics import (
    bandwidth,
    bond_energy,
    crossing_ratio,
    crossings,
    expected_crossings,
    grouping_efficacy,
    kendall_distance,
    morans_i,
    msr,
    per_element_crossings,
    q_measure,
    stability,
    total_objective,
)
from .refine import refine_orders
from .schema import Anchor, EntitySet, Relation, Schema
from .weights import apply_transform, sample_weights, transform_matrix

__version__ = "1.0"

# submodules loaded on first access (they may pull in optional dependencies)
_LAZY_MODULES = ("cells", "rank", "mcdm", "anomaly", "datasets", "io", "viz")
# flat names served from lazily loaded submodules
_LAZY_NAMES = {
    "Cells": "cells",
    "segment": "cells",
    "joint_segment": "cells",
    "consensus": "rank",
    "oriented": "rank",
    "rank_intervals": "rank",
    "srd": "rank",
    "conflict_matrix": "mcdm",
    "promethee_vs_crossing": "mcdm",
    "link_scores": "anomaly",
    "structure_test": "anomaly",
    "make_star": "datasets",
    "make_chain": "datasets",
    "make_cycle": "datasets",
    "make_dsm": "datasets",
    "cell_metrics": "cells",
    "cohesive_order": "cells",
    "aggregate": "rank",
    "topsis": "mcdm",
    "davis_southern_women": "datasets",
    "les_miserables": "datasets",
    "product_knowledge_graph": "datasets",
    "bipartite_pattern": "datasets",
    "make_multipartite": "datasets",
    "from_triples": "io",
}


def _available(module: str) -> bool:
    if importlib.util.find_spec(f"{__name__}.{module}") is None:
        return False
    if module == "viz":
        return importlib.util.find_spec("matplotlib") is not None
    return True


def __getattr__(name: str) -> Any:
    if name in _LAZY_MODULES:
        if not _available(name):
            raise AttributeError(f"{__name__}.{name} is unavailable (missing optional dependency?)")
        mod = importlib.import_module(f"{__name__}.{name}")
        globals()[name] = mod
        return mod
    if name in _LAZY_NAMES:
        mod = __getattr__(_LAZY_NAMES[name])
        value = getattr(mod, name)
        globals()[name] = value
        return value
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))


__all__ = [
    "__version__",
    # core
    "Schema",
    "EntitySet",
    "Relation",
    "Anchor",
    "CoCross",
    "order_to_pos",
    "pos_to_order",
    # measures
    "crossings",
    "expected_crossings",
    "crossing_ratio",
    "total_objective",
    "q_measure",
    "grouping_efficacy",
    "morans_i",
    "bandwidth",
    "bond_energy",
    "per_element_crossings",
    "msr",
    "kendall_distance",
    "stability",
    # algorithms
    "seriate",
    "refine_orders",
    "crossing_matrix",
    "one_sided_exact",
    "transform_matrix",
    "apply_transform",
    "sample_weights",
    "contextual_orders",
    "tension",
    "derived_relation",
    "add_derived",
    "fit_sequence",
    "temporal_drift",
    "insert_elements",
    # submodules
    "metrics",
    "order",
    "refine",
    "exact",
    "weights",
    "context",
    "dynamic",
]
__all__ += [m for m in _LAZY_MODULES if _available(m)]
__all__ += [k for k, m in _LAZY_NAMES.items() if _available(m)]
