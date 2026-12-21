# 9 From orders to cells

> An order shows groups to the eye, but it does not say where one group ends and the next begins. This chapter turns orders into cells.

Source: https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html

## Chapter 9
From orders to cells

An order shows groups to the eye, but it does not say where one group ends and the next begins. This chapter turns orders into cells. It first defines what a cell is and how its quality is measured: exceptional elements, voids, density, grouping efficiency and efficacy, the weighted efficacy, the mean squared residue, modularity and bond energy, each with a hand example on the running table and with the difference between weighted and binarised tables made explicit. It then cuts an order exactly by dynamic programming, with the table of the programme drawn for six machines, chooses the number of cells, cuts several relations at once, respects a capacity such as a tool magazine, reads the order as a production sequence with tool switches, and finally lets cells overlap. After the chapter the reader can segment any co-ordered set, judge the cells with the right measure, and explain why a weighted and a binarised table give different cells.

### 9.1 What a cell is

A cell is a group of rows together with a group of columns that belong to each other. In the machine–part table of chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001) a cell is a set of machines and the set of parts these machines make; in a design structure matrix it is a module of components; in a document–term table a topic with its documents. Once a good order has been found, the groups are runs of neighbours, so a cell is a rectangle on the diagonal of the reordered table. Turning an order into cells means drawing these rectangles, and judging cells means comparing what falls inside the rectangles with what falls outside.

Section [1.8](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-140001.8) cut the running example into its two cells and named the two kinds of imperfection, the exceptional element, a link outside every cell, and the void, an empty entry inside a cell. Figure [9.1] recalls them in the planted order: the single exceptional element is the link from M4 to P6, and the four voids are the missing links of M2 to P5, M4 to P4, M1 to P3 and M5 to P1. The two-layer drawing on the right adds the view of this book: the links of each cell form a bundle, and the exceptional link is the only line that leaves its bundle and crosses over to the other one.

![Figure 9.1](https://complexsystemsintelligence.github.io/cocross/book/main_web83x.svg)

Figure 9.1. The running example in its planted order with its two cells (green frames). The vermilion entry is the exceptional element, the only link between the groups, and the circles mark the four voids, empty entries inside the cells. On the right the same table as a two-layer drawing: each cell is a bundle of links, and the exceptional link is the only one that leaves its bundle.

The definitions are short. Let every row i and every column j carry a cell label, ℓi and ℓ′j; an entry (i,j) is inside when ℓi=ℓ′j and outside otherwise. A link is a non-zero entry, e is the number of links and ein the number inside, so that the exceptional elements number eout=e−ein. If Nin entries lie inside, the voids number v=Nin−ein. On the running example e=18, ein=17, eout=1, Nin=21 (twelve entries in the first cell and nine in the second) and v=4. Every measure of this chapter is built from these few counts, or from the same counts with link values in place of ones.

Cells are cut from an order, but the measures do not need one. They take any labelling of the rows and columns, which is why the same function scores the planted cells, the cells found by segmentation, and the groups of a clustering method that knows nothing about orders. The order matters in two places only: the segmentation of section [9.4] looks for cells that are runs of the order, and the bond energy of section [9.3] scores the order itself.

### 9.2 Counting links inside and outside the cells

The oldest measures of cell quality come from cellular manufacturing, where a machine–part incidence table is cut into machine groups and part families and a good cut has few exceptional elements and few voids. Two numbers are not one, however, and a cut with two exceptional elements and no void cannot be compared with one with one exceptional element and three voids without a rule that weighs the two. The measures below are such rules; Sarker reviews the many proposals of the manufacturing literature [[70](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@sarker:2001)].

The simplest rule is the density of the cells, the share of inside entries that are links,

| δ=einNin=einein+v. | (9.1) |
|---|---|

It counts voids and ignores exceptional elements, so it rewards small, tight cells and is maximised trivially by cells of single links. On the running example δ=17∕21=0.81; the first cell has density 0.833 and the second 0.778. Density is a good description of each cell, as the per-cell values show, but a poor objective on its own.

Chandrasekharan and Rajagopalan combined the two kinds of error into the grouping efficiency [[54](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@chandrasekharan:1986)]. It averages the share of ones among the inside entries and the share of zeros among the outside entries,

| η=qη1+(1−q)η2,η1=einNin,η2=Nout−eoutNout, | (9.2) |
|---|---|

with Nout the number of outside entries and q=0.5 by default. The running example has Nout=21 outside entries, of which 20 are zeros, so η1=17∕21, η2=20∕21 and η=0.881. The weakness of the measure is visible in η2. In a large table with many cells almost every outside entry is a zero, so η2 is close to one whatever the cells are, and the efficiency stays high even for poor cuts.

Kumar and Chandrasekharan repaired this with the grouping efficacy [[11](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@kumar:1990)], which counts both errors against the links instead of against the entries,

| Γ=e−eoute+v=eine+v. | (9.3) |
|---|---|

It is one for a perfect block diagonal and falls with every exceptional element (the numerator loses a link) and every void (the denominator gains one). The empty outside entries do not appear at all, so the size of the table no longer inflates the score. On the running example Γ=(18−1)∕(18+4)=0.773. Grouping efficacy is the standard measure of cell formation and the default objective of the segmentation in this book.

The code computes all measures in one call. cells.[cell_metrics](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cell_metrics.html) takes the table and the cell label of every row and column; the listing scores the planted cells of the counts version of the running example, once with the links counted as ones and once with their values.

```
from cocross.cells import cell_metrics

W = np.array([[4, 5, 2, 0, 0, 0, 0],      # M2
              [3, 5, 4, 2, 0, 0, 0],      # M6
              [0, 2, 3, 4, 0, 1, 0],      # M4
              [0, 0, 0, 0, 5, 3, 2],      # M3
              [0, 0, 0, 0, 4, 4, 0],      # M1
              [0, 0, 0, 0, 0, 2, 5]])     # M5
rows, cols = [0, 0, 0, 1, 1, 1], [0, 0, 0, 0, 1, 1, 1]
for weighted in (False, True):
    r = cell_metrics(W, rows, cols, weighted=weighted)
    print(f"weighted={weighted}: exc {r[’exceptional’]}, "
          f"voids {r[’voids’]}, GE {r[’grouping_efficacy’]:.3f}, "
          f"wGE {r[’weighted_grouping_efficacy’]:.3f}, "
          f"Q {r[’modularity’]:.3f}")
```

```
weighted=False: exc 1, voids 4, GE 0.773, wGE 0.805, Q 0.432
weighted=True: exc 1, voids 4, GE 0.773, wGE 0.805, Q 0.472
```

The counts of exceptional elements and voids, and the grouping efficacy, do not depend on the switch: they are defined on the links as ones. The weighted efficacy is always reported in its weighted form, and the modularity, like the density, the efficiency, the residue and the bond energy, follows the switch. The next section explains the weighted versions. Figure [9.2] shows the same cells as the package draws them: viz.[heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html) with the cells of a segmentation outlines the exceptional link in vermilion and circles the voids, and with link values it writes each value into its cell. The segmentation, which is the subject of section [9.4], finds exactly the planted cells, with 1 exceptional element and 4 voids, in both versions of the table.

![Figure 9.2](https://complexsystemsintelligence.github.io/cocross/book/figures/ch09_running_heatmap.png)

Figure 9.2. The running example as drawn by the heat-map view with the cells of a segmentation: (a) the counts version with the value of every link, (b) the binarised version. Green frames are the cells, the vermilion outline marks the exceptional link and the circles the voids.

### 9.3 Measures that use the link values

Counting links as ones throws information away. A machine that makes a part once a year and a machine that makes it every day are both a one in the binarised table, and an exceptional link of the first kind is a nuisance while one of the second kind is a production problem. Four measures use the values: a weighted grouping efficacy, the mean squared residue, the modularity and the bond energy. Each answers a different question, and the hand examples below show which.

#### 9.3.1 Weighted grouping efficacy and density

The weighted efficacy measures every link in units of the mean link weight w¯=W∕e, where W is the total weight. A link of weight w counts as w∕w¯ ones, so a heavy link counts more than one and a light link less, while a void still counts as one missing link of average weight. With Wout the weight of the exceptional links the efficacy becomes

| Γw=W−WoutW+w¯v. | (9.4) |
|---|---|

On binary data w¯=1 and Γw=Γ. On the counts version of the running example W=60, e=18, so w¯=3.333; the exceptional link has weight Wout=1, and Γw=(60−1)∕(60+3.333⋅4)=0.805, higher than the unweighted 0.773. The light exceptional link costs less than one average link. If the same link had weight five, the total would be 64 and Γw would drop to 0.754, while the unweighted efficacy would stay at 0.773. This is exactly the distinction the binarised table cannot make.

The unit of the mean link weight is a deliberate choice. Counting a void as one missing link of average weight keeps the two kinds of error on the same scale, so a weighted efficacy of one still means a perfect block diagonal and the values remain comparable with the unweighted ones; measuring links by their raw weight would let the efficacy of a table of counts depend on the unit in which the counts happen to be recorded. The weighted density follows the same rule, δw=ein∗∕(ein∗+v) with ein∗=Win∕w¯, and its pooled form over all cells is the "density" objective of the segmentation. When all links carry the same value the weighted and unweighted measures coincide, so [cell_metrics](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cell_metrics.html) switches to the weighted version only when the absolute link values differ.

#### 9.3.2 Mean squared residue

Some tables have no zeros: a table of indicator values, of expression levels or of ratings. Every entry is a link, density and efficacy are one for every cut, and cells are not dense but coherent. Cheng and Church called a block coherent when its rows are shifted copies of each other [[71](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@cheng:2000)]. For a cell with rows I and columns J the residue of an entry is what remains after removing the row mean, the column mean and the cell mean,

| rij=wij−wiJ−wIj+wIJ,H(I,J)=1\|I\|\|J\|∑i∈I,j∈Jrij2, | (9.5) |
|---|---|

where wiJ, wIj and wIJ are the means of row i, of column j and of the whole cell. Figure [9.3] works two small cells by hand. In the left cell the second row is the first plus two, so every entry is explained by its row and column means and every residue is zero. In the right cell the second row runs the other way; the row means are equal, the column means are flat, and the residues are ±1 in the outer columns, so H=4∕6=2∕3. The package reports the residues summed over all cells and divided by Nin; lower is better, and the "msr" objective minimises it. On the running example the binarised residue is 0.108 and the counts residue 2.315, in the squared units of the link values.

The residue looks at the values inside the cells only, so it is blind to exceptional elements, and it is not scale free: doubling every value multiplies it by four. It is therefore a measure for comparing cuts of the same table, not tables. As an objective of the segmentation it is applied to bands of rows taken over all columns, the natural form for a table without zeros, where a column has no cell of its own; the residue always falls when a band is split, so the number of bands is chosen at the elbow of its curve (section [9.5]).

![Figure 9.3](https://complexsystemsintelligence.github.io/cocross/book/main_web84x.svg)

Figure 9.3. The mean squared residue of two small cells, worked by hand. Left: the second row is the first shifted by two, row and column means explain every entry and the residue is zero. Right: the rows run in opposite directions, the means explain nothing, and the residues in the outer columns are plus and minus one.

#### 9.3.3 Modularity

Modularity asks whether the cells hold more weight than chance would put there. For a bipartite table Barber compares the weight inside each cell with the weight expected from the row and column sums alone [[65](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@barber:2007)],

| Q=1E∑i,j(wij−kidjE)[ℓi=ℓ′j], | (9.6) |
|---|---|

with row sums ki, column sums dj and total E. For a symmetric one-mode table, such as a design structure matrix, it equals Newman’s modularity [[64](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@newman:2006)]. Modularity is zero for a single cell holding everything (observed and expected weight are both E) and for cells that hold only what chance predicts, and it is positive when the cells are denser than the margins explain. Unlike efficacy it is a sum over the cells, which matters for the segmentation: the dynamic programme of section [9.4] maximises it directly.

The left panel of fig. [9.4] computes Q for the binarised running example. The row sums of the first cell’s machines add up to 11 and the column sums of its parts to 10, so chance would put 11⋅10∕18=6.11 links into it, against 10 observed. The second cell has an expected 3.11 against 7 observed. The excesses add up, divided by E=18, to Q=0.432; with the counts, Q=0.472. The highest value a cut can reach depends on the margins, so modularity values are compared between cuts of the same table, not between tables.

#### 9.3.4 Bond energy

The bond energy of McCormick, Schweitzer and White scores the order, not the cells [[7](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@mccormick:1972)]. It sums the products of horizontally and vertically adjacent entries,

| BE=∑i,jwij(wi,j+1+wi+1,j), | (9.7) |
|---|---|

so for a binary table it counts the pairs of neighbouring ones. The right panel of fig. [9.4] draws these bonds as short segments: the planted order has 21 of them, the recorded order of chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001) only 5. Bond energy needs no cells, which makes it a measure of how compact the order is before any cut, and it is the objective of the classical bond energy algorithm discussed in chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005). With the counts the products of the values are summed, here 256, so heavy links next to heavy links dominate.

Two properties make bond energy a useful companion of the crossing count. It splits into a horizontal part that depends only on the column order and a vertical part that depends only on the row order, so it rewards each order separately, and it is local: it sees only neighbours, while crossings compare every pair of links. A high bond energy with many crossings indicates an order that is compact in small patches but not globally consistent; a low crossing count with a low bond energy indicates a globally consistent order of a table with diffuse blocks. Reporting both, as the benchmark of chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005) does, separates the two cases.

![Figure 9.4](https://complexsystemsintelligence.github.io/cocross/book/main_web85x.svg)

Figure 9.4. Two value-based measures on the binarised running example. Left: modularity compares the links inside each cell with the number expected from the row sums (right margin) and column sums (bottom margin). Right: bond energy counts the pairs of horizontally or vertically adjacent ones, drawn as vermilion segments; it scores the order and needs no cells.

#### 9.3.5 Weighted, unweighted and binarised side by side

The measures can now be compared on one table. Table [9.1] collects every measure for the planted cells of the running example in four versions: the counts table scored unweighted and weighted, the counts table with a heavy exceptional link of weight five, and the binarised table. The counts of exceptional elements and voids are properties of the pattern and do not change; in the weighted column the exceptional elements are reported by their weight. The unweighted and the binarised columns agree everywhere, because the unweighted version counts every link as a one. The weighted column shows the two effects of the values: the light exceptional link raises the weighted efficacy above the unweighted one, the heavy one in the third column lowers it below, and the modularity rises because the heavy links sit inside the cells.

The table also shows which measures can be compared across its columns. Exceptional elements, voids and the unweighted efficacy describe the pattern and are the same in every column. The weighted efficacy and density are comparable with their unweighted counterparts, because they measure links in units of the mean link. The residue and the bond energy are not: they carry the units of the values, so the weighted column is larger simply because the counts are larger than one. Modularity is a share of the total weight and stays comparable, which is one reason to prefer it when tables with different value scales have to be compared.

Table 9.1. Every cell measure for the planted cells of the running example. Unweighted and weighted: the counts table with links counted as ones and with their values. Heavy exception: the same table with the exceptional link raised to five. Binarised: the binary table. In the efficacy row the weighted columns give the weighted grouping efficacy.

| measure | unweighted | weighted | heavy exception | binarised |
|---|---|---|---|---|
| exceptional elements | 1 | 1 | 5 | 1 |
| voids | 4 | 4 | 4 | 4 |
| density | 0.81 | 0.816 | 0.806 | 0.81 |
| grouping efficiency | 0.881 | 0.9 | 0.87 | 0.881 |
| grouping efficacy | 0.773 | 0.805 | 0.754 | 0.773 |
| mean squared residue | 0.108 | 2.315 | 2.315 | 0.108 |
| modularity | 0.432 | 0.472 | 0.415 | 0.432 |
| bond energy | 21 | 256 | 268 | 21 |

#### 9.3.6 Which measure to use

The measures behave differently when the cells deteriorate, and fig. [9.5] shows how, on planted cell formation instances of thirty machines and sixty parts where the true cells are known and only the noise changes. Panel (a) adds voids inside the cells: efficacy and density fall steeply and together, efficiency falls slowly, and modularity falls only a little, because the voids also lower the row and column sums and with them the weight that chance would place inside the cells. Panel (b) adds exceptional entries outside the cells: density does not notice them at all, efficacy and modularity fall, and efficiency again falls slowly. Panel (c) keeps the noise fixed and changes the number of planted cells: the efficiency stays at about 0.876 from two to ten cells, while the efficacy falls from 0.772 to 0.647 because a fixed share of exceptional entries means more of them in a table with more, smaller cells. Modularity rises over the first cells because its largest possible value grows with the number of cells: K perfect cells of equal weight give Q=1−1∕K. The flat efficiency curve is the inflation by empty outside entries that made Kumar and Chandrasekharan propose the efficacy.

![Figure 9.5](https://complexsystemsintelligence.github.io/cocross/book/figures/ch09_metric_response.png)

Figure 9.5. How four cell measures react to noise on planted cell formation instances with thirty machines and sixty parts, averaged over four instances: (a) growing share of voids inside the cells, (b) growing share of exceptional entries outside them, (c) growing number of planted cells at fixed noise.

The practical advice follows from these curves and from the hand examples. For binary tables use the grouping efficacy: it weighs both errors, ignores the empty outside entries and is comparable between tables. For weighted tables use the weighted efficacy or density, which keep the meaning of efficacy but let heavy links count more. For tables without zeros, where every entry carries a value, use the mean squared residue. Use modularity when the margins are very uneven, for example when a few rows or columns carry most of the weight, because it discounts what the margins already explain, and when the number of cells should be chosen by the measure itself. Report density per cell and bond energy as descriptions, not as objectives. Grouping efficiency is worth computing only to compare with older studies.

### 9.4 Cutting an order exactly

Finding cells from scratch is a clustering problem, and clustering is hard: the number of ways to split thirty machines into five groups exceeds 1018. Once an order is fixed the problem changes completely. A cell is now a run of consecutive elements, and choosing K cells means choosing K−1 cut points among n−1 gaps, which a dynamic programme does exactly. This is the reason for the two-step approach of the book: the hard combinatorial work goes into the order, where crossing minimisation has good heuristics, and the cut along the order is then exact.

#### 9.4.1 The recursion

Let the elements of the segmented set be in their order at positions 1,…,n, and let g(q,p) be the value of a cell that holds positions q+1 to p. If the value of a segmentation is the sum of the values of its cells, the best value f(p,k) of cutting the first p positions into k cells satisfies

| f(0,0)=0,f(p,k)=max⁡q<pf(q,k−1)+g(q,p), | (9.8) |
|---|---|

because the last of the k cells starts after some position q and the first q positions must then be cut into k−1 cells as well as possible. The table f has (n+1)(K+1) entries and each takes a maximum over at most n values, so the programme runs in O(n2K) time. Storing the maximising q with each entry lets the cut points be traced back from f(n,K).

Two details make the recursion work on a two-mode table. First, the value of a run of rows depends on which columns belong to it. The package assigns every column to the run that holds the weighted median of its links, the run where the column carries at least half its weight, so the value of a run is fixed by the run alone and the programme stays exact for this rule. After the programme every column is re-assigned to the cell where it has most weight, and a few alternating rounds re-cut the rows for these assignments while the score improves (refine_rounds). Second, efficacy and density are ratios, not sums. Dinkelbach’s method turns a ratio into a sequence of sums [[72](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@dinkelbach:1967)]: for a guess λ of the best ratio, the programme maximises the sum of the linearised cell values, inside links minus λ times voids, and the ratio of the resulting cut becomes the next guess. The guesses increase and stop at the optimum after a few rounds. Modularity is a sum over cells from the start, and the residue is minimised as a sum.

![Algorithm](https://complexsystemsintelligence.github.io/cocross/book/main_web86x.svg)

#### 9.4.2 The programme by hand

The recursion is easiest to follow on the six machines of the running example in their planted order, with modularity as the objective because it is a plain sum; fig. [9.6] shows the two tables of the programme. Panel (a) holds the value g(q,p) of every possible run: the row is the position q after which the run starts and the column the position p where it ends. The run of the first three machines, g(0,3)=0.216, and the run of the last three, g(3,6)=0.216, are the best single cells; the run of all six, g(0,6)=0, has zero modularity as every single cell does. Panel (b) fills f(p,k) row by row. The row k=1 copies g(0,p). For k=2 and p=6 the programme compares every last cut q: f(3,1)+g(3,6)=0.216+0.216 wins against, for example, f(2,1)+g(2,6)=0.173+0.173, so f(6,2)=0.432 with the last cut after position 3. The best three-cell cut reaches only f(6,3)=0.389, because any third cell splits a good one, so modularity chooses two cells. Tracing back from f(6,2) through the highlighted entries gives the planted cells.

![Figure 9.6](https://complexsystemsintelligence.github.io/cocross/book/main_web87x.svg)

Figure 9.6. The dynamic programme on the six machines of the running example (planted order, modularity). (a) The value of a cell holding positionsq+1to p. (b) The best value of cutting the first ppositions into kcells, with the position qof the last cut below each value. Highlighted entries form the best two-cell segmentation: cells1–3and 4–6.

The package call is one line. cells.[segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html) takes a fitted model (or a dict of orders with the schema), the set to cut and the objective; the listing fits the running example and cuts the machines with three objectives.

```
from cocross.cells import segment

model = CoCross(random_state=0).fit(rx.schema("binary"))
for obj in ("efficacy", "modularity", "msr"):
    c = segment(model, on="machines", objective=obj)
    print(obj, c.n_cells, c.sizes, round(c.score, 3))
names = c.set_labels
for k in range(c.n_cells):
    print(k, [names["machines"][i] for i in c.members(k)],
          [names["parts"][j] for j in c.members(k, "parts")])
```

```
efficacy 2 [3 3] 0.773
modularity 2 [3 3] 0.432
msr 2 [3 3] 0.075
0 [’M2’, ’M6’, ’M4’] [’P4’, ’P2’, ’P7’, ’P5’]
1 [’M5’, ’M3’, ’M1’] [’P3’, ’P6’, ’P1’]
```

All three objectives find the planted cells; the co-ordered order happens to list the second cell in the opposite direction, which does not matter for the cells. The [Cells](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html) result holds the cut positions, the cell label of every element of every linked set, the exceptional links and voids of every relation, the cell profiles, the score and the objective curve.

cells.[segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html)(model_or_orders, schema=None, on=None, objective="efficacy", n_cells="auto", capacity=None, capacity_relation=None, min_size=1, relation=None, max_cells=20, max_positions=1500, refine_rounds=5)

model_or_orders: a fitted [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html), a dict of orders with schema, or a matrix already in its order. on: the set whose order is cut. objective: "efficacy" (binarised links), "density" (weighted efficacy), "modularity" or "msr". n_cells: a number, or "auto" to take the best score up to max_cells (the elbow of the curve for "msr"). capacity, capacity_relation: at most capacity distinct linked elements per cell. min_size: smallest cell. relation: the relation to cut by (default the first active relation of on). max_positions: cuts on a coarse grid for very long orders. refine_rounds: re-cutting rounds after the columns are assigned. Returns a [Cells](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html) object: n_cells, boundaries, sizes, labels, members(k, set), exceptional, voids, profiles, score, efficacy, relation_efficacy, curve, loads, table.

#### 9.4.3 A realistic table

The same steps work unchanged on tables far too large to cut by hand. Figure [9.7] applies them to a cell formation instance of 30 machines and 60 parts with 5 planted cells, a quarter of the cell entries emptied and a few per cent exceptional entries added; the planted cells have an efficacy of 0.578. The table is co-ordered and the machines are cut with the efficacy objective. The heat map shows the machines in their co-ordered order and every part in the column block of the cell it is assigned to, in the co-ordered order within the block, with the cells framed and the exceptional links outlined; this is the figure that the first edition drew with the mosaic view, where three quarters of the area were empty blocks. The segmentation finds 7 cells with efficacy 0.553, 81 exceptional links and 92 voids. The adjusted Rand index of the machine cells against the planted ones is 0.83 and of the part cells 0.93: the large cells are found, and the extra cells are small pieces that the efficacy prefers to cut off because they raise the share of links inside.

Reading the figure from the cells outwards gives the practical result. Each frame is a machine group with its part family; the outlined entries outside the frames are the parts that would have to travel between groups, and the empty places inside the frames are the machines a family passes by without using. Rows or columns with several outlined entries are the candidates for duplication: a machine bought twice, or a part routed differently, removes them. Some exceptional entries are caused by the order itself, where two rows of different cells interleave; the cell-preserving co-ordering of chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) removes those, while the segmentation, which takes the order as given, cannot. The next section shows how the number of cells is chosen and why the objectives disagree about it.

![Figure 9.7](https://complexsystemsintelligence.github.io/cocross/book/figures/ch09_cells_heatmap.png)

Figure 9.7. A cell formation instance (thirty machines, sixty parts, five planted cells) cut into cells by the efficacy objective. The machines are in their co-ordered order, the parts grouped by their cells and co-ordered within each group. Green frames are the cells, vermilion outlines the exceptional links; the empty places inside the frames are the voids.

### 9.5 Choosing the number of cells

The dynamic programme gives the best segmentation for every number of cells K at once, as the last column of the table f. Choosing K is then a question of reading this curve, and fig. [9.8] draws it for the four objectives on the instance of fig. [9.7]. The dotted line marks the five planted cells and the circle the number each objective chooses.

![Figure 9.8](https://complexsystemsintelligence.github.io/cocross/book/figures/ch09_ncells.png)

Figure 9.8. Score of the best segmentation against the number of cells for the four objectives on the instance of the previous figure. The dotted line marks the five planted cells, the circle the number of cells each objective chooses: the maximum of the curve for the first three, the elbow for the mean squared residue, which always falls.

Efficacy and density rise steeply up to five cells and then stay almost flat; their maximum lies at 7 cells, slightly beyond the planted number, because cutting off a small piece with many voids raises the ratio a little. Modularity peaks at 5 cells: cutting a true cell in two removes more observed weight from inside the cells than the reduction of the expected weight gives back. The residue falls with every additional cell, since smaller cells are always more coherent, so it has no maximum; the package takes the elbow of the curve, the point farthest below the chord from K=1 to the largest K, here 5 cells.

The flat top of the efficacy curve is a warning, not a defect. It says that several numbers of cells are almost equally good, and the choice among them belongs to the analyst. When the cells will become machine groups in a factory, a small number of larger cells is usually preferred; when they will become topics of a document collection, finer cells may be welcome. Fixing n_cells, setting min_size to forbid tiny cells, or switching to modularity are the three ways to express this preference. The worked example at the end of the chapter compares them on the same instance.

### 9.6 Weighted or binarised cells

Weighted tables are often binarised before cells are cut, because the classical measures of cell formation are defined for zeros and ones. The hand example of section [9.3] showed that binarising changes the scores; this section shows that it can change the cells themselves. The table of fig. [9.9] has 20 machines and 24 products in four groups. Inside the groups the links are heavy, between three and six. The second and third groups are also tied by many light links of weight one, occasional use of a machine by products of the neighbouring group, and a few light links are scattered elsewhere; the mean link weight is 3.37.

![Figure 9.9](https://complexsystemsintelligence.github.io/cocross/book/figures/ch09_weighted_binary.png)

Figure 9.9. One weighted machine–product table in its co-ordered orders, cut twice. (a) Cut by the binarised score (grouping efficacy): the light occasional links between two groups count as full links and the two groups merge into one cell. (b) Cut by the weighted score (density): the light links become cheap exceptional elements (vermilion outlines) and the four groups are separated.

The binarised score sees the occasional links as full links. Between the second and third groups they are so many that a merged cell has fewer voids than two separate cells have exceptional elements, so the efficacy objective cuts 3 cells and merges the two groups (panel a). The weighted score measures each light link as a fraction of the mean link, so the same links are cheap exceptional elements, and the density objective cuts the 4 groups (panel b). Table [9.2] scores both cuts with both versions of the measures. The binarised cut has only 2 exceptional elements but 30 voids; the weighted cut has 46 exceptional links, all of them light, so their weight is also 46, and only 14 voids. Each cut wins under its own measure, and the modularity, which uses the weights, prefers the weighted cut in its weighted version.

Table 9.2. The two cuts of the previous figure scored by both versions of the measures: exceptional elements (count and weight), voids, grouping efficacy (GE), weighted grouping efficacy and modularity (Q).

| cut by | cells | exc. | exc. weight | voids | GE | weighted GE | Q | weighted Q |
|---|---|---|---|---|---|---|---|---|
| binarised (efficacy) | 3 | 2 | 2 | 30 | 0.824 | 0.832 | 0.508 | 0.58 |
| weighted (density) | 4 | 46 | 46 | 14 | 0.639 | 0.833 | 0.426 | 0.655 |

Neither answer is wrong. If any use of a machine by a product forces the two into the same cell, for example because the machine must be physically nearby, the binarised cut is right. If occasional use can be served by moving the part, the weighted cut is right and the light links are exactly the exceptional elements a planner would accept. The choice is a statement about the meaning of the link values, and it should be made explicitly, not by default. The package makes the default visible: [cell_metrics](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cell_metrics.html) chooses the weighted version when the absolute link values differ, and [segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html) uses binarised links for "efficacy" and the values for "density", "modularity" and "msr".

### 9.7 Cutting several relations at once

A schema with several relations offers several views of the same set, and each view may show only part of its structure. A product set linked to features, suppliers and production sites is a star (chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002)); the features may separate some product groups, the suppliers others. Cutting the product order by one relation uses one view; cells.[joint_segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.joint_segment.html) cuts it by all of them, with the objective summed over the relations (weighted by weights), so that a cut is good only when it is good for the relations together. The dynamic programme is the same: the value of a run is the sum of its values in the relations, which keeps it additive.

Figure [9.10] shows a star built to make the point. Thirty-two products fall into four groups; the features merge the first two groups, the suppliers the last two and the sites the middle two, so no relation alone separates all four. The star is co-ordered, and the mosaic view draws the three relations side by side with the product order shared by all blocks. Table [9.3] compares the cuts. Each relation alone produces four or five cells, but their adjusted Rand index against the planted groups is only 0.62, because each merges two groups and splits another by noise. The joint cut finds 4 cells with an index of 1. Its efficacy in each relation is lower than the efficacy of the cut made for that relation alone, which is the price of serving three relations with one cut; the cells it finds are the only ones that are true for all three.

![Figure 9.10](https://complexsystemsintelligence.github.io/cocross/book/figures/ch09_joint.png)

Figure 9.10. A star with a product set at the centre and three leaf relations, each of which separates only some of four product groups, co-ordered and cut jointly. The mosaic view shares the product order across the three blocks; the green frames are the joint cells, the same rows in every block.

Table 9.3. Cutting the product order of the star by one relation at a time and by all three jointly: number of cells, adjusted Rand index (ARI) of the product cells against the planted groups, and grouping efficacy in the relation(s) used.

| cut by | cells | ARI | efficacy |
|---|---|---|---|
| features alone | 4 | 0.62 | 0.673 |
| suppliers alone | 5 | 0.62 | 0.672 |
| sites alone | 4 | 0.62 | 0.650 |
| all three jointly | 4 | 1.00 | 0.57, 0.57, 0.55 |

The same mechanism handles one-mode relations. A set with a one-mode table, such as components with their design structure matrix, is cut along its single order with the one-mode table on the diagonal; with a two-mode relation in addition, the joint cut finds modules that are coherent both in their internal dependencies and in their links to the other set. When the order itself does not keep modules together, cutting it cannot recover them; the cell-preserving co-ordering of chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) (cells.[cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html)) alternates segmentation and ordering so that the cells stay runs of the order.

### 9.8 Capacity and the Pareto front

Cells in practice have limits. A group of products can be made on one machine only if all the tools it needs fit into the machine’s tool magazine, which has a fixed number of pockets. Darányi and co-authors formulated this tool assignment problem and solved it with a multi-objective hierarchical clustering [[3](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@daranyi:2023)]. Along an order the limit is easy to respect: the load of a run of products is the number of distinct tools linked to them, the dynamic programme forbids every run whose load exceeds the capacity, and the result is still exact. The capacity and capacity_relation arguments of [segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html) do this.

The tool assignment instance of cocross.datasets has 60 products, 120 tools, 6 machines and magazines of 40 pockets; products come in families with their own tool kits, and some general tools are used by many families. Figure [9.11](a) shows the co-ordered product–tool table cut without a limit: 11 cells with efficacy 0.467, the largest needing 38 tools. The vertical stripes are the general tools, which are needed in almost every cell and therefore count as exceptional links of whichever cell they are assigned to. Since the largest load is below the magazine, imposing the actual magazine changes nothing. Panel (b) imposes a tighter magazine of 30 pockets: the programme now needs 15 cells, splits the large families, and the largest load is exactly 30. Among the cells are single products that the order placed between families; forbidding them with min_size=3 gives 9 cells without a limit, but no feasible cut with the tight magazine at all, a reminder that size and capacity limits interact.

![Figure 9.11](https://complexsystemsintelligence.github.io/cocross/book/figures/ch09_capacity.png)

Figure 9.11. The product–tool table of the tool assignment instance, cut by the efficacy objective (a) without a capacity limit and (b) with a magazine of thirty tools per cell. The products are in their co-ordered order, the tools grouped by the cell they are assigned to. The vertical stripes are general tools used by many families.

How much does a smaller magazine cost? cells.[pareto_front](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.pareto_front.html) answers this for every number of cells at once: it runs the programme with the capacity as the quantity to minimise and reports, for each K, the smallest magazine that admits a segmentation into K cells, together with the extra load, the number of tools that have to be loaded into more than one cell. Figure [9.12] plots the front. One cell needs all 120 tools, two cells need 69, four need 47; the real magazine of 40 is reached with 6 cells (circle), at the price of 56 duplicated tools. Further cells lower the required magazine more and more slowly, to 27 at 14 cells, while the duplicated tools keep growing, to 143. Read the other way, the front gives the fewest cells for a given magazine, which is the question of the planner who has to buy machines.

![Figure 9.12](https://complexsystemsintelligence.github.io/cocross/book/figures/ch09_pareto.png)

Figure 9.12. The Pareto front of the tool assignment instance. (a) The smallest magazine that admits a segmentation of the co-ordered products into a given number of cells; the dashed line is the actual magazine and the circle the fewest cells that fit it. (b) The extra load, tools that must be loaded into several cells.

### 9.9 Tool switching along the order

If the products are made one after another on the same machine, the order itself matters, not only the cells. Each job needs a few tools, the magazine holds a limited number, and a tool missing for the next job has to be switched in. For a fixed sequence the best switching policy is known: before each job, load the missing tools and remove the tools whose next use lies farthest in the future (keep tool needed soonest, KTNS), which Tang and Denardo proved optimal [[73](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@tang:1988)]. The hard part is the sequence, and a co-ordered product list is a natural candidate, because co-ordering puts products with similar tool needs next to each other, which makes each tool’s column in the product–tool table a run of consecutive ones. A tool whose column is one run is loaded once and never removed while it is needed.

Figure [9.13] works the policy by hand on five jobs, five tools and a magazine of three. The magazine starts with the three tools needed soonest, T1, T2 and T3. Jobs J1 and J2 find their tools. Job J3 needs T4: of the tools in the magazine T2 is needed again latest (by J5), so T2 goes out. Job J4 needs T5, and T4 is never needed again, so it goes out. Job J5 needs T2 back, which costs a third switch. The package confirms 3 switches, and the better sequence J1, J5, J3, J2, J4, which keeps the jobs with T1 and T2 together, needs 2.

![Figure 9.13](https://complexsystemsintelligence.github.io/cocross/book/main_web88x.svg)

Figure 9.13. Tool switching by hand. Top: the tools each of five jobs needs. Bottom: the magazine of three pockets before each job under the policy that removes the tool needed farthest in the future; the three vermilion entries are the switches.

cells.[tool_switches](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.tool_switches.html) counts the switches of the order of a set under KTNS, together with the initial load and the number of breaks, the runs of consecutive jobs per tool minus one, which are the switches of a magazine that keeps only the tools of the current job. Figure [9.14] compares sequences of the tool assignment instance for magazines from twenty to eighty pockets. With the actual magazine of forty pockets the co-ordered sequence needs 80 switches after the first load of 40 tools, the sequence that lists the planted families one after another also 80, and random sequences 252 on average. The breaks show why: the co-ordered order has 316 breaks against 551 for a random order, so the tool columns are far closer to runs. With a small magazine of twenty pockets the planted family order is better than the co-ordered one, because a family’s tools then fill the magazine and the order of families matters more than the order inside them.

![Figure 9.14](https://complexsystemsintelligence.github.io/cocross/book/figures/ch09_switches.png)

Figure 9.14. Tool switches of the tool assignment instance under the keep-tool-needed-soonest policy for growing magazines: the co-ordered product order, the planted family order and twenty random sequences (mean and range).

The connection to crossings is direct. A tool column is a run of ones exactly when the product–tool table has the consecutive ones property for that column, and spectral seriation recovers such orders when they exist [[24](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@atkins:1998)]. Crossing minimisation does not optimise switches, but it favours orders with few breaks, and it does so for all relations of a schema at once, so the same order can also respect the machine–operator or product–fixture tables. For a dedicated solution the co-ordered sequence is a good start for a local search on the switches themselves.

### 9.10 Overlapping cells

Cells along an order cannot overlap, but real groups often do: a component belongs to two modules, a customer to two segments, a part to two families. The multi-block clustering of Kosztyán, Telcs and Abonyi finds overlapping blocks in high-dimensional binary data, each block a subset of elements in several dimensions [[2](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@kosztyan:2022)]. Co-ordering and block finding help each other. The co-ordered tables are a good start for the block search, and the blocks can be drawn on co-ordered tables, where overlapping blocks become visible as overlapping rectangles.

The link is made by treating the blocks as a set of their own. Every block becomes an element of a new set block, and its relation to every dimension is membership: the block is linked to the elements it contains. io.[from_blockclust](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_blockclust.html) builds this star with the blocks at the centre; the membership weight can be the purity of the block, its significance, or the contribution of each element, and elements that the block search tested and rejected can enter as negative links that push them away from the block. With co_membership=True every dimension also receives a one-mode context relation that counts the blocks two elements share. Co-ordering the star places overlapping blocks next to each other and puts the elements shared by two blocks between them.

Figure [9.15] shows a table of sixty rows and forty columns with four planted blocks, of which a third of the rows belong to two blocks. The blocks enter as a hub set and the schema is co-ordered. Panel (b) draws the membership of the rows in the blocks in the co-ordered row order: the blocks form a staircase, and the rows that belong to two blocks sit exactly where two steps meet. Of the 16 rows that belong to two blocks, 16 lie between the centres of their two blocks. Panel (a) shows the data in the same order, where the blocks overlap as a band instead of separating into rectangles. A segmentation of this order would have to put every shared row into one cell; the membership table keeps the overlap and shows it.

![Figure 9.15](https://complexsystemsintelligence.github.io/cocross/book/figures/ch09_overlap.png)

Figure 9.15. Overlapping blocks entered as a hub set and co-ordered with the data. (a) The table of sixty rows and forty columns in the co-ordered orders. (b) The membership of the rows in the four blocks in the same row order: rows shared by two blocks lie where two blocks meet.

Overlap also appears inside ordinary segmentations, in disguise. A row whose links are spread evenly over two cells is assigned to one of them and leaves exceptional links in the other; the vertical stripes of the general tools in fig. [9.11] are columns of this kind. Such elements are candidates for an overlapping description, and the cell profiles of a [Cells](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html) result, the mean link weight of every cell to every element of the other set, show them as elements with two high profile values. The cell-preserving ordering of chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) goes one step further and recognises elements linked to most cells as buses, which get a cell of their own.

### 9.11 Worked example: cell measures and objectives, weighted and binarised

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch09a_metrics.ipynb)[This example in the gallery, with its notebook and script: `ch09a_metrics.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09a_metrics.html)

This chapter defines the cell measures and cuts orders into cells. This example takes a cell formation instance with known cells, scores the planted cells with every measure, gives the links values and compares the weighted and the binarised measures, studies how the measures react to voids and exceptional elements, and finally cuts the co-ordered table with the four objectives of the segmentation.

The example is the script examples/book/ch09a_metrics.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09a_metrics.html) shows it with its outputs and offers it as a notebook.

#### 9.11.1 The data

Twenty machines and forty parts in four planted cells, with a fifth of the cell entries emptied (voids) and a few entries outside the cells (exceptional elements). The generator returns the planted cell label of every machine and part, so the measures can be computed for the true cells before any ordering.

```
import numpy as np
from sklearn.metrics import adjusted_rand_score

from cocross import CoCross, Schema, viz
from cocross.cells import cell_metrics, segment
from cocross.datasets import make_cell_formation

s, truth = make_cell_formation(
    20, 40, 4, voids=0.2, exceptional=0.04, random_state=1
)
W = s.relations[0].matrix.toarray()
rows, cols = truth["labels"]["machine"], truth["labels"]["part"]
print(s)
print(
    f"links {int(W.sum())}, planted efficacy "
    f"{truth[’grouping_efficacy’]:.3f}"
)
```

```
Schema(sets=[machine(20), part(40)], relations=[routing[core]], kind=’pair’)
links 170, planted efficacy 0.652
```

#### 9.11.2 Every measure for the planted cells

[cell_metrics](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cell_metrics.html) takes the matrix and the cell label of every row and column. On a binary table the weighted and the unweighted versions agree; the grouping efficiency is much higher than the efficacy, because most entries outside the cells are zeros.

```
m = cell_metrics(W, rows, cols)
for key in (
    "exceptional",
    "voids",
    "density",
    "grouping_efficiency",
    "grouping_efficacy",
    "modularity",
    "msr",
    "bond_energy",
):
    print(f"{key:20s} {m[key]:8.3f}")
print(
    m["cells"][
        ["cell", "n_rows", "n_cols", "links", "voids", "density"]
    ]
)
```

```
exceptional            24.000
voids                  54.000
density                 0.730
grouping_efficiency     0.845
grouping_efficacy       0.652
modularity              0.608
msr                     0.152
bond_energy           187.000
   cell  n_rows  n_cols  links  voids  density
0     0       5      10     38     12     0.76
1     1       5      10     35     15     0.70
2     2       5      10     37     13     0.74
3     3       5      10     36     14     0.72
```

#### 9.11.3 Giving the links values

A weighted version of the same table: links inside the cells get values from three to six (routine use), links outside get one (occasional use). The pattern is the same, so the counts of exceptional elements and voids do not change, but the weighted efficacy rises, because the exceptional links are light. Making the exceptional links heavy instead lowers it below the binary value.

```
rng = np.random.default_rng(0)
inside = rows[:, None] == cols[None, :]
Wv = np.where(inside, rng.integers(3, 7, W.shape), 1) * W
heavy = np.where(inside, Wv, 6 * W)
print("table        GE     wGE    Q      wQ")
for name, A in (
    ("binary", W),
    ("light exc.", Wv),
    ("heavy exc.", heavy),
):
    u = cell_metrics(A, rows, cols, weighted=False)
    w = cell_metrics(A, rows, cols, weighted=True)
    print(
        f"{name:11s} {u[’grouping_efficacy’]:.3f}  "
        f"{w[’weighted_grouping_efficacy’]:.3f}  "
        f"{u[’modularity’]:.3f}  {w[’modularity’]:.3f}"
    )
```

```
table        GE     wGE    Q      wQ
binary      0.652  0.652  0.608  0.608
light exc.  0.652  0.733  0.608  0.714
heavy exc.  0.652  0.625  0.608  0.571
```

#### 9.11.4 How the measures react to voids

The same generator with a growing share of voids and the planted cells kept. Efficacy falls fastest, efficiency slowly; modularity falls least, because voids also lower the margins.

```
print("voids  efficiency  efficacy  modularity")
for v in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5):
    sv, tv = make_cell_formation(
        20, 40, 4, voids=v, exceptional=0.04, random_state=1
    )
    r = cell_metrics(
        sv.relations[0].matrix.toarray(),
        tv["labels"]["machine"],
        tv["labels"]["part"],
    )
    print(
        f"{v:5.1f}  {r[’grouping_efficiency’]:10.3f}"
        f"  {r[’grouping_efficacy’]:8.3f}  {r[’modularity’]:10.3f}"
    )
```

```
voids  efficiency  efficacy  modularity
  0.0       0.980     0.893       0.643
  0.1       0.920     0.786       0.629
  0.2       0.845     0.652       0.608
  0.3       0.797     0.567       0.591
  0.4       0.755     0.491       0.571
  0.5       0.720     0.429       0.550
```

#### 9.11.5 How the measures react to exceptional elements

Now the voids are fixed and the exceptional share grows. Density does not see exceptional elements at all; efficacy and modularity do.

```
print("exceptional  density  efficacy  modularity")
for e in (0.0, 0.03, 0.06, 0.09, 0.12):
    se, te = make_cell_formation(
        20, 40, 4, voids=0.2, exceptional=e, random_state=1
    )
    r = cell_metrics(
        se.relations[0].matrix.toarray(),
        te["labels"]["machine"],
        te["labels"]["part"],
    )
    print(
        f"{e:11.2f}  {r[’density’]:7.3f}  "
        f"{r[’grouping_efficacy’]:8.3f}  {r[’modularity’]:10.3f}"
    )
```

```
exceptional  density  efficacy  modularity
       0.00    0.730     0.730       0.750
       0.03    0.730     0.673       0.646
       0.06    0.730     0.632       0.574
       0.09    0.730     0.573       0.476
       0.12    0.730     0.537       0.420
```

#### 9.11.6 Co-ordering and cutting with four objectives

The table is co-ordered and the machine order is cut with every objective. The adjusted Rand index compares the machine cells with the planted ones. On this clean instance all four objectives recover the four planted cells exactly; the chapter shows a noisier instance where they disagree about the number of cells.

```
model = CoCross(random_state=0).fit(s)
print("objective   cells  efficacy  exc  voids  ARI")
for obj in ("efficacy", "density", "modularity", "msr"):
    c = segment(model, on="machine", objective=obj)
    ari = adjusted_rand_score(rows, c.labels["machine"])
    print(
        f"{obj:10s}  {c.n_cells:5d}  {c.efficacy:8.3f}"
        f"  {len(c.exceptional[’routing’]):3d}"
        f"  {c.voids[’routing’]:5d}  {ari:4.2f}"
    )
```

```
objective   cells  efficacy  exc  voids  ARI
efficacy        4     0.652   24     54  1.00
density         4     0.652   24     54  1.00
modularity      4     0.652   24     54  1.00
msr             4     0.652   24     54  1.00
```

#### 9.11.7 The weighted table cut by the binarised and the weighted score

On the weighted table the efficacy objective uses binarised links and the density objective the values. The binarised score keeps the four planted cells; the weighted score cuts one more, because the random values make part of one cell lighter than the rest, and a light part of a cell is cheap to cut off when links are measured by weight.

```
sw = Schema()
sw.add_set("machine", labels=s.sets["machine"].labels)
sw.add_set("part", labels=s.sets["part"].labels)
sw.add_relation("machine", "part", Wv, name="routing")
mw = CoCross(random_state=0).fit(sw)
for obj in ("efficacy", "density"):
    c = segment(mw, on="machine", objective=obj)
    ari = adjusted_rand_score(rows, c.labels["machine"])
    print(f"{obj:8s} cells {c.n_cells}, ARI {ari:.2f}")
```

```
efficacy cells 4, ARI 1.00
density  cells 5, ARI 0.93
```

#### 9.11.8 Fixing the number of cells

The curve of the best score for every number of cells shows a clear maximum at four cells. Fixing n_cells gives the best cut for any other number; the Rand index shows what a wrong choice costs.

```
c = segment(model, on="machine", objective="efficacy", max_cells=8)
print(c.curve.round(3).to_string(index=False))
print("cells  efficacy  ARI")
for k in (2, 3, 4, 5, 6):
    c = segment(model, on="machine", n_cells=k)
    ari = adjusted_rand_score(rows, c.labels["machine"])
    print(f"{k:5d}  {c.efficacy:8.3f}  {ari:4.2f}")
```

```
 n_cells  score
       1  0.212
       2  0.377
       3  0.478
       4  0.652
       5  0.648
       6  0.636
       7  0.619
       8  0.602
cells  efficacy  ARI
    2     0.377  0.46
    3     0.478  0.68
    4     0.652  1.00
    5     0.648  0.93
    6     0.636  0.86
```

#### 9.11.9 The cells drawn

```
c = segment(model, on="machine", objective="efficacy")
fig = viz.[heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html)(
    model, cells=c, labels=False, colorbar=False, group_cells=True
)
```

![Figure 9.16](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch09a_1.png)

Figure 9.16. The cell formation instance in its co-ordered orders, cut by the efficacy objective. Frames are cells, outlined entries exceptional links, empty places inside the frames voids. The columns are drawn grouped by cell, so that every cell reads as one block.

#### 9.11.10 What next

Before cutting, decide what the link values mean: if any use forces a machine and a part into the same cell, cut by the binarised efficacy; if light links may cross cells, cut by the weighted density. Then read the curve over the number of cells and fix n_cells or min_size when its top is flat.

### 9.12 Worked example: tool magazines: capacity, Pareto front and tool switches

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch09b_capacity.ipynb)[This example in the gallery, with its notebook and script: `ch09b_capacity.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09b_capacity.html)

This chapter adds a capacity to the segmentation and reads an order as a production sequence. This example follows the tool assignment problem: products need tools, every cell of products must fit a machine’s tool magazine, and the products of a cell are made one after another, so the number of tool switches depends on their order. It co-orders the product–tool table, cuts it with and without the magazine, computes the Pareto front between the number of cells and the magazine, and counts the tool switches of several sequences.

The example is the script examples/book/ch09b_capacity.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09b_capacity.html) shows it with its outputs and offers it as a notebook.

#### 9.12.1 The data

Sixty products, a hundred and twenty tools and six machines. Products come in families with their own tool kits, and some general tools are needed by many families. The second relation says which tool fits which machine; it is a context relation with a small coupling.

```
import numpy as np

from cocross import CoCross, viz
from cocross.cells import pareto_front, segment, tool_switches
from cocross.datasets import tool_assignment

s, truth = tool_assignment(random_state=0)
print(s)
print("magazine:", truth["magazine"], " families:", truth["n_blocks"])
model = CoCross(random_state=0).fit(s)
print(
    "crossing ratios:",
    {k: round(v, 3) for k, v in model.crossing_ratios_.items()},
)
```

```
Schema(sets=[product(60), tool(120), machine(6)], relations=[uses[core], fits[co ...
magazine: 40  families: 8
crossing ratios: {’uses’: 0.35, ’fits’: 0.798}
```

#### 9.12.2 Cells without a limit

The co-ordered product order is cut by the efficacy objective. The table of the result lists every cell with its positions, size, the number of tools assigned to it and its voids.

```
free = segment(model, on="product", relation="uses")
print(free)
print(free.table.to_string(index=False))
```

```
Cells(on=’product’, objective=’efficacy’, n_cells=11, sizes=[8, 7, 6, 1, 9, 8, 8 ...
 cell  first  last  size  n_tool  weight_in  voids
    0      0     7     8      14       79.0     33
    1      8    14     7      16       63.0     49
    2     15    20     6      15       59.0     31
    3     21    21     1       0        0.0      0
    4     22    30     9      18       95.0     67
    5     31    38     8      15       69.0     51
    6     39    46     8      15       69.0     51
    7     47    52     6      14       51.0     33
    8     53    53     1       0        0.0      0
    9     54    54     1       0        0.0      0
   10     55    59     5      13       46.0     19
```

#### 9.12.3 The load of every cell

The load is the number of distinct tools a cell needs. Passing a very large capacity returns the loads without changing the cut.

```
loads = segment(
    model,
    on="product",
    relation="uses",
    n_cells=free.n_cells,
    capacity=10**6,
).loads
print("loads:", loads.tolist(), " largest:", int(loads.max()))
```

```
loads: [27, 27, 24, 10, 38, 22, 34, 33, 10, 11, 23]  largest: 38
```

#### 9.12.4 The Pareto front

For every number of cells the front gives the smallest magazine that admits a segmentation, the total load and the extra load (tools loaded into more than one cell). More cells need smaller magazines but duplicate more tools.

```
front = pareto_front(
    model, on="product", capacity_relation="uses", max_cells=12
)
print(
    front[
        ["n_cells", "min_capacity", "total_load", "extra_load"]
    ].to_string(index=False)
)
```

```
 n_cells  min_capacity  total_load  extra_load
       1         120.0       120.0         0.0
       2          69.0       131.0        11.0
       3          56.0       140.0        20.0
       4          47.0       152.0        32.0
       5          41.0       162.0        42.0
       6          39.0       176.0        56.0
       7          38.0       186.0        66.0
       8          36.0       197.0        77.0
       9          33.0       207.0        87.0
      10          32.0       217.0        97.0
      11          31.0       229.0       109.0
      12          30.0       239.0       119.0
```

#### 9.12.5 A parameter study on the magazine

For a range of magazines the front gives the fewest cells, and the dynamic programme then cuts that many cells under the limit, exactly. A larger magazine allows fewer, larger cells, which hold more voids, so the efficacy falls as the magazine grows.

```
print("magazine  cells  largest load  efficacy")
for cap in (30, 35, 40, 50, 70):
    k = int(front.loc[front["min_capacity"] <= cap, "n_cells"].min())
    c = segment(
        model, on="product", relation="uses", capacity=cap, n_cells=k
    )
    print(
        f"{cap:8d}  {k:5d}  {int(c.loads.max()):12d}  {c.efficacy:8.3f}"
    )
```

```
magazine  cells  largest load  efficacy
      30     12            30     0.458
      35      9            34     0.459
      40      6            40     0.365
      50      4            47     0.300
      70      2            69     0.183
```

#### 9.12.6 Tool switches of the co-ordered sequence

Read the product order as a production sequence. [tool_switches](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.tool_switches.html) applies the keep-tool-needed-soonest policy, optimal for a fixed sequence, and also reports the breaks: runs of consecutive products per tool, minus one.

```
for cap in (30, 40, 60):
    r = tool_switches(
        model, on="product", relation="uses", capacity=cap
    )
    print(
        f"magazine {cap}: switches {r[’switches’]}, "
        f"breaks {r[’breaks’]}, initial load {r[’initial’]}"
    )
```

```
magazine 30: switches 96, breaks 316, initial load 30
magazine 40: switches 80, breaks 316, initial load 40
magazine 60: switches 60, breaks 316, initial load 60
```

#### 9.12.7 Against random sequences

Random product sequences need far more switches, because their tool columns are broken into many runs.

```
rng = np.random.default_rng(0)
print("magazine  co-ordered  random (mean of 20)")
for cap in (30, 40, 60):
    cc = tool_switches(
        model, on="product", relation="uses", capacity=cap
    )["switches"]
    rand = 
    for _ in range(20):
        orders = dict(model.orders_)
        orders["product"] = rng.permutation(len(orders["product"]))
        rand.append(
            tool_switches(
                orders, s, on="product", relation="uses", capacity=cap
            )["switches"]
        )
    print(f"{cap:8d}  {cc:10d}  {np.mean(rand):19.1f}")
```

```
magazine  co-ordered  random (mean of 20)
      30          96                335.4
      40          80                253.4
      60          60                141.2
```

#### 9.12.8 The capacity-bound cells drawn

```
k = int(front.loc[front["min_capacity"] <= 30, "n_cells"].min())
cap = segment(
    model, on="product", relation="uses", capacity=30, n_cells=k
)
fig = viz.[heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html)(
    model,
    relation="uses",
    cells=cap,
    labels=False,
    colorbar=False,
    highlight_exceptions=False,
    group_cells=True,
)
```

![Figure 9.17](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch09b_1.png)

Figure 9.17. The co-ordered product–tool table cut into the fewest cells that fit a magazine of thirty tools. The vertical stripes are general tools used by many families.

#### 9.12.9 What next

The front tells the planner how many machines a magazine size implies; the switches tell the shop floor how good the co-ordered sequence is. A local search on the switches themselves, started from the co-ordered sequence, is the natural next step, and chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014) develops the case with element weights (product volumes).

In a nutshell: From orders to cells

- A cell is a group of rows with a group of columns. Links outside the cells are exceptional elements, empty entries inside them are voids, and every cell measure is built from these counts or their weighted versions.
- Grouping efficacy weighs both errors against the links and is the measure for binary tables; grouping efficiency is inflated by the empty outside entries. The weighted efficacy measures links in units of the mean link, the mean squared residue judges tables without zeros, modularity discounts what the margins explain, and bond energy scores the order itself.
- Weighted and binarised tables can give different cells: binarising turns occasional light links into full links and can merge groups. The choice is a statement about what the link values mean.
- Once the order is fixed, cells are runs, and the best cut points are found exactly by dynamic programming; ratio objectives are handled by Dinkelbach’s method, and the curve of the best score over the number of cells shows how many cells the data support.
- Several relations are cut jointly by summing their objectives; a capacity such as a tool magazine is checked per cell, and the Pareto front gives the magazine every number of cells needs.
- Read as a production sequence, a co-ordered order has few tool switches, because it turns tool columns into runs; overlapping blocks enter as a hub set and are drawn on the co-ordered tables.
