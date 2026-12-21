> A copy of a schema whose link weights carry the element weights. Every link (i, j) of a relation between sets with element weights v and u gets the weight w_ij * v_i**power * u_j**power.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.apply_element_weights.html

# cocross.weights.apply_element_weights

cocross.weights.apply_element_weights(*schema*, *sets=None*, *power=1.0*, *normalize=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/weights.html#apply_element_weights)

A copy of a schema whose link weights carry the element weights.

Every link `(i,j)` of a relation between sets with element weights `v` and `u` gets the weight `w_ij*v_i**power*u_j**power`. A heavy element then pulls its neighbours harder in the barycentre updates (its own weight cancels from its own barycentre) and every crossing that touches it costs more. Sets without weights count as unit weights.

Parameters:

**schema**Schema

**sets**list of str, optional

Sets whose weights are used (all weighted sets by default).

**power**float, default 1.0

Exponent of the element weights (0.5 splits the effect between the two ends of a link).

**normalize**bool, default False

Divide the (powered) weights of every set by their mean, so the total link mass stays comparable; this is what `CoCross(element_weights=True)` uses.

Returns:

Schema

In the book

Explained in [Chapter 7, Weights, signs and uncertainty in multipartite networks](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
