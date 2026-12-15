"""Helpers of the sphinx-gallery configuration, importable so that Sphinx can cache the settings."""

from __future__ import annotations


def reset_argv(gallery_conf, script_vars):
    """Run every example with ``--plot``, so that it draws its figures."""
    return ["--plot"]
