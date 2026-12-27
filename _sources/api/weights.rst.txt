Weights, signs and uncertainty
==============================

.. currentmodule:: cocross.weights

.. automodule:: cocross.weights
   :no-members:

Transforms of the link weights, signed helpers and resampled weights.

Functions
---------

.. autosummary::
   :toctree: generated/
   :template: autosummary/function.rst

   transform_matrix
   apply_transform
   apply_element_weights
   split_signed
   to_signed
   negative_share
   alpha_cut
   sample_weights

Constants
---------

``TRANSFORMS``
   One of ``'none'``, ``'log1p'``, ``'sqrt'``, ``'rank'``, ``'binary'``, ``'row'``, ``'col'``, ``'chi2'``, ``'residual'``.
