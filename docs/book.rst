The book
========

.. image:: _static/book-cover.png
   :width: 220px
   :align: right
   :alt: Cover of Seeing Structure in Linked Tables
   :target: cocross-book.pdf

*Seeing Structure in Linked Tables: Co-Ordering Many Matrices by Crossing
Minimisation* (János Abonyi) is the companion book of the package. It starts from
one table whose structure appears once its rows and columns are put in order, and
goes from one table to many linked tables, to knowledge graphs, cells, rankings,
decisions and views. Every figure and every quoted number is computed with the
package by ``book/build_figures.py``. The book is published under the CC BY 4.0
licence: `read it online <book/index.html>`__, or download the
`PDF <cocross-book.pdf>`__ or the `EPUB <cocross-book.epub>`__ edition.

What the book covers
--------------------

The fifteen chapters are grouped into four parts.

* **Foundations** (Chapters 1 to 4) shows why a good order reveals the structure
  of a table, how linked tables, labelled graphs and RDF knowledge graphs become
  one schema, the kinds of bipartite and multipartite graphs and their drawings,
  and how crossings are counted and turned into one objective.
* **Algorithms** (Chapters 5 and 6) orders a single table with fifteen methods
  and says which to use when, then co-orders many tables of any schema and keeps
  modules whole when they should stay together.
* **Extensions** (Chapters 7 to 13) adds weights, signs and uncertainty; context
  tables, anchors and time; cells and their measures; orders read as rankings and
  merged into one; decision methods such as AHP, PROMETHEE and TOPSIS read as
  linked tables; a catalogue of views; and anomalies and statistical tests.
* **Applications and evaluation** (Chapters 14 and 15) tells seven case studies,
  from tool magazines and requirements traceability to an RDF product graph and
  Les Misérables, and measures how close the methods come to the optimum, how
  they scale and where they stop working.

Contents
--------

Each chapter gives the idea on a small example, the algorithm, the functions with
their parameters, and ends with one to three worked examples that are run from
the first line to the last. The worked examples are the pages of the
:doc:`second part of the gallery <auto_examples/index>`: the book prints their
code and output, and the gallery offers them as scripts and notebooks. A worked
example is named after its chapter, so ``ch06b`` is the second worked example of
Chapter 6.

.. include:: book_contents.rst

Appendices: the package at a glance; every function at a glance, with the chapter
that explains it; data sets and generators; the parameter reference, which
tabulates the call and the parameters of every public class and function; and the
proofs.

How the book, the gallery and the API reference are linked
-----------------------------------------------------------

* Every page of the :doc:`API reference <api/index>` names the chapter that
  explains the class or function, lists the worked examples that use it, and
  shows the gallery examples in which it appears.
* Every page of the gallery links to its chapter, and every function called in
  its code links to the API reference.
* In the web edition of the book, the names of the package link to the API
  reference, and every worked example links to its gallery page and its
  notebook.
