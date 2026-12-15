"""Views of co-ordered matrices: static figures and interactive HTML.

The static views (:mod:`cocross.viz.static`) need matplotlib
(``pip install cocross[plot]``); they are imported lazily, so ``import
cocross`` never needs it.  :func:`to_html` writes a self-contained page
(inline SVG and plain JavaScript, no network access) and needs nothing
beyond numpy.

Every view takes a fitted :class:`~cocross.CoCross` model or the plain
pieces (a schema and a dict of orders) and returns a matplotlib Figure, or
the written path for :func:`to_html`.  ``theme="pe"`` switches to the colours
of the University of Pannonia.
"""

from __future__ import annotations

from ._style import DEFAULT, PE, Theme, get_theme
from .html import to_html
from .layered import alluvial, bipartite, bipartite_compare, multipartite, sweep_steps
from .static import (
    aggregated,
    before_after,
    block_matrix,
    caption,
    chain,
    component_maps,
    component_order,
    conflict_map,
    convergence,
    heatmap,
    mosaic,
    parallel_lists,
    radial,
    rank_bump,
    rank_intervals,
    schema_graph,
    show_captions,
    small_multiples,
    srd,
    star,
)

__all__ = [
    "bipartite",
    "bipartite_compare",
    "sweep_steps",
    "heatmap",
    "block_matrix",
    "multipartite",
    "alluvial",
    "mosaic",
    "chain",
    "star",
    "parallel_lists",
    "radial",
    "schema_graph",
    "convergence",
    "before_after",
    "rank_bump",
    "rank_intervals",
    "conflict_map",
    "component_maps",
    "component_order",
    "srd",
    "small_multiples",
    "aggregated",
    "to_html",
    "caption",
    "show_captions",
    "Theme",
    "DEFAULT",
    "PE",
    "get_theme",
]
