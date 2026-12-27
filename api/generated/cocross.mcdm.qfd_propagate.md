> Carry the importance of the needs through the houses. Normalised importance of every level (first = the needs); usable as anchors (schema.anchor(name, target=-importance)).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.qfd_propagate.html

# cocross.mcdm.qfd_propagate

cocross.mcdm.qfd_propagate(*importance*, *matrices*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/mcdm.html#qfd_propagate)

Carry the importance of the needs through the houses.

Parameters:

**importance**sequence of float

Importance of the needs.

**matrices**sequence of array-like

As in [`qfd_houses()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.qfd_houses.html#cocross.mcdm.qfd_houses).

Returns:

list of ndarray

Normalised importance of every level (first = the needs); usable as anchors (`schema.anchor(name,target=-importance)`).

In the book

Explained in [Chapter 11, Crossings as conflicts in decisions](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html); also used in [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html#sphx-glr-auto-examples-book-ch11a-methods-py), [Traceability with a house of quality](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html#sphx-glr-auto-examples-book-ch14b-traceability-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use qfd_propagate

!

[Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html)

Six decision methods on one supplier selection

!

[Traceability with a house of quality](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html)

Traceability with a house of quality
