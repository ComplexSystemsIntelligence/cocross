> Compare the PROMETHEE II ranking with the crossing-optimal ranking. With the usual criterion, c_ij = sum_k w_k [g_k(j) > g_k(i)] is the weight of the criteria that disagree with putting i before j, i.e.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.promethee_vs_crossing.html

# cocross.mcdm.promethee_vs_crossing

cocross.mcdm.promethee_vs_crossing(*performance*, *weights=None*, *maximise=None*, *exact_max_n=10*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/mcdm.html#promethee_vs_crossing)

Compare the PROMETHEE II ranking with the crossing-optimal ranking.

With the usual criterion, `c_ij=sum_kw_k[g_k(j)>g_k(i)]` is the weight of the criteria that disagree with putting `i` before `j`, i.e. the crossings between the consensus axis and the criterion axes that the pair `(i,j)` causes. The crossing-optimal ranking solves the linear ordering problem with cost `c`. The net flow satisfies `phi_i=-(1/(n-1))sum_ja_ij` with `a_ij=c_ij-c_ji`, so the PROMETHEE II ranking is the row-sum heuristic of that problem.

Parameters:

**performance**array-like of shape (n_alternatives, n_criteria)

**weights**array-like of shape (n_criteria,), optional

**maximise**bool or sequence of bool, optional

**exact_max_n**int, default 10

Solve exactly (dynamic programming over subsets) up to this size; otherwise insertion local search from the net-flow order.

Returns:

PrometheeComparison

In the book

Explained in [Chapter 11, Crossings as conflicts in decisions](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html). Worked examples with parameter studies: [Conflicts, decision chains and the least contradictory ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html#sphx-glr-auto-examples-book-ch11b-conflicts-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use promethee_vs_crossing

!

[Crossings as conflicts: a decision chain and its conflict map](https://complexsystemsintelligence.github.io/cocross/auto_examples/09_mcdm_conflict_map.html)

Crossings as conflicts: a decision chain and its conflict map

!

[Conflicts, decision chains and the least contradictory ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html)

Conflicts, decision chains and the least contradictory ranking
