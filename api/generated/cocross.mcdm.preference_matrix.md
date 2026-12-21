> Aggregated PROMETHEE preference pi[i, j] of alternative i over j. For every criterion k the difference d = g_k(i) - g_k(j) is turned into a preference degree P_k(d) in [0, 1] by one of the six generalised criteria of Brans and…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.preference_matrix.html

# cocross.mcdm.preference_matrix

cocross.mcdm.preference_matrix(*performance*, *weights=None*, *preference='usual'*, *q=None*, *p=None*, *maximise=None*, *s=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/mcdm.html#preference_matrix)

Aggregated PROMETHEE preference `pi[i,j]` of alternative `i` over `j`.

For every criterion `k` the difference `d=g_k(i)-g_k(j)` is turned into a preference degree `P_k(d)` in `[0,1]` by one of the six generalised criteria of Brans and Vincke (1985, doi:10.1287/mnsc.31.6.647) (all are 0 for `d<=0`):

`"usual"`

1 for any `d>0`;

`"u-shape"` (quasi-criterion)

1 when `d>q`, else 0;

`"v-shape"` (linear preference)

`d/p` up to `p`, then 1;

`"level"`

0 up to `q`, 1/2 between `q` and `p`, 1 above `p`;

`"linear"` (V-shape with indifference)

0 up to `q`, `(d-q)/(p-q)` between, 1 above `p`;

`"gaussian"`

`1-exp(-d**2/(2s**2))`.

`pi[i,j]=sum_kw_kP_k(g_k(i)-g_k(j))`.

Parameters:

**performance**array-like of shape (n_alternatives, n_criteria)

**weights**array-like of shape (n_criteria,), optional

Normalised to sum one; equal when omitted.

**preference**str or sequence of str, default “usual”

One of the six types, or one type per criterion.

**q, p, s**float or array-like of shape (n_criteria,), optional

Indifference threshold (default 0), preference threshold (default 1) and Gaussian spread (default `(q+p)/2`), in the units of each criterion. `"v-shape"` needs `p>0`, `"level"` and `"linear"` need `p>q`, `"gaussian"` needs `s>0`.

**maximise**bool or sequence of bool, optional

Returns:

ndarray of shape (n, n)

Examples

Two alternatives and one criterion with difference 0.6: the usual criterion gives 1, the V-shape with `p=1` gives 0.6, the level criterion with `q=0.5` and `p=1` gives 1/2.

```
>>> g = [[1.6], [1.0]]
>>> [round(float(preference_matrix(g, preference=t, q=0.5, p=1.0)[0, 1]), 6)
...  for t in ("usual", "v-shape", "level")]
[1.0, 0.6, 0.5]

```

In the book

Explained in [Chapter 11, Crossings as conflicts in decisions](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html). Worked examples with parameter studies: [Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html#sphx-glr-auto-examples-book-ch11a-methods-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use preference_matrix

!

[Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html)

Six decision methods on one supplier selection
