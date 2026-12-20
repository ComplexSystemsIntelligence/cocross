"""Sphinx configuration of the cocross documentation.

Build::

    python book/build_crossref.py      # optional: links between the book and the API pages
    python docs/build_api_pages.py
    sphinx-build -b html docs docs/_build/html

Everything that comes from the book (``book/chapters.json``, ``book/crossref.json``,
``docs/_extra`` with the PDF, the EPUB and the web edition) is optional: without it the
pages are built without the links to the book.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import sys
from datetime import date

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
sys.path.insert(0, os.path.join(_ROOT, "src"))
sys.path.insert(0, os.path.join(_HERE, "sphinxext"))

import cocross

project = "cocross"
author = "János Abonyi"
copyright = f"{date.today().year}, {author}"
release = cocross.__version__
version = release

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "sphinx.ext.intersphinx",
    "sphinx.ext.mathjax",
    "sphinx.ext.viewcode",
    "numpydoc",
    "sphinx_gallery.gen_gallery",
    "sphinx_copybutton",
    "sphinx_design",
    "myst_parser",
]

templates_path = ["_templates"]
exclude_patterns = [
    "_build", "_gallery_src", "_extra", "sphinxext", "api/book_links", "book_contents.rst", "gallery_headers",
    "Thumbs.db", ".DS_Store",
]
source_suffix = {".rst": "restructuredtext", ".md": "markdown"}

autosummary_generate = True
autodoc_default_options = {"members": True, "inherited-members": False, "show-inheritance": True}
autodoc_typehints = "none"
numpydoc_show_class_members = False
numpydoc_class_members_toctree = False
copybutton_prompt_text = r">>> |\.\.\. |\$ "
copybutton_prompt_is_regexp = True

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "numpy": ("https://numpy.org/doc/stable/", None),
    "scipy": ("https://docs.scipy.org/doc/scipy/", None),
    "sklearn": ("https://scikit-learn.org/stable/", None),
    "pandas": ("https://pandas.pydata.org/docs/", None),
    "networkx": ("https://networkx.org/documentation/stable/", None),
    "matplotlib": ("https://matplotlib.org/stable/", None),
}
intersphinx_timeout = 10

# --------------------------------------------------------------------------- the book
# chapters.json and crossref.json are written by the build scripts of the book; both are
# optional, so that the documentation builds before the book does.
_BOOK = os.path.join(_ROOT, "book")
_DOCS_URL = "https://complexsystemsintelligence.github.io/cocross"
_PDF = "cocross-book.pdf"
_EPUB = "cocross-book.epub"


def _load_chapters() -> dict[int, dict]:
    path = os.path.join(_BOOK, "chapters.json")
    try:
        with open(path, encoding="utf-8") as fh:
            return {int(c["n"]): c for c in json.load(fh) if "n" in c}
    except (OSError, ValueError, KeyError, TypeError):
        return {}


_CHAPTERS = _load_chapters()
# copy what exists of the built book (PDF, EPUB, web edition, cover) into docs/_extra
sys.path.insert(0, _HERE)
try:
    import collect_book

    collect_book.collect()
except Exception as _exc:  # the book is optional
    print(f"book files not collected: {_exc}")
finally:
    sys.path.remove(_HERE)
_HAS_EXTRA = os.path.isdir(os.path.join(_HERE, "_extra"))


def _chapter_link(n: int, up: str, text: str | None = None) -> str:
    """reST link to chapter ``n`` of the web edition (plain text when the book is not built)."""
    label = text or f"Chapter {n} of the book"
    chapter = _CHAPTERS.get(n)
    if chapter is None or not chapter.get("web"):
        return label
    return f"`{label} <{up}book/{chapter['web']}>`__"


def _chapter_title(n: int) -> str:
    chapter = _CHAPTERS.get(n)
    return f", *{chapter['title']}*," if chapter and chapter.get("title") else ""


# --------------------------------------------------------------------------- sphinx-gallery
# The example scripts run with --plot from a staged copy (docs/_gallery_src) in which the
# closing plt.close("all") is dropped, so that their figures are shown on the pages, and in
# which every page gets a note on the chapter of the book that explains it.
_GAL = os.path.join(_HERE, "_gallery_src")
_EXAMPLES = os.path.join(_ROOT, "examples")
_HEADERS = os.path.join(_HERE, "gallery_headers")
shutil.rmtree(_GAL, ignore_errors=True)
if os.path.isdir(_EXAMPLES):
    # only examples/ (the main gallery) and examples/book/ (the worked examples of the book);
    # the worked examples of the first edition in examples/book_v1/ are not shown
    shutil.copytree(_EXAMPLES, _GAL, ignore=shutil.ignore_patterns(
        "output", "book_v1", "*.png", "*.html", "*.ipynb", "__pycache__"))
    for _entry in os.listdir(_GAL):
        if os.path.isdir(os.path.join(_GAL, _entry)) and _entry != "book":
            shutil.rmtree(os.path.join(_GAL, _entry))
else:
    os.makedirs(_GAL)
os.makedirs(os.path.join(_GAL, "book"), exist_ok=True)
# the gallery headers: the README.rst of examples/ and examples/book/, or the default text
# kept in docs/gallery_headers when they are missing, still describe another package or
# still describe the first edition of the book (one worked example per chapter)
for _sub, _header in (("", "examples.rst"), ("book", "book.rst")):
    _target = os.path.join(_GAL, _sub, "README.rst")
    _text = ""
    if os.path.exists(_target):
        with open(_target, encoding="utf-8") as _fh:
            _text = _fh.read()
    if not _text.strip() or "hingekit" in _text.lower() or "one example per chapter" in _text.lower():
        shutil.copy(os.path.join(_HEADERS, _header), _target)

# the chapter of the book that explains what each example of the main gallery shows
_EXAMPLE_CHAPTER = {"01": 6, "02": 7, "03": 7, "04": 8, "05": 6, "06": 6, "07": 9, "08": 10, "09": 11,
                    "10": 12, "11": 13, "12": 8}
# the worked examples of the book: examples/book/chNNa_*.py, chNNb_*.py, ... A key chNNa
# belongs to chapter NN; the book labels its section sec:worked:chNNa, and the web edition
# anchors that section as #worked-chNNa
_WORKED_FILES = sorted(n[:-3] for n in os.listdir(os.path.join(_GAL, "book")) if re.match(r"ch\d\d[a-z]?_.*\.py$", n))
_WORKED = {}  # chapter -> its worked examples, in order
for _stem in _WORKED_FILES:
    _WORKED.setdefault(int(_stem[2:4]), []).append(_stem)


def _worked_label(key: str) -> str:
    """LaTeX label of the section of the book that prints worked example ``key`` (e.g. ch01a)."""
    return f"sec:worked:{key}"


def _worked_anchor(key: str) -> str:
    """Anchor of that section in the web edition."""
    return "worked-" + _worked_label(key).rsplit(":", 1)[-1]


def _add_to_docstring(text: str, addition: str) -> str:
    """Append a paragraph to the module docstring of an example."""
    try:
        start = text.index('"""')
        end = text.index('"""', start + 3)
    except ValueError:
        return text
    return text[:end].rstrip() + "\n\n" + addition + "\n" + text[end:]


def _stage_example(path: str, name: str, up: str) -> None:
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    text = re.sub(r'^\s*plt\.close\("all"\)\s*\n', "", text, flags=re.M)
    if name.startswith("ch"):
        n = int(name[2:4])
        key = name.split("_", 1)[0]
        text = re.sub(r"\{book:(\d+)\}", lambda m: _chapter_link(int(m.group(1)), up), text)
        text = re.sub(r"^# Figure: ", "# ", text, flags=re.M)
        if n in _CHAPTERS:
            web = _CHAPTERS[n].get("web", "")
            pdf = f" and in the `PDF <{up}{_PDF}>`__" if _HAS_EXTRA else ""
            siblings = [s for s in _WORKED.get(n, []) if s != name[:-3]]
            also = ""
            if siblings:
                refs = ", ".join(f":ref:`sphx_glr_auto_examples_book_{s}.py`" for s in siblings)
                also = f" The chapter's other worked example{'s' if len(siblings) > 1 else ''}: {refs}."
            text = _add_to_docstring(text, (
                f".. admonition:: In the book\n\n"
                f"   This page is a worked example of {_chapter_link(n, up)}{_chapter_title(n)} which gives the "
                f"theory, the algorithms and the parameters behind it. The same code and output are printed in "
                f"the chapter, in the `web edition <{up}book/{web}#{_worked_anchor(key)}>`__{pdf}.{also} Every "
                f"function used below links to its page in the API reference."))
    else:
        n = _EXAMPLE_CHAPTER.get(name[:2])
        if n is not None and n in _CHAPTERS:
            note = f".. admonition:: In the book\n\n   {_chapter_link(n, up)}{_chapter_title(n)} explains the method."
            if _WORKED.get(n):
                refs = ", ".join(f":ref:`sphx_glr_auto_examples_book_{s}.py`" for s in _WORKED[n])
                several = len(_WORKED[n]) > 1
                note += (f" Its worked example{'s' if several else ''}, {refs}, go{'' if several else 'es'} "
                         f"through the functions and their parameters step by step.")
            text = _add_to_docstring(text, note)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


for _folder, _up in ((_GAL, "../"), (os.path.join(_GAL, "book"), "../../")):
    for _name in sorted(os.listdir(_folder)):
        if _name.endswith(".py"):
            _stage_example(os.path.join(_folder, _name), _name, _up)


sphinx_gallery_conf = {
    "examples_dirs": "_gallery_src",
    "gallery_dirs": "auto_examples",
    "filename_pattern": r"/(ch)?\d\d[a-z]?_",
    "ignore_pattern": r"(/output/|__init__\.py)",
    "within_subsection_order": "FileNameSortKey",
    "reset_argv": "cocross_gallery.reset_argv",
    "download_all_examples": True,
    "remove_config_comments": True,
    "image_scrapers": ("matplotlib",),
    "reference_url": {"cocross": None},
    "backreferences_dir": os.path.join("api", "generated"),
    "doc_module": ("cocross",),
    "first_notebook_cell": "%pip install -q cocross[plot]",
    "default_thumb_file": os.path.join(_HERE, "_static", "logo.png"),
    "show_memory": False,
    "abort_on_example_error": False,
    "only_warn_on_example_error": True,
}
# set COCROSS_DOCS_NO_GALLERY=1 for a quick build that shows the examples without running them
if os.environ.get("COCROSS_DOCS_NO_GALLERY"):
    sphinx_gallery_conf["plot_gallery"] = "False"

# --------------------------------------------------------------------------- HTML
# The book (PDF and EPUB built from book/ with XeLaTeX and tex4ht, and the web edition in
# book/) is served next to the pages from docs/_extra.
html_theme = "pydata_sphinx_theme"
html_static_path = ["_static"]
html_extra_path = ["_extra"] if _HAS_EXTRA else []
html_css_files = ["custom.css"]
html_js_files = ["new-tab.js"]
html_logo = "_static/logo.svg"
html_favicon = "_static/favicon.png"
html_title = "cocross"
html_theme_options = {
    "github_url": "https://github.com/ComplexSystemsIntelligence/cocross",
    "logo": {"text": "cocross"},
    "external_links": [
        {"name": "The book", "url": f"{_DOCS_URL}/book/"},
        {"name": "All textbooks", "url": "https://complexsystemsintelligence.github.io/#textbooks"},
    ],
    "icon_links": [
        {"name": "PyPI", "url": "https://pypi.org/project/cocross/", "icon": "fa-brands fa-python"},
    ],
    "navbar_end": ["theme-switcher", "navbar-icon-links"],
    "show_toc_level": 2,
    "navigation_with_keys": False,
    "secondary_sidebar_items": ["page-toc", "sourcelink"],
    "footer_start": ["copyright"],
    "footer_end": ["sphinx-version"],
}
html_context = {"github_user": "ComplexSystemsIntelligence", "github_repo": "cocross",
                "github_version": "main", "doc_path": "docs"}

# GoatCounter page-view counter (added by add_goatcounter.py)
html_js_files = list(globals().get("html_js_files", [])) + [
    ("https://gc.zgo.at/count.js", {"async": "async", "data-goatcounter": "https://complexsystemsintelligence.goatcounter.com/count"}),
]

# --- search and AI-assistant metadata (docs/_ext/csi_seo.py) -----------------
import os as _os  # noqa: E402
import sys as _sys  # noqa: E402

_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "_ext"))
extensions = list(extensions) + ["csi_seo"]
