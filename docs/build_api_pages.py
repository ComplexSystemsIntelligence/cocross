"""Generate docs/api/*.rst (autosummary stubs) from the public API of every module.

Usage::

    python docs/build_api_pages.py

Modules that do not exist (yet) or fail to import are skipped with a message. For every
documented name a note on the book is written to ``docs/api/book_links``; it is filled
from ``book/crossref.json`` (written by ``book/build_crossref.py``) when that file exists
and is empty otherwise, so that the pages build with or without the book.
"""

from __future__ import annotations

import importlib
import inspect
import json
import pathlib
import pkgutil
import re
import sys
import traceback

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
ROOT = HERE / "api"
BOOK = REPO / "book"
PDF = "cocross-book.pdf"
sys.path.insert(0, str(REPO / "src"))

SECTIONS = [
    ("cocross.schema", "Schemas",
     "Entity sets, relations and anchors: the input of every method. A relation is two-mode or one-mode, "
     "weighted or signed, and plays the role of a core, a context or a supplementary table. A schema can be "
     "laid out as one structured block matrix or drawn as a multipartite graph."),
    ("cocross.estimator", "Co-ordering",
     "The :class:`~cocross.estimator.CoCross` estimator: one order per entity set so that every relation "
     "shows its blocks."),
    ("cocross.seriate", "Ordering a single table",
     "Fifteen ways to order one two-mode or one-mode table: crossing minimisation (barycentre, median, "
     "insertion, local search, exact, annealing), spectral and correspondence orders, and neighbour-similarity "
     "methods (rank order clustering, bond energy, optimal leaf ordering), with a side-by-side comparison."),
    ("cocross.order", "Update rules and starts",
     "Barycentre and median updates of one set, the joint spectral start and its coordinates, random starts "
     "and the sweep schedule of a schema."),
    ("cocross.metrics", "Crossings and measures",
     "Weighted and signed crossing counts, their expectation under random orders, the crossing ratio, the "
     "objective of a schema, and measures of block structure and of the distance between orders."),
    ("cocross.refine", "Local refinement",
     "Adjacent exchange and sifting on the total objective, and the crossings of every element."),
    ("cocross.exact", "Exact one-sided ordering",
     "One-sided crossing minimisation as a linear ordering problem, solved exactly for small sets."),
    ("cocross.weights", "Weights, signs and uncertainty",
     "Transforms of the link weights, signed helpers and resampled weights."),
    ("cocross.context", "Context and derived relations",
     "Contextual orders tied to a consensus order, the tension of each relation, and relations derived "
     "through a chain of sets."),
    ("cocross.dynamic", "Orders over time",
     "Stable orders over a sequence of schemas, temporal drift and incremental placement of new elements."),
    ("cocross.cells", "Cells",
     "Optimal segmentation of an order into cells, measures of the cells, capacity limits, Pareto fronts, "
     "joint segmentation, and co-ordering that keeps given groups whole."),
    ("cocross.rank", "Rankings",
     "Orientation, Kemeny refinement, consensus, rank aggregation by six methods and their comparison, rank "
     "intervals, leagues, SerialRank and the sum of ranking differences."),
    ("cocross.mcdm", "Decisions",
     "Decision chains, AHP with its consistency ratio, ANP, QFD and DEMATEL as schemas; PROMETHEE and TOPSIS; "
     "the crossing-optimal ranking; the conflict matrix of the criteria."),
    ("cocross.anomaly", "Anomalies and tests",
     "The crossing contribution of every link and a permutation test of block structure."),
    ("cocross.viz", "Views",
     "Static views drawn with matplotlib (install ``cocross[plot]``): two-layer drawings, heatmaps, block "
     "matrices, multipartite and alluvial drawings, mosaics, chains, stars, rank and decision views, "
     "captions and themes; and self-contained interactive HTML."),
    ("cocross.datasets", "Data sets",
     "Real data sets (the Southern Women, Les Mis\u00e9rables, a product knowledge graph), the instances of "
     "the case studies, and generators with planted structure for every pattern and schema type."),
    ("cocross.io", "Input and output",
     "RDF triples and Turtle files, Excel, NetworkX, GraphML, OCEL and incidence formats."),
]
# modules that are not listed above are documented after them with this text
GENERIC = "Public classes and functions of the module."


# what each chapter covers, for the table of contents on the book page
BLURBS = {
    1: "why an order reveals structure, a table as a drawing, the barycentre, cells, the Southern Women",
    2: "tables as graphs, entity sets and relations in code, labelled graphs, RDF knowledge graphs, roles",
    3: "kinds of bipartite graphs, one-mode tables, three drawings of a multipartite graph, block matrices",
    4: "counting crossings, weights and signs, the linear ordering problem, barycentric coordinates, energy",
    5: "the one-sided problem, alternation, fifteen seriation methods, weighting a table, which method when",
    6: "the star algorithm by hand, any schema, starts and restarts, refinement, targeted co-ordering, modules",
    7: "relation weights, transforms and correspondence analysis, the mirror rule, element and uncertain weights",
    8: "context and supplementary tables, anchors, contextual orders, derived relations, time, new elements",
    9: "cells and their measures, exact cuts, the number of cells, joint cuts, capacity, tool switching",
    10: "Borda, Copeland, Kemeny and SerialRank, crossings as disagreements, rank intervals, leagues, SRD",
    11: "AHP, ANP, DEMATEL, PROMETHEE, TOPSIS and QFD as linked tables; crossings as trade-offs",
    12: "two-layer, matrix and multipartite views, diagnostics, rankings, component maps, interactive pages",
    13: "links and elements that do not fit, planted exceptions, a permutation test of structure",
    14: "tool magazines, requirements traceability, a university ranking, an RDF product graph, Les "
        "Mis\u00e9rables, a signed interaction table, suppliers over time",
    15: "optimality gaps, planted schemas, single-table methods side by side, scale, limits, software design",
}


def kind(obj: object) -> str:
    if inspect.isclass(obj):
        return "class"
    return "function" if callable(obj) else "data"


def public_names(mod) -> list[str]:
    """Names of ``__all__`` that exist, or the classes and functions defined in the module."""
    names = getattr(mod, "__all__", None)
    if names is None:
        names = [k for k, v in vars(mod).items() if not k.startswith("_")
                 and (inspect.isclass(v) or inspect.isfunction(v)) and getattr(v, "__module__", "") == mod.__name__]
    return [n for n in names if hasattr(mod, n) and not n.startswith("_")]


def load_book() -> tuple[dict, dict]:
    """Chapters and cross references of the book, or empty dictionaries."""
    try:
        chapters = {int(c["n"]): c for c in json.loads((BOOK / "chapters.json").read_text(encoding="utf-8"))}
    except (OSError, ValueError, KeyError, TypeError):
        chapters = {}
    try:
        xref = json.loads((BOOK / "crossref.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        xref = {}
    return chapters, xref


def book_note(name: str, chapters: dict, xref: dict) -> str:
    """The 'In the book' note of one API page (empty when the book says nothing about the name)."""
    entry = xref.get(name)
    if not entry or not chapters:
        return ""
    up = "../../"

    def link(n: int, text: str | None = None) -> str:
        chapter = chapters.get(n)
        label = text or (f"Chapter {n}, {chapter['title']}" if chapter else f"Chapter {n}")
        return f"`{label} <{up}book/{chapter['web']}>`__" if chapter and chapter.get("web") else label

    parts = []
    if entry.get("chapter") is not None:
        text = f"Explained in {link(entry['chapter'])}"
        others = [n for n in entry.get("chapters", []) if n != entry["chapter"]]
        if others:
            text += "; also used in " + ", ".join(link(n, f"Chapter {n}") for n in others)
        parts.append(text + ".")
    elif entry.get("appendix") is not None:
        parts.append(f"Described in Appendix {entry['appendix']} of the `book <{up}book/index.html>`__.")
    if entry.get("worked"):
        refs = ", ".join(f":ref:`sphx_glr_auto_examples_book_{stem}.py`" for stem in entry["worked"])
        parts.append(f"Worked examples with parameter studies: {refs}.")
    if not parts:
        return ""
    parts.append(f"All parameters are tabulated in Appendix D, *Parameter reference*, of the `PDF <{up}{PDF}>`__.")
    return ".. admonition:: In the book\n   :class: seealso\n\n   " + " ".join(parts) + "\n"


def book_parts() -> dict[int, str]:
    """The part of the book that holds each chapter, read from the ``\\part`` lines of book/main.tex."""
    try:
        text = (BOOK / "main.tex").read_text(encoding="utf-8")
    except OSError:
        return {}
    parts, current = {}, None
    for line in text.splitlines():
        line = line.split("%", 1)[0]
        if m := re.search(r"\\part\{([^}]*)\}", line):
            current = m.group(1)
        elif "\\appendix" in line or "\\backmatter" in line:
            current = None
        elif (m := re.search(r"\\input\{chapters/(\d\d)_", line)) and current:
            parts[int(m.group(1))] = current
    return parts


def worked_examples() -> dict[int, list[str]]:
    """The worked examples of every chapter: examples/book/chNNa_*.py, chNNb_*.py, ..."""
    worked: dict[int, list[str]] = {}
    for p in sorted((REPO / "examples" / "book").glob("ch[0-9][0-9]*_*.py")):
        if re.match(r"ch\d\d[a-z]?_", p.stem):
            worked.setdefault(int(p.stem[2:4]), []).append(p.stem)
    return worked


def book_contents(chapters: dict) -> None:
    """docs/book_contents.rst: the chapters by part, with their worked examples."""
    worked = worked_examples()
    parts = book_parts()
    head = [".. list-table::", "   :header-rows: 1", "   :widths: 5 60 35", "",
            "   * - ", "     - Chapter", "     - Worked examples"]
    lines: list[str] = []
    part = None
    numeral = 0
    for n in sorted(chapters):
        if parts.get(n) != part or not lines:
            part = parts.get(n)
            if part:
                numeral += 1
                title = f"Part {'I II III IV V VI VII VIII'.split()[numeral - 1]}: {part}"
                lines += ([""] if lines else []) + [title, "~" * len(title), ""]
            lines += head
        chapter = chapters[n]
        title = f"`{chapter['title']} <book/{chapter['web']}>`__" if chapter.get("web") else chapter.get("title", "")
        blurb = chapter.get("blurb") or chapter.get("summary") or BLURBS.get(n, "")
        refs = [f":ref:`sphx_glr_auto_examples_book_{stem}.py`" for stem in worked.get(n, [])]
        cell = ["     - " + ("* " + refs[0] if refs else "")] + [f"       * {r}" for r in refs[1:]]
        lines += [f"   * - {n}", f"     - {title}" + (f": {blurb}" if blurb else ""), *cell]
    if not chapters:
        lines = ["The list of chapters appears here once the book is built (``book/chapters.json``)."]
    (HERE / "book_contents.rst").write_text("\n".join(lines) + "\n", encoding="utf-8")


def constants(mod) -> list[str]:
    """reST of the module-level constants of ``__all__``: their values or their ``#:`` comment."""
    names = [n for n in public_names(mod) if kind(getattr(mod, n)) == "data"]
    if not names:
        return []
    docs: dict[str, str] = {}
    try:
        from sphinx.pycode import ModuleAnalyzer

        sources = [mod.__name__] + [f"{mod.__name__}.{m.name}" for m in pkgutil.iter_modules(getattr(mod, "__path__", []))]
        for source in sources:
            try:
                for (_, attr), comment in ModuleAnalyzer.for_module(source).find_attr_docs().items():
                    docs.setdefault(attr, " ".join(c.strip() for c in comment if c.strip()))
            except Exception:  # a source without attribute comments
                continue
    except ImportError:
        pass
    lines = ["Constants", "---------", ""]
    for n in names:
        value = getattr(mod, n)
        if isinstance(value, dict) and value and all(isinstance(v, str) for v in value.values()):
            lines += [f"``{n}``", f"   {docs.get(n, 'Names and one-line descriptions.')}", "",
                      "   .. list-table::", "      :widths: 22 78", ""]
            for key, text in value.items():
                lines += [f"      * - ``{key}``", f"        - {text}"]
            lines.append("")
        elif isinstance(value, (tuple, list)) and all(isinstance(v, str) for v in value):
            lines += [f"``{n}``", "   " + (docs.get(n, "") + " " if n in docs else "")
                      + "One of " + ", ".join(f"``'{v}'``" for v in value) + ".", ""]
        elif n in docs:
            lines += [f"``{n}``", f"   {docs[n]}", ""]
        else:
            lines += [f"``{n}``", f"   ``{value!r}``", ""]
    return lines


def main() -> None:
    ROOT.mkdir(exist_ok=True)
    links = ROOT / "book_links"
    links.mkdir(exist_ok=True)
    for old in links.glob("*.rst"):
        old.unlink()
    chapters, xref = load_book()
    index = ["API reference", "=" * 13, "",
             "The public API of ``cocross`` by module. Every method works on a :class:`~cocross.schema.Schema` "
             "and on the orders found by :class:`~cocross.estimator.CoCross`: a dictionary from the name of each "
             "entity set to the indices of its elements, first to last. The notation is the one of the "
             ":doc:`book <../book>`.", "",
             ".. toctree::", "   :maxdepth: 1", ""]
    documented: set[int] = set()
    written = 0
    import cocross

    listed = {modname for modname, _, _ in SECTIONS}
    missing = [f"cocross.{m.name}" for m in pkgutil.iter_modules(cocross.__path__)
               if not m.name.startswith("_") and f"cocross.{m.name}" not in listed]
    for modname in missing:
        print(f"note: {modname} is not in SECTIONS; documented with a generic text")
    sections = SECTIONS + [(m, m.split(".")[-1].capitalize(), GENERIC) for m in missing]
    for modname, title, blurb in sections:
        try:
            mod = importlib.import_module(modname)
        except ModuleNotFoundError as exc:
            if exc.name == modname:
                print(f"skipped {modname}: not there")
            else:
                print(f"skipped {modname}: {exc}")
            continue
        except Exception:  # a module under construction must not stop the documentation
            print(f"skipped {modname}: import failed\n{traceback.format_exc(limit=1)}")
            continue
        names = public_names(mod)
        slug = modname.split(".")[-1]
        lines = [title, "=" * len(title), "", f".. currentmodule:: {modname}", "",
                 f".. automodule:: {modname}", "   :no-members:", "", blurb, ""]
        for heading, wanted, tmpl in [("Classes", "class", "autosummary/class.rst"),
                                      ("Functions", "function", "autosummary/function.rst")]:
            items = [n for n in names if kind(getattr(mod, n)) == wanted]
            if not items:
                continue
            lines += [heading, "-" * len(heading), "", ".. autosummary::", "   :toctree: generated/",
                      f"   :template: {tmpl}", ""]
            lines += [f"   {n}" for n in items] + [""]
            for n in items:
                (links / f"{modname}.{n}.rst").write_text(book_note(n, chapters, xref), encoding="utf-8")
                documented.add(id(getattr(mod, n)))
                written += 1
        lines += constants(mod)
        (ROOT / f"{slug}.rst").write_text("\n".join(lines), encoding="utf-8")
        index.append(f"   {slug}")
    # helpers exported at the top level whose module is private or not documented above

    extra = [n for n in getattr(cocross, "__all__", []) if not n.startswith("_") and hasattr(cocross, n)
             and kind(getattr(cocross, n)) in ("class", "function") and id(getattr(cocross, n)) not in documented]
    if extra:
        lines = ["Top-level helpers", "=================", "", ".. currentmodule:: cocross", "",
                 "Helpers exported at the top level of the package.", ""]
        for heading, wanted, tmpl in [("Classes", "class", "autosummary/class.rst"),
                                      ("Functions", "function", "autosummary/function.rst")]:
            items = [n for n in extra if kind(getattr(cocross, n)) == wanted]
            if items:
                lines += [heading, "-" * len(heading), "", ".. autosummary::", "   :toctree: generated/",
                          f"   :template: {tmpl}", ""] + [f"   {n}" for n in items] + [""]
                for n in items:
                    (links / f"cocross.{n}.rst").write_text(book_note(n, chapters, xref), encoding="utf-8")
                    written += 1
        (ROOT / "utilities.rst").write_text("\n".join(lines), encoding="utf-8")
        index.append("   utilities")
    (ROOT / "index.rst").write_text("\n".join(index) + "\n", encoding="utf-8")
    book_contents(chapters)
    with_book = sum(1 for p in links.glob("*.rst") if p.read_text(encoding="utf-8"))
    print(f"api pages written: {len(index) - 8} pages, {written} names, {with_book} with a note on the book")


if __name__ == "__main__":
    main()
