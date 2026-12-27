> Optimal free-layer order by trying every permutation (n <= 9; for tests). Order of the fixed layer. Optimal order of the free layer. Explained in Chapter 5, Ordering a single table.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.one_sided_bruteforce.html

# cocross.exact.one_sided_bruteforce

cocross.exact.one_sided_bruteforce(*matrix*, *fixed_order*, *side='row'*, *signed=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/exact.html#one_sided_bruteforce)

Optimal free-layer order by trying every permutation (n <= 9; for tests).

Parameters:

**matrix**array-like or sparse

Link weights.

**fixed_order**array of int

Order of the fixed layer.

**side**{“row”, “col”}, default “row”

The free layer.

**signed**bool, default False

Mirror negative links.

Returns:

**order**ndarray of int

Optimal order of the free layer.

**cost**float

Its crossings.

In the book

Explained in [Chapter 5, Ordering a single table](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html). Worked examples with parameter studies: [Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html#sphx-glr-auto-examples-book-ch05a-methods-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use one_sided_bruteforce

!

[Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html)

Comparing ordering methods on the Southern Women
