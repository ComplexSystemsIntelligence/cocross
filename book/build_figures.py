"""Compute every figure, table and quoted number of the book with cocross.

Usage::

    python book/build_figures.py                 # all chapters
    python book/build_figures.py ch05 ch06       # some chapters
    python book/build_figures.py ch05 -k bench   # functions of ch05 whose name contains "bench"

Each chapter has a script ``book/figs/chNN.py`` (see ``book/figs/_common.py`` for the rules).
Its functions whose names start with ``fig_``, ``num_`` or ``table_`` run in the order in
which they are defined. Figures go to ``book/figures/<name>.pdf``, generated tables to
``book/figures/<name>.tex`` and the numbers of the chapter to
``book/figures/numbers/chNN.json``; ``book/build_numbers.py`` turns all of them into the
``\\cx{key}`` macros. A function that fails is reported and skipped, so the book still
compiles (a missing number prints as ``??key``).
"""

from __future__ import annotations

import importlib.util
import inspect
import pathlib
import sys
import time
import traceback

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "figs"))
import _common  # noqa: E402

PREFIXES = ("fig_", "num_", "table_")


def chapter_functions(module) -> list:
    funcs = [f for name, f in inspect.getmembers(module, inspect.isfunction)
             if name.startswith(PREFIXES) and f.__module__ == module.__name__]
    return sorted(funcs, key=lambda f: inspect.getsourcelines(f)[1])


def run_chapter(path: pathlib.Path, pattern: str | None) -> list[str]:
    chapter = path.stem
    spec = importlib.util.spec_from_file_location(f"figs_{chapter}", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    _common.NUMBERS.open(chapter)
    failed = []
    for f in chapter_functions(module):
        if pattern and pattern not in f.__name__:
            continue
        t = time.perf_counter()
        try:
            f()
            print(f"{chapter}.{f.__name__}: {time.perf_counter() - t:.1f} s")
        except Exception:
            failed.append(f"{chapter}.{f.__name__}")
            print(f"{chapter}.{f.__name__}: FAILED")
            traceback.print_exc(limit=4)
        _common.NUMBERS.write()
        _common.plt.close("all")
    return failed


if __name__ == "__main__":
    args = sys.argv[1:]
    pattern = None
    if "-k" in args:
        i = args.index("-k")
        pattern = args[i + 1]
        args = args[:i] + args[i + 2:]
    scripts = sorted((HERE / "figs").glob("ch[0-9][0-9].py"))
    if args:
        scripts = [s for s in scripts if s.stem in args]
    failed: list[str] = []
    for s in scripts:
        failed += run_chapter(s, pattern)
    n = sum(len(__import__("json").loads(p.read_text())) for p in _common.NUMDIR.glob("ch*.json"))
    print(f"{n} numbers in {len(list(_common.NUMDIR.glob('ch*.json')))} chapters; failed: {failed}")
