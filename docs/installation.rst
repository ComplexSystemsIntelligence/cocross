Installation
============

``cocross`` requires Python 3.10 or newer and depends on NumPy, SciPy,
scikit-learn, pandas and NetworkX.

.. code-block:: bash

   pip install cocross

Optional extras
---------------

.. code-block:: bash

   pip install "cocross[plot]"   # matplotlib, for the static views of cocross.viz
   pip install "cocross[test]"   # pytest, matplotlib and openpyxl, to run the tests
   pip install "cocross[dev]"    # the test tools plus ruff, mypy, build and twine
   pip install "cocross[docs]"   # Sphinx and the extensions of this documentation

The interactive views of :func:`cocross.viz.to_html` are self-contained HTML files
and need no extra package. Reading and writing Excel files with :mod:`cocross.io`
needs ``openpyxl``.

With conda
----------

.. code-block:: bash

   conda install -c conda-forge cocross

From source
-----------

.. code-block:: bash

   git clone https://github.com/ComplexSystemsIntelligence/cocross.git
   cd cocross
   pip install -e ".[dev]"
   pytest

The documentation is built with

.. code-block:: bash

   pip install -e ".[docs]"
   python book/build_crossref.py      # optional: links between the book and the API pages
   python docs/build_api_pages.py
   sphinx-build -b html docs docs/_build/html

``COCROSS_DOCS_NO_GALLERY=1`` builds the pages without running the examples.
