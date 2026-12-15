# Contributing

## Setting up

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev,docs]"
```

## Checks

Every change should pass the same checks as the continuous integration:

```bash
ruff check src tests examples benchmarks   # lint (line length 110)
mypy src                                   # types
pytest                                     # tests
python -m build && twine check --strict dist/*
```

The documentation is built with

```bash
python book/build_crossref.py      # links between the book and the API reference
python docs/build_api_pages.py     # the API pages, from the __all__ of every module
sphinx-build -b html docs docs/_build/html
```

and `COCROSS_DOCS_NO_GALLERY=1` builds it without running the examples.

## Conventions

- **Data model.** Every method works on a `cocross.Schema` (entity sets, relations,
  anchors) and on orders: a dictionary from the name of each entity set to the indices
  of its elements, first to last. New methods take and return these, not private
  structures.
- **Interface.** `CoCross` follows the scikit-learn conventions: parameters are stored
  unchanged in `__init__`, validated in `fit`, and fitted attributes end in an
  underscore. `tests/test_sklearn_api.py` checks parameters, cloning and the fitted
  attributes.
- **Public names.** Every module lists its public classes and functions in `__all__`;
  `tests/test_exports.py` checks it, and `docs/build_api_pages.py` builds the API
  reference from it.
- **Docstrings.** NumPy style, with Parameters, Returns, the reference of the method and
  an example where it is cheap. Type hints on every public function. British spelling
  in prose ("minimise", "colour").
- **Dependencies.** NumPy, SciPy, scikit-learn, pandas and NetworkX at run time;
  matplotlib only in `cocross.viz` (extra `plot`), imported when a view is drawn.
  Interactive views are self-contained HTML, without further packages.
- **Examples.** The scripts in `examples/` and `examples/book/` are deterministic, print
  their results and save their figures when run with `--plot`. What the main examples
  print is recorded in `examples/output/`; after a change of behaviour, run them again
  and update the outputs and the prose that quotes them.
- **Book.** Every figure and number of the book is computed with the package:
  `python book/build_figures.py && python book/build_numbers.py`. Do not type computed
  numbers into the chapters.
- **Tests.** A new feature comes with tests of its behaviour and of its input
  validation. Tests must not depend on the network.

## Layout

```text
src/cocross/        the package (src/cocross/viz: the views)
tests/              unit tests
examples/           gallery scripts and the worked examples of the book (examples/book)
benchmarks/         benchmark script and its results
docs/               Sphinx documentation
book/               LaTeX sources of the companion book and its build scripts
recipe/             conda-forge recipe
```

## Releasing

1. Update `CHANGELOG.md` and the version in `pyproject.toml`, `src/cocross/__init__.py`,
   `CITATION.cff`, `.zenodo.json` and `recipe/recipe.yaml`.
2. `python -m build` and `twine check --strict dist/*`; check the contents of the
   archives in `dist/`.
3. Publish a GitHub release with the tag `v<version>`: the release workflow uploads the
   distributions to PyPI and attaches them and the book to the release; Zenodo archives
   the release.
4. Fill in the sha256 of the sdist in `recipe/recipe.yaml` and update the conda-forge
   feedstock.
