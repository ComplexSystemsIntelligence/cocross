# 13 Anomalies and statistical tests

> The crossings that remain after co-ordering are not all alike. Most are the unavoidable price of noise and of dense blocks; a few belong to links that do not fit anywhere, and some tables have no structure to fit at all.

Source: https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html

## Chapter 13
Anomalies and statistical tests

The crossings that remain after co-ordering are not all alike. Most are the unavoidable price of noise and of dense blocks; a few belong to links that do not fit anywhere, and some tables have no structure to fit at all. This chapter turns crossings into evidence. It defines the crossing contribution of a link and its ratio to the random-order expectation, sums them per element, and measures on planted anomalies how well they find exceptional links, corrupted rows and errors in one table of a schema, compared with the distance of a link from the diagonal and with residuals against blocks and against independence. It closes with a permutation test of the question that should come before any interpretation: does the table have a structure at all? After the chapter you will be able to rank suspicious links and elements with anomaly.[link_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_scores.html) and anomaly.[element_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.element_scores.html), know when these scores find what they are meant to find and when a cell-based residual is better, and test a co-ordered table with anomaly.[structure_test](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.structure_test.html).

### 13.1 Links that do not fit

A co-ordered table with clean blocks still has a few entries outside them: a part that visits a machine of another cell, a requirement allocated to a function of another subsystem, a payment between a customer and a merchant that have nothing else in common. In the two-layer drawing such an entry is a long line that runs against the others, and it crosses many of them. The number of crossings a link takes part in is therefore a natural measure of how badly it fits the order, and it has an exact meaning: removing the link removes exactly the crossings it takes part in, so its crossing count is the drop of the objective without it.

Which links does a given link cross? Draw the table as a matrix in the two orders and look at the cell (i,j) of the link. Another link (k,l) crosses it exactly when it lies in one of two quadrants: rows above i and columns right of j, or rows below i and columns left of j (chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004)). Links in the same row or the same column share an end and never cross it. The crossing contribution of the link is its weight times the weight in the two quadrants,

| sij=wij(∑k≺i∑l≻jwkl+∑k≻i∑l≺jwkl), | (13.1) |
|---|---|

where k≺i means that k comes before i in the order of the rows. Summed over all links, every crossing is counted twice, once from each of its two links, so ∑ ⁡sij=2C.

![Figure 13.1](https://complexsystemsintelligence.github.io/cocross/book/main_web102x.svg)

Figure 13.1. The crossings of one link, the exceptional entry M4–P6 of the running example, in the planted order. (a) In the matrix, a link crosses exactly the links in the two shaded quadrants: rows above and columns to the right, rows below and columns to the left. Here two links (orange) lie in them. (b) The same two crossings in the two-layer drawing.

Figure [13.1] applies this to the running example of Part I in its planted order, with the machines M2, M6, M4 in the first group and M3, M1, M5 in the second. The exceptional entry M4–P6 links machine M4 of the first group to part P6 of the second. The quadrant above it and to the right holds no link, because the first group does not use P3; the quadrant below it and to the left holds the two links of M3 and M1 to P1. The link takes part in 2 of the 13 crossings of the table.

A raw count favours links in busy regions: a link with many potential partners collects crossings even in a good order. The scores therefore compare the count with its expectation. If both orders were drawn at random, every pair of links that share no end would cross with probability one half, so the expected contribution of a link is half the weight of the links that share neither its row nor its column, times its own weight,

| 𝔼[sij]=12wij(W−ri−cj+wij), | (13.2) |
|---|---|

with W the total weight, ri the row sum and cj the column sum. The crossing ratio sij∕𝔼[sij] is about 1 for a link in a random order, below 1 for a link that fits the order and above 1 for a link that runs against it. For M4–P6, the eighteen links of the table minus the four of M4 and the four of P6, with the link itself added back once because both sums contain it, leave eleven, so 𝔼[s]=5.5 and the ratio is 0.36.

anomaly.[link_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_crossings.html) returns the contributions of all links of one matrix at once. It does not compare pairs of links: it builds a summed-area table of the link weights in the positions of the two orders, from which each quadrant sum of eq. ([13.1]) is two look-ups, so all contributions cost one pass over the table and one over the links (a sort-based sweep replaces the table for very large layers). With the matrix of the running example in its planted order:

```
import numpy as np
from cocross import Schema, anomaly

W = np.array([[1, 1, 1, 0, 0, 0, 0],   # M2
              [1, 1, 1, 1, 0, 0, 0],   # M6
              [0, 1, 1, 1, 0, 1, 0],   # M4
              [0, 0, 0, 0, 1, 1, 1],   # M3
              [0, 0, 0, 0, 1, 1, 0],   # M1
              [0, 0, 0, 0, 0, 1, 1]])  # M5
rows, cols, w, contrib = anomaly.[link_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_crossings.html)(W)
print("total crossings:", contrib.sum() / 2)
k = np.flatnonzero((rows == 2) & (cols == 5))[0]
print("link M4-P6:", contrib[k])
```

```
total crossings: 13.0
link M4-P6: 2.0
```

anomaly.[link_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_scores.html) works on a schema and a set of orders, either a fitted model or a dictionary, and returns a data frame with one row per link of every relation: the element indices and labels, the weight, the crossing contribution, its expectation and the ratio, sorted by the ratio. A link that is unusual in one table of a schema is found even when the other tables are clean (section [13.4]).

```
s = Schema()
s.add_set("machines", ["M2", "M6", "M4", "M3", "M1", "M5"])
s.add_set("parts", ["P4", "P2", "P7", "P5", "P1", "P6", "P3"])
s.add_relation("machines", "parts", W, name="uses")
orders = {"machines": np.arange(6), "parts": np.arange(7)}
cols_ = ["source_label", "target_label", "crossings", "expected", "ratio"]
print(anomaly.[link_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_scores.html)(s, orders)[cols_].head(5).round(2))
```

```
  source_label target_label  crossings  expected  ratio
0           M4           P2        3.0       6.0   0.50
1           M2           P7        3.0       6.5   0.46
2           M3           P3        3.0       7.0   0.43
3           M1           P1        3.0       7.5   0.40
4           M4           P6        2.0       5.5   0.36
```

![Figure 13.2](https://complexsystemsintelligence.github.io/cocross/book/figures/ch13_running.png)

Figure 13.2. Crossing scores of the running example in its planted order. Every link is a cell; the number in it is its crossing contribution, the shade its crossing ratio. The grey numbers at the margins are the element ratios of section [13.2]. The planted exceptional entry M4–P6 is framed.

The result is a lesson about what the scores measure, and fig. [13.2] shows it for the whole table. In the planted order every ratio is well below 1; their mean is 0.22, against 0.77 in a random order. The link with the highest ratio is M4–P2 (3 crossings against 6 expected), a link at the edge of the first block, and the planted exception M4–P6 comes only 5th. The order has accommodated the exception: M4 stands at the bottom of the first group, next to the second, and P6 stands among the first columns of the second group, so the link between them is short and crosses little. Co-ordering minimises crossings, and an exceptional link that can be made short by placing the blocks it joins next to each other will be made short. The scores find links that the order could not accommodate, which is not the same as the links that a human would call exceptions. Section [13.3] measures how much this matters.

anomaly.[link_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_scores.html)(schema, orders, relation=None, weighted=True, sort=True)

schema: the schema. orders: a fitted [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html) (or any result with orders_) or a dictionary set name → order. relation: score only this relation; default all. weighted: weight the crossings by the product of the link weights; False counts them. sort: sort by the ratio, largest first. Returns a data frame with relation, source, target (element indices), source_label, target_label, weight, [crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html), expected and ratio. Related: anomaly.[link_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_crossings.html)(matrix, row_order=None, col_order=None, signed=False, weighted=True) returns the row and column indices, weights and contributions of the links of one matrix (negative links at their mirror position with signed=True).

### 13.2 Elements that do not fit

What holds for links holds for elements: a row whose links cross many others sits in the wrong place for its links, or has no right place at all. anomaly.[element_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.element_scores.html) adds up the crossing contributions of the links of every element of a set and divides the sum by the sum of their expectations, so that the element ratio is again about 1 in a random order. For the running example in its planted order:

```
print(anomaly.[element_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.element_scores.html)(s, orders, "machines").round(2))
```

```
   element label  crossings  expected  ratio
0        4    M1        4.0      14.0   0.29
1        2    M4        6.0      24.0   0.25
2        3    M3        5.0      20.0   0.25
3        1    M6        6.0      25.0   0.24
4        0    M2        4.0      20.0   0.20
5        5    M5        1.0      14.0   0.07
```

All six machines fit; M1, whose part P1 also serves M3, is the most tangled with a ratio of 0.29. A small table with two clean groups has no anomalous element, and the scores say so: every element ratio is far below 1.

![Figure 13.3](https://complexsystemsintelligence.github.io/cocross/book/figures/ch13_elements.png)

Figure 13.3. Element scores of a cell formation table with 24 machines, 48 parts and two corrupted rows. Left: the crossing ratio of every machine in the co-ordered order; one machine’s links were replaced by random links (vermilion), another’s were half moved to a second cell (purple). Right: the rank of the two corrupted machines among the 24 over ten tables.

On larger tables the element scores separate two kinds of corrupted rows that a reader might expect to look alike. Figure [13.3] takes a cell formation table with four cells and corrupts two machines. The first is a data error: its routing was entered at random, with the right number of parts but no relation to its cell. The second is a machine shared by two cells: half of its parts were moved to another cell. In the table on the left, the random row has the largest ratio, 0.33 against a median of 0.22; over ten tables (right) it ranks first 8 times out of ten. The shared machine is not found; its median rank is 14.5. The reason is the same as for the exceptional link: co-ordering places the shared machine between the two cells it serves, where its links are short. A random row has no such place, because its links point everywhere. Element scores therefore find rows without structure, such as mistyped records, and the cells of chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009) find rows that belong to two groups, as exceptional elements of the segmentation.

anomaly.[element_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.element_scores.html)(schema, orders, set_name, relation=None, weighted=True)

schema, orders: as for [link_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_scores.html). set_name: the set to score. relation: only this relation; default every relation that touches the set. weighted: weight the crossings. Returns a data frame with element (index), label, [crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html), expected and ratio, sorted by the ratio, largest first.

### 13.3 Finding planted exceptions

How well do crossing scores find exceptional links in practice? The question needs data with known answers, and planted anomalies provide them. The generator datasets.[make_cell_formation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cell_formation.html) draws machine–part tables with a given number of cells, voids inside the cells and a share of exceptional links outside them, and it returns the exceptional links with the table. A table with 24 machines, 48 parts, four cells and 3 per cent exceptional links has 27 planted exceptions among 275 links. The natural test is precision at k: flag as many links as there are planted exceptions, the k links with the largest ratio, and count how many of them are planted.

```
from cocross import CoCross, datasets

s, truth = datasets.[make_cell_formation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cell_formation.html)(
    24, 48, 4, voids=0.15, exceptional=0.03, random_state=0)
model = CoCross(random_state=0).fit(s)
scores = anomaly.[link_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_scores.html)(s, model)
k = len(truth["exceptional"])
top = set(zip(scores.source[:k], scores.target[:k]))
print("planted:", k, " found among the top", k, ":",
      len(top & set(truth["exceptional"])))
```

```
planted: 27  found among the top 27 : 14
```

![Figure 13.4](https://complexsystemsintelligence.github.io/cocross/book/figures/ch13_planted_heatmap.png)

Figure 13.4. A co-ordered cell formation table with 27 planted exceptional links (vermilion frames) and the 27 links with the largest crossing ratio (green circles). Flagged exceptions far from their cells are found; exceptions between neighbouring cells, and links at the edges of the cells, compete for the remaining places.

Figure [13.4] shows where the 14 hits and the misses lie. The exceptions that link a cell to a distant one, in the corners of the heat map, are all flagged. The misses are exceptions between neighbouring cells, which co-ordering has made short, and the false alarms are ordinary links at the edges of the cells, whose quadrants reach into the neighbouring blocks. A precision of 0.52, against 0.1 for a random guess, is much better than chance and far from perfect.

A fair judgement needs a comparison, and four other scores are at hand. The distance of a link from the diagonal, |xi−xj| with the scaled positions of chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004), measures how long the link is drawn; it is the square root of the link’s unweighted term in the quadratic energy that the barycentre method minimises. The block residual uses the cells of chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009): segment the co-ordered table, compute the density dIJ of the block of cell I of the rows and cell J of the columns, and score a link in that block by 1−dIJ, so that a link in an almost empty block is surprising. The independence residual ignores the order and the cells: under independence of rows and columns, a link between a row with ri links and a column with cj links is expected with weight ricj∕W, and 1−ricj∕W is large for a link between two rarely linked elements. The raw crossing contribution, without the division by its expectation, completes the list.

![Figure 13.5](https://complexsystemsintelligence.github.io/cocross/book/figures/ch13_pr_curves.png)

Figure 13.5. Precision against recall for five anomaly scores, averaged over eight tables. Left: cell formation tables with four cells and 3 per cent exceptional links. Right: banded tables (a continuous gradient, no cells) with ten planted links far from the band. The crossing ratio and the crossing contribution almost coincide.

Figure [13.5] compares the five scores on two kinds of tables, and table [13.1] gives their precision at k. On the cell formation tables (left), the block residual is almost perfect: the exceptions are by definition the links outside the planted cells, and the segmentation recovers the cells, so every exception lies in a sparse block; in the table of fig. [13.4] the segmentation flags 27 exceptional links, and 27 of them are planted. The three order-based scores, crossing ratio, crossing contribution and distance from the diagonal, find the exceptions far from their cells first, with perfect precision up to a recall of about 0.4, and then fall steeply, because the remaining exceptions lie between neighbouring cells; the independence residual is useless, because exceptional links do not connect rarely used machines or parts. On the banded tables (right) the picture changes. A band has no cells, and the segmentation cuts it into blocks that do not describe it; the order-based scores now find the planted far links almost perfectly, and the block residual loses precision as recall grows.

Table 13.1. Precision at kof five anomaly scores (k= number of planted anomalies), mean of eight tables of each kind.

| score | cells, 3 % exceptions | band, 10 far links |
|---|---|---|
| crossing ratio | 0.53 | 0.99 |
| crossing contribution | 0.53 | 0.99 |
| distance from diagonal | 0.54 | 0.99 |
| block residual | 1.00 | 0.96 |
| independence residual | 0.02 | 0.00 |

![Figure 13.6](https://complexsystemsintelligence.github.io/cocross/book/figures/ch13_share.png)

Figure 13.6. Precision atkagainst the share of exceptional links in cell formation tables (six tables per share), for four scores and for a random guess.

The share of exceptional links matters as well (fig. [13.6]). With few exceptions (about 8.7 per table at 1 per cent) the crossing ratio flags 0.36 of them in its top k, ten times better than a random guess; as exceptions become common they dominate the top of the list and the precision rises to 0.73 at 10 per cent (about 79.5 exceptions). The block residual stays at or above 0.97 throughout. The comparison has a clear message. When the structure is a set of cells and the anomalies are defined by them, segment the table and use the cells; when the structure is a gradient, a sequence or anything else that cells describe badly, the crossing scores need no segmentation, no number of cells and no model, and they work. Both are cheap, and computing both and looking at the links they agree on is a good default.

### 13.4 Errors in one table of a schema

In a schema with several relations, an error is usually confined to one table: a batch of supplier assignments mis-keyed, one export that mixed up two codes. [link_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_scores.html) scores the links of every relation with the same orders, so the question is whether the corrupted relation stands out from the clean ones. A star schema of products linked to suppliers, plants and customers, four planted groups and no noise, gets 12 errors in one relation, links from products to plants of another group.

![Figure 13.7](https://complexsystemsintelligence.github.io/cocross/book/figures/ch13_star.png)

Figure 13.7. The thirty links with the largest crossing ratio in a star schema of products with suppliers, plants and customers, after errors were planted in the product–plant relation. Bar colour: the relation of the link; black outline: a planted error.

Figure [13.7] lists the thirty links with the largest ratio over all 414 links of the three relations. The top of the list belongs to the corrupted product–plant relation: 8 of the first twelve links come from it, and the first clean link appears in place 6. Further down, links of the clean relations at the edges of their blocks mix in. Over six such schemas the precision at k is 0.51. The scores point to the right table and to its worst errors, and the remaining errors are again those that link neighbouring groups. Because all relations share the orders of their common sets, an error in one table cannot be hidden by moving elements without paying in the other tables, which is what makes the scores of a schema more informative than those of a single table.

### 13.5 Is there any structure?

Co-ordering always produces a picture. A random table, ordered to minimise its crossings, also shows something that looks like blocks, because the optimiser exploits every accidental concentration of links. Before the blocks of a table are interpreted, it is worth asking whether a table without structure would have looked just as good. The crossing ratio of the fitted orders is the natural statistic, but its reference value is not 1, the ratio of random orders (chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004)); it is the ratio that the optimiser reaches on tables without structure, which is far below 1.

The structure test answers the question by permutation. Shuffle the entries of every row of the table independently, which keeps the row sums and the distribution of the link weights and destroys any structure shared by the rows. Co-order the shuffled table with the same settings and record its crossing ratio. Repeat this B times. If the table has no structure beyond its row sums, the observed ratio is just one more draw from the same distribution; if it has, the observed ratio is smaller than most shuffled ones. The p-value is the share of shuffled tables whose fitted ratio is at least as small as the observed one, counting the observed table itself,

| p=1+#{b:Fb≤Fobs}1+B, | (13.3) |
|---|---|

so that it is never zero and its smallest value is 1∕(1+B). A one-mode table keeps one order for rows and columns, and the shuffle moves the entries of a row among the off-diagonal positions. Figure [13.8] and algorithm [13.1] summarise the procedure.

![Figure 13.8](https://complexsystemsintelligence.github.io/cocross/book/main_web103x.svg)

Figure 13.8. The permutation test of structure. The observed table andBrow-shuffled copies are co-ordered with the same settings; thep-value is the share of shuffled tables that reach a crossing ratio at least as small as the observed one.

![Algorithm](https://complexsystemsintelligence.github.io/cocross/book/main_web104x.svg)

anomaly.[structure_test](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.structure_test.html) carries out the test and returns a [StructureTest](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.StructureTest.html) with the observed ratio, the null ratios, the p-value, a standardised distance z=(F¯−Fobs)∕sF and the effect Fobs∕F¯, the observed ratio as a fraction of the mean null ratio. For a table of 30 objects and 24 attributes with three weak blocks:

```
s, _ = datasets.[make_star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_star.html)(30, (24,), n_blocks=3, density=0.45,
                          noise=0.12, random_state=1)
res = anomaly.[structure_test](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.structure_test.html)(s.relations[0], n_perm=99, random_state=0)
print(res)
print("null mean:", res.null.mean().round(3),
      " null min:", res.null.min().round(3))
```

```
StructureTest(statistic=0.4864, p_value=0.0100, z=4.20, effect=0.885, n_perm=99)
null mean: 0.55  null min: 0.515
```

![Figure 13.9](https://complexsystemsintelligence.github.io/cocross/book/figures/ch13_null.png)

Figure 13.9. Null distributions of the structure test with 99 row shuffles each. Left: a table with three weak blocks; right: a table of the same size and density without structure. Grey: the fitted crossing ratios of the shuffled tables; vermilion: the observed ratio.

Figure [13.9] shows the two cases the test must tell apart. The table with three weak blocks (left), with link probability 0.45 inside the blocks and 0.12 outside, has a fitted ratio of 0.486; its shuffled versions reach 0.55 on average and no less than 0.515, so none of them is as good and p=0.01, the smallest value 99 shuffles allow. A table of the same size and density 0.25 without any structure (right) has a fitted ratio of 0.536, in the middle of its null distribution (mean 0.533), and p=0.53. The numbers carry the main lesson of the section: the fitted ratios of tables without structure are near one half, not near one, so a fitted ratio of one half says nothing by itself; only the comparison with the fitted ratios of shuffled tables does. The test is calibrated: of 20 tables without structure, each tested with 39 shuffles, 1 was rejected at the 5 per cent level, and the mean p-value was 0.53, as it should be for uniform p-values.

![Figure 13.10](https://complexsystemsintelligence.github.io/cocross/book/figures/ch13_power.png)

Figure 13.10. Power of the structure test on tables with three blocks and link probability 0.15 outside them (16 tables per point, 29 shuffles each). Left: the share of tests that reject at the 5 per cent level; the dotted line is the level, the dashed line marks the tables without structure. Right: the mean effect.

How strong must a structure be to be detected? Figure [13.10] varies the link probability inside three blocks from 0.15, no structure, to 0.6, with 0.15 outside, for tables of 30 and 60 objects. Without structure the test rejects at about its level (0.03 on average). For a contrast of 0.5 against 0.15 the share of rejections is 1 with 60 objects but only 0.44 with 30, while for a contrast of 0.3 against 0.15 the share is only 0.25 even with 60 objects. The test has little power for weak contrasts because its reference is demanding: the optimiser makes structureless tables look tidy, so a structure must go well beyond what it can create from noise, and the effect (right) falls clearly below 1 only for strong contrasts. More objects help, as in any test, and so do more shuffles, which lower the smallest attainable p-value (0.033 with 29 shuffles).

The choice of null model deserves a word. Shuffling within rows keeps every row sum but not the column sums, so a table whose only feature is a few very popular columns is compared with shuffled tables in which popularity is spread evenly; such a table may appear structured, and the structure it has is real but uninteresting. Swap randomisation, which exchanges the corners of 2×2 submatrices and keeps both margins, is the stricter alternative for binary tables; the package does not offer it, but the test is a short loop around [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html) and the shuffle is easily replaced. In a schema with several relations, the test is applied to one relation at a time, and when many relations or many tables are tested, the usual corrections for multiple testing apply.

anomaly.[structure_test](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.structure_test.html)(matrix_or_relation, n_perm=199, random_state=None, **cocross_kw)

matrix_or_relation: an array, sparse matrix, data frame or a schema [Relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html); a one-mode relation keeps one order for rows and columns. n_perm: number of shuffles B. random_state: seed. **cocross_kw: passed to [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html) (default n_init=2, max_iter=15); use the settings of the analysis that is being tested. Returns a [StructureTest](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.StructureTest.html) with statistic, null, p_value, z and effect.

### 13.6 Uses of crossing scores, and their limits

Crossing scores turn a co-ordered drawing into a ranked list of suspects, and the list is useful wherever a table records relations that are expected to follow groups. In transaction data, customers against merchants or accounts against counterparties, a payment between parties that belong to different groups is a candidate for fraud review. In production data, a routing that sends a part to a machine of another cell is either a data error or an unusual routing that costs transport and planning effort. In engineering data, an allocation of a requirement to a function of another subsystem, or a test that verifies a component outside its subsystem, is a traceability question. In each case the scores do not decide; they order the cases for a human to look at, and the drawing shows why a case was flagged.

The limits follow from what a crossing is. A link that the order can make short does not cross much, so exceptions between neighbouring groups are found less well than exceptions between distant groups, and an element that bridges two groups is placed between them rather than flagged. When the structure is a set of clear cells, the cell-based residual of section [13.3] is the better detector, and the exceptional links and elements of a segmentation (chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009)) are the natural list. Missing links do not cross anything: an untested requirement or an orphan test in a traceability chain is a gap, found by following the chain rather than by crossing scores (chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014)). And no score means anything if the table has no structure, which is why the structure test comes first: a significant test says that the blocks are worth reading, the scores then say which links do not fit them.

### 13.7 Worked example: auditing a supplier-part table

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch13a_anomalies.ipynb)[This example in the gallery, with its notebook and script: `ch13a_anomalies.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch13a_anomalies.html)

This chapter turns crossings into evidence: a structure test first, then crossing scores for links and elements. This example audits a table of order volumes between 24 suppliers and 40 parts, into which mis-keyed orders and one corrupted supplier record were planted. It asks whether the table has a structure, which links and suppliers do not fit it, how the answer depends on the number and the size of the errors, and how the crossing scores compare with a residual against the cells.

The example is the script examples/book/ch13a_anomalies.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch13a_anomalies.html) shows it with its outputs and offers it as a notebook.

#### 13.7.1 A clean table and planted errors

[supplier_timeline](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.supplier_timeline.html) draws supplier x part order volumes (counts from 1 to 10) in four families; its first period without noise is the clean table. Twelve mis-keyed orders are planted between suppliers and parts of different families, with volumes drawn like the real ones, and the record of supplier 0 is replaced by orders for random parts.

```
import numpy as np

from cocross import CoCross, Schema, anomaly, cells, datasets

schemas, truth = datasets.[supplier_timeline](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.supplier_timeline.html)(
    n_periods=2, noise=0.0, random_state=3
)
A = schemas[0].relations[0].matrix.toarray()
fam_s = np.asarray(truth["labels"][0]["supplier"])
fam_p = np.asarray(truth["labels"][0]["part"])


def plant(A, n_err, scale, seed):
    rng = np.random.default_rng(seed)
    B = A.copy()
    cand = np.argwhere((fam_s[:, None] != fam_p[None, :]) & (B == 0))
    cand = cand[cand[:, 0] != 0]
    pick = cand[rng.choice(len(cand), n_err, replace=False)]
    vals = rng.choice(A[A > 0], n_err) * scale
    B[pick[:, 0], pick[:, 1]] = np.maximum(1, np.round(vals))
    k = int((B[0] > 0).sum())
    B[0] = 0
    B[0, rng.choice(B.shape[1], k, replace=False)] = rng.integers(
        1, 8, k
    )
    s = Schema()
    s.add_set("supplier", [f"S{i:02d}" for i in range(B.shape[0])])
    s.add_set("part", [f"P{j:02d}" for j in range(B.shape[1])])
    s.add_relation("supplier", "part", B, name="orders")
    return s, {(int(i), int(j)) for i, j in pick}


s, errors = plant(A, 12, 1.0, 0)
W = s.relation("orders").matrix.toarray()
print(
    f"{W.shape[0]} suppliers, {W.shape[1]} parts, {int((W > 0).sum())}"
    f" links, {len(errors)} planted errors"
)
```

```
24 suppliers, 40 parts, 148 links, 12 planted errors
```

#### 13.7.2 Is there a structure at all?

The structure test co-orders the table and 49 row-shuffled copies. A small p-value and an effect clearly below 1 say that the families are real and worth reading; only then do the scores below mean anything.

```
res = anomaly.[structure_test](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.structure_test.html)(
    s.relation("orders"), n_perm=49, random_state=0
)
print(res)
print(
    "null ratios: mean",
    res.null.mean().round(3),
    " min",
    res.null.min().round(3),
)
```

```
StructureTest(statistic=0.1741, p_value=0.0200, z=10.47, effect=0.438, n_perm=49)
null ratios: mean 0.398  min 0.354
```

#### 13.7.3 Co-ordering and the most suspicious links

[link_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_scores.html) ranks every link by its crossing ratio. The table marks the planted errors: seven of the first twelve links are planted, and a link of the corrupted supplier S00 also appears, because its random orders run against the families.

```
model = CoCross(random_state=0).fit(s)
sc = anomaly.[link_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_scores.html)(s, model)
sc["planted"] = [(a, b) in errors for a, b in zip(sc.source, sc.target)]
cols = [
    "source_label",
    "target_label",
    "weight",
    "crossings",
    "expected",
    "ratio",
    "planted",
]
print(sc[cols].head(12).round(2).to_string())
```

```
   source_label target_label  weight  crossings  expected  ratio  planted
0           S01          P38     3.0      510.0     810.0   0.63     True
1           S21          P39     4.0      652.0    1040.0   0.63     True
2           S19          P26     2.0      314.0     529.0   0.59     True
3           S00          P01     4.0      636.0    1086.0   0.59    False
4           S07          P05     6.0      906.0    1617.0   0.56     True
5           S01          P15     3.0      417.0     775.5   0.54     True
6           S12          P05     4.0      488.0    1066.0   0.46    False
7           S14          P15     2.0      228.0     515.0   0.44    False
8           S15          P35     4.0      460.0    1074.0   0.43     True
9           S14          P14     3.0      318.0     804.0   0.40    False
10          S21          P20     6.0      594.0    1539.0   0.39    False
11          S06          P01     3.0      294.0     802.5   0.37    False
```

#### 13.7.4 The scores from the matrix alone

[link_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_crossings.html) computes the same contributions from the matrix and the two orders; their sum is twice the weighted number of crossings, and the contribution of the top link agrees with [link_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_scores.html).

```
o_s, o_p = model.orders_["supplier"], model.orders_["part"]
r, c, w, contrib = anomaly.[link_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_crossings.html)(W, o_s, o_p)
top = sc.iloc[0]
k = np.flatnonzero((r == top.source) & (c == top.target))[0]
print("weighted crossings:", contrib.sum() / 2)
print("top link:", contrib[k], "=", top.crossings)
```

```
weighted crossings: 13517.0
top link: 510.0 = 510.0
```

#### 13.7.5 Suppliers that do not fit

[element_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.element_scores.html) adds the contributions of every supplier’s links. The corrupted record S00 has no place in any family and comes first; some suppliers with a planted error follow, their one wrong order diluted by their correct ones.

```
es = anomaly.[element_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.element_scores.html)(s, model, "supplier")
with_err = {a for a, _ in errors}
es["has error"] = [e in with_err for e in es.element]
print(es.head(6).round(2).to_string())
```

```
   element label  crossings  expected  ratio  has error
0        0   S00      924.0    3275.0   0.28      False
1       21   S21     2929.0   11610.5   0.25       True
2       19   S19     2236.0    8919.0   0.25       True
3        6   S06     1241.0    5146.0   0.24      False
4        4   S04     1159.0    4841.5   0.24      False
5       12   S12     1881.0    7948.0   0.24       True
```

#### 13.7.6 How many errors can be found?

A parameter study: 4 to 40 planted errors, five tables each. The precision at k (k = number of errors, the links of S00 excluded) is given for the crossing ratio and for the block residual, which scores a link by one minus the density of its block among the cells found by cells.[segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html). Here the families are clear cells, and the block residual is the better detector at every level, as in this chapter. The crossing ratio improves as errors become common: with few errors, links at the edges of the families compete with them for the top places; with many, the errors fill the top of the list.

```
def block_residual(s, model):
    """One minus the link density of the block of every link."""
    cl = cells.[segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html)(model, s)
    B = s.relation("orders").matrix.toarray() > 0
    lr, lc = cl.labels["supplier"], cl.labels["part"]
    out = {}
    for a, b in zip(*np.nonzero(B)):
        block = B[np.ix_(lr == lr[a], lc == lc[b])]
        out[(a, b)] = 1 - block.mean()
    return out


def precision(s, errors, model):
    sc = anomaly.[link_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_scores.html)(s, model)
    sc = sc[sc.source != 0]
    k = len(errors)
    keys = list(zip(sc.source, sc.target))
    p_cross = np.mean([x in errors for x in keys[:k]])
    br = block_residual(s, model)
    br = {x: v for x, v in br.items() if x[0] != 0}
    best = sorted(br, key=lambda x: -br[x])[:k]
    return p_cross, np.mean([x in errors for x in best])


print("errors  crossing ratio  block residual")
for n_err in (4, 12, 24, 40):
    vals = 
    for seed in range(5):
        si, ei = plant(A, n_err, 1.0, seed)
        mi = CoCross(random_state=0).fit(si)
        vals.append(precision(si, ei, mi))
    pc, pb = np.mean(vals, axis=0)
    print(f"{n_err:6d}  {pc:14.2f}  {pb:14.2f}")
```

```
errors  crossing ratio  block residual
     4            0.35            0.95
    12            0.47            0.78
    24            0.57            0.88
    40            0.58            0.73
```

#### 13.7.7 Small and large errors, weighted and unweighted

A second study: the planted volumes are scaled from a tenth to three times the typical volume. The two scores react in opposite ways. The weighted barycentre pulls the ends of a heavy link together, so the order bends towards heavy errors and they cross less: their ratio falls. The raw contribution multiplies by the weight and still favours them. Light errors are ignored by the order, stay long and have high ratios but small contributions. The unweighted ratio (weighted=False) counts crossings only and follows the ratio, because the orders are the same.

```
print("scale  contribution  ratio  unweighted ratio")
for scale in (0.1, 0.5, 1.0, 3.0):
    out = 
    for seed in range(5):
        si, ei = plant(A, 12, scale, seed)
        mi = CoCross(random_state=0).fit(si)
        row = 
        for key, wtd in (
            ("crossings", True),
            ("ratio", True),
            ("ratio", False),
        ):
            t = anomaly.[link_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_scores.html)(si, mi, weighted=wtd, sort=False)
            t = t[t.source != 0].sort_values(key, ascending=False)
            keys = list(zip(t.source, t.target))[:12]
            row.append(np.mean([x in ei for x in keys]))
        out.append(row)
    a, b, c = np.mean(out, axis=0)
    print(f"{scale:5.1f}  {a:12.2f}  {b:5.2f}  {c:16.2f}")
```

```
scale  contribution  ratio  unweighted ratio
  0.1          0.08   0.68              0.65
  0.5          0.27   0.53              0.55
  1.0          0.35   0.47              0.47
  3.0          0.63   0.27              0.27
```

#### 13.7.8 Reading the results

The audit runs in three steps. The structure test confirms that the supplier families are real. The link scores then rank the mis-keyed orders that cross families, together with the orders of the corrupted supplier record, which the element scores single out on their own. With clear families, the residual against the cells is the stronger detector; the crossing scores need no segmentation and stay useful when the families are less crisp. The choice between ratios and raw contributions decides whether small or large errors come first, so an audit should look at both lists. In a real audit the next step is to look at the flagged orders in the co-ordered heat map (chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012)) and to check the corresponding records.

In a nutshell: Anomalies and statistical tests

- The crossing contribution of a link is the weight of the links in its two crossing quadrants times its own weight, the drop of the objective without it; divided by its random-order expectation it is the crossing ratio, about 1 in a random order.
- anomaly.[link_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_scores.html) scores every link of every relation of a schema, anomaly.[element_scores](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.element_scores.html) every element of a set; anomaly.[link_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_crossings.html) gives the contributions of one matrix.
- Co-ordering hides exceptions it can accommodate: exceptions between distant groups and random rows are found, exceptions between neighbouring groups and elements shared by two groups much less well.
- With clear cells, a residual against the block densities finds planted exceptions almost perfectly; with gradients, the crossing scores are better; computing both is cheap.
- A co-ordered random table also looks structured; the structure test compares the fitted crossing ratio with those of row-shuffled tables and gives a calibrated permutation p-value.
