> The houses of quality of QFD as a chain with a signed roof. Relationship matrices of the houses: needs x characteristics, characteristics x parts, parts x processes, processes x operations (any number of houses;

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.qfd_houses.html

# cocross.mcdm.qfd_houses

cocross.mcdm.qfd_houses(*matrices*, *roof=None*, *names=None*, *roof_set=None*, *roof_coupling=0.5*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/mcdm.html#qfd_houses)

The houses of quality of QFD as a chain with a signed roof.

Parameters:

**matrices**sequence of array-like

Relationship matrices of the houses: needs x characteristics, characteristics x parts, parts x processes, processes x operations (any number of houses; DataFrames give labels).

**roof**array-like of shape (n, n), optional

The signed correlation roof (positive: synergy, negative: conflict).

**names**sequence of str, optional

Set names; default `need`, `characteristic`, `part`, `process`, `operation`.

**roof_set**str, optional

The set the roof belongs to; default the second set (characteristics).

**roof_coupling**float, default 0.5

Strength of the roof as a context relation.

Returns:

Schema

A chain `house1`, `house2`, … and the one-mode signed `roof`.

In the book

Explained in [Chapter 11, Crossings as conflicts in decisions](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html). Worked examples with parameter studies: [Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html#sphx-glr-auto-examples-book-ch11a-methods-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use qfd_houses

!

[Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html)

Six decision methods on one supplier selection
