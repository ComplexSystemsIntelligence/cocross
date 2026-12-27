> PROMETHEE II leaving, entering and net flows (Brans and Vincke 1985, doi:10.1287/mnsc.31.6.647).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.promethee_flows.html

# cocross.mcdm.promethee_flows

cocross.mcdm.promethee_flows(*performance*, *weights=None*, *preference='usual'*, *q=None*, *p=None*, *maximise=None*, *s=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/mcdm.html#promethee_flows)

PROMETHEE II leaving, entering and net flows (Brans and Vincke 1985, doi:10.1287/mnsc.31.6.647).

`phi_plus(i)` is the mean preference of `i` over the others, `phi_minus(i)` the mean preference of the others over `i`, and the net flow `phi=phi_plus-phi_minus` ranks the alternatives.

Parameters:

**performance**array-like of shape (n_alternatives, n_criteria)

**weights, preference, q, p, maximise, s**

As in [`preference_matrix()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.preference_matrix.html#cocross.mcdm.preference_matrix) (six preference function types).

Returns:

pandas.DataFrame

`phi_plus`, `phi_minus`, `phi` (net flow) and `rank` (1 = best) per alternative.

Examples

```
>>> promethee_flows([[3, 1], [2, 2], [1, 3]])["rank"].tolist()
[1, 1, 1]
>>> promethee_flows([[3, 1], [2, 2], [1, 3]], weights=[2, 1], preference="v-shape", p=2)["rank"].tolist()
[1, 2, 3]

```

In the book

Explained in [Chapter 11, Crossings as conflicts in decisions](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html). Worked examples with parameter studies: [Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html#sphx-glr-auto-examples-book-ch11a-methods-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use promethee_flows

!

[Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html)

Six decision methods on one supplier selection
