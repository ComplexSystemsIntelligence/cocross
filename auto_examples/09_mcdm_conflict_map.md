> In a multi-criteria decision every crossing has a meaning. Two criteria whose axes cross for a pair of alternatives rank that pair in opposite directions: a trade-off.

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/09_mcdm_conflict_map.html

# Crossings as conflicts: a decision chain and its conflict map

In a multi-criteria decision every crossing has a meaning. Two criteria whose axes cross for a pair of alternatives rank that pair in opposite directions: a trade-off. Two stakeholders whose weight profiles cross value the criteria differently: a disagreement. The example takes twelve universities of the synthetic ranking as alternatives, the nine indicators as criteria and four stakeholder groups with their weights, orders the stakeholder - criterion - alternative chain, draws the conflict map of the criteria, and compares the crossing-optimal ranking of every stakeholder with the PROMETHEE II ranking.

Run: python examples/09_mcdm_conflict_map.py [–plot]

In the book

[Chapter 11 of the book](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html), *Crossings as conflicts in decisions*, explains the method. Its worked examples, [Six decision methods on one supplier selection](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html#sphx-glr-auto-examples-book-ch11a-methods-py), [Conflicts, decision chains and the least contradictory ranking](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html#sphx-glr-auto-examples-book-ch11b-conflicts-py), go through the functions and their parameters step by step.

```Python
from __future__ import annotations

import sys
from pathlib import [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)
from cocross.datasets import [university_ranking](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.university_ranking.html#cocross.datasets.university_ranking)
from cocross.mcdm import (
    [axis_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.axis_order.html#cocross.mcdm.axis_order),
    [conflict_index](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_index.html#cocross.mcdm.conflict_index),
    [conflict_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_matrix.html#cocross.mcdm.conflict_matrix),
    [decision_chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.decision_chain.html#cocross.mcdm.decision_chain),
    [promethee_vs_crossing](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.promethee_vs_crossing.html#cocross.mcdm.promethee_vs_crossing),
    [trade_off_pairs](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.trade_off_pairs.html#cocross.mcdm.trade_off_pairs),
)

[OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) = [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)(__file__).resolve().parent / "output" if "__file__" in globals() else [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)("output")

```

## The decision problem

Twelve alternatives (every fifth university), nine benefit criteria and the stakeholder weight table that comes with the data set.

```Python
[_](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema), [truth](https://docs.python.org/3/builtins/stdtypes.html#dict) = [university_ranking](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.university_ranking.html#cocross.datasets.university_ranking)(random_state=0)
[perf](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["performance"][[truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["periods"][-1]].iloc[::5]
[weights](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [truth](https://docs.python.org/3/builtins/stdtypes.html#dict)["stakeholder_weights"]
print([weights.round](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.round.html#pandas.DataFrame.round)(2).to_string())

```

```
                        P  P_top10  P_top1  PP_top10  PP_top1  PP_collab  PP_int_collab  PP_industry  PP_OA
prospective student  0.05     0.05    0.05      0.25     0.10       0.05           0.20         0.05   0.20
research funder      0.10     0.15    0.15      0.20     0.20       0.05           0.05         0.00   0.10
industry partner     0.10     0.05    0.05      0.10     0.05       0.15           0.10         0.40   0.00
policy maker         0.20     0.10    0.05      0.10     0.05       0.10           0.15         0.10   0.15

```

## The decision chain

`decision_chain` builds the stakeholder x criterion and criterion x alternative relations (criteria rescaled to 0-1). One fit orders all three sets: stakeholders with similar weights sit together, criteria that agree sit together, and alternatives follow the criteria they are good at.

```Python
[chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [decision_chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.decision_chain.html#cocross.mcdm.decision_chain)([weights](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), [perf](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame))
[model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
print("\n" + [model.summary](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross.summary)())
for [name](https://docs.python.org/3/builtins/stdtypes.html#str) in [chain.sets](https://docs.python.org/3/builtins/stdtypes.html#dict):
    print(f"{[name](https://docs.python.org/3/builtins/stdtypes.html#str):12s}: {', '.join([model.labels](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross.labels)([name](https://docs.python.org/3/builtins/stdtypes.html#str)))}")

```

```
CoCross: schema star, objective 1.2484, sweeps 7
  weights                      core          crossings          1.6  ratio 0.581
  performance                  core          crossings        284.3  ratio 0.667
stakeholder : industry partner, policy maker, prospective student, research funder
criterion   : PP_industry, PP_collab, PP_int_collab, PP_OA, P, PP_top10, PP_top1, P_top10, P_top1
alternative : U01, U11, U06, U51, U36, U41, U46, U21, U26, U31, U56, U16

```

## The conflict map

Entry (k, l) of the conflict matrix counts the alternative pairs that criteria k and l rank in opposite directions: the crossings between their axes in a parallel-coordinates plot. The best axis order puts agreeing criteria side by side. The three size indicators agree almost perfectly, the two impact shares agree, the collaboration and open access shares form a third group, and the industry share is the odd one out, in conflict with size above all. The conflict index of the whole problem is close to 1: the criteria are nearly as discordant as unrelated ones would be.

```Python
[cm](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [conflict_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_matrix.html#cocross.mcdm.conflict_matrix)([perf](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), normalized=True)
[order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [total](https://docs.python.org/3/builtins/functions.html#float) = [axis_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.axis_order.html#cocross.mcdm.axis_order)([cm](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame))
print("\nconflict between criteria (share of discordant pairs):")
print([cm.iloc](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.iloc.html#pandas.DataFrame.iloc)[[order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)].round(2).to_string())
print(f"axis order with the fewest adjacent crossings: {[[cm.columns](https://pandas.pydata.org/docs/reference/api/pandas.Index.html#pandas.Index)[i] for i in [order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)]}")
print(f"conflict index (0 = criteria agree, 1 = unrelated): {[conflict_index](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_index.html#cocross.mcdm.conflict_index)([perf](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)):.2f}")

```

```
conflict between criteria (share of discordant pairs):
               PP_industry  PP_collab  PP_int_collab  PP_OA  PP_top1  PP_top10  P_top1  P_top10     P
PP_industry           0.00       0.42           0.48   0.48     0.56      0.55    0.65     0.65  0.65
PP_collab             0.42       0.00           0.24   0.30     0.50      0.55    0.42     0.44  0.41
PP_int_collab         0.48       0.24           0.00   0.27     0.44      0.55    0.47     0.50  0.44
PP_OA                 0.48       0.30           0.27   0.00     0.41      0.52    0.52     0.53  0.53
PP_top1               0.56       0.50           0.44   0.41     0.00      0.11    0.33     0.39  0.52
PP_top10              0.55       0.55           0.55   0.52     0.11      0.00    0.35     0.41  0.53
P_top1                0.65       0.42           0.47   0.52     0.33      0.35    0.00     0.03  0.15
P_top10               0.65       0.44           0.50   0.53     0.39      0.41    0.03     0.00  0.12
P                     0.65       0.41           0.44   0.53     0.52      0.53    0.15     0.12  0.00
axis order with the fewest adjacent crossings: ['PP_industry', 'PP_collab', 'PP_int_collab', 'PP_OA', 'PP_top1', 'PP_top10', 'P_top1', 'P_top10', 'P']
conflict index (0 = criteria agree, 1 = unrelated): 0.86

```

## Stakeholders: PROMETHEE II against the crossing-optimal ranking

For every stakeholder the PROMETHEE II net-flow ranking is the row-sum heuristic of a linear ordering problem whose exact solution is the crossing-optimal ranking. The two agree on all but a few of the 66 pairs, and where they differ the exact solution has fewer weighted disagreements. The conflict index under each weight vector says how hard the stakeholder’s problem is: the industry partner, who weighs the odd criterion most, has the hardest one and the largest gap between the two rankings.

```Python
print("\nstakeholder          conflict  Kendall distance  net-flow cost  crossing cost  top three (crossing)")
for [st](https://docs.python.org/3/builtins/stdtypes.html#str), [w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) in [weights.iterrows](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.iterrows.html#pandas.DataFrame.iterrows)():
    [cmp](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.PrometheeComparison.html#cocross.mcdm.PrometheeComparison) = [promethee_vs_crossing](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.promethee_vs_crossing.html#cocross.mcdm.promethee_vs_crossing)([perf](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), [w.to_numpy](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)())
    [top](https://docs.python.org/3/builtins/stdtypes.html#str) = ", ".join([perf.index](https://pandas.pydata.org/docs/reference/api/pandas.Index.html#pandas.Index)[[cmp.crossing_order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)[:3]])
    print(
        f"{[st](https://docs.python.org/3/builtins/stdtypes.html#str):19s}  {[conflict_index](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_index.html#cocross.mcdm.conflict_index)([perf](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), [w.to_numpy](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)()):8.2f}  {[cmp.kendall_distance](https://docs.python.org/3/builtins/functions.html#float):16.0f}"
        f"  {[cmp.net_flow_cost](https://docs.python.org/3/builtins/functions.html#float):13.2f}  {[cmp.crossing_cost](https://docs.python.org/3/builtins/functions.html#float):13.2f}  {[top](https://docs.python.org/3/builtins/stdtypes.html#str)}"
    )

```

```
stakeholder          conflict  Kendall distance  net-flow cost  crossing cost  top three (crossing)
prospective student      0.86                 3          19.75          19.35  U56, U26, U21
research funder          0.74                 3          16.40          15.80  U56, U26, U46
industry partner         0.98                 7          21.35          20.75  U01, U46, U56
policy maker             0.88                 2          20.20          19.75  U46, U26, U56

```

## The strongest trade-offs

A pair of alternatives is in a strong trade-off when heavy criteria favour each of them; with the policy maker’s weights these are the pairs to discuss first. One university is strong on exactly half of the weight and weak on the other half, so it is in a balanced trade-off with most others.

```Python
[w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [weights.loc](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.loc.html#pandas.DataFrame.loc)["policy maker"].to_numpy()
[pairs](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) = [trade_off_pairs](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.trade_off_pairs.html#cocross.mcdm.trade_off_pairs)([perf](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), [w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [top](https://docs.python.org/3/builtins/stdtypes.html#str)=5)
print("\n" + [pairs](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)[["a", "b", "a_better", "b_better", "strength"]].round(2).to_string(index=False))

if "--plot" in [sys.argv](https://docs.python.org/3/builtins/stdtypes.html#list):
    import matplotlib.pyplot as plt

    from cocross import viz

    [OUT.mkdir](https://docs.python.org/3/library/pathlib.html#pathlib.Path.mkdir)(exist_ok=True)
    [viz.conflict_map](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.conflict_map.html#cocross.viz.conflict_map)([cm](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), [order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)=[order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)).savefig([OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "09_conflict_map.png", dpi=150)
    [viz.chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.chain.html#cocross.viz.chain)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), path=["stakeholder", "criterion", "alternative"]).savefig([OUT](https://docs.python.org/3/library/pathlib.html#pathlib.PosixPath) / "09_chain.png", dpi=150)
    print("\nSaved 09_conflict_map.png and 09_chain.png")

```

- ![Conflict map: criteria seriated so that compatible ones are neighbours](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_09_mcdm_conflict_map_001.png)- ![Staircase along stakeholder → criterion → alternative, weights   ratio 0.58, performance   ratio 0.67](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_09_mcdm_conflict_map_002.png)```
  a   b  a_better  b_better  strength
U01 U16       0.5       0.5       0.5
U06 U16       0.5       0.5       0.5
U11 U16       0.5       0.5       0.5
U16 U36       0.5       0.5       0.5
U16 U41       0.5       0.5       0.5

Saved 09_conflict_map.png and 09_chain.png

```**Total running time of the script:** (0 minutes 1.179 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
