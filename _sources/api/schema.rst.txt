Schemas
=======

.. currentmodule:: cocross.schema

.. automodule:: cocross.schema
   :no-members:

Entity sets, relations and anchors: the input of every method. A relation is two-mode or one-mode, weighted or signed, and plays the role of a core, a context or a supplementary table. A schema can be laid out as one structured block matrix or drawn as a multipartite graph.

Classes
-------

.. autosummary::
   :toctree: generated/
   :template: autosummary/class.rst

   EntitySet
   Relation
   Anchor
   Schema

Constants
---------

``ROLES``
   One of ``'core'``, ``'context'``, ``'supplementary'``.
