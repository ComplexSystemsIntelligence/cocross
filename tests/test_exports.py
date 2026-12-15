"""Every module of cocross declares its public names in ``__all__``.

For each module in ``src/cocross`` and ``src/cocross/viz``:

* every name in ``__all__`` exists in the module;
* every public class and function defined in the module (not imported into it) is
  listed in ``__all__``;
* ``__all__`` has no duplicates.

Modules that do not exist yet are skipped, so the test can run while the package grows.
"""

from __future__ import annotations

import importlib
import inspect
import pathlib

import pytest

import cocross

SRC = pathlib.Path(cocross.__file__).resolve().parent
EXPECTED = [
    "schema", "estimator", "order", "metrics", "refine", "exact", "weights", "context", "dynamic", "seriate",
    "cells", "rank", "mcdm", "anomaly", "datasets", "io", "viz",
]


def module_names() -> list[str]:
    """Dotted names of every public module of the package (private ``_x.py`` excluded)."""
    names = ["cocross"]
    for path in sorted(SRC.glob("*.py")):
        if not path.stem.startswith("_"):
            names.append(f"cocross.{path.stem}")
    viz = SRC / "viz"
    if (viz / "__init__.py").exists():
        names.append("cocross.viz")
        for path in sorted(viz.glob("*.py")):
            if not path.stem.startswith("_"):
                names.append(f"cocross.viz.{path.stem}")
    for short in EXPECTED:  # planned modules appear as skipped tests until they exist
        full = f"cocross.{short}"
        if full not in names:
            names.append(full)
    return names


def load(name: str):
    exists = (SRC / f"{name.split('.', 1)[1].replace('.', '/')}.py").exists() if "." in name else True
    if name == "cocross.viz":
        exists = (SRC / "viz" / "__init__.py").exists()
    if not exists:
        pytest.skip(f"{name} does not exist yet")
    return importlib.import_module(name)


def defined_here(module) -> list[str]:
    """Public classes and functions whose home is this module."""
    out = []
    for key, value in vars(module).items():
        if key.startswith("_"):
            continue
        is_definition = inspect.isclass(value) or inspect.isfunction(value)
        if is_definition and getattr(value, "__module__", None) == module.__name__:
            out.append(key)
    return out


@pytest.mark.parametrize("name", module_names())
def test_all_is_declared(name):
    module = load(name)
    assert hasattr(module, "__all__"), f"{name} has no __all__"
    assert all(isinstance(key, str) for key in module.__all__)


@pytest.mark.parametrize("name", module_names())
def test_names_in_all_exist(name):
    module = load(name)
    missing = [key for key in getattr(module, "__all__", []) if not hasattr(module, key)]
    assert not missing, f"{name}.__all__ lists names that do not exist: {missing}"


@pytest.mark.parametrize("name", module_names())
def test_all_has_no_duplicates(name):
    module = load(name)
    names = list(getattr(module, "__all__", []))
    duplicates = sorted({key for key in names if names.count(key) > 1})
    assert not duplicates, f"{name}.__all__ repeats {duplicates}"


@pytest.mark.parametrize("name", module_names())
def test_public_definitions_are_exported(name):
    module = load(name)
    exported = set(getattr(module, "__all__", []))
    unlisted = sorted(set(defined_here(module)) - exported)
    assert not unlisted, f"{name} defines public names missing from __all__: {unlisted}"


def test_top_level_exports_core_api():
    for key in ("Schema", "CoCross", "crossings", "expected_crossings", "crossing_ratio", "__version__"):
        assert key in cocross.__all__
    assert cocross.__version__ == "1.0"
