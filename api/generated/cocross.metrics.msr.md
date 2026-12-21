> Mean squared residue of a (sub)matrix (Cheng and Church 2000, ISMB, PMID 10977070). H = mean((a_ij - a_iJ - a_Ij + a_IJ)^2) with row, column and overall means of the submatrix; 0 for a perfectly additive (coherent) cell.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.msr.html

# cocross.metrics.msr

cocross.metrics.msr(*matrix*, *rows=None*, *cols=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/metrics.html#msr)

Mean squared residue of a (sub)matrix (Cheng and Church 2000, ISMB, PMID 10977070).

`H=mean((a_ij-a_iJ-a_Ij+a_IJ)^2)` with row, column and overall means of the submatrix; 0 for a perfectly additive (coherent) cell.

Parameters:

**matrix**array-like or sparse

**rows, cols**sequence of int, optional

The cell; the whole matrix when omitted.

Returns:

float

The mean squared residue `H`.

In the book

Explained in [Chapter 9, From orders to cells](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html); also used in [Chapter 10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [Cell measures and objectives, weighted and binarised](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09a_metrics.html#sphx-glr-auto-examples-book-ch09a-metrics-py), [Rank intervals, leagues and SRD for a university ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html#sphx-glr-auto-examples-book-ch10b-intervals-srd-py), [A university ranking: conflicts, consensus and leagues](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html#sphx-glr-auto-examples-book-ch14c-ranking-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
