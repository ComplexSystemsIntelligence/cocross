> A stakeholder - criterion - alternative chain. Weight every stakeholder (decision maker, group) gives every criterion. Element names (DataFrame labels are used when given).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.decision_chain.html

# cocross.mcdm.decision_chain

cocross.mcdm.decision_chain(*stakeholder_weights*, *performance*, *stakeholders=None*, *criteria=None*, *alternatives=None*, *maximise=None*, *normalise=True*, *names=('stakeholder','criterion','alternative')*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/mcdm.html#decision_chain)

A stakeholder - criterion - alternative chain.

Parameters:

**stakeholder_weights**array-like of shape (n_stakeholders, n_criteria)

Weight every stakeholder (decision maker, group) gives every criterion.

**performance**array-like of shape (n_alternatives, n_criteria)

The decision matrix.

**stakeholders, criteria, alternatives**sequence of str, optional

Element names (DataFrame labels are used when given).

**maximise**bool or sequence of bool, optional

Benefit (True) or cost (False) criteria; costs are reversed.

**normalise**bool, default True

Rescale every criterion to `[0,1]` (min-max), so that a link weight is the alternative’s relative performance.

**names**tuple of str

Set names.

Returns:

Schema

Relations `"weights"` (stakeholder x criterion) and `"performance"` (criterion x alternative).

In the book

Explained in [Chapter 11, Crossings as conflicts in decisions](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html). Worked examples with parameter studies: [Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html#sphx-glr-auto-examples-book-ch11a-methods-py), [Conflicts, decision chains and the least contradictory ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html#sphx-glr-auto-examples-book-ch11b-conflicts-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use decision_chain

!

[Crossings as conflicts: a decision chain and its conflict map](https://complexsystemsintelligence.github.io/cocross/auto_examples/09_mcdm_conflict_map.html)

Crossings as conflicts: a decision chain and its conflict map

!

[Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html)

Six decision methods on one supplier selection

!

[Conflicts, decision chains and the least contradictory ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html)

Conflicts, decision chains and the least contradictory ranking
