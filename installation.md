> cocross requires Python 3.10 or newer and depends on NumPy, SciPy, scikit-learn, pandas and NetworkX. The interactive views of cocross.viz.to_html() are self-contained HTML files and need no extra package.

Source: https://complexsystemsintelligence.github.io/cocross/installation.html

# Installation

`cocross` requires Python 3.10 or newer and depends on NumPy, SciPy, scikit-learn, pandas and NetworkX.

```bash
pip install cocross

```

## Optional extras

```bash
pip install "cocross[plot]"   # matplotlib, for the static views of cocross.viz
pip install "cocross[test]"   # pytest, matplotlib and openpyxl, to run the tests
pip install "cocross[dev]"    # the test tools plus ruff, mypy, build and twine
pip install "cocross[docs]"   # Sphinx and the extensions of this documentation

```

The interactive views of [`cocross.viz.to_html()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.to_html.html#cocross.viz.to_html) are self-contained HTML files and need no extra package. Reading and writing Excel files with [`cocross.io`](https://complexsystemsintelligence.github.io/cocross/api/io.html#module-cocross.io) needs `openpyxl`.

## With conda

```bash
conda install -c conda-forge cocross

```

## From source

```bash
git clone https://github.com/ComplexSystemsIntelligence/cocross.git
cd cocross
pip install -e ".[dev]"
pytest

```

The documentation is built with

```bash
pip install -e ".[docs]"
python book/build_crossref.py      # optional: links between the book and the API pages
python docs/build_api_pages.py
sphinx-build -b html docs docs/_build/html

```

`COCROSS_DOCS_NO_GALLERY=1` builds the pages without running the examples.
