> Spectral coordinate of every element: the joint Fiedler vector, set by set. The values behind spectral_orders() (which sorts them): every element of every set is a vertex of one graph, every active relation adds its balanced…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.spectral_coordinates.html

# cocross.order.spectral_coordinates

cocross.order.spectral_coordinates(*schema*, *relation_weighting='equal_mass'*, *seed=0*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/order.html#spectral_coordinates)

Spectral coordinate of every element: the joint Fiedler vector, set by set.

The values behind [`spectral_orders()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.spectral_orders.html#cocross.order.spectral_orders) (which sorts them): every element of every set is a vertex of one graph, every active relation adds its balanced absolute weights as edges, and the second eigenvector of the normalised Laplacian (`D^{-1/2}AD^{-1/2}` rescaled by `D^{-1/2}`) gives a coordinate in `[0,1)`. Connected components are laid side by side (the integer part of the value is the component’s rank) and isolated elements go last.

Parameters:

**schema**Schema

The schema.

**relation_weighting**{“equal_mass”, “inverse_size”, “none”}, default “equal_mass”

How relations of different size are balanced (see [`relation_scale()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.relation_scale.html#cocross.order.relation_scale)).

**seed**int, default 0

Seed of the eigensolver start vector.

Returns:

dict of str to ndarray

The coordinate of every element of every set (element order).

Examples

```
>>> import numpy as np
>>> from cocross import Schema
>>> s = Schema()
>>> _ = s.add_relation("a", "b", np.eye(3) + np.eye(3, k=1))
>>> c = spectral_coordinates(s)
>>> sorted(c), len(c["a"])
(['a', 'b'], 3)

```

In the book

Explained in [Chapter 15, Evaluation, limits and software design](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
