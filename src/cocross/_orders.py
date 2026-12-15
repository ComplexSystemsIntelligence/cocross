"""Small helpers for orders and positions (internal)."""

from __future__ import annotations

import numpy as np

__all__ = ["order_to_pos", "pos_to_order", "scaled_positions", "rank_sort"]


def order_to_pos(order: np.ndarray) -> np.ndarray:
    """Position of every element: ``pos[order[k]] = k``.

    Parameters
    ----------
    order : array of int
        Element indices, first to last.

    Returns
    -------
    ndarray of int
        ``pos[i]`` is the position of element ``i``.
    """
    order = np.asarray(order, int)
    pos = np.empty_like(order)
    pos[order] = np.arange(len(order))
    return pos


def pos_to_order(pos: np.ndarray) -> np.ndarray:
    """Order (element indices first to last) from integer positions.

    Parameters
    ----------
    pos : array of int
        Position of every element.

    Returns
    -------
    ndarray of int
        Element indices, first to last.
    """
    return np.argsort(np.asarray(pos), kind="stable")


def scaled_positions(order: np.ndarray) -> np.ndarray:
    """Positions scaled to ``[0, 1]`` so sets of different size compare."""
    n = len(order)
    return order_to_pos(order).astype(float) / max(n - 1, 1)


def rank_sort(values: np.ndarray, tie: np.ndarray) -> np.ndarray:
    """Order by ``values``; ties broken by ``tie`` (the previous positions)."""
    return np.lexsort((np.asarray(tie, float), np.asarray(values, float)))
