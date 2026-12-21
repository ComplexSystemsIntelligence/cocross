# 15 Evaluation, limits and software design

> The fourteen chapters before this one built a method and showed it at work. This last chapter steps back and asks how good the method is, where it fails and how the software is put together.

Source: https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html

## Chapter 15
Evaluation, limits and software design

The fourteen chapters before this one built a method and showed it at work. This last chapter steps back and asks how good the method is, where it fails and how the software is put together. After reading it you will be able to judge a co-ordered picture by three yardsticks (the exact optimum, a planted truth and chance), to read the two benchmark reports that come with the package, to estimate how long a fit of your data will take and how much memory it needs, to recognise the four kinds of data on which co-ordering misleads (modules that must stay whole, very dense tables, overlapping groups and consecutive-ones tables) together with the remedy for each, to extend the package with your own orders, start points and local searches, and to choose between cocross and the other software for ordering tables.

### 15.1 Three yardsticks for an order

An order of a table cannot be checked against a single right answer, because most tables have none. Three yardsticks are nevertheless available, and each answers a different question. The first is the exact optimum of the crossing objective, which tells how far a heuristic is from the best possible order; it can be computed only for small problems, but for those it is unambiguous. The second is a planted truth: a generator from chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003) hides blocks, bands or modules in a table, shuffles the rows and columns, and the method is asked to find them again. The third is chance: a table of the same size and density without any structure, which shows how good an order looks when there is nothing to find. A method is trustworthy when it comes close to the exact optimum on small problems, recovers planted structure when there is some, and does not invent structure when there is none.

The three yardsticks can be read on the running example of Part I, the table of six machines and seven parts of chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001), which is small enough for the exact solver of [seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html) to prove its optimum. The listing enters the table in its recorded order, orders it exactly and by the barycentre, and prints the crossings of the orders together with their expectation under random orders.

```
import numpy as np
from cocross import metrics, seriate

W = np.array([[1, 0, 0, 0, 0, 1, 0],    # M1   (columns P1 ... P7)
              [0, 1, 0, 1, 0, 0, 1],    # M2
              [1, 0, 1, 0, 0, 1, 0],    # M3
              [0, 1, 0, 0, 1, 1, 1],    # M4
              [0, 0, 1, 0, 0, 1, 0],    # M5
              [0, 1, 0, 1, 1, 0, 1]])   # M6
exact = seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(W, "exact")
bary = seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(W, "barycenter", random_state=0)
print("recorded order:", metrics.[crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html)(W))
print("exact optimum: ", exact.[crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html), exact.info["optimal"])
print("barycentre:    ", bary.crossings)
print("expected:      ", metrics.[expected_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.expected_crossings.html)(W))
```

```
recorded order: 51.0
exact optimum:  11.0 True
barycentre:     11.0
expected:       58.5
```

Figure [15.1] places these numbers on one axis of crossings. On the right is chance: random orders give 58.5 crossings on average, with a standard deviation of 10.3 (the band), and the recorded order, with 51 crossings, lies inside the band, so it carries no information for the reader. On the left are the planted order, with 13 crossings, and the proved optimum, 11, which the barycentre reaches. The optimum lies below the planted truth, an effect that returns on every benchmark of this chapter, and both lie far outside anything chance produces. Their crossing ratios, the crossings divided by the expectation, are 0.188 and 0.222, against 0.872 for the recorded order.

![Figure 15.1](https://complexsystemsintelligence.github.io/cocross/book/main_web107x.svg)

Figure 15.1. The three yardsticks on the running example: the proved optimum, reached by the barycentre, and the planted order on the left; the recorded order and the expectation under random orders on the right, where the grey band spans one standard deviation of the crossings of random orders on either side of their mean.

The package carries two benchmark scripts that apply these yardsticks to many instances, and the figures of the next four sections are drawn from their output. benchmarks/run.py evaluates the co-ordering of whole schemas: stars, chains, cycles, twisted cycles and design structure matrices with planted blocks, the one-sided problem against its exact optimum, the runtime of counting and fitting as the data grow, and the multilevel scheme. benchmarks/seriation.py evaluates the single-table methods of chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005) on the pattern gallery of chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003) and on two real tables. Both write their raw results as CSV files and a report in Markdown to benchmarks/results (benchmark.md and seriation.md); the figure script of this chapter reads the CSV files, so the book always quotes the last run. Figure [15.2] shows the plan that both scripts follow.

![Figure 15.2](https://complexsystemsintelligence.github.io/cocross/book/main_web108x.svg)

Figure 15.2. The plan of the two benchmark scripts. Instances come from generators with a planted truth, from real tables and from random tables without structure; every method orders every instance, and the orders are scored by the yardsticks before the results are written as CSV files and Markdown reports.

The yardsticks are measured in units that were introduced earlier in the book. The crossing ratio of chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) divides the weighted crossings of an order by their expectation under random orders, so that 1 means no better than chance and values far below 1 mean many links run in parallel. For a whole schema the objective is the sum of the crossing ratios of the core relations, and the benchmark of schemas reports it relative to the objective of the planted orders: a value below 1 means that the method found orders with fewer crossings than those used to generate the data. This is not a paradox. Within a planted block the order of the elements is arbitrary, and noise links make the planted orders sub-optimal for the table that was actually drawn, so a good optimiser beats the truth on its own objective. Whether it also keeps the planted blocks together is a separate question, and the second half of the chapter shows that the answer is not always yes.

### 15.2 How close the heuristics come to the optimum

The cleanest test of a heuristic is the one-sided problem of chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004): one side of a table fixed, the other free, and the exact optimum computable as a linear ordering problem. The benchmark draws tables with 10 to 25 free rows and a fixed column order, with noise 0.05 or 0.2, five seeds each, and solves every instance exactly with the mixed-integer solver of exact.[solve_lop](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.solve_lop.html). Optimality was proved in 100 % of the runs, and the solver needed on average 0.074 s for 25 free elements, so these instances are large enough to be non-trivial and small enough to be certain.

Figure [15.3] shows the excess of five heuristics over the optimum. Each dot is one instance, and the short bar marks the mean of a method for one size. The plain barycentre is on average 1.68 % above the optimum, with a worst case of 7.04 %; the median is on average 1.61 % above it but has the worst single instance, 11.54 %. A pass of adjacent exchanges after the barycentre leaves at most 1.22 %, and sifting after the barycentre reaches the optimum in every run (worst case 0 %), as does sifting from a random start. Two lessons follow. The barycentre is a very good first step but rarely the last one, and the cheap local searches of chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) close almost the whole remaining gap. Noise does not make the problem harder for the heuristics: with 20 % noise the barycentre is closer to the optimum than with 5 %, presumably because noisy rows have more links, and the barycentre of a row with many links depends less on the position of any one of them.

![Figure 15.3](https://complexsystemsintelligence.github.io/cocross/book/figures/ch15_onesided.png)

Figure 15.3. Excess crossings of five one-sided heuristics over the exact optimum, for tables with 10 to 25 free rows and two noise levels. Each dot is one instance and each bar the mean of a method; sifting after the barycentre and sifting from a random start reach the optimum in every instance.

The one-sided result does not carry over to whole schemas without a caveat. In a schema every set is free, the objective couples many relations, and no exact solver is practical beyond small cases (chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) explains why the problem is NP-hard). The proved optimality of the one-sided steps therefore guarantees only that each step of a sweep is close to the best response to the other orders, not that the sweep ends at the global optimum. For whole schemas the planted truth has to stand in for the optimum, which is the subject of the next section.

### 15.3 Co-ordering planted schemas

The benchmark of schemas generates five kinds of instance with the generators of chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003): a star with a centre of 60 elements and three leaves, a chain of four sets, a cycle of four sets, a twisted cycle in which the blocks of the last relation do not match those of the first, and a design structure matrix of 60 components with buses. Each is drawn with noise 0.02, 0.05 and 0.1 and two seeds, 30 instances in all. Seven methods order every instance: random orders, one spectral seriation of the union graph with raw weights, the balanced spectral start of order.[spectral_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.spectral_orders.html) alone, one barycentre run from a random start, the median and the barycentre with the default eight starts, and the barycentre followed by sifting.

Figure [15.4] plots the objective of each method relative to the planted objective, one panel per kind of schema and one line per method. Random orders lie far above the plot (on average 1.94 times the planted objective) and are left out. The dashed line at 1 is the planted truth. On the star the two spectral methods are no better than the truth, at about 1 with little noise, while every sweep-based method is well below it; on the chain and the cycle the spectral methods are below 1 but clearly above the sweeps. The twisted cycle and the design structure matrix give the lowest relative values, because their planted orders are far from crossing-optimal: the twist makes one relation disagree with the others, and the buses of a DSM, which the generator puts at the end, cross almost everything there. Barycentre with sifting is the best method in 15 of the 15 combinations of kind and noise.

![Figure 15.4](https://complexsystemsintelligence.github.io/cocross/book/figures/ch15_planted.png)

Figure 15.4. Objective of six methods relative to the objective of the planted orders on planted schemas, by kind of schema and noise (mean of two seeds). Values below the dashed line mean fewer crossings than the planted truth; sweeps with several starts and a final sifting are the best in every panel.

Averaged over all instances, the union-graph seriation reaches 0.82 of the planted objective and the balanced spectral start 0.82; one barycentre run from a random start reaches 0.77, the median and the barycentre with eight starts 0.75 and 0.75, and the barycentre with sifting 0.73. The differences between the last four are small next to the gap between them and the spectral methods. A single run from a random start is cheap, 0.036 s per instance against 0.29 s for eight starts and 0.42 s with sifting, but on 3 combinations it ends worse than the spectral start alone; restarts and the spectral start are insurance against bad local optima rather than a source of large average gains. The median beats the barycentre on 6 of the fifteen combinations, which agrees with its robustness to stray links (chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004)). The spectral start itself takes about 3.4 ms, so there is no reason ever to skip it.

The relative objective says nothing about whether the planted blocks were found. All sweep-based methods reach fewer crossings than the planted orders, and on a star with noise 0.1 barycentre with sifting stands at 0.86 of the planted objective; the price of these savings is paid in contiguity of the blocks, as section [15.7] shows. A benchmark of crossings alone would call every one of these orders a success.

### 15.4 Single-table methods side by side

The benchmark of single-table methods runs the fifteen methods of seriate.METHODS on the eight patterns of datasets.[bipartite_pattern](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.bipartite_pattern.html) (blocks, bicliques, checkerboard, nested, banded, staircase, power-law and random), each with four groups and 5 % of the entries flipped, at two sizes (30×40 and 200×300) and with 3 seeds. Rows and columns are shuffled before ordering. The six patterns from blocks to staircase are called structured below; the power-law table has a degree structure but no groups, and the random table has nothing to find.

Figure [15.5] is the main result: one row per method, one column per pattern, and the mean crossing ratio in each cell, with light cells for low ratios. The crossing heuristics (barycentre, median, greedy insertion, adjacent exchange, sifting, the exact one-sided alternation and simulated annealing) form a nearly uniform light band. On the structured 30×40 tables their mean ratios range from 0.395 for annealing and sifting to 0.402 for the plain barycentre, while the planted orders have 0.61. At 200×300 the same methods reach 0.463 to 0.468 against 0.627 for the planted orders. Reciprocal averaging is the best method that does not count crossings, at 0.428 and 0.491; spectral seriation follows at 0.492 and 0.535.

![Figure 15.5](https://complexsystemsintelligence.github.io/cocross/book/figures/ch15_seriation_heat.png)

Figure 15.5. Mean crossing ratio of fifteen single-table methods on eight patterns with 5 % noise, for small and large tables (three seeds). Light cells are good orders; the crossing heuristics form a uniform light band, rank order clustering, bond energy and optimal leaf ordering fall behind, and the exact method refuses the large tables.

The darker rows of the figure are the classical methods of combinatorial data analysis, and each has a clear reason for its place. Rank order clustering sorts rows and columns by their binary patterns read as numbers, so a single stray entry in a leading column moves a row far away; its mean ratios are 0.76 and 0.843, and on the nested 30×40 tables it is worse than random, at 1.09. Bond energy (0.574 and 0.769) and optimal leaf ordering (0.542 and 0.588) order the rows and the columns separately: each puts the rows of a block together and the columns of a block together, but nothing makes the sequence of row blocks follow the sequence of column blocks, and a misaligned sequence costs many crossings. The nested column shows a different effect. The planted nested order, with the staircase in the upper left corner as ecologists draw it, has a ratio of 1.3, and so does the order by degree; crossing minimisers turn the staircase to the other diagonal by reversing one side. For this convention, crossings are the wrong yardstick.

The random column calibrates the scale. On random 30×40 tables the best method reaches a ratio of 0.58, on random 200×300 tables 0.85. A ratio around these values on real data of the same size and density means no structure beyond chance; section [15.6] returns to this point, because the value depends strongly on size and density.

#### 15.4.1 Two criteria that disagree

Crossings are one criterion among several, and the classical methods were designed for others. Figure [15.6] places every method by its mean crossing ratio on the structured tables (horizontal axis) and its bond energy relative to the best bond energy any method reached on the same table (vertical axis); open circles are the small tables, filled circles the large ones, and a thin line joins the two points of a method. Bond energy, the sum of products of neighbouring entries of chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005), rewards neighbouring rows and columns that look alike, whatever happens elsewhere in the table. The two criteria pull apart. Bond energy ordering reaches 0.999 of the best bond energy on the small tables, as it should, but ranks 11th of 14 by crossings; annealing on crossings is first by crossings and reaches 0.934 of the best bond energy. Optimal leaf ordering sits near bond energy, high on the vertical axis and far to the right.

![Figure 15.6](https://complexsystemsintelligence.github.io/cocross/book/figures/ch15_criteria.png)

Figure 15.6. Every single-table method placed by its mean crossing ratio and its relative bond energy on the structured tables, small (open circles) and large (filled circles). Crossing heuristics are in the upper left, classical seriation methods high but far to the right: the two criteria reward different orders.

The disagreement is not a defect of either criterion but a difference in what they reward. Bond energy and leaf ordering look only at neighbours, so they produce tight local similarity and do not care about the sequence of blocks; crossings look at every pair of links, so they care about the global arrangement and tolerate some local roughness. For a single table whose rows and columns may be read separately, as in a dendrogram-ordered heat map, the local criteria are fine. For linked tables, where the order of a set must serve several relations and the reader follows links from one table to the next, the global criterion is the one that matters, which is why cocross is built on crossings. The package reports both (metrics.[bond_energy](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.bond_energy.html) and metrics.[crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html)), and seriate.[compare](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.compare.html) prints them side by side, so that the choice can be made with the numbers in view.

#### 15.4.2 Time against quality

The last view of the single-table benchmark weighs quality against time. Figure [15.7] plots, on logarithmic axes, the mean time per 200×300 table against the crossings above the fewest any method found on the same table. On the large tables the plain barycentre needs 1.08 s and stays 1.18 % above the best order found; the median needs 0.81 s for a gap of 0.32 %, sifting 1.24 s and greedy insertion 2.72 s. Reciprocal averaging needs only about 10 ms but leaves 7.2 %. The exact method is the slowest on the small tables (0.6 s per table) and is not run on the large ones, because it refuses sides of more than 60 elements.

![Figure 15.7](https://complexsystemsintelligence.github.io/cocross/book/figures/ch15_time_quality.png)

Figure 15.7. Mean time per table against the crossings above the best order found on the same table, for the structured patterns of 200 by 300 (gaps below 0.03 % are drawn at 0.03 %). Blue: crossing heuristics; green: spectral and correspondence methods; vermilion: classical seriation; grey: random order and order by degree.

The two real tables of the benchmark tell the same story at a smaller scale. On the Southern Women table of chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001) the barycentre and the local searches reach a crossing ratio of 0.358, bond energy 0.527 and optimal leaf ordering 0.697. On the Les Misérables co-appearance table, which is one-mode, annealing reaches 0.254, the barycentre 0.26 and reciprocal averaging 0.263, while rank order clustering stays at 0.691. In practice the barycentre with a local search is the default for one table, reciprocal averaging is a fast and respectable alternative when time matters more than the last per cent, and annealing is worth its time only when the last per cent matters.

### 15.5 Runtime, memory and scale

The cost of co-ordering is dominated by two operations, and both grow with the number of links rather than with the number of elements. Counting the weighted crossings of a relation sorts its links and counts the inversions of their column positions by merging (chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004)), which needs O(Elog ⁡E) operations for E links in the classical form and O(Elog ⁡2E) array operations in the vectorised form of the package. One barycentre update of a set visits every link incident to it once, so a sweep over a schema costs O(E) plus the sorting of the sets. A fit repeats sweeps until the objective stops improving and keeps the best of several starts, so its cost is the cost of a sweep times the number of sweeps and starts.

The scaling benchmark measures both operations on sparse planted chains of two relations and stars of three, from about six hundred to a million links. Figure [15.8], left, plots the time of one fit (one start, at most eight sweeps) and of one crossing count against the number of links, on logarithmic axes. Both curves are nearly straight lines of slope one: a least-squares fit of the chain times from ten thousand links upwards gives a slope of 1.16, the star 1.14, so doubling the data a little more than doubles the time. The largest instance, a chain with 1 062 743 links and 11 382 elements, needed 0.68 s for one crossing count and 19.8 s for one fit on a shared two-core machine. The default fit with eight starts costs about eight times as much.

![Figure 15.8](https://complexsystemsintelligence.github.io/cocross/book/figures/ch15_scaling.png)

Figure 15.8. Left: time of one fit and of one crossing count against the number of links, for sparse chains and stars; the dotted line has slope one. Right: the default eight starts on the full schema against the multilevel scheme on a chain and a star of more than a hundred thousand links; the numbers above the bars are the objectives reached.

The multilevel scheme of chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) attacks the factor of eight. It cuts every large set into runs of its spectral order, runs the restarts on the coarse schema, expands the best coarse orders and finishes with sweeps on the full schema. The right panel of fig. [15.8] compares it with the default on a chain of 132 388 links and a star of 117 505 links. On the chain the multilevel fit took 5.9 s instead of 24.8 s and reached the same objective, 1.028; on the star it took 5.5 s instead of 18 s, with objectives that agree to three decimals (1.822). For sets of thousands of elements, CoCross(multilevel=True) is therefore the setting of choice.

Memory grows linearly with the links as well, because every relation is kept as a sparse matrix and the sweeps work on its index arrays. The figure script measures the peak memory of one fit with Python’s tracemalloc: 6 MB for a chain with 40 000 links and 26.1 MB for 216 000 links, about 120 bytes per additional link. A table with ten million links therefore fits in the memory of a laptop. Three parts of the package do not follow this rule and are meant for moderate sizes: the exact solvers, which are exponential or solve integer programmes; the cell-preserving order and the classical seriation methods, which work on dense copies of the tables; and the static views, which draw every cell and every link and bin the elements of sets with more than 1200 elements by default (chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012)). What does not scale at all is the eye. A co-ordered table of a hundred thousand rows has to be aggregated before it can be seen, and the aggregation decides what is shown; for such data the cells and the measures of the package are more useful than any picture.

### 15.6 When there is nothing to see

The most common misuse of any reordering method is to interpret a picture that would have looked the same for random data. An optimiser always finds some accidental concentration of links, so a co-ordered random table has a crossing ratio well below one, and how far below depends on the size and the density of the table. Figure [15.9] measures this dependence. Each blue line shows the crossing ratio that the barycentre reaches on random tables of one density, for sizes from 10×13 to 320×426; the band around each line spans three seeds. The vermilion line shows tables of the same sizes with four planted blocks and 5 % noise.

![Figure 15.9](https://complexsystemsintelligence.github.io/cocross/book/figures/ch15_null.png)

Figure 15.9. Crossing ratio of the barycentre order on random tables of three densities and on tables with four planted blocks, against the size of the table (three seeds; bands from the smallest to the largest value). Small and sparse random tables reach ratios that would look like strong structure on large tables.

The figure contains the most important warning of this chapter. A random 80×106 table reaches a ratio of 0.39 with density 0.05, 0.73 with density 0.2 and 0.86 with density 0.5. A random 20×26 table with density 0.05 reaches 0.02: on so small and sparse a table almost every set of links can be drawn without crossings, structure or not. As the tables grow the random ratios rise towards one (0.71 and 0.93 for the largest tables), while the planted tables stay near 0.42. Below about 40×53 the planted blocks and a random table of density 0.05 cannot be told apart by their ratios at all. A crossing ratio is therefore meaningful only against the ratio of random tables of the same size and density.

The remedy is cheap and should be routine. The permutation test of chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013) shuffles the entries of every row of a relation, co-orders the shuffled tables with the same settings, and compares the observed crossing ratio with theirs; it answers exactly the question of the figure for the table at hand. For a schema with several tables the test should be run per relation, because one strongly structured table can make the whole objective look good while another contributes only noise. The same caution applies to small differences between orders. Two orders with nearly equal objectives can look quite different, because blocks can be listed in any order and the order inside a block is arbitrary; the rank intervals of chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007) show how much of an order is determined by the data. A finding that rests on the exact position of an element inside a block says more about the optimiser than about the data.

### 15.7 When modules must stay whole

Fewer crossings do not always mean better blocks, and the design structure matrix is where this matters most. Engineers read a DSM as a set of modules, dense diagonal blocks of components that interact strongly, and expect every module to be one run of consecutive components [[16](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@steward:1981), [25](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@eppinger:2012)]. The crossing objective does not insist on this. Figure [15.10] shows a generated DSM of 40 components with 4 modules and 2 bus components that interface with every module, in three orders; the coloured strips along the edges give the planted module of every component, with the buses in black. The planted order on the left keeps every module whole (contiguity 1) at a crossing ratio of 0.762. The CoCross order in the middle has far fewer crossings, a ratio of 0.458, but its strips are broken: two modules are interleaved and a bus sits inside a module, and the contiguity of datasets.[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html) falls to 0.44.

![Figure 15.10](https://complexsystemsintelligence.github.io/cocross/book/figures/ch15_dsm_heat.png)

Figure 15.10. A design structure matrix with four modules and two bus components in the planted order, the CoCross order and the cohesive order of the cell-preserving co-ordering. The coloured strips give the planted module of every component (buses in black); the cohesive order keeps every module whole at a crossing ratio slightly below that of CoCross.

The decomposition of the crossings in table [15.1] explains the breakup, here for the same generator without buses. Each crossing is a pair of links, and a pair is of one of three kinds: two links inside the same module, links inside two different modules, or a pair in which at least one link is a noise link between modules (the column headed noise link). In the planted order the second kind cannot occur, because the modules occupy disjoint runs of rows and columns. The table shows that the planted order nevertheless pays for 3084 of its 4987 crossings with the 18 noise links among 113: a noise link from one module to another spans the whole distance between them and crosses most of the links it passes. CoCross cuts the crossings with noise links to 1396 by moving the components that carry them towards their partners, and pays 506 crossings between modules that now overlap. The trade is good for the objective and bad for the reader.

Table 15.1. Crossings of a DSM with four modules and no buses, split by the kind of link pair, in three orders. Interleaving modules creates crossings between modules but removes more crossings with noise links; the cohesive order removes both.

| order | same module | two modules | noise link | total | contiguity |
|---|---|---|---|---|---|
| planted | 1903 | 0 | 3084 | 4987 | 1.00 |
| CoCross | 1757 | 506 | 1396 | 3659 | 0.25 |
| cohesive order | 1595 | 0 | 1780 | 3375 | 1.00 |

The reason lies in what a crossing count can see. The crossings between two links of the same module depend only on the relative order of that module’s components, so they are the same whether the module is one run or spread over the whole order. The only force that keeps a module together is the crossings it would create with links of other modules if it were spread out, and when modules are sparse this force is weak next to the pull of noise links and buses. A bus is the extreme case: it interfaces with every module, so no position is good for it, and the optimiser puts it wherever its crossings are cheapest, often in the middle of a module.

The remedy, introduced in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) and detailed in chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009), is to make the modules part of the search. cells.[cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html) alternates an exact segmentation of the current order into cells, moves of single components between cells, an ordering of the cells as units by block-level barycentres, and an ordering of the members inside each cell; it returns the best round whose crossing objective is within a tolerance of the start. The right panel of fig. [15.10] shows its result with the modularity objective: every module whole (contiguity 1), the buses found and put together as a cell of their own, and a crossing ratio of 0.446, slightly below that of CoCross. The last row of table [15.1] shows why the ratio can fall: with whole modules there are no crossings between modules, and ordering the members inside each cell lowers the crossings within the modules, for a total of 3375 against 3659.

Figure [15.11] repeats the experiment on ten generated DSMs, with two buses (left) and without (right), and places every order by its crossing ratio and its contiguity. The planted orders (stars) are whole but have high ratios. CoCross (circles) has a mean contiguity of 0.55 with buses and 0.61 without, down to 0.33 and 0.25 on the worst seeds. The cohesive order with the grouping-efficacy objective (triangles) raises the means to 0.78 and 0.73; with the modularity objective (squares) to 0.91 and 0.86, at mean ratios of 0.467 and 0.257 against 0.467 and 0.267 for CoCross. The grey segments join the CoCross and modularity orders of the same seed; they are nearly vertical, which means that contiguity is bought at almost no cost in crossings.

![Figure 15.11](https://complexsystemsintelligence.github.io/cocross/book/figures/ch15_dsm_seeds.png)

Figure 15.11. Module contiguity against crossing ratio for ten generated DSMs, with and without bus components, in the planted order, the CoCross order and the cohesive orders with two cell objectives. Grey segments join the CoCross and modularity orders of one DSM.

The two cell objectives behave differently, and the difference decided the default. Grouping efficacy prefers small dense cells and cuts sparse modules into pieces, while modularity compares the links inside a cell with their expectation and keeps the modules whole; modularity was better or equal in every family of schemas tried during the development of the function, and it is the default objective of [cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html). For design structure matrices, and for any table whose groups must stay together, the recommendation is therefore to fit CoCross first and then call cohesive_order(model). On noisy chains the same effect appears in a milder form, and there the median update of chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) is a second remedy, because a single stray link moves the median of a component less than its barycentre.

### 15.8 When the table is very dense

Crossings measure order in tables whose links are a minority of the possible entries. When most entries are links, every pair of rows has links to most columns, and the crossing count becomes dominated by the background. Figure [15.12] shows what happens on 60×80 tables with three planted blocks whose contrast stays the same while the fill grows: the probability of a link is 0.3 higher inside a block than outside it, and the outside probability runs from 0 to 0.7. The left panel plots the crossing ratio of the planted order, of the barycentre order, and of the barycentre order of a random table with the same fill. The right panel plots how well the barycentre and optimal leaf ordering recover the row blocks, measured by the adjusted Rand index between the planted blocks and a cut of each order into three equal runs; the index is 1 for identical groupings and close to 0 for groupings that agree only by chance.

![Figure 15.12](https://complexsystemsintelligence.github.io/cocross/book/figures/ch15_dense.png)

Figure 15.12. Block tables with constant contrast and growing fill. Left: crossing ratio of the planted order, of the barycentre order and of the barycentre order of a random table of the same fill. Right: recovery of the planted row blocks by the barycentre and by optimal leaf ordering (adjusted Rand index; five seeds).

Both panels say that a dense table is a weak signal for crossings. At the lowest fill the planted order has a ratio of 0.32 and the barycentre recovers the blocks perfectly (adjusted Rand index 1). At a fill of 0.2 the planted order already has 0.69, practically the same as the barycentre order of a random table, 0.7; the barycentre order of the structured table is lower, 0.57, and the recovery falls to 0.77. At a fill of 0.8 all three ratios are crowded near one (0.92, 0.89 and 0.92), and the recovery stays around one half (0.52 at a fill of 0.5). Optimal leaf ordering, which works on cosine similarities of rows, is better at low fill (0.85 against 0.77) and worse in the middle (0.42 against 0.52); no method recovers the blocks reliably once the background fills.

Three practical rules follow. First, a crossing ratio near one on a dense table does not mean that the table has no structure; it means that the ratio is the wrong scale, and the comparison must be made with a random table of the same fill, as in the left panel. Second, transforms that remove the background are no cure on their own. On the tables of the figure the chi2 transform of weights.[transform_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.transform_matrix.html) (chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007)) gives a recovery of 0.74 at a fill of 0.2, against 0.77 without it, and the residual transform 0.59, falling to 0.1 at a fill of 0.5, because the signed residuals of a dense binary table are dominated by noise. What helps is information that the dense table does not hold by itself: a threshold on link strengths that a domain expert can defend, or a second, sparser table that carries the same groups and can enter as a context relation (chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008)). Third, dense real-valued tables, such as performance scores or correlations, are often better served by methods made for dissimilarity matrices, collected in the R package seriation [[52](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@hahsler:2008), [53](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@hahsler:2017)]; co-ordering still works on them, as the university ranking of chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014) shows, but its result is then often close to sorting by the first axis of correspondence analysis.

### 15.9 When groups overlap

A cell along an order is a run of consecutive elements, so an element that belongs to two groups can sit between them but cannot be inside both runs. Whether this matters depends on the pattern of the overlaps. Figure [15.13] shows two tables with four row groups, co-ordered by CoCross, with the group memberships of the rows drawn as coloured marks to the left of each heat map; a row with two memberships has two marks. On the left, generated by datasets.[make_overlapping](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_overlapping.html), each group shares rows only with the next one, so the overlaps form a chain; the co-ordered table shows four runs that overlap like roof tiles, and the largest spread of a group, the length of the stretch of the order between its first and last member divided by its size, is only 1.11. On the right, one group shares rows with each of the three others. A line can give a group at most two neighbours, so no order can show this pattern: the hub group is split, with a spread of 1.68.

![Figure 15.13](https://complexsystemsintelligence.github.io/cocross/book/figures/ch15_overlap.png)

Figure 15.13. Two tables with four overlapping row groups after co-ordering; the marks to the left of each heat map give the groups of every row, one column of marks per group. Overlaps that form a chain fit on a line (left); a group that overlaps three others is split (right).

Cutting such an order into cells loses the overlap entirely. A segmentation into four cells assigns each of the 9 shared rows of the right-hand table to exactly one cell, so the analyst who reads only the cells never learns that these rows belong to two groups. When overlap is the point of the analysis, as with modules that share components or customers in several segments, a method that finds overlapping blocks should find the groups, and co-ordering should only draw them. The multi-block clustering of Kosztyán, Telcs and Abonyi [[2](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@kosztyan:2022)], Boolean matrix factorisation [[100](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@marette:2023)] and biclustering by greedy deletion [[71](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@cheng:2000)] or by crossing minimisation in bipartite graphs [[101](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@erten:2009)] are such methods.

The package connects to them through io.[from_blockclust](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_blockclust.html), which turns the blocks found by any of these methods into a new hub set of a star: every block becomes an element of the hub, linked to its members in every mode, and every mode gets a context relation that counts how often two elements share a block. For the right-hand table this gives a schema of 3 sets and 5 relations. Co-ordering it cannot change the geometry of the line (the hub group still spreads by 1.62), but the hub set is now drawn as a layer of its own, and every membership is visible as a link to a block element instead of being hidden by the cut into runs. A picture in the style of the hub layer, of set-based views such as Parallel Sets [[46](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@kosara:2006)] or of bicluster views [[88](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@sun:2016), [89](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@sun:2022)], is the honest way to show overlap.

### 15.10 When the pattern is a band

A table has the consecutive-ones property when its columns can be ordered so that the ones of every row are consecutive; banded and staircase tables are the typical examples, and Robinson matrices are their one-mode relatives. Such tables have a known exact solution without noise: spectral seriation recovers the consecutive-ones order from the Fiedler vector [[24](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@atkins:1998)]. One might expect the joint spectral start of CoCross, which works on all relations at once, to be weaker on such tables than Atkins’ method, which looks at one table only. It is not: on noise-free banded and staircase tables the joint spectral start and seriate(method="spectral") both recover a consecutive-ones order in every instance tried (chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006)), and so do the barycentre, sifting, reciprocal averaging and optimal leaf ordering in every one of the 10 seeds of fig. [15.14].

![Figure 15.14](https://complexsystemsintelligence.github.io/cocross/book/figures/ch15_c1p.png)

Figure 15.14. Agreement of five methods with the planted order of banded and staircase tables of 30 by 40 as the share of flipped entries grows (ten seeds). Without noise every method recovers the band; with noise the spectral methods fall behind and optimal leaf ordering and sifting stay closest to the band.

The figure shows what happens when entries are flipped. The vertical axis is the agreement of the found order with the planted order, the mean absolute Kendall correlation of the row and column positions, so that 1 means the band was found exactly up to reversal. With 5 % noise, spectral seriation keeps an agreement of 0.75 on banded tables, sifting 0.92 and optimal leaf ordering 0.96. One eigenvector of a noisy similarity matrix is a fragile summary, because flipped entries make the similarities of distant rows non-zero, while the crossing heuristics and leaf ordering use the whole table and degrade gracefully.

At 10 % noise a quieter point appears: fewer crossings no longer mean a better band. On banded tables sifting reaches a crossing ratio of 0.44, below the planted order’s 0.47, with an agreement of 0.67; optimal leaf ordering has more crossings (0.57) and a better agreement (0.72). On staircase tables sifting is the best on both counts. A band is a one-dimensional structure whose natural criterion is the distance of the ones from the diagonal, and when that is what the reader wants to see, the agreement of the band itself, or for one-mode tables metrics.[bandwidth](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.bandwidth.html), should guide the choice between the orders, with crossings as a second opinion.

Before reading a co-ordered picture

- Compare the crossing ratio of every relation with that of random tables of the same size and density, or run anomaly.[structure_test](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.structure_test.html) on it.
- When groups must stay whole, measure them along the order and call cells.[cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html); try method="median" on noisy data.
- Make dense tables sparse before ordering them, with a threshold that can be defended, and judge their ratios against a random table of the same fill.
- When groups overlap, find them with a block method and draw them as a hub set with io.[from_blockclust](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_blockclust.html).
- For bands and gradients, check the agreement of the band itself, not only the crossings.
- Report the relation weights, couplings, transforms and settings with every figure.

### 15.11 Other limits in brief

Four further limits are more conceptual than numerical and were discussed where they arise; they are collected here so that the list is complete. The first is structure that is not a line. An order places every element on a line, and data whose structure is two-dimensional or cyclic, such as cities that vary with latitude and longitude or a process whose last state leads back to the first, cannot be drawn on a line without cutting it somewhere. The co-ordered table then shows a band that folds back on itself or two gradients interleaved. Correspondence analysis with two or more axes, or a two-dimensional layout of the elements, is the better tool, and comparing the first correspondence axis with the order (chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007)) detects the case.

The second is tables that disagree. Co-ordering finds a compromise between tables, and a compromise between tables that group the same set differently shows each grouping only in part. The tension of the relations and the bending of contextual orders (chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008)) diagnose the situation; the remedy is a decision about which table leads, expressed by roles and couplings, or a separate order for each table. Relation weights, couplings and transforms are choices of the analyst, and the package cannot tell which is right; they should be reported with every published figure, like the parameters of any statistical model.

The third is a claim of optimality. The algorithms of chapters [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005) and [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) are heuristics for an NP-hard problem, and a claim that an order is the best possible needs an exact solver, which is available only for one-sided problems and small tables. Where optimality matters, as in a consensus ranking that decides a prize, the exact Kemeny ranking of chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010) or the one-sided exact solution should be computed, with the heuristic order as a start. The fourth is prediction. Co-ordering describes the tables at hand and says nothing about new data: a cell found in last year’s routing sheets is a hypothesis about next year’s production, and a link with a high crossing score in chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013) is a suspect that someone has to check. Prediction, classification and causal questions need models of their own; co-ordering helps to choose their variables, to group their inputs and to show their results.

### 15.12 The design of the programming interface

The package is organised around three ideas, and each of them was chosen so that the rest of the book could be written with a small vocabulary. The first is that the data model is a schema: a set of named entity sets and a set of relations between them, each relation a sparse matrix with a role, a coupling and a weight (chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002)). Every input format of cocross.io produces a schema and every analysis consumes one, so a reader of RDF triples, a reader of event logs and a hand-built table meet in the same object. The second is that an order is a dictionary from set names to arrays of element indices, listed from first to last; positions are their inverse, and order_to_pos and pos_to_order convert between the two. The third is that the estimator follows the conventions of scikit-learn: its parameters are set in the constructor and returned by get_params, fit returns the estimator, results are attributes with a trailing underscore, and a fit is deterministic for a given random_state. The module map and the full list of functions are in chapters [A](https://complexsystemsintelligence.github.io/cocross/book/a-software-overview.html#x18-500000A) and [B](https://complexsystemsintelligence.github.io/cocross/book/b-every-function-at-a-glance.html#x19-506000B).

These three choices make the package open at well-defined points, which fig. [15.15] draws along the life of a fit. A schema can be built by hand, by any reader, or by a user’s own code; relation roles, couplings, weights, element weights and anchors of chapters [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007) and [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008) change what the fit optimises without changing the algorithm. A fit can start from any orders through CoCross(init=orders). The default start is available on its own as well: order.[spectral_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.spectral_orders.html) returns the spectral start orders and order.[spectral_coordinates](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.spectral_coordinates.html) the values they sort, the joint Fiedler vector of all sets scaled to the unit interval, which is a one-dimensional embedding of every element that can be plotted, perturbed or blended with domain knowledge into a start of one’s own. The fitted orders can be polished by [refine_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.refine_orders.html), with the sum or the maximum of the crossings as objective and with groups that must stay runs; CoCross(refine="max") applies sifting and then the min–max refinement inside the fit. Above all, every function downstream of the fit, from cells.[segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html) and [cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html) to the ranking functions and every view, accepts any object that has two attributes, orders_ and schema_. A result of cells.[cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html) is such an object, and so is any order computed elsewhere once it is wrapped with its schema. Results that hold their orders under another name are wrapped in the same way: the [ContextualOrders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.ContextualOrders.html) returned by context.[contextual_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.contextual_orders.html) (chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008)) keeps a consensus order of every set in [consensus](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.consensus.html) and the local orders of every relation in local, and a namespace with orders_=result.consensus and the schema passes the consensus to the cells and the views.

![Figure 15.15](https://complexsystemsintelligence.github.io/cocross/book/main_web109x.svg)

Figure 15.15. The life of a fit (solid boxes, left to right) and the points at which a user can plug in (dashed boxes): data and settings enter the schema, start orders and algorithmic options enter the fit, local searches and the cell-preserving order act on the fitted orders, and every downstream function accepts any object that carries orders and a schema.

The listing below uses three of these points at once on a planted chain of four sets, A to D. It fits CoCross, wraps the planted orders in a plain namespace object, polishes them with sifting, uses the polished orders as the start of a single new run, and passes all four results to the same two functions: the objective of metrics.[total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html) and a segmentation into four cells.

```
from types import SimpleNamespace as Model
from cocross import CoCross, cells, datasets, metrics, refine_orders

s, truth = datasets.[make_chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_chain.html)(noise=0.05, random_state=1)
fitted = CoCross(random_state=0).fit(s)
planted = Model(orders_=truth["orders"], schema_=s)
sifted = refine_orders(s, planted.orders_, method="sifting")
polished = Model(orders_=sifted, schema_=s)
warm = CoCross(init=sifted, n_init=1, random_state=0).fit(s)
for name, m in [("CoCross", fitted), ("planted", planted),
                ("planted + sifting", polished), ("warm start", warm)]:
    obj = metrics.[total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html)(s, m.orders_)
    eff = cells.[segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html)(m, on="A", n_cells=4).efficacy
    print(f"{name:18s} objective {obj:.3f}  efficacy {eff:.3f}")
```

```
CoCross            objective 1.117  efficacy 0.484
planted            objective 1.325  efficacy 0.510
planted + sifting  objective 1.104  efficacy 0.510
warm start         objective 1.104  efficacy 0.510
```

The output makes two points. The interface is uniform: a plain object with two attributes is accepted wherever a fitted model is. The extension points also pay off in practice: sifting from the planted orders reaches a lower objective than CoCross from its own start, while keeping the better cells of the planted orders, so on this instance the sweeps ended in a local optimum that a different start avoids. A warm start from the polished orders keeps them, because the sweeps never accept a worse objective. Domain knowledge that comes as an order, such as the sequence of process steps, a published ranking or the result of another method, can therefore enter the analysis at the start, be improved by the local search and be read with every tool of the book.

Some extensions are deliberately not offered. The update rules, the relation weightings and the cell objectives are fixed lists checked by name rather than plug-in registries, because a new rule changes the meaning of every result downstream and should come with tests and documentation in the package itself. The views are matplotlib functions that return a figure, so a reader who wants another look takes the orders and draws it; the interactive page is a single self-contained HTML file without network access, so that it can be archived with the analysis. New readers, generators and measures need no registration at all: a function that returns a schema or takes a model is part of the ecosystem by construction.

### 15.13 How cocross relates to other software

Ordering tables is an old problem with a large literature [[9](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@liiv:2010), [10](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@behrisch:2016)], and several kinds of software address parts of what cocross does. Table [15.2] compares them by what they take as input, what they produce and what they optimise. The comparison concerns the scope of each tool, and each of them is the better choice for the problem it was made for.

Table 15.2. Software for ordering and grouping tables, by input, output and objective.

| Tool | Input | Output | Objective and scope |
|---|---|---|---|
| R package seriation [[52](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@hahsler:2008),[53](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@hahsler:2017)] | one dissimilarity matrix or one two-mode table | one order per mode | many seriation methods and criteria (bond energy, leaf ordering, travelling salesman, spectral, anti-Robinson); single tables |
| ReorderBench [[57](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@zhu:2025)] | benchmark matrices with labelled patterns | scores of reordering methods | evaluation of matrix reordering for visualisation; not an ordering tool |
| Multi-block clustering [[2](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@kosztyan:2022)] | high-dimensional binarised sparse data | overlapping blocks | finds significant blocks across modes; no order |
| DSM and MDM tools [[17](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@browning:2016),[21](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@lindemann:2009),[25](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@eppinger:2012)] | design structure and multiple-domain matrices | modules, sequences | clustering of components into modules, sequencing of tasks to reduce feedback; engineering matrices |
| Layered graph drawing [[34](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@sugiyama:1981),[37](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@junger:1997),[49](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@matuszewski:1999)] | layered (directed) graphs | coordinates of a drawing | crossing minimisation layer by layer; drawings, not tables |
| Matrix and multi-table views [[90](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@lex:2012),[91](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@gratzl:2014),[95](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@henry:2006),[96](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@henry:2007)] | networks, linked tabular data sets | interactive views | reordering and linking in the interface; analysis left to the user |
| cocross | any schema of linked tables, one- and two-mode, signed, weighted | one order per set, cells, rankings, conflicts, views | weighted crossings of all relations together, with roles, anchors and time |
|  |

The closest relative for a single table is the R package seriation. It offers far more methods and criteria for one dissimilarity matrix than cocross.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html), and for a single dense table whose rows and columns may be read separately it is the more complete tool. cocross reimplements a representative subset (rank order clustering, bond energy, spectral seriation, reciprocal averaging, optimal leaf ordering, annealing and the crossing heuristics) so that single-table results can be compared with co-ordered ones in the same units, and it adds the crossing criteria and the one-sided exact solver. ReorderBench plays the role of a common test set for reordering methods in visualisation and complements the pattern gallery of datasets.[bipartite_pattern](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.bipartite_pattern.html).

The multi-block clustering of Kosztyán, Telcs and Abonyi finds what an order cannot: overlapping blocks in sparse data with many modes. The two tools are complementary, and io.[from_blockclust](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_blockclust.html) turns its blocks into a hub set that co-ordering can draw (section [15.9]). DSM and MDM tools address the engineering matrices of chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014) with objectives made for them, clustering components into modules with interface costs and sequencing tasks so that as few marks as possible remain on the feedback side of the diagonal; cocross reads and writes multiple-domain matrices as spreadsheets (io.[from_excel_mdm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_excel_mdm.html), io.[to_excel_mdm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_excel_mdm.html)) and adds the co-ordering of all domains at once, while [cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html) gives it a module-preserving mode. Layered graph drawing is where the barycentre heuristic comes from [[34](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@sugiyama:1981), [40](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@eades:1994)]; its software draws graphs rather than tables and takes the layers as given, whereas cocross treats each table as a pair of layers and the schema as the graph of layers. Interactive systems for matrices and linked tables put the reordering into the hands of the analyst; the interactive page of chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012), with its pinning and re-sorting in the browser, borrows that idea.

What none of these tools does, and what cocross was written for, is to order every set of a schema of many linked tables at once by one objective, so that the shared sets have one order everywhere, and to carry those orders on into cells, rankings, conflicts, anomalies and views. The limits described in this chapter mark where it should hand over to one of its neighbours.

### 15.14 Worked example: a benchmark of your own

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch15a_benchmark.ipynb)[This example in the gallery, with its notebook and script: `ch15a_benchmark.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch15a_benchmark.html)

The benchmark reports of the package answer general questions on generated data. Before trusting co-ordering on a new kind of data it is worth running a small benchmark that looks like that data: the same schema shape, similar sizes and a plausible amount of noise. This example builds such a benchmark for chains of four sets, applies the three yardsticks of the chapter (chance, the planted truth and the blocks), compares four settings of the estimator, repairs the blocks with the cell-preserving order, studies the number of restarts, and ends with the settings to use.

The example is the script examples/book/ch15a_benchmark.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch15a_benchmark.html) shows it with its outputs and offers it as a notebook.

#### 15.14.1 Instances that look like the data

Suppose the real data are a chain of four sets with a few dozen elements each and an unknown, moderate amount of noise. datasets.[make_chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_chain.html) plants four aligned blocks in such a chain; three noise levels and three seeds give nine instances, each with its planted orders and block labels.

```
import time

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from cocross import CoCross, anomaly, cells, datasets, metrics, seriate

instances = 
for noise in (0.02, 0.05, 0.10):
    for seed in range(3):
        s, truth = datasets.[make_chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_chain.html)(
            (40, 50, 30, 40), noise=noise, random_state=seed
        )
        instances.append((noise, seed, s, truth))
s0 = instances[0][2]
print(s0)
print(
    "links per instance:",
    [
        sum(r.matrix.nnz for r in inst[2].relations)
        for inst in instances
    ],
)
```

```
Schema(sets=[A(40), B(50), C(30), D(40)], relations=[A-B[core], B-C[core], C-D[c ...
links per instance: [794, 778, 756, 894, 898, 836, 1076, 1070, 1013]
```

#### 15.14.2 The first yardstick: chance

A crossing ratio means something only against random tables of the same size and density. anomaly.[structure_test](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.structure_test.html) shuffles the entries of every row and refits; seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html) on a random table of the same density gives a second reference. Both are computed for the first relation of the noisiest instance.

```
noise, seed, s, truth = instances[-1]
rel = s.relations[0]
test = anomaly.[structure_test](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.structure_test.html)(rel, n_perm=19, random_state=0)
print(test)
a = rel.matrix.toarray()
rng = np.random.default_rng(0)
rand = (rng.random(a.shape) < (a != 0).mean()).astype(float)
ref = seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(rand, "barycenter", random_state=0)
print(
    "random table of the same density: ratio",
    round(ref.[crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html), 3),
)
```

```
StructureTest(statistic=0.4928, p_value=0.0500, z=12.50, effect=0.787, n_perm=19)
random table of the same density: ratio 0.639
```

#### 15.14.3 Four settings of the estimator

The settings differ in the update rule, the number of starts and the local search after the sweeps. Every fit is scored by its objective relative to the planted orders (below 1 means fewer crossings than the truth), by the mean block contiguity over the four sets and by its time.

```
settings = {
    "default": {},
    "median": {"method": "median"},
    "one random start": {"init": "random", "n_init": 1},
    "sifting": {"refine": "sifting"},
}


def contiguity(orders, truth):
    return np.mean(
        [
            datasets.[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html)(orders[k], truth["labels"][k])
            for k in orders
        ]
    )


rows, models = , {}
for noise, seed, s, truth in instances:
    planted = metrics.[total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html)(s, truth["orders"])
    for name, kw in settings.items():
        t0 = time.perf_counter()
        m = CoCross(random_state=seed, **kw).fit(s)
        dt = time.perf_counter() - t0
        obj = metrics.[total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html)(s, m.orders_)
        rows.append(
            dict(
                noise=noise,
                seed=seed,
                setting=name,
                rel=obj / planted,
                contiguity=contiguity(m.orders_, truth),
                seconds=dt,
            )
        )
        models[(noise, seed, name)] = m
res = pd.DataFrame(rows)
table = res.pivot_table(
    index="setting", columns="noise", values=["rel", "contiguity"]
).round(3)
print(table)
print(res.groupby("setting").seconds.mean().round(3))
```

```
                 contiguity                  rel
noise                  0.02   0.05   0.10   0.02   0.05   0.10
setting
default               0.919  0.670  0.383  0.769  0.828  0.847
median                1.000  0.924  0.749  0.772  0.829  0.844
one random start      0.892  0.616  0.295  0.795  0.853  0.880
sifting               1.000  0.856  0.666  0.749  0.809  0.833
setting
default             0.143
median              0.130
one random start    0.021
sifting             0.167
Name: seconds, dtype: float64
```

#### 15.14.4 Reading the table

Every setting reaches fewer crossings than the planted orders, and sifting reaches the fewest at every noise level. The contiguity columns tell the other half of the story: with the default barycentre the blocks stay one run only at low noise and break up as the noise grows. The median update, whose positions a stray link moves less, keeps the blocks best at almost the same objective, and sifting also helps. The single random start is the cheapest and the worst on both counts.

```
best = res.groupby(["noise", "setting"]).rel.mean().unstack()
print("lowest objective per noise:", best.idxmin(axis=1).to_dict())
cont = res.groupby(["noise", "setting"]).contiguity.mean().unstack()
print("best contiguity per noise:", cont.idxmax(axis=1).to_dict())
```

```
lowest objective per noise: {0.02: ’sifting’, 0.05: ’sifting’, 0.1: ’sifting’}
best contiguity per noise: {0.02: ’median’, 0.05: ’median’, 0.1: ’median’}
```

#### 15.14.5 The third yardstick: the blocks

cells.[cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html) makes the blocks part of the search: it cuts every set into cells, orders the cells as units and the members within them, and keeps a round only if the crossings stay within five per cent of the start. It is applied to the default fit of every instance.

```
rows = 
for noise, seed, s, truth in instances:
    m = models[(noise, seed, "default")]
    planted = metrics.[total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html)(s, truth["orders"])
    coh = cells.[cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html)(m, random_state=0)
    rows.append(
        dict(
            noise=noise,
            seed=seed,
            rel_before=m.objective_ / planted,
            rel_after=coh.objective_ / planted,
            contiguity_before=contiguity(m.orders_, truth),
            contiguity_after=contiguity(coh.orders_, truth),
        )
    )
coh_res = pd.DataFrame(rows)
print(coh_res.groupby("noise").mean().drop(columns="seed").round(3))
```

```
       rel_before  rel_after  contiguity_before  contiguity_after
noise
0.02        0.769      0.749              0.919             1.000
0.05        0.828      0.811              0.670             0.967
0.10        0.847      0.838              0.383             0.944
```

#### 15.14.6 How many restarts

The default of eight starts is a compromise. On the noisiest instance the objective and the time are recorded for one to sixteen starts. The first start is the spectral one, and on this instance it is already as good as the best of many: the time grows with the starts and the objective hardly moves. The restarts are insurance against the rare instance on which the spectral start is poor.

```
noise, seed, s, truth = instances[-1]
planted = metrics.[total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html)(s, truth["orders"])
for n_init in (1, 2, 4, 8, 16):
    t0 = time.perf_counter()
    m = CoCross(n_init=n_init, random_state=0).fit(s)
    dt = time.perf_counter() - t0
    print(
        f"n_init={n_init:2d}  rel={m.objective_ / planted:.4f}"
        f"  seconds={dt:.2f}"
    )
```

```
n_init= 1  rel=0.8397  seconds=0.02
n_init= 2  rel=0.8397  seconds=0.04
n_init= 4  rel=0.8397  seconds=0.07
n_init= 8  rel=0.8397  seconds=0.14
n_init=16  rel=0.8396  seconds=0.30
```

#### 15.14.7 The trade-off in one picture

Each point is one setting at one noise level: its objective relative to the truth against its block contiguity. The cohesive order is added as a fifth setting; it moves up, towards whole blocks, and slightly to the left, towards fewer crossings, at every noise level.

```
fig, ax = plt.subplots(figsize=(7.2, 4.2))
colours = dict(
    zip(
        list(settings) + ["cohesive order"],
        ["#0072B2", "#E69F00", "#6B7785", "#009E73", "#D55E00"],
    )
)
marks = {0.02: "o", 0.05: "s", 0.10: "^"}
g = res.groupby(["setting", "noise"])[["rel", "contiguity"]].mean()
for (name, noise), row in g.iterrows():
    ax.scatter(
        row.rel,
        row.contiguity,
        color=colours[name],
        marker=marks[noise],
        s=60,
    )
c = coh_res.groupby("noise")[["rel_after", "contiguity_after"]].mean()
for noise, row in c.iterrows():
    ax.scatter(
        row.rel_after,
        row.contiguity_after,
        color=colours["cohesive order"],
        marker=marks[noise],
        s=60,
    )
for name, col in colours.items():
    ax.scatter(, , color=col, label=name, s=50)
ax.set_xlabel("objective / planted objective", fontsize=11)
ax.set_ylabel("mean block contiguity", fontsize=11)
ax.tick_params(labelsize=10)
ax.legend(frameon=False, fontsize=10, loc="lower left", ncol=2)
fig.tight_layout()
```

![Figure 15.16](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch15a_1.png)

Figure 15.16. Objective relative to the planted orders against block contiguity for four settings of the estimator and the cohesive order, at noise 0.02 (circles), 0.05 (squares) and 0.10 (triangles).

#### 15.14.8 What to do next

For data like these the default fit followed by the cohesive order is the setting to use: its crossings are close to those of sifting and its blocks are nearly whole at every noise level. Where the cohesive order is too slow, the median update is the next best choice. The structure test says that the structure is real, so the cells may be read. On the real data the same script is run with the generator replaced by the data and the planted orders dropped; the chance yardstick and the cohesive order still apply.

```
summary = pd.DataFrame(
    {
        "default": cont["default"],
        "cohesive": coh_res.groupby("noise").contiguity_after.mean(),
    }
).round(3)
print(summary)
```

```
       default  cohesive
noise
0.02     0.919     1.000
0.05     0.670     0.967
0.10     0.383     0.944
```

In a nutshell: Evaluation, limits and software design

- Three yardsticks judge an order: the exact optimum (small problems), a planted truth (generated data) and chance (random tables of the same size and density); the benchmark scripts benchmarks/run.py and benchmarks/seriation.py apply them.
- The barycentre comes within a few per cent of the one-sided optimum, and sifting closes the gap; on planted schemas sweeps with restarts and sifting beat every spectral method and reach fewer crossings than the truth.
- Crossings and bond energy reward different orders; classical seriation methods order rows and columns separately and lose on crossings, crossing heuristics lose on bond energy.
- Time and memory grow linearly with the number of links; a million links take seconds to count and tens of seconds to fit, and the multilevel scheme cuts the cost of restarts.
- A crossing ratio means something only against random tables of the same size and density: small sparse random tables reach very low ratios.
- Fewer crossings can break modules; cells.[cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html) with the modularity objective keeps them whole at almost no cost in crossings.
- Dense tables, overlapping groups and noisy bands are weak spots: make dense tables sparse, find overlapping groups with a block method and draw them as a hub set, and judge bands by their bandwidth as well.
- The interface rests on a schema, orders as dictionaries and a scikit-learn estimator; any object with orders_ and schema_ works with every downstream function.
