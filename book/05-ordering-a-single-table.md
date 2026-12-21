# 5 Ordering a single table

> This chapter is about the simplest case of the book: one table, two orders to find.

Source: https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html

## Chapter 5
Ordering a single table

This chapter is about the simplest case of the book: one table, two orders to find. It starts with the one-sided problem, in which one side is fixed and the other is free, and works through six ways of solving it, from the barycentre to an exact algorithm, on the running example and on two hundred random tables. It then frees both sides, shows how alternating one-sided steps converge and where they get stuck, and asks what should be counted at all: weighted or unit crossings, or the neighbour criteria of seriation such as bond energy. The classical seriation methods (rank order clustering, the bond energy algorithm, spectral seriation, reciprocal averaging, optimal leaf ordering and simulated annealing) are explained one by one with what each of them optimises. The chapter closes with weighting techniques and a comparison of all fifteen methods of cocross.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html), the losers included. After reading it you can choose an ordering method for a table, run it, and judge the order it returns.

Ordering one table is an old problem with two traditions. Graph drawing asks for a two-layer drawing of a bipartite graph with few crossings and has produced fast heuristics with known guarantees [[37](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@junger:1997), [40](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@eades:1994)]. Seriation, which grew out of archaeology, ecology, production flow analysis and statistics, asks for an order in which similar rows and similar columns are neighbours, and has produced methods that optimise many different criteria [[9](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@liiv:2010), [10](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@behrisch:2016)]. The two traditions rarely meet, although they work on the same objects. This chapter treats both with one vocabulary and one package module, cocross.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html), so that their methods can be run on the same table and compared by the same numbers. Everything here concerns a single relation; chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) carries the crossing heuristics over to schemas of many tables, and the reader who knows this chapter will recognise every step there.

The crossing number C(π,σ), the crossing matrix cuv, the barycentre and the median, the expected number of crossings 𝔼[C] and the crossing ratio ρ=C∕𝔼[C] were introduced in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004); this chapter uses them without repeating their definitions. The running example is the six-machine, seven-part table of chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001), with 51 crossings in the recorded order.

### 5.1 Fixing one side: the one-sided problem

The one-sided problem keeps the order of one side of the table fixed and asks for the best order of the other side. It is the building block of almost every crossing heuristic, because a sweep orders one side at a time (section [5.2]), and it is a practical problem in its own right whenever one set already has a meaningful order: parts listed in catalogue order, years in time order, criteria in the order of a standard. Section [4.4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-830004.4) wrote it as a linear ordering problem: with the columns fixed, the crossings between the links of two rows u and v depend only on which of the two comes first, and with cuv the crossings when u is placed before v, the crossings of a row order π are

| C(π)=∑ubefore vin πcuv, | (5.1) |
|---|---|

that is, for every pair one of the two orientations is paid for, subject to the choices forming an order [[36](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@marti:2011)]. Whatever the order, each pair costs at least the smaller of its two values, which gives the lower bound

| C(π)≥∑u<vmin⁡(cuv,cvu). | (5.2) |
|---|---|

Figure [5.1] shows the data of the problem for the running example. The parts stay in their recorded order P1, …, P7, the machines are free, and the matrix on the right holds cuv for every ordered pair. Machine M1 uses parts P1 and P6, machine M2 uses P2, P4 and P7. If M1 comes before M2, only the link M1–P6 crosses links of M2, namely M2–P2 and M2–P4, so cM1,M2=2; if M2 comes first, all three links of M2 cross M1–P1 and the link M2–P7 also crosses M1–P6, so cM2,M1=4. The green entries are the cheaper orientation of every pair. Their sum, the bound ([5.2]), is 44 crossings, against 51 in the recorded machine order. An order that pays only green entries reaches the bound and is therefore optimal; the order M3, M1, M2, M6, M5, M4 does so. On most tables the green entries contradict each other (M1 before M2, M2 before M3 and M3 before M1, say), the bound cannot be reached, and finding the optimum becomes hard: the one-sided problem is NP-hard [[40](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@eades:1994)], as chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) discussed.

![Figure 5.1](https://complexsystemsintelligence.github.io/cocross/book/main_web41x.svg)

Figure 5.1. The one-sided problem on the running example. Left: the parts are fixed in their recorded order (positions 1 to 7 below them), the machines are free. Right: the crossing matrix, whose entry in rowuand column vcounts the crossings between the links ofuand vwhen uis placed before v; the cheaper orientation of every pair is shaded green.

#### 5.1.1 Barycentre and median

The barycentre heuristic gives every free row the mean position of its columns and sorts the rows by these means; the median heuristic uses the median position instead (chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004)). Neither looks at the crossing matrix, which is why they are fast: one pass over the links and one sort. Rows with equal values keep their current relative order, and a row without links keeps its place, so that a step never moves an element for no reason.

The first half-step of the sweep in chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001) was exactly this barycentre step, and on the running example it reaches the optimum: the barycentre order M3, M1, M2, M5, M6, M4 has 44 crossings, and so has the median order. The worst-case guarantees of Eades and Wormald, discussed in section [4.5](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-840004.5), bound the median order by three times the optimum and the barycentre order by a factor of order n [[40](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@eades:1994)]. These are worst cases; on real tables both are much closer to the optimum, though often not at it, as the experiment at the end of this section shows.

#### 5.1.2 Greedy insertion

Greedy insertion builds the order one element at a time. It takes the rows in decreasing order of their weighted degree, because heavy rows decide most crossings, and inserts each row at the slot where it adds the fewest crossings with the rows already placed. If the placed rows are a1,…,ak and the new row u goes into slot s, after as, the added cost is

| fu(s)=∑t≤scatu+∑t>scuat,s=0,…,k, | (5.3) |
|---|---|

and all slots are evaluated with two running sums. Algorithm [5.1] summarises the procedure. It is the insertion heuristic that Jünger and Mutzel included in their comparison of two-layer heuristics [[37](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@junger:1997)].

![Algorithm](https://complexsystemsintelligence.github.io/cocross/book/main_web42x.svg)

Figure [5.2] traces the insertion on the running example. The machines arrive in the order M4, M6, M2, M3, M1, M5. In step 2 machine M6 can go before or after M4; the two slots cost 5, 8 crossings (read from fig. [5.1]: cM6,M4 and cM4,M6), so M6 goes first. Every later step compares more slots, and the final order M1, M3, M5, M2, M6, M4 has 44 crossings, the optimum again, although it is a different order from the barycentre’s: the problem has several optimal solutions. Greedy insertion never revises a decision. An early row placed well with respect to the few rows present at the time may sit badly once all rows have arrived, and the local searches of the next subsection exist to repair such mistakes.

![Figure 5.2](https://complexsystemsintelligence.github.io/cocross/book/main_web43x.svg)

Figure 5.2. Greedy insertion of the machines of the running example against the fixed parts. In each step the green machine is inserted; the numbers in the gaps of the current order are the crossings it would add in that slot, and the framed number is the cheapest slot.

#### 5.1.3 Adjacent exchange and sifting

Local search starts from an order and improves it by small moves. Adjacent exchange swaps two neighbouring elements a,b whenever cba<cab, which lowers the crossings by cab−cba and changes nothing else, because the pairs of a and b with all other elements keep their orientation. Passes over the order repeat until no swap helps (algorithm [5.2]). Sifting is stronger: it takes every element in turn, removes it, computes the cost fu(s) of ([5.3]) for every slot of the remaining order, and puts it back at the cheapest slot (algorithm [5.3]) [[49](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@matuszewski:1999)]. One move of sifting can carry an element across the whole order, which a sequence of adjacent swaps can do only if every intermediate swap pays off. Both searches never increase the crossings, so in the package they start from the barycentre order and can only improve it. They are also available for any cost matrix: refine.[pairwise_cost](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.pairwise_cost.html) builds the crossing matrix of one side from a table and the order of the other side, and refine.[adjacent_exchange](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.adjacent_exchange.html) and refine.[sift_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.sift_order.html) improve an order on it (section [5.7] uses them).

![Algorithm](https://complexsystemsintelligence.github.io/cocross/book/main_web44x.svg)![Algorithm](https://complexsystemsintelligence.github.io/cocross/book/main_web45x.svg)

Figure [5.3] shows both searches on the running example, started from the recorded machine order for the sake of illustration. Adjacent exchange needs 3 swaps in its first pass; the label of each step gives the two crossing counts compared, and after the third swap no neighbouring pair is in its expensive orientation any more, with 44 crossings. The lower part shows one sifting move: machine M4 is taken out of the recorded order and tried in all six slots. Its pairs cost 31, 28, 26, 21, 20, 17 crossings from the first slot to the last; it currently pays 21 (dashed frame) and moves to the end, where it pays 17. Sifting all machines in this way also ends at 44 crossings.

![Figure 5.3](https://complexsystemsintelligence.github.io/cocross/book/main_web46x.svg)

Figure 5.3. Local search on the running example, starting from the recorded machine order. Top: adjacent exchange; green machines have just been swapped, and the label gives the crossings of the pair after and before the swap. Bottom: sifting machine M4; the numbers and bars are the crossings of its pairs in each slot of the other machines, the dashed frame marks its current slot and the vermilion frame the best one.

#### 5.1.4 The exact solution

For a free side of up to about fourteen elements the optimum can be found by dynamic programming over subsets. Let F(S) be the smallest cost of an order of the subset S placed at the front. The last element u of such an order comes after all other elements of S, so

| F(S)=min⁡u∈S[F(S∖{u})+∑v∈S∖{u}cvu],F(∅)=0, | (5.4) |
|---|---|

and F of the whole side is the optimum. The table has 2n entries and each costs O(n), which is a fraction of a second for n=14 and hopeless for n=40. Beyond the subset limit the package solves the linear ordering problem as an integer program (exact.[solve_lop](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.solve_lop.html), chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004)); branch and cut solves instances with a few dozen elements routinely [[36](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@marti:2011), [37](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@junger:1997)]. seriate.[one_sided](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.one_sided.html)(..., "exact") calls exact.[one_sided_exact](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.one_sided_exact.html), which chooses between the two.

The exact solution has two uses besides small tables. It is the yardstick against which the heuristics are measured in section [5.1.6], and it is the inner step of the exact two-sided method of section [5.2.2]. The same linear ordering problem, with a different cost matrix, returns in chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010) as the Kemeny consensus of several rankings, where exact.[solve_lop](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.solve_lop.html) is used unchanged.

#### 5.1.5 The six heuristics in code

seriate.[one_sided](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.one_sided.html) solves the one-sided problem with any of these rules. The listing orders the machines of the running example against the fixed recorded part order and prints each order with its crossings.

```
import numpy as np
from cocross import metrics, seriate

W = np.array([[1, 0, 0, 0, 0, 1, 0], [0, 1, 0, 1, 0, 0, 1],
              [1, 0, 1, 0, 0, 1, 0], [0, 1, 0, 0, 1, 1, 1],
              [0, 0, 1, 0, 0, 1, 0], [0, 1, 0, 1, 1, 0, 1]])
parts = np.arange(7)                 # the fixed order P1, ..., P7
for m in ["identity", "degree", "barycenter", "median",
          "greedy_insertion", "sifting", "exact"]:
    rows = seriate.[one_sided](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.one_sided.html)(W, parts, m)
    print(f"{m:16s} M{rows + 1}  {metrics.[crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html)(W, rows, parts):.0f}")
```

```
identity         M[1 2 3 4 5 6]  51
degree           M[4 6 2 3 1 5]  70
barycenter       M[3 1 2 6 5 4]  44
median           M[1 3 5 2 6 4]  44
greedy_insertion M[1 3 5 2 6 4]  44
sifting          M[3 1 2 6 5 4]  44
exact            M[3 1 2 6 5 4]  44
```

Sorting by degree, heaviest first, is worse than the recorded order: it puts M4 and M6, which use parts from both ends of the order, at the top. Every crossing heuristic reaches the optimum of 44 on this small table, with two different optimal orders.

seriate.[one_sided](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.one_sided.html)(matrix, fixed_order, method="barycenter", *, side="row", weighting=None, signed=False, random_state=None, **method_kw)

Orders one side of a table while the other keeps fixed_order. method: "identity", "random", "degree", "barycenter", "median", "greedy_insertion", "adjacent" and "sifting" (both start from the barycentre order), "exact" or "anneal". side: "row" orders the rows against fixed columns, "col" the columns against fixed rows. weighting: a transform of weights.[transform_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.transform_matrix.html) applied first (section [5.5]). signed: mirror rule for negative links (chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007)). method_kw: time_limit (exact), n_steps, window, t_ratio (anneal). Returns the order of the free side as an array of indices.

#### 5.1.6 How close the heuristics come to the optimum

A single small table cannot separate the heuristics, so fig. [5.4] repeats the experiment on 200 random tables with six to twelve free rows and eight to fifteen fixed columns, half of them binary and half with link values from one to five. For each table the exact optimum is computed first, and each heuristic is scored by how many per cent more crossings its order has. The box plot on the left shows the distribution of this gap on a logarithmic scale; the green figure at the right of each box is the share of tables on which the heuristic found an optimal order, and the bars on the right give the mean time per table.

![Figure 5.4](https://complexsystemsintelligence.github.io/cocross/book/figures/ch05_onesided_box.png)

Figure 5.4. One-sided heuristics on two hundred small random tables. Left: crossings above the exact optimum, in per cent (boxes span the middle half, the vermilion line is the median, dots are single tables); the green figures give the share of tables solved optimally. Right: mean time per table; the dashed line is the exact solution.

The figure separates the heuristics into three groups. Ordering by degree is useless (a median gap of 50.4 %, about as bad as a random order with 50 %). The barycentre has a median gap of 0.6 % and is optimal on 32 % of the tables; the median is clearly worse on these small tables, with a median gap of 5.5 % and only 8 % optimal, because many rows share the same median position and the tie decides. The methods that look at the crossing matrix form the third group: greedy insertion is optimal on 95 % of the tables, adjacent exchange on 82.5 %, sifting on 99.5 % (its largest gap is 0.3 %) and annealing on 100 %. The price is time: the barycentre needs 0.39 ms per table, sifting 1 ms, annealing 36.31 ms and the exact solution 16.2 ms. On tables of this size sifting is the best buy; the exact solution is affordable as well, but it is the only one of the methods whose time grows exponentially.

### 5.2 Both sides free: ordering by alternation

When neither side is fixed, the natural strategy is to alternate: fix the columns and solve the one-sided problem for the rows, then fix the rows and solve it for the columns, and repeat. Each half-step uses the freshest order of the other side. With an exact rule, or a local search started from the current order, no half-step can increase the crossings, so the sequence of crossing counts falls until it reaches a fixed point, an order pair in which neither side can be improved alone. With the barycentre or the median a half-step can occasionally increase the crossings, because the rule minimises a proxy and not the count itself, so the package evaluates the crossings after every sweep and keeps the best orders seen. A sweep is one row step followed by one column step. Algorithm [5.4] is the skeleton shared by barycenter, median and greedy_insertion; adjacent, sifting and anneal run it with the barycentre and then improve its result.

![Algorithm](https://complexsystemsintelligence.github.io/cocross/book/main_web47x.svg)

Figure [5.5] follows the crossing ratio of a 30 by 40 table with four noisy blocks during alternation, for 20 random starts (grey) and the spectral start of chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) (vermilion). Most of the work is done in the first two sweeps, which bring the ratio from about one, the value of a random order, to below one half. The runs then settle within a few sweeps at different fixed points: the barycentre runs from random starts end between 0.344 and 0.385, and the spectral start begins where the random runs need two sweeps to arrive and ends at 0.345. The dashed green line is the planted order with 0.446: every run ends below it. The generator flips five per cent of the entries, and a crossing minimiser rearranges the rows and columns at the block borders to accommodate the flipped entries, so it beats the order that generated the table. The median rule (right) behaves alike, with a wider spread from random starts (0.358 to 0.428).

![Figure 5.5](https://complexsystemsintelligence.github.io/cocross/book/figures/ch05_alternation.png)

Figure 5.5. Crossing ratio after each sweep of alternating barycentre (left) and median (right) steps on a 30 by 40 table with four noisy blocks: twenty random starts (grey) and the spectral start (vermilion). The dashed line is the crossing ratio of the planted order.

#### 5.2.1 Restarts

Because different starts end at different fixed points, the simplest improvement is to run the alternation several times and keep the best result. The iterated barycentre method, which Jünger and Mutzel found to be the heuristic of choice for two free layers (section [4.4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-830004.4)), depends on its start, and [seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html) therefore restarts it by default with n_init=8: the first start is the spectral one, the others are random.

Figure [5.6] quantifies the benefit on four kinds of 30 by 40 tables. Each kind was ordered from 48 random starts; the curves show the expected gap between the best of k starts and the best of all runs, and the stars at the left mark a single run from the spectral start. With one random start the gap is 5.6 % on the block table and 6.4 % on the band; eight starts reduce it to 0.7 % and 0.9 %. The spectral start alone is as good as eight random starts on the blocks (0.8 %) but not on the band (6.2 %), and on the nested table every start ends at practically the same order. Restarts are cheap insurance: their cost grows linearly with their number, and they remove most of the luck from the result.

![Figure 5.6](https://complexsystemsintelligence.github.io/cocross/book/figures/ch05_multistart.png)

Figure 5.6. Expected crossings above the best of all runs when the best ofkrandom starts of the alternating barycentre is kept, for four kinds of 30 by 40 tables. The stars at the left are single runs from the spectral start.

#### 5.2.2 Where alternation gets stuck

A fixed point of the alternation is a local optimum, and even sifting and annealing applied to it may fail to leave it. The running example with link values shows how. The barycentre, the median, adjacent exchange, sifting and annealing all end at 86 weighted crossings, while the exact two-sided solution has 84 (greedy insertion happens to find it too):

```
W = np.array([[4, 0, 0, 0, 0, 4, 0], [0, 5, 0, 4, 0, 0, 2],
              [5, 0, 2, 0, 0, 3, 0], [0, 2, 0, 0, 4, 1, 3],
              [0, 0, 5, 0, 0, 2, 0], [0, 5, 0, 3, 2, 0, 4]])
for m in ["barycenter", "sifting", "anneal", "exact"]:
    r = seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(W, m, random_state=0)
    print(f"{m:10s} {r.crossings:4.0f} {r.crossing_ratio:.3f}"
          f"  M{r.row_order + 1}  P{r.col_order + 1}")
print(r.info)
```

```
barycenter   86 0.129  M[5 3 1 4 6 2]  P[3 6 1 5 7 2 4]
sifting      86 0.129  M[5 3 1 4 6 2]  P[3 6 1 5 7 2 4]
anneal       86 0.129  M[5 3 1 4 6 2]  P[3 6 1 5 7 2 4]
exact        84 0.126  M[1 3 5 4 6 2]  P[1 6 3 5 7 2 4]
{’optimal’: True, ’mode’: ’global’, ’lops_solved’: 1}
```

Figure [5.7] draws the two solutions. They agree on the lower group of machines and parts and differ only in the upper group, which the exact solution turns upside down: M5, M3, M1, M4, M6, M2 against M1, M3, M5, M4, M6, M2 for the machines, P3, P6, P1, P5, P7, P2, P4 against P1, P6, P3, P5, P7, P2, P4 for the parts. Both have 11 unit crossings; the difference lies in which links cross. Reversing a group is a single step in the space of orders, but for a heuristic that moves one element or one side at a time it is a long path, and every intermediate order on it has more crossings than either end. The barycentre cannot see the improvement because it works on positions, not on crossings, and sifting, which moves one element at a time, cannot reach it either. The example is tiny, but it is typical: local optima of crossing minimisation differ by the orientation of whole groups and by the placement of a few elements between groups.

![Figure 5.7](https://complexsystemsintelligence.github.io/cocross/book/figures/ch05_localopt.png)

Figure 5.7. The running example with link values (line width) in the order found by the barycentre and sifting (left) and in the exact optimum (right). The two orders differ only in the orientation of the upper group of machines and parts.

seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(matrix, method="barycenter", *, one_mode=None, weighting=None, signed=None, n_init=8, max_iter=50, random_state=None, **method_kw)

Orders the rows and columns of one table (a NumPy array, a sparse matrix or a DataFrame, whose labels are kept). method: one of the fifteen names of seriate.METHODS (table [5.2]). one_mode: one order for a square table; detected automatically for symmetric tables. weighting: a transform applied to what the method sees, never to the reported crossings. signed: mirror rule for negative links. n_init: starts of the multi-start methods. max_iter: sweeps or iterations. method_kw: init ("spectral", "atkins", "identity", "random", "degree", another method name or a pair of orders), patience; max_rounds, budget (local search); metric, linkage_method (olo); n_steps, t_start, t_ratio, phases, window (anneal). Returns a [SeriationResult](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.SeriationResult.html) with row_order, col_order, [crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html), [crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html) (always of the input table), method, time, history (crossings per sweep or phase), one_mode, info (such as optimal for exact), row_labels, col_labels, and the method apply(matrix), which reorders an array, sparse matrix or DataFrame.

The exact two-sided solution exploits the smallness of one side. It enumerates the orders of the smaller side, one of every reversed pair, solves the one-sided problem of the larger side exactly for each, and skips an order of the smaller side whenever the bound ([5.2]) of the larger side already exceeds the best solution found. On the running example a single linear ordering problem had to be solved (lops_solved in the output). The result is the proved global optimum when the smaller side has at most eight elements and the larger at most twenty-four; on larger tables exact alternates exact one-sided steps, which gives a fixed point of algorithm [5.4] with an optimal rule, but not necessarily the global optimum, and it refuses tables with more than sixty elements on a side. The info dictionary of the result records what was proved: optimal is true only for the global optimum, and mode says whether the enumeration ("global") or the alternation of exact one-sided steps ("alternating") was used. The difference matters in practice: on the 30 by 40 tables of the benchmark of section [5.6], where both sides exceed eight elements, another method found fewer crossings than exact on 10 of 18 structured tables, by small margins. An exact inner step does not make the outer alternation exact.

Table 5.1. Five orders of the running example with link values, evaluated by the four crossing counts of chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004)and by bond energy. The first four orders were computed on the link values (counts) or on the binary pattern; the last by the bond energy algorithm.

| order found by | product | min | max | unit | bond energy |
|---|---|---|---|---|---|
| barycentre, counts | 86 | 23 | 40 | 11 | 265 |
| barycentre, binary | 113 | 28 | 42 | 11 | 239 |
| exact, counts | 84 | 23 | 38 | 11 | 263 |
| exact, binary | 113 | 28 | 42 | 11 | 239 |
| bond energy | 368 | 84 | 123 | 29 | 265 |
| expected (random orders) | 664.5 | 156.5 | 238.5 | 58.5 |  |

### 5.3 What to count

Every ordering method optimises something, and before methods can be compared it must be clear what. The crossing count itself comes in several variants (chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004)): with link values, a crossing of two links can cost the product of their values (the default), the smaller or the larger of the two, or one regardless of the values (the unit count). Seriation adds criteria that look only at neighbouring rows and columns. The choice matters, because an order that is optimal for one criterion can be poor for another.

#### 5.3.1 Weighted and unit crossings

Whether link values enter the count changes which order is best, and the running example with link values shows by how much. Table [5.1] evaluates five of its orders under every pair rule. The orders were found by the barycentre and by the exact method, each once on the link values and once on the binary pattern (weighting="binary", which makes the method minimise unit crossings), and by the bond energy algorithm of section [5.4.2]. The two orders computed on link values are also optimal for the unit count, with 11 unit crossings, but the converse fails: the orders computed on the binary pattern have 113 weighted crossings instead of 84, because the unit count cannot tell a crossing of two heavy links from a crossing of two light ones and its many optimal orders include some that cross the heavy links. The min and max rules rank these orders in the same way as the product, and the last row gives the expectations under random orders, the denominators of the crossing ratio.

The rules disagree when the link values are very unequal. Figure [5.8] shows a table of five rows and five columns in which row R1 has two links of value 9 and all other links have the value 1 or 2. All its order pairs were evaluated under every rule, and the panels show the best ones. The order that minimises the product (left) keeps the two heavy links nearly free of crossings and accepts 7 unit crossings. The order with the fewest unit crossings (right), which on this table also minimises the min rule, has only 5, but light links cross both heavy ones, and its product count is 38 against the optimum of 17. The min rule charges a crossing at the lighter of its two links and so forgives a heavy link that crosses many light ones; the max rule charges it at the heavier link, without multiplying, and its best order (middle, 16 against 29 for the unit optimum) lies between the two extremes. Which rule is right depends on what a heavy link means. If it is a strong relationship that the reader must be able to follow, the product or the max rule protects it; if every link is a fact of equal standing whatever its value, the unit count is the honest measure.

![Figure 5.8](https://complexsystemsintelligence.github.io/cocross/book/figures/ch05_pairs_fig.png)

Figure 5.8. The best orders of a small table with two heavy links (line width) under three ways of counting crossings, found by evaluating every order pair. Above each panel: the crossings of the order under all four rules.

Element weights, such as the volume of a part, can enter the count as well: the cost of a crossing is then also multiplied by the weights of the elements at the ends of the two links (metrics.[crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html)(..., row_weights=..., col_weights=...)), and chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007) discusses when that is appropriate. For a one-mode table, such as the co-appearances of section [5.6.3], rows and columns share one order and the crossings are counted on the drawing with that order on both layers (chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004)).

The rule to remember is that a method can only minimise what it sees. [seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html) reports the weighted (product) crossings of the input table whatever the method saw, so that a method run on a transformed or binarised table is judged on the same scale as the others; metrics.[crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html)(W, rows, cols, pair=...) evaluates any order under any rule.

#### 5.3.2 Bond energy and other neighbour criteria

McCormick, Schweitzer and White measured the quality of an order by the sum of the products of neighbouring entries [[7](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@mccormick:1972)]. With rows in order π and columns in order σ, the bond energy is

| BE(π,σ)=∑k=1nA∑l=1nB−1wπkσlwπkσl+1+∑k=1nA−1∑l=1nBwπkσlwπk+1σl, | (5.5) |
|---|---|

every horizontally or vertically adjacent pair counted once (the original measure counts each twice). Large values sit next to large values when the bond energy is high, so it rewards dense patches. It splits into a row part and a column part: the second sum depends only on the row order and equals ∑ ⁡ksπkπk+1 with the row similarity suv=∑ ⁡jwujwvj, and the first depends only on the column order. Maximising bond energy is therefore two separate travelling salesman problems, one on the rows and one on the columns [[50](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@arabie:1990)] (proposition [E.4](https://complexsystemsintelligence.github.io/cocross/book/e-proofs.html#x22-710002r4)). Two other neighbour criteria appear in the comparisons of this chapter. Moran’s I [[51](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@moran:1950)] is the spatial autocorrelation of the ordered table on its grid: positive when neighbouring entries have similar values. For one-mode tables, the number of anti-Robinson events counts the triples that violate the Robinson shape, in which values fall away from the diagonal [[6](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@robinson:1951)]; metrics.[bond_energy](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.bond_energy.html), metrics.[morans_i](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.morans_i.html) and metrics.[anti_robinson_events](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.anti_robinson_events.html) compute the three.

Figure [5.9] shows how neighbour criteria and crossings part ways. A table with three dense blocks is drawn twice. On the left the row blocks and the column blocks come in the same sequence; on the right the second and third column blocks are swapped. The blocks are as compact as before, so the bond energy hardly changes (93 against 92), and Moran’s I barely moves (0.655 against 0.651). The crossings more than double, from 259 to 581, because every link of the misplaced blocks now crosses every link of the block it jumped over. Bond energy is local: it sees whether neighbours agree, not whether the row sequence and the column sequence tell the same story. Crossings are global: every pair of links counts, however far apart. Reversing the order inside one column block is a smaller change that both criteria register mildly (275 crossings, bond energy 92). Which criterion is right depends on the use of the order. A reader who scans the table for patches is served by bond energy; a reader who follows a row to its columns, or who wants the same order to make sense in a drawing or in a second table, needs aligned sequences, which only the crossing count enforces.

![Figure 5.9](https://complexsystemsintelligence.github.io/cocross/book/figures/ch05_criteria.png)

Figure 5.9. The same table with three noisy blocks in two orders: row and column blocks aligned (left), and the second and third column blocks swapped (right). Bond energy, a neighbour criterion, is almost unchanged; the crossings more than double.

### 5.4 Classical seriation methods

The methods of this section were developed in production flow analysis, operations research, ecology and cluster analysis, long before crossings were counted. Each has a clear idea and optimises its own criterion, often implicitly. They are fast, they are widely available (the R package seriation offers most of them [[52](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@hahsler:2008), [53](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@hahsler:2017)]), and they are the natural reference against which crossing minimisation must be judged. Table [5.2] lists all fifteen methods of cocross.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html); the six that have not appeared yet follow one by one, each with a small illustration and with what it optimises.

Table 5.2. The fifteen methods of cocross.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html): what each optimises and where it is explained.

| Method | Idea and criterion | Section |
|---|---|---|
| identity, random | input order, uniformly random order (baselines) | – |
| degree | rows and columns by weighted degree, heaviest first | – |
| barycenter, median | alternating mean or median positions of the other side; proxies for crossings | [5.1.1],[5.2] |
| greedy_insertion | insert elements where they add the fewest crossings; crossings | [5.1.2] |
| adjacent, sifting | local search on the crossings from the barycentre order | [5.1.3] |
| exact | exact one-sided steps; global optimum on tiny tables; crossings | [5.1.4],[5.2.2] |
| roc | rank order clustering: sort by binary words; no explicit criterion | [5.4.1] |
| bea | bond energy algorithm: greedy placement; bond energy | [5.4.2] |
| spectral | Fiedler vectors of row and column similarities; a quadratic relaxation | [5.4.3] |
| ra | reciprocal averaging, the first correspondence analysis axis; a quadratic criterion | [5.4.4] |
| olo | clustering tree with optimal leaf order; sum of neighbour distances | [5.4.5] |
| anneal | simulated annealing on the crossings from the barycentre order | [5.4.6] |
|  |

#### 5.4.1 Rank order clustering

King’s rank order clustering was designed for machine–part tables in production flow analysis [[8](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@king:1980)], the setting of the running example. It reads every row of the binary table as a binary number whose leading digit is the first column, sorts the rows by these numbers in decreasing order, then reads every column as a binary number whose leading digit is the first row and sorts the columns, and repeats until neither order changes (algorithm [5.5]). Rows that use the leading columns move up, columns that are used by the leading rows move left, and the ones gather in blocks along the diagonal when the table has a block structure.

![Algorithm](https://complexsystemsintelligence.github.io/cocross/book/main_web48x.svg)

Figure [5.10] carries out the algorithm on the running example. In panel (a) the columns carry the weights 64 to 1 in their recorded order and every row its binary word as a number; machine M1 uses P1 and P6 and gets 64+2=66. Sorting by these numbers gives the machine order M3, M1, M6, M2, M4, M5. In panel (b) the rows carry the weights 32 to 1, and the column words below the table give the part order P6, P1, P3, P2, P7, P4, P5. After 3 iterations the orders stop changing (panel c): machines M3, M1, M5, M4, M6, M2, parts P6, P1, P3, P2, P7, P5, P4, with 21 crossings, against the optimum of 11 found by the crossing heuristics. The groups are found, but the exceptional part P6 has been pulled to the front of the first group, because the first machine uses it, and the exceptional link of machine M4 now crosses the whole first block.

![Figure 5.10](https://complexsystemsintelligence.github.io/cocross/book/main_web49x.svg)

Figure 5.10. Rank order clustering of the running example. (a) Column weights (blue) and the binary word of every row as a number (vermilion). (b) Rows sorted by their numbers; row weights (blue) and the word of every column (vermilion). (c) The fixed point after the iterations.

Rank order clustering optimises no explicit criterion; its fixed point is a lexicographic order that pushes the ones towards the upper left corner. This makes it fast and easy to compute by hand, which explains its popularity in cell formation [[54](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@chandrasekharan:1986)], but it also makes it fragile. The leading columns dominate the binary words, so a single stray entry in a leading column moves a row far away, and link values are ignored entirely. On nested tables the method produces the upper-left staircase, which has more crossings than a random order (section [5.6]).

#### 5.4.2 The bond energy algorithm

The bond energy algorithm of McCormick, Schweitzer and White maximises the bond energy ([5.5]) greedily [[7](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@mccormick:1972)]. Since the criterion splits into a row part and a column part, the two orders are found separately. For the columns, the bond of two columns is sjl=∑ ⁡iwijwil, the number of machines (or the weight of the machines) they share. The algorithm places one column, then repeatedly inserts the column and the slot with the largest gain in bond energy: inserting column u between neighbours a and b gains sau+sub−sab, and at an end only one bond is added (algorithm [5.6]). The rows are ordered in the same way with their own bonds. The package runs the placement from n_init first elements, keeps the best, and reverses the column order if that gives fewer crossings, because bond energy cannot tell an order from its reverse.

![Algorithm](https://complexsystemsintelligence.github.io/cocross/book/main_web50x.svg)

Figure [5.11] computes the column order of the running example. The bond matrix at the top counts the machines shared by two parts; P2 and P7, for instance, share 3 machines. Starting from P1, every step inserts the part with the largest gain, and the numbers in the gaps are the gains of the inserted part at each slot. The result P4, P7, P2, P5, P3, P6, P1 chains the parts so that neighbours share as many machines as possible, with a total bond of 11 along the chain.

![Figure 5.11](https://complexsystemsintelligence.github.io/cocross/book/main_web51x.svg)

![Figure 5.11](https://complexsystemsintelligence.github.io/cocross/book/main_web52x.svg)

Figure 5.11. The bond energy algorithm on the parts of the running example. Top: the bond of two parts, the number of machines that use both. Bottom: the placement; in each step the green part is inserted, the numbers are the bond gains of its slots, and the framed slot is chosen.

On the running example with link values, the bond energy algorithm reaches the largest bond energy of all methods, 265, and at the same time the most crossings of all non-baseline methods, 368 (fig. [5.16]). The two groups are there and compact, but inside each group the machines run in the opposite direction to their parts. The algorithm orders rows and columns independently, so nothing aligns the row sequence with the column sequence; this is the effect of fig. [5.9] on real data. Arabie and Hubert showed that the method is a heuristic for two travelling salesman problems and that better tours give higher bond energy [[50](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@arabie:1990)]; better tours do not cure the misalignment, which lies in the criterion and not in the heuristic.

#### 5.4.3 Spectral seriation

Spectral seriation replaces the search for an order by an eigenvalue problem [[24](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@atkins:1998)]. For the rows, build the similarity S= |W| |W|T, whose entry suv is the shared weight of rows u and v, and its Laplacian L=D−S with the row sums of S on the diagonal D. The eigenvector f of the second smallest eigenvalue of L, the Fiedler vector [[42](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@fiedler:1973)], minimises ∑ ⁡u,vsuv(fu−fv)2 among unit vectors orthogonal to the constant vector, so similar rows get close values; sorting the rows by f gives the order (algorithm [5.7]). The columns are treated in the same way with |W|T |W|, and the column direction is chosen by the crossings. Atkins, Boman and Hendrickson proved that this order is exact for tables with the consecutive ones property: if the rows can be ordered so that the ones of every column are consecutive, the Fiedler vector finds such an order, provided its eigenvalue is simple. The package handles every connected component separately and orders runs of tied entries of the Fiedler vector recursively, as Atkins’ algorithm prescribes. The relaxation of the crossing energy in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) leads to the same kind of eigenvector on the graph of the links, and the spectral start of algorithm [5.4] is that joint version.

![Algorithm](https://complexsystemsintelligence.github.io/cocross/book/main_web53x.svg)

Figure [5.12] shows both sides of this result. A staircase table, in which every row holds one run of consecutive columns, is shuffled (upper left, 7750 crossings) and ordered by the spectral method (upper right): the staircase reappears exactly, with 1443 crossings, the number of the planted order. The lower right panel plots the Fiedler vector of the rows in the found order; without noise it rises smoothly through flat runs. With five per cent of the entries flipped (lower left), similarities between distant rows are no longer zero, the vector bends in the wrong places, and the order breaks into misplaced runs, with 4259 crossings (ratio 0.478), whereas the barycentre finds 2602 (ratio 0.292) on the same noisy table. One eigenvector summarises the whole table; when the table has more than one direction of variation, such as several groups or noise, one vector cannot separate them all. On the running example the spectral method gives 14 crossings against the optimum of 11.

![Figure 5.12](https://complexsystemsintelligence.github.io/cocross/book/figures/ch05_spectral.png)

Figure 5.12. Spectral seriation of a 24 by 30 staircase table. Top: shuffled, and ordered by the spectral method. Bottom left: ordered by the spectral method after five per cent of the entries were flipped. Bottom right: the Fiedler vector of the rows in the found order, without and with noise.

#### 5.4.4 Reciprocal averaging

Reciprocal averaging comes from plant ecology, where tables record which species grow at which sites [[41](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@hill:1973)]. Every site gets the average score of its species, weighted by abundance, every species the average score of its sites, and the two steps repeat:

| xi←∑jwijyj∑jwij,yj←∑iwijxi∑iwij, | (5.6) |
|---|---|

each followed by a rescaling of the scores to the interval from 0 to 1, without which they would shrink to a constant. This is the barycentre update without the rank step: the barycentre method sorts the scores after every half-step and continues with positions, reciprocal averaging continues with the scores themselves. Hill showed that the iteration converges to the first non-trivial axis of correspondence analysis, so the method is an eigenvector method in disguise, and the rescaling to [0,1] does not change the limit order (proposition [E.7](https://complexsystemsintelligence.github.io/cocross/book/e-proofs.html#x22-712001r7) and the remark after it). The package computes that axis directly by a singular value decomposition ("ra"), separately for every connected component.

Figure [5.13] runs the iteration with the package’s barycentre numerators and denominators (order.[set_pull](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.set_pull.html)) on a band of 9 sites and 12 species with abundances, starting from the recorded species order. The site scores on the left settle after about 14 iterations into a stable order, the same as the order computed by the method "ra". The right panel places the sites and the species at their final scores on two parallel lines: every site sits among its species, and rows and columns come out aligned on one gradient, which is the strength of reciprocal averaging. On this noise-free band its order has 108.66 weighted crossings, the planted and optimal value.

![Figure 5.13](https://complexsystemsintelligence.github.io/cocross/book/figures/ch05_ra.png)

Figure 5.13. Reciprocal averaging on a band of sites and species with abundances. Left: site scores, rescaled to the interval from 0 to 1 after every iteration. Right: sites (circles) and species (squares) at their final scores, with their links; line width shows the abundance.

The weakness of the first axis appears on block structures. On the running example the axis separates the two groups of machines and parts, giving one group scores near 0 and the other near 1, and the order inside each group is decided by small differences. The result, M5, M3, M1, M4, M6, M2 for the machines, is the barycentre’s order and has 87 weighted crossings against the optimum of 84. With more groups, the first axis separates one of them from the rest and leaves the others mixed; correspondence analysis then needs further axes, which a single order cannot show. Chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007) returns to correspondence analysis as a weighting of count tables.

#### 5.4.5 Optimal leaf ordering

Hierarchical clustering produces a tree whose leaves can be drawn in 2n−1 orders, because the two branches below every inner node can be swapped. The heat maps of genomics order rows and columns by such trees, and Bar-Joseph, Gifford and Jaakkola showed how to choose, among all leaf orders compatible with the tree, the one that minimises the sum of distances between neighbouring leaves, in polynomial time by dynamic programming over the tree [[55](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@barjoseph:2001)]. The package clusters the rows by average linkage on cosine distances, applies the optimal leaf ordering of scipy, does the same for the columns, and chooses the column direction by the crossings. Cosine distance is the default because Euclidean distance groups sparse rows by their degree rather than by their pattern.

Figure [5.14] applies the method to the women of Davis’ Southern Women table [[12](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@davis:1941)], introduced in chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001). The left tree is drawn in the leaf order that the clustering returns, the middle one in the optimal leaf order; the trees are the same, only branches are swapped. The sum of cosine distances between neighbouring women falls from 5.172 to 4.694. The heat map on the right shows the table in the optimal leaf orders of women and events: the two circles of women and their events stand out, and the bond energy is 118, slightly above the barycentre’s 115. The crossings tell another story: 1176 against 605 for the barycentre. The event order E1, E2, E6, E5, E3, E4, E13, E14, E10, E12, E9, E8, E7, E11 was built from the events’ own tree, and nothing makes it follow the women: the events that both circles attend, E7, E8 and E9, end up at the far right, next to the events of the second circle, so every link from the first circle to them crosses the whole second block. The tree guarantees good neighbours on each side, not aligned sides.

![Figure 5.14](https://complexsystemsintelligence.github.io/cocross/book/figures/ch05_olo.png)

Figure 5.14. Optimal leaf ordering of Davis’ Southern Women. Left: the average-linkage tree of the women (cosine distance) in the leaf order of the clustering. Middle: the same tree in the optimal leaf order. Right: the table with women and events in their optimal leaf orders.

#### 5.4.6 Simulated annealing

Simulated annealing escapes local optima by accepting some moves that make the order worse [[56](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@kirkpatrick:1983)]. A move swaps two elements of one side or moves one element to another slot, both within a window of ten positions; its effect on the crossings, Δ, is read from the crossing matrix of that side. Improving moves are always accepted, worsening ones with probability exp ⁡(−Δ∕T), where the temperature T falls geometrically during the run (algorithm [5.8]). Early on, at high temperature, the order wanders almost freely; at the end only improvements pass, and the run ends in a local optimum, hopefully a better one than its start. The package starts from the barycentre order, alternates the sides in twenty phases of the run, sets the initial temperature so that the median uphill move is accepted with probability one half, cools to a thousandth of it over n_steps moves (20 000 by default), and returns the best orders visited.

![Algorithm](https://complexsystemsintelligence.github.io/cocross/book/main_web54x.svg)

Figure [5.15] follows two runs of 40 000 moves on a 30 by 40 table with four noisy blocks. From a random order (vermilion) the crossing ratio falls from 0.936 to 0.31 as the temperature (dashed, right axis) drops. From the barycentre order (blue), which starts at 0.304, the run first gets worse while the temperature is high, then finds a better region and ends at 0.292. The comparison makes two points. Annealing is a refinement, not a substitute for a good start: with the same number of moves, the random start ends worse than the barycentre start. And its improvements over the barycentre are real but small, a few per cent of the crossings, which is consistent with the experiments of section [5.6].

![Figure 5.15](https://complexsystemsintelligence.github.io/cocross/book/figures/ch05_anneal.png)

Figure 5.15. Simulated annealing on a 30 by 40 table with four noisy blocks, from a random order and from the barycentre order: crossing ratio of the current orders during the run (solid), the best ratio reached (dotted), and the temperature (dashed, logarithmic right axis).

#### 5.4.7 Six methods on the running example

The six classical methods can now be compared on the table that has accompanied the chapter, the running example with link values (fig. [5.16]). The recorded order has 557 weighted crossings and the exact optimum 84. Annealing and optimal leaf ordering find 86, spectral seriation and reciprocal averaging 87: four very different methods agree on a good order of this small, clean table. Rank order clustering, with 223 crossings, ignores the link values and pulls the exceptional part to the front.

The bond energy algorithm finds both groups but runs each of them backwards, so its 368 crossings are far above the rest while its bond energy, 265, is the highest. The heat maps show why both readings are defensible: every panel except rank order clustering shows two compact blocks, but only in the low-crossing panels does each block run from its upper left to its lower right corner, so that the strongest links of a machine sit under the part it shares with its neighbour.

![Figure 5.16](https://complexsystemsintelligence.github.io/cocross/book/figures/ch05_gallery.png)

Figure 5.16. The running example with link values ordered by the six classical methods, with the weighted crossings and the bond energy of each order. Darker squares mark larger counts.

### 5.5 Weighting the table before ordering

Link values decide how strongly a row is pulled towards its columns, and when they are very unequal a few large values decide the whole order. A count table in which one entry is a thousand times the median is ordered around that entry, which may or may not be what the analyst wants. The standard remedy is to transform the values before ordering. seriate(..., weighting=...) applies any transform of weights.[transform_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.transform_matrix.html) to what the method sees, while the reported crossings stay those of the input table, so that orders computed under different transforms remain comparable. Table [5.3] lists the transforms.

Table 5.3. Transforms of link values available as weighting(signs are kept;riandcjare row and column sums).

| Name | New value | Use |
|---|---|---|
| none | wij | values on a meaningful scale |
| binary | sign ⁡(wij) | presence only; minimises unit crossings |
| log1p | sign ⁡(wij)log ⁡(1+ \|wij\|) | counts and flows with a long tail |
| sqrt | sign ⁡(wij) \|wij\| | milder compression, Poisson counts |
| rank | rank of \|wij\|among the links, scaled to(0,1] | ordinal values, outliers |
| row, col | wij∕ri,wij∕cj | profiles: rows (or columns) of different size |
| chi2 | wij∕ricj, rescaled to the total | contingency tables (correspondence analysis) |
| residual | (pij−pi⋅p⋅j)∕pi⋅p⋅j | departures from independence (signed) |

Figure [5.17] orders a heavy-tailed table with the barycentre under eight transforms. The table has four planted blocks, eight per cent noise and 165 links whose values range up to 5583 with a median of 9.66; the largest five per cent of the links carry 68 % of the total weight. Each panel shows the table in the order found under one transform; the squares are shaded on a logarithmic scale in every panel, so that the patterns can be compared. The two numbers above each panel are the crossing ratio of the order counted with the original values and counted as unit crossings. Figure [5.18] plots the same two numbers against each other.

![Figure 5.17](https://complexsystemsintelligence.github.io/cocross/book/figures/ch05_weighting.png)

Figure 5.17. A heavy-tailed count table with four planted blocks ordered by the barycentre under eight transforms of its values. Above each panel: the crossing ratio with the original values and the unit crossing ratio. The squares are shaded on a logarithmic scale.

![Figure 5.18](https://complexsystemsintelligence.github.io/cocross/book/figures/ch05_weighting_tradeoff.png)

Figure 5.18. The orders of the previous figure as points: crossing ratio with the original values against the unit crossing ratio, one point per transform.

No transform wins on both counts, and each wins where its definition says it should. Without a transform the weighted ratio is the lowest, 0.033, because the method sees exactly what is counted, but the unit ratio is poor, 0.482: the order serves the heavy links and lets the light ones cross freely. The binary transform gives the lowest unit ratio, 0.397, and the highest weighted one, 0.224, and it breaks the planted blocks: their contiguity, the minimum number of block changes along an order divided by the actual number, drops to 0.25, against 1 without a transform, because a noise link counts as much as a link of the pattern and the method rearranges the order to accommodate the noise. The compressing transforms log1p, sqrt and rank lie between the two, with weighted ratios between 0.07 and 0.08, unit ratios between 0.415 and 0.433, and blocks kept whole. The normalising transforms keep the weighted ratio low, but row and chi2 give the worst unit ratios (0.501 and 0.491) and split some blocks (contiguity 0.8 and 0.875), because they inflate the links of light rows and columns. The practical advice follows: use log1p or rank for counts with a long tail, binary only when presence is all that matters, chi2 when the table is a contingency table, and compare orders under the original values, as [seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html) does by default. Chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007) treats weights in multipartite networks, where the relative weight of whole tables enters as well.

### 5.6 Which method when

The comparison of all methods on many tables comes from the benchmark script benchmarks/seriation.py of the repository; the figures and numbers of this section are read from its result files (benchmarks/results/seriation_patterns.csv and seriation_real.csv). The script draws the eight kinds of bipartite pattern of chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003) with four groups, five per cent of the entries flipped and rows and columns shuffled, at two sizes, 30 by 40 and 200 by 300, with 3 seeds each, and adds Davis’ Southern Women and the co-appearance table of Les Misérables [[26](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@knuth:1993)], both shuffled.

#### 5.6.1 Crossings on the pattern gallery

A heat table summarises the crossings of all methods on all kinds of pattern. Figure [5.19] gives the mean crossing ratio of every method on every kind of 30 by 40 table, green where it is low and vermilion where it is near or above one, the level of a random order. The rows fall into three bands. The baselines (identity, random, degree) are near one everywhere, and degree is far above one on the nested tables. The crossing minimisers form a solid green band: on the six structured kinds without the power-law tables, their mean ratios lie between 0.395 (annealing) and 0.402 (barycentre), while the planted orders have 0.61. The classical methods are mixed: reciprocal averaging (0.428) is the best of them and close to the crossing minimisers, spectral seriation (0.492) is good on bands and staircases and weak on noisy blocks, and rank order clustering (0.76), the bond energy algorithm (0.574) and optimal leaf ordering (0.542) trail.

![Figure 5.19](https://complexsystemsintelligence.github.io/cocross/book/figures/ch05_bench.png)

Figure 5.19. Mean crossing ratio of every method on the eight kinds of 30 by 40 tables of the benchmark (five per cent noise, three seeds), and of the planted orders. Lower is better; one is the level of a random order.

The columns tell their own stories. The random tables have no structure, and the best any method reaches there is a ratio of 0.58 at this size and 0.849 at 200 by 300; a ratio near these values on real data means that the order has found nothing beyond chance. On nested tables the planted order and the degree order put the staircase in the upper left corner and have ratios above one; the crossing minimisers turn it towards the other diagonal by reversing one side. Ecologists draw nested tables in the upper-left form, and for that convention the crossing ratio is the wrong yardstick. Rank order clustering, which also produces the upper-left form, is worse than random on nested tables for the same reason. At 200 by 300 the ranking of the methods is the same, with the crossing minimisers at 0.463 to 0.468, reciprocal averaging at 0.491, spectral seriation at 0.535, optimal leaf ordering at 0.588, the bond energy algorithm at 0.769 and rank order clustering at 0.843.

#### 5.6.2 Crossings and bond energy disagree

Bond energy, the criterion of the oldest seriation method, ranks the methods very differently from the crossings. Figure [5.20] sets the mean crossing ratio of every method against its mean bond energy relative to the best method on the same table. If the two criteria agreed, the points would line up from the upper left (few crossings, high bond energy) to the lower right. They do not. The bond energy algorithm has the highest bond energy at both sizes (0.999 and 1 of the best) and optimal leaf ordering is close behind (0.981), but both have far more crossings than the crossing minimisers, whose bond energy is around 0.934 of the best. Reciprocal averaging and spectral seriation have neither the fewest crossings nor the highest bond energy.

The reason is the one shown in fig. [5.9]: bond energy and leaf distances are sums over neighbours on each side separately, and they are satisfied by compact blocks in any sequence, whereas crossings require the row blocks and the column blocks to come in the same sequence and in the same direction. Neither criterion is wrong. A method should be judged by the criterion that matches the purpose of the order, and a comparison that uses only one of them, in either direction, is not neutral.

![Figure 5.20](https://complexsystemsintelligence.github.io/cocross/book/figures/ch05_tradeoff.png)

Figure 5.20. Mean crossing ratio against mean bond energy relative to the best method on the same table, over the six structured kinds of the benchmark, at two table sizes. Blue: crossing minimisers (the unlabelled points next to the barycentre are the median, greedy insertion, adjacent exchange, sifting, exact and annealing); green: spectral seriation and reciprocal averaging; vermilion: rank order clustering, bond energy algorithm and optimal leaf ordering; grey: degree.

#### 5.6.3 Two real tables

Generated patterns have known structure and controlled noise; real tables have neither, so the benchmark adds two of them. Table [5.4] repeats the comparison on Davis’ Southern Women (18 women, 14 events) and on the co-appearances of the 77 characters of Les Misérables, a one-mode table ordered with one order for rows and columns. On Davis every crossing minimiser reaches a ratio of 0.358, the best value found, and reciprocal averaging is close with 0.366; the bond energy algorithm has the highest bond energy and a ratio of 0.527, optimal leaf ordering 0.697. On Les Misérables the best ratio is 0.254, by annealing, with the barycentre at 0.26; the bond energy algorithm and rank order clustering are at 0.621 and 0.691. The exact method refuses the 77 characters (more than sixty elements).

Table 5.4. Crossing ratio and bond energy relative to the best method on two real tables, means over three shuffles (from benchmarks/seriation.py).

|  | Davis (18 ×14) | Les Misérables (77) |
|---|---|---|
|  |  |  |
| method | ratio | bond | ratio | bond |
| identity | 0.943 | 0.48 | 1.025 | 0.20 |
| random | 0.941 | 0.59 | 1.038 | 0.26 |
| degree | 1.208 | 0.63 | 0.830 | 0.54 |
| barycentre | 0.358 | 0.92 | 0.260 | 0.58 |
| median | 0.363 | 0.93 | 0.263 | 0.59 |
| greedy insertion | 0.358 | 0.92 | 0.291 | 0.66 |
| adjacent exchange | 0.358 | 0.92 | 0.255 | 0.65 |
| sifting | 0.358 | 0.92 | 0.255 | 0.66 |
| exact | 0.358 | 0.92 | n/a | n/a |
| annealing | 0.358 | 0.92 | 0.254 | 0.68 |
| spectral | 0.433 | 0.92 | 0.365 | 0.55 |
| reciprocal averaging | 0.366 | 0.95 | 0.263 | 0.59 |
| rank order clustering | 0.574 | 0.82 | 0.691 | 0.56 |
| bond energy | 0.527 | 1.00 | 0.621 | 1.00 |
| optimal leaf ordering | 0.697 | 0.96 | 0.501 | 0.66 |

Figure [5.21] shows Les Misérables in four of these orders (from one shuffle of our own, so the numbers differ slightly from the table). The barycentre order puts the dense groups of characters, the scenes and families of the novel, as squares along the diagonal, with the central characters, who appear with everybody, as crosses of lines. Spectral seriation finds a similar arrangement with more spread. The bond energy algorithm has by far the highest bond energy, 13432 against 7866 for the barycentre: it packs the heavy co-appearances of the main characters into one dense centre, which is exactly what the criterion rewards, but it scatters the smaller groups, and its crossing ratio is 0.706. Optimal leaf ordering keeps most groups together but places them in an arbitrary sequence, so that the links between groups run far from the diagonal (ratio 0.501).

![Figure 5.21](https://complexsystemsintelligence.github.io/cocross/book/figures/ch05_lesmis.png)

Figure 5.21. The co-appearance table of Les Misérables (77 characters, one order for rows and columns) ordered by the barycentre, spectral seriation, the bond energy algorithm and optimal leaf ordering, with crossing ratio and bond energy.

#### 5.6.4 Time

Speed matters for large tables and for interactive use, and the methods differ in it by two orders of magnitude. Figure [5.22] gives the time of one call of every method on block tables of growing size, measured on the machine that built this book. The eigenvector methods, rank order clustering and optimal leaf ordering need at most a few tens of milliseconds up to a table of 192 by 256 (reciprocal averaging 0.017 s); the bond energy algorithm needs 0.164 s.

The crossing minimisers are slower by one or two orders of magnitude, because they run eight starts of repeated sweeps and, for sifting and annealing, a local search on top, but they still need about a second at that size (0.424 s for the barycentre, 0.895 s for annealing); greedy insertion, which evaluates every slot for every element in every sweep, is the slowest at 2.89 s. The exact method needed 0.4 s for 24 by 32 and is not defined beyond sixty elements per side. For tables of tens of thousands of elements, chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) adds multilevel coarsening to the sweeps.

![Figure 5.22](https://complexsystemsintelligence.github.io/cocross/book/figures/ch05_runtime.png)

Figure 5.22. Time of one call of each method (default parameters) on block tables of growing size, logarithmic axes. Solid lines: crossing minimisers and the exact method; dashed and dotted: classical methods.

#### 5.6.5 Choosing a method

The evidence of this chapter leads to a short list of rules, collected in the box below. They concern one table; with several tables that share sets, the same crossing heuristics carry over, while the classical methods do not, because they have no way to take a second table into account (chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006)).

Hahsler, Hornik and Buchta’s seriation package for R offers a much larger collection of criteria and methods for single tables and dissimilarity matrices [[52](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@hahsler:2008), [53](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@hahsler:2017)], and the recent ReorderBench collects reordering methods and a benchmark of matrices for visualisation [[57](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@zhu:2025)]; cocross.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html) covers the methods most often used, with the crossing count as the common yardstick, and seriate.[compare](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.compare.html) runs any selection of them side by side on one’s own table.

Choosing an ordering method for one table

- Start with the default, seriate(W): barycentre sweeps with eight starts, fast and within one or two per cent of the best crossings found by anything else.
- If the crossings matter, add method="sifting" or "anneal"; for a table with at most eight elements on one side and twenty-four on the other, "exact" proves the optimum.
- For a gradient (a band, a staircase, sites along an environmental axis), compare with "ra" and "spectral", which recover clean gradients exactly.
- If compact patches matter more than aligned sequences, use "bea" or "olo", and do not judge them by crossings.
- Compress long-tailed values with weighting="log1p" or "rank"; judge every order on the original values.
- Compare: seriate.[compare](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.compare.html)(W) prints crossings, ratio, bond energy, Moran’s I and time of every method; a crossing ratio near that of a random table of the same size means there is nothing to see.

seriate.[compare](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.compare.html)(matrix, methods=None, *, one_mode=None, n_repeats=3, random_state=0, weighting=None, signed=None)

Runs several methods on one table. methods: a list of method names (all fifteen by default) or a dictionary from a row label to keyword arguments of [seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html), such as {"bary (log1p)": {"method": "barycenter", "weighting": "log1p"}}. n_repeats: runs of every randomised method with seeds random_state, random_state + 1, …; deterministic methods run once. Returns a DataFrame indexed by method with the columns [crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html), ratio (of the input table), [bond_energy](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.bond_energy.html) (of its absolute values), [morans_i](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.morans_i.html), time_s, runs and note (why a method gave no result, such as exact on a large table).

### 5.7 Worked example: comparing ordering methods on the Southern Women

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch05a_methods.ipynb)[This example in the gallery, with its notebook and script: `ch05a_methods.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html)

Davis’ Southern Women table records which of eighteen women attended which of fourteen social events. This example orders it with all fifteen methods of cocross.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html), reads the comparison table, looks at three orders side by side, studies two parameters (the number of restarts of the barycentre and the length of an annealing run) and checks how well each method recovers the two circles of women that the original study found.

The example is the script examples/book/ch05a_methods.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html) shows it with its outputs and offers it as a notebook.

#### 5.7.1 The data

The table is loaded shuffled, so that no method profits from the order of the original publication. A DataFrame keeps the names of the women and the events, and every result of [seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html) then carries labels.

```
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from cocross import datasets, metrics, seriate, viz

s = datasets.[davis_southern_women](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.davis_southern_women.html)(shuffle=True, random_state=1)
rel = s.relations[0]
women = [n.split()[0] for n in s.sets["woman"].labels]
events = list(s.sets["event"].labels)
W = pd.DataFrame(rel.matrix.toarray(), index=women, columns=events)
print(W.shape, "links:", int(W.to_numpy().sum()))
print("crossings as loaded:", metrics.[crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html)(W.to_numpy()))
print(
    "expected for random orders:",
    metrics.[expected_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.expected_crossings.html)(W.to_numpy()),
)
```

```
 links: 89
crossings as loaded: 1570.0
expected for random orders: 1690.0
```

#### 5.7.2 All methods at once

seriate.[compare](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.compare.html) runs every method (three seeds for the randomised ones) and tabulates the crossings and crossing ratio of the found order, its bond energy, Moran’s I and the time. Sorting by the ratio shows the three groups of this chapter: the crossing minimisers at the top, reciprocal averaging and spectral seriation next, then the bond energy algorithm, rank order clustering and optimal leaf ordering, and the baselines last.

```
tab = seriate.[compare](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.compare.html)(W.to_numpy(), n_repeats=3, random_state=0)
cols = ["crossings", "ratio", "bond_energy", "morans_i", "time_s"]
print(tab[cols].sort_values("ratio").round(3).to_string())
```

```
                  crossings  ratio  bond_energy  morans_i  time_s
method
greedy_insertion    605.000  0.358      114.000     0.493   0.038
anneal              605.000  0.358      115.000     0.502   0.098
adjacent            606.667  0.359      115.667     0.505   0.014
barycenter          606.667  0.359      115.667     0.505   0.012
exact               606.667  0.359      115.667     0.505   0.030
sifting             606.667  0.359      115.667     0.505   0.014
median              612.000  0.362      114.000     0.493   0.011
ra                  619.000  0.366      118.000     0.517   0.001
spectral            731.000  0.433      115.000     0.489   0.002
bea                 737.667  0.436      125.000     0.582   0.003
roc                 955.000  0.565      103.000     0.407   0.001
olo                1176.000  0.696      118.000     0.517   0.002
identity           1570.000  0.929       63.000     0.036   0.000
random             1614.333  0.955       74.000     0.132   0.000
degree             2046.000  1.211       88.000     0.285   0.000
```

The bond energy column ranks the methods almost in reverse: the bond energy algorithm has the highest value and some of the most crossings. The two criteria answer different questions (this chapter).

```
best_be = tab["bond_energy"].idxmax()
best_cr = tab["ratio"].idxmin()
print(
    "highest bond energy:",
    best_be,
    "with ratio",
    round(tab.loc[best_be, "ratio"], 3),
)
print(
    "lowest ratio:",
    best_cr,
    "with bond energy",
    round(tab.loc[best_cr, "bond_energy"], 1),
)
```

```
highest bond energy: bea with ratio 0.436
lowest ratio: greedy_insertion with bond energy 114.0
```

#### 5.7.3 The default order with labels

The default method, barycentre sweeps with eight starts, returns the orders as indices and, for a DataFrame, as labels. apply reorders the table.

```
r = seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(W, random_state=0)
print(r)
print("women: ", ", ".join(r.row_labels))
print("events:", ", ".join(r.col_labels))
print(r.apply(W).iloc[:5, :8].astype(int).to_string())
```

```
SeriationResult(method=’barycenter’, shape=(18, 14), crossings=610, crossing_rat ...
women:  Charlotte, Brenda, Evelyn, Laura, Frances, Theresa, Eleanor, Ruth, Pearl ...
events: E4, E1, E3, E2, E5, E6, E7, E8, E9, E12, E10, E13, E14, E11
           E4  E1  E3  E2  E5  E6  E7  E8
Charlotte   1   0   1   0   1   0   1   0
Brenda      1   1   1   0   1   1   1   1
Evelyn      1   1   1   1   1   1   0   1
Laura       0   1   1   1   1   1   1   1
Frances     0   0   1   0   1   1   0   1
```

#### 5.7.4 Three orders side by side

The barycentre order, the bond energy order and the optimal leaf order drawn as heat maps. All three show two circles of women; only the first puts the events of each circle under its women in the same direction.

```
big = {"font.size": 11, "axes.titlesize": 11}
with plt.rc_context(big):
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 3.2))
    for ax, m in zip(axes, ["barycenter", "bea", "olo"]):
        res = seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(W.to_numpy(), m, random_state=0)
        viz.[heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html)(
            W.to_numpy(),
            res.row_order,
            res.col_order,
            ax=ax,
            colorbar=False,
            labels=False,
            highlight_exceptions=False,
            title=f"{m}: {res.crossings:.0f} crossings",
        )
    fig.tight_layout()
```

![Figure 5.23](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch05a_1.png)

Figure 5.23. The Southern Women table ordered by the barycentre, the bond energy algorithm and optimal leaf ordering, with the crossings of each order.

#### 5.7.5 How many restarts

The barycentre is run from random starts only, with one to sixteen starts and ten seeds each. The table gives the mean and the worst ratio over the seeds. On this small table even a single random start ends within a few per cent of the best ratio, and the spread over the seeds shrinks steadily with more starts.

```
print("n_init  mean ratio  worst ratio")
for k in [1, 2, 4, 8, 16]:
    vals = [
        seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(
            W.to_numpy(),
            "barycenter",
            init="random",
            n_init=k,
            random_state=sd,
        ).crossing_ratio
        for sd in range(10)
    ]
    print(f"{k:6d}  {np.mean(vals):10.3f}  {np.max(vals):11.3f}")
```

```
n_init  mean ratio  worst ratio
     1       0.363        0.367
     2       0.362        0.366
     4       0.360        0.366
     8       0.359        0.361
    16       0.358        0.358
```

#### 5.7.6 How long to anneal

Simulated annealing from a random order, with runs of growing length. A run of 500 moves ends worse than the barycentre; from 2000 moves on, annealing reaches the best ratio found by any method, and longer runs only cost time.

```
print("n_steps  ratio   time, s")
for n in [500, 2000, 8000, 32000]:
    a = seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(
        W.to_numpy(),
        "anneal",
        init="random",
        n_init=1,
        n_steps=n,
        random_state=0,
    )
    print(f"{n:7d}  {a.crossing_ratio:.3f}  {a.time:7.3f}")
```

```
n_steps  ratio   time, s
    500  0.367    0.007
   2000  0.358    0.013
   8000  0.358    0.036
  32000  0.358    0.131
```

#### 5.7.7 Is the best order optimal?

Both sides have more than eight elements, so exact cannot prove the global optimum here; it alternates exact one-sided steps and reports the mode it used. Its fixed point, with optimal steps on both sides, is still not the best order: greedy insertion and annealing found fewer crossings in the comparison table above.

```
e = seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(W.to_numpy(), "exact", random_state=0)
print(e.[crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html), e.info)
```

```
610.0 {’optimal’: False, ’mode’: ’alternating’, ’one_sided_optimal’: True}
```

#### 5.7.8 The one-sided building blocks

With the events fixed in the order found above, the crossing matrix of the women is all that the local searches of this chapter need. refine.[pairwise_cost](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.pairwise_cost.html) builds it, refine.[adjacent_exchange](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.adjacent_exchange.html) and refine.[sift_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.sift_order.html) improve an order on it, and exact.[order_cost](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.order_cost.html) evaluates any order. Here both searches reach the exact one-sided optimum from a random order: with the events in a good order, the crossing matrix of the women has few traps. For a handful of rows, exact.[one_sided_bruteforce](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.one_sided_bruteforce.html) tries every order.

```
from cocross import exact, refine

ev = r.col_order
cost = refine.[pairwise_cost](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.pairwise_cost.html)(W.to_numpy(), ev)
start = np.random.default_rng(0).permutation(len(women))
adj, _ = refine.[adjacent_exchange](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.adjacent_exchange.html)(start, cost)
sif, _ = refine.[sift_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.sift_order.html)(start, cost)
opt = seriate.[one_sided](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.one_sided.html)(W.to_numpy(), ev, "exact")
for name, o in [
    ("random", start),
    ("adjacent", adj),
    ("sifting", sif),
    ("exact", opt),
]:
    print(f"{name:9s} {exact.[order_cost](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.order_cost.html)(o, cost):5.0f} crossings")
o8, c8 = exact.[one_sided_bruteforce](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.one_sided_bruteforce.html)(W.to_numpy()[:7], ev)
print("first seven women, all orders tried:", c8)
```

```
random     2104 crossings
adjacent    610 crossings
sifting     610 crossings
exact       610 crossings
first seven women, all orders tried: 55.0
```

#### 5.7.9 Do the methods agree?

datasets.[order_agreement](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.order_agreement.html) is the absolute Kendall correlation of two orders (1 when they are equal or reversed). Agreement with the sifting order is high but not complete, because women inside a circle can often change places at little cost. Reciprocal averaging is the closest; the bond energy algorithm and rank order clustering differ most.

```
ref = seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(W.to_numpy(), "sifting", random_state=0).row_order
for m in ["median", "anneal", "ra", "spectral", "bea", "olo", "roc"]:
    o = seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(W.to_numpy(), m, random_state=0).row_order
    print(f"{m:9s} {datasets.[order_agreement](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.order_agreement.html)(o, ref):.3f}")
```

```
median    0.869
anneal    0.817
ra        0.961
spectral  0.791
bea       0.739
olo       0.791
roc       0.765
```

#### 5.7.10 The two circles

The data set carries the two circles of the original study as planted groups (shared events have the label -1 and are skipped). Block contiguity is 1 when every circle is one run along the order. The crossing minimisers, reciprocal averaging, spectral seriation and rank order clustering keep both circles of women whole. The bond energy algorithm and optimal leaf ordering split them, because they place a bridging woman next to her most similar neighbour, whichever circle that is. The events, without the shared ones, stay contiguous for all.

```
g = s.meta["groups"]
print("method      women  events")
for m in [
    "barycenter",
    "sifting",
    "ra",
    "spectral",
    "bea",
    "olo",
    "roc",
]:
    o = seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(W.to_numpy(), m, random_state=0)
    cw = datasets.[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html)(o.row_order, g["woman"])
    ce = datasets.[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html)(o.col_order, g["event"])
    print(f"{m:10s}  {cw:5.2f}  {ce:6.2f}")
```

```
method      women  events
barycenter   1.00    1.00
sifting      1.00    1.00
ra           1.00    1.00
spectral     1.00    1.00
bea          0.33    1.00
olo          0.33    1.00
roc          1.00    1.00
```

#### 5.7.11 What next

The ordered table is the input of the cell analysis of chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009), which cuts the two circles and their events into cells and names the women who bridge them. If a second table about the same women were available, for instance their neighbourhoods, the orders would be found jointly with the co-ordering of chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) instead of table by table.

### 5.8 Worked example: weighting a count table before ordering

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch05b_weighting.ipynb)[This example in the gallery, with its notebook and script: `ch05b_weighting.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html)

Count tables often have a long tail: a few links carry most of the weight. This example builds such a table with four planted groups, orders it under the transforms of weights.[transform_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.transform_matrix.html), measures each order on the original values, on the binary pattern and against the planted groups, studies the threshold of the binary transform, and checks whether the choice of transform matters equally for every ordering method.

The example is the script examples/book/ch05b_weighting.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05b_weighting.html) shows it with its outputs and offers it as a notebook.

#### 5.8.1 A table with a long tail

The generator plants four blocks with log-normal link values and flips eight per cent of the entries; cubing the values makes the tail long. The largest links are thousands of times the median.

```
import matplotlib.pyplot as plt
import numpy as np

from cocross import datasets, metrics, seriate, viz, weights

W, truth = datasets.[bipartite_pattern](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.bipartite_pattern.html)(
    "blocks",
    24,
    32,
    k=4,
    weights="lognormal",
    noise=0.08,
    random_state=1,
)
W = W**3
vals = np.sort(W[W > 0])[::-1]
print(
    "links:",
    vals.size,
    " median:",
    round(float(np.median(vals)), 2),
    " max:",
    round(float(vals[0]), 1),
)
top = vals[: vals.size // 20].sum() / vals.sum()
print(f"share of the weight in the top 5% of links: {top:.2f}")
lab_r = np.asarray(truth["labels"]["row"])
lab_c = np.asarray(truth["labels"]["col"])
```

```
links: 165  median: 9.66  max: 5582.8
share of the weight in the top 5% of links: 0.68
```

#### 5.8.2 One method, eight transforms

seriate.[compare](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.compare.html) accepts a dictionary of settings, so the transforms can be compared as if they were methods. The reported crossings and ratio are always those of the original values.

```
spec = {
    w: {"method": "barycenter", "weighting": w}
    for w in [
        "none",
        "binary",
        "log1p",
        "sqrt",
        "rank",
        "chi2",
        "row",
        "col",
    ]
}
tab = seriate.[compare](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.compare.html)(W, spec, n_repeats=1)
print(tab[["crossings", "ratio", "bond_energy"]].round(3).to_string())
```

```
          crossings  ratio  bond_energy
method
none     552396.768  0.033  2215444.999
binary  3784160.603  0.224  2035887.884
log1p   1265688.809  0.075  1394565.702
sqrt    1187330.552  0.070  3076390.621
rank    1358823.378  0.080  1515492.714
chi2    1117692.070  0.066  1363255.080
row      851763.263  0.050  3137569.180
col      795716.201  0.047  2400007.122
```

#### 5.8.3 Three ways to judge an order

The weighted ratio is what the default reports; the unit ratio counts every crossing once, as on the binary pattern; block contiguity says whether the planted groups stay whole (1 = every group one run). The untransformed values win the weighted count, the binary pattern wins the unit count and loses the groups, and the compressing transforms keep the groups with good values on both counts.

```
B = (W > 0).astype(float)


def judge(rows, cols):
    wr = metrics.[crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html)(W, rows, cols)
    ur = metrics.[crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html)(B, rows, cols)
    cont = 0.5 * (
        datasets.[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html)(rows, lab_r)
        + datasets.[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html)(cols, lab_c)
    )
    return wr, ur, cont


print("weighting  weighted   unit  contiguity")
points = {}
for w in spec:
    r = seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(W, "barycenter", weighting=w, random_state=0)
    points[w] = judge(r.row_order, r.col_order)
    print(
        f"{w:9s}  {points[w][0]:8.3f}  {points[w][1]:5.3f}"
        f"  {points[w][2]:10.2f}"
    )
```

```
weighting  weighted   unit  contiguity
none          0.033  0.482        1.00
binary        0.224  0.397        0.25
log1p         0.075  0.429        1.00
sqrt          0.070  0.433        1.00
rank          0.080  0.415        1.00
chi2          0.066  0.491        0.88
row           0.050  0.501        0.80
col           0.047  0.466        1.00
```

#### 5.8.4 The threshold of the binary transform

transform_matrix(W, "binary", threshold=t) drops the links of at most t before binarising. Dropping the lightest quarter of the links, mostly noise in this generator, brings part of the groups back and lowers the weighted ratio; higher thresholds remove pattern links as well and every measure gets worse. No threshold matches the compressing transforms.

```
print("threshold  links  weighted   unit  contiguity")
for q in [0, 10, 25, 40, 60, 80]:
    t = float(np.percentile(vals, q)) if q else 0.0
    Wt = weights.[transform_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.transform_matrix.html)(W, "binary", threshold=t)
    r = seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(Wt, "barycenter", random_state=0)
    wr, ur, cont = judge(r.row_order, r.col_order)
    print(
        f"{t:9.2f}  {int((Wt > 0).sum()):5d}  {wr:8.3f}  {ur:5.3f}"
        f"  {cont:10.2f}"
    )
```

```
threshold  links  weighted   unit  contiguity
     0.00    165     0.224  0.397        0.25
     0.45    148     0.207  0.418        0.29
     1.70    123     0.075  0.470        0.68
     5.25     99     0.108  0.519        0.55
    14.87     66     0.208  0.752        0.62
    38.35     33     0.203  0.926        0.26
```

#### 5.8.5 Seeing the difference

Three of the orders as heat maps, with the cells shaded on a logarithmic scale: the plain binary transform, the binary transform after dropping the lightest quarter of the links, and log1p. Only the last shows the four planted blocks as four clean squares along the diagonal.

```
t25 = float(np.percentile(vals, 25))
cases = {
    "binary": weights.[transform_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.transform_matrix.html)(W, "binary"),
    "binary, threshold": weights.[transform_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.transform_matrix.html)(
        W, "binary", threshold=t25
    ),
    "log1p": weights.[transform_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.transform_matrix.html)(W, "log1p"),
}
with plt.rc_context({"font.size": 11, "axes.titlesize": 11}):
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.8))
    for ax, (name, Wt) in zip(axes, cases.items()):
        r = seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(Wt, "barycenter", random_state=0)
        wr, ur, cont = judge(r.row_order, r.col_order)
        viz.[heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html)(
            np.log1p(W),
            r.row_order,
            r.col_order,
            ax=ax,
            colorbar=False,
            labels=False,
            highlight_exceptions=False,
            title=f"{name}\ncontiguity {cont:.2f}",
        )
        print(f"{name:18s} weighted {wr:.3f}  contiguity {cont:.2f}")
    fig.tight_layout()
```

```
binary             weighted 0.224  contiguity 0.25
binary, threshold  weighted 0.075  contiguity 0.68
log1p              weighted 0.075  contiguity 1.00
```

![Figure 5.24](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch05b_1.png)

Figure 5.24. The heavy-tailed table ordered by the barycentre on its binary pattern, on its binary pattern without the lightest quarter of the links, and on log-compressed values.

#### 5.8.6 Does the transform matter for every method?

Three transforms for five methods, judged by the weighted ratio on the original values. Rank order clustering looks only at the binary pattern, so the transform cannot change it. Reciprocal averaging and spectral seriation need the values: on the binary pattern their ratios rise several-fold. The bond energy algorithm behaves the other way round: with the raw values its products are dominated by a few heavy links and it misplaces whole blocks, while on the binary pattern it does far better.

```
print("method      none   log1p  binary")
for m in ["barycenter", "ra", "spectral", "bea", "roc"]:
    row = [
        seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(
            W, m, weighting=w, random_state=0
        ).crossing_ratio
        for w in ["none", "log1p", "binary"]
    ]
    print(f"{m:10s} " + "  ".join(f"{v:5.3f}" for v in row))
```

```
method      none   log1p  binary
barycenter 0.033  0.075  0.224
ra         0.041  0.233  0.341
spectral   0.082  0.134  0.568
bea        0.835  0.730  0.321
roc        0.786  0.786  0.786
```

#### 5.8.7 One side fixed

[one_sided](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.one_sided.html) accepts the same transforms. With the columns fixed in the planted order, the rows are ordered under three transforms and the result is compared with the planted row order (1 = the same order or its reverse) and by the weighted crossings.

```
cols = np.asarray(truth["col_order"])
for w in ["none", "log1p", "binary"]:
    rows = seriate.[one_sided](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.one_sided.html)(W, cols, "sifting", weighting=w)
    agree = datasets.[order_agreement](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.order_agreement.html)(
        rows, np.asarray(truth["row_order"])
    )
    cr = metrics.[crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html)(W, rows, cols)
    print(f"{w:7s} agreement {agree:.3f}  weighted ratio {cr:.3f}")
```

```
none    agreement 0.754  weighted ratio 0.071
log1p   agreement 0.754  weighted ratio 0.114
binary  agreement 0.761  weighted ratio 0.284
```

#### 5.8.8 Reading the result

The transform decides which links the order serves. Without one, the order is built around the heaviest links, which is right when the values are on a meaningful scale and the heavy links are what matters (flows, costs). For counts with a long tail log1p or rank keep the groups and serve light and heavy links alike. Binarising is right only when presence is all that matters, and then preferably with a threshold that removes the noise floor. Chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007) carries the same choice over to schemas of several tables, where the weight of whole tables enters too.

In a nutshell: Ordering a single table

- With one side fixed, ordering the other is a linear ordering problem on the crossing matrix; barycentre and median are fast proxies, greedy insertion, adjacent exchange and sifting work on the crossing matrix itself, and subset dynamic programming solves it exactly for up to about fourteen elements.
- With both sides free, alternating one-sided steps reach a fixed point in a few sweeps; restarts remove most of the dependence on the start, but local optima that differ by the orientation of whole groups remain.
- What is counted decides what is optimal: weighted and unit crossings favour different orders, and neighbour criteria such as bond energy reward compact blocks in any sequence, whereas crossings demand aligned row and column sequences.
- Rank order clustering, the bond energy algorithm, spectral seriation, reciprocal averaging, optimal leaf ordering and simulated annealing each optimise their own criterion; reciprocal averaging and spectral seriation recover clean gradients exactly, the bond energy algorithm and optimal leaf ordering win on bond energy and lose on crossings.
- Transforms of the link values (log, rank, binary, chi-square, profiles) change what the method sees; compressing transforms balance heavy and light links, and orders should always be compared on the original values.
