> An AHP hierarchy as a chain of local priority matrices. Local priorities level by level: levels[0] is goal x criteria (shape (1, n_1)), levels[1] criteria x sub-criteria, …, the last one … x alternatives.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_tree.html

# cocross.mcdm.ahp_tree

cocross.mcdm.ahp_tree(*levels*, *names=None*, *labels=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/mcdm.html#ahp_tree)

An AHP hierarchy as a chain of local priority matrices.

Parameters:

**levels**sequence of array-like

Local priorities level by level: `levels[0]` is goal x criteria (shape `(1,n_1)`), `levels[1]` criteria x sub-criteria, …, the last one … x alternatives. Row `i` of a level holds the priorities of the next level’s elements under element `i`.

**names**sequence of str, optional

Set names, one more than the levels; default `goal`, `criterion`, `subcriterion`, …, `alternative`.

**labels**dict of str to sequence of str, optional

Element names per set.

Returns:

Schema

A chain (a tree when drawn per parent).

In the book

Explained in [Chapter 11, Crossings as conflicts in decisions](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html). Worked examples with parameter studies: [Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html#sphx-glr-auto-examples-book-ch11a-methods-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use ahp_tree

!

[Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html)

Six decision methods on one supplier selection
