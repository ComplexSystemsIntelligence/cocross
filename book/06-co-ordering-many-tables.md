# 6 Co-ordering many tables

> Chapter 5 ordered one table at a time. This chapter orders many tables at once, so that every set gets one order and every table that contains the set shows its blocks in that order.

Source: https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html

## Chapter 6
Co-ordering many tables

Chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005) ordered one table at a time. This chapter orders many tables at once, so that every set gets one order and every table that contains the set shows its blocks in that order. You will trace the star algorithm of Pigler, Fogarassy-Vathy and Abonyi by hand on the machines, parts, operators and tools of the running example, see how its barycentre sweeps generalise to chains, trees, cycles, one-mode and parallel relations, choose starting points, restarts, local refinement and the multilevel scheme for large data, and read every attribute of a fitted [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html) model. The second half turns from plain co-ordering to targeted co-ordering, in which you decide which tables shape the orders and which only follow them, and to two newer algorithms that take the cells into account: the cell-preserving cells.[cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html), which keeps the modules of a design structure matrix whole, and the min–max refinement, which removes the worst crossings of the most entangled element.

A collection of linked tables is more than a pile of separate tables. In the star of the running example the machines are the rows of three tables at once: the parts they use, the operators who run them and the tools they need. Ordering each table alone with a method of chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005) gives three orders of the machines, one per table, and the reader cannot compare the tables side by side, because the same machine sits in a different row of each. Co-ordering asks for one order of every set that makes all its tables readable together. It is a co-clustering of the whole collection by ordering: the blocks of every table appear along the shared orders, and the groups of one set are explained by the groups of all the sets linked to it.

### 6.1 The star algorithm by hand

The first algorithm for this task was written for a star: one central set, for instance machines, and several attribute sets linked only to the centre [[1](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@pigler:2016)]. It generalised the barycentre heuristic of chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) from two layers to a centre with any number of attribute layers and was applied to production flow analysis, where machines, parts, products, resources and operator skills form exactly such a star. Its steps can be followed by hand on a star small enough to check every number.

#### 6.1.1 A tiny star from the running example

The tiny star is the star of the machine shop introduced in section [1.6](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-120001.6): the six machines and seven parts of the running example, four operators and five tools, joined by the tables uses, runs and needs (fig. [6.1]). Operator O1 runs the three machines of the first group, O2 and O4 those of the second group, and O3 only machine M3; the machines of the first group need tools among T1 to T3, those of the second group T4 and T5, and the bridging machine M4 needs T4 as well. Drawn side by side in one band, with the machines as the common rows, the three tables of fig. [1.13](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-12002r13) show the shape of the problem at a glance: one order of the rows must serve three tables, while the columns of every table can be ordered freely.

![Figure 6.1](https://complexsystemsintelligence.github.io/cocross/book/main_web55x.svg)![Figure 6.1](https://complexsystemsintelligence.github.io/cocross/book/main_web56x.svg)

Figure 6.1. The tiny star. Left: the schema graph, with the machines at the centre and the number of elements under every set name. Right: its three tables in the recorded order, drawn as one band whose rows are the machines; a filled square is a link, and the number under every table is its count of crossings.

In the recorded order the three tables have 51, 19 and 51 crossings, 121 in all, and none of them shows a block. The task is to find an order of the machines and an order of every attribute set so that the sum of the crossings of the three tables is small. The algorithm does this with nothing more than averages and sorting, and it works on the orders only: the tables themselves are never rearranged in memory, which is one reason why it scales to large data.

#### 6.1.2 Positions as coordinates and one vote per table

Every element gets a coordinate from its position, as in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004): the element at the 0-based position p of a set of n elements has the scaled position x=p∕(n−1), so the first element sits at 0, the last at 1, and sets of different sizes share the same scale. The barycentre of a machine i in one table m is the average scaled position of its neighbours in that table,

| bim=∑jwijmxj∑jwijm, | (6.1) |
|---|---|

and the centre is updated by letting every table cast one vote: the new coordinate of machine i is the mean of its barycentres in the tables in which it has links,

| bi=1\|Mi\|∑m∈Mibim, | (6.2) |
|---|---|

where Mi is the set of tables in which machine i has at least one link. The machines are then sorted by bi. Pigler and co-authors weighted the attribute tables so that attribute sets with different numbers of elements have the same influence on the centre, which with positions counted from 1 to n amounts to dividing them by the size of the set [[1](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@pigler:2016)]. Scaled positions serve the same purpose, and the mean in ([6.2]) gives every table the same weight; the two weightings agree for large sets but are not identical, because p∕n and the scaled position (p−1)∕(n−1) differ by an offset that depends on the size of the table, so on small tables they can order two elements differently.

![Figure 6.2](https://complexsystemsintelligence.github.io/cocross/book/main_web57x.svg)

Figure 6.2. The first half of the first sweep: the centre update. The grey numbers above the columns are the scaled positions of the parts, operators and tools in the recorded order. On the right, every machine has its barycentre in each of the three tables, the mean of the three, and its new position (counted from 1) after sorting by the mean.

Figure [6.2] carries out this update for the recorded order. Machine M1 uses parts P1 and P6, at scaled positions 0 and .83, so its barycentre in the parts table is 0.42. It is run by operators O2 and O4, at .33 and 1, which gives 0.67, and it needs tools T4 and T5, at .75 and 1, which gives 0.88. Its vote-weighted coordinate is the mean of the three, 0.65. Machine M6 has the smallest mean, 0.28, because its operator O1 and its tools T1 to T3 sit at the start of their sets, and it moves to the top. Sorting all six means gives the new order M6, M2, M4, M3, M1, M5.

The new order of the machines is a compromise between the three tables. The operators and the tools agree on it, and their tables fall from 19 to 5 and from 51 to 10 crossings. The parts table gets worse, from 51 to 65, because its columns are still in the recorded order, which favours no order of the machines. The total nevertheless falls from 121 to 80, and the parts table will recover as soon as its columns follow the machines.

#### 6.1.3 The leaves follow the centre

The second half of the sweep updates every attribute set, or leaf of the star, from the new positions of the machines. An attribute is linked only to the centre, so its barycentre is ([6.1]) with the roles of rows and columns exchanged: the average scaled position of the machines that use the part, are run by the operator or need the tool. The three leaves do not influence each other, so they can be updated in any order, or in parallel.

![Figure 6.3](https://complexsystemsintelligence.github.io/cocross/book/main_web58x.svg)

Figure 6.3. The second half of the first sweep: the leaf update. The machines (green labels) are in their new order, with their scaled positions on the left; the columns are still in the recorded order. The blue number under every column is its barycentre, the average position of its machines; sorting every attribute set by these numbers finishes the sweep.

In fig. [6.3] the machines are in their new order at positions 0, .2, .4, .6, .8 and 1. Part P1 is used by M3 and M1, at .6 and .8, so its barycentre is 0.7; part P6 is used by M3, M4, M1 and M5, also with barycentre 0.7. Such ties are broken by the current position, so P1 stays before P6. The tools show a larger tie: T1, T2 and T3 are needed by machines at the top of the order and all three have the barycentre .2, so they keep their recorded order. Sorting every attribute set gives the parts in the order P4, P5, P2, P7, P1, P6, P3, the operators in the order O1, O3, O2, O4 and the tools in the order T1, T2, T3, T4, T5.

#### 6.1.4 Sweeps until nothing moves

After the first sweep the three tables have 16, 3 and 10 crossings, 29 in all, against 121 in the recorded order (table [6.1]). The second sweep computes new barycentres of the machines from the new orders of the leaves; M6 now has 0.17 and M5 0.88, the two ends of the order, and the sorting reproduces the order of the first sweep. The leaves then see the same machine positions as before and do not move either. The orders are a fixed point of the sweep, and the algorithm stops.

Table 6.1. Crossings of the three tables of the tiny star after every half-step of two sweeps of the star algorithm from the recorded order, and for the orders found by CoCross with its default settings.

| half-step | uses | runs | needs | total |
|---|---|---|---|---|
| recorded order | 51 | 19 | 51 | 121 |
| sweep 1, centre | 65 | 5 | 10 | 80 |
| sweep 1, leaves | 16 | 3 | 10 | 29 |
| sweep 2, centre | 16 | 3 | 10 | 29 |
| sweep 2, leaves | 16 | 3 | 10 | 29 |
| CoCross defaults | 11 | 3 | 8 | 22 |

Figure [6.4] shows the band at the end of every half-step. The centre update (b) groups the machines, M6, M2 and M4 at the top and M3, M1 and M5 below, which is the planted grouping of the running example, and the operator and tool tables show their blocks at once. The parts table looks worse than before, because its columns have not moved yet. After the leaf update (c) every table shows two blocks along a staircase, the exceptional machine M4 sits at the border between the groups and the exceptional part P6 at the border of the parts. Panel (d) shows the orders that the package finds with its default settings: the same machine groups, the parts in a slightly different order and 22 crossings in all. The fixed point of the hand trace is a local optimum, and the difference to the package comes from the starting point and the restarts of section [6.3], not from a different update rule.

![Figure 6.4](https://complexsystemsintelligence.github.io/cocross/book/figures/ch06_hand_sweeps.png)

Figure 6.4. The three tables of the tiny star after every half-step of the star algorithm. (a) The recorded order; (b) after the centre update of the first sweep; (c) after the leaf update, which is already the fixed point; (d) the orders of CoCross with its default settings. The number under every table is its count of crossings.

The same orders can be read as a drawing, the view of chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004). Figure [6.5] places the machines in the middle layer, the parts on the left and the tools on the right, and marks every crossing with a dot; the operator table, the third leaf of the star, cannot be a neighbour of the machines in the same row of layers and is left out. In the recorded order the links between parts and machines and between machines and tools form a dense web with 51 and 51 crossings. In the co-ordered drawing two bundles of links separate cleanly, M2, M6 and M4 with the parts P4, P7, P2 and P5 and the tools T1 to T3, and M5, M1 and M3 with the other parts and tools, and the remaining 11 and 8 crossings sit inside the bundles and at the exceptional machine M4, whose links reach into both groups. The blocks of the tables and the bundles of the drawing are the same structure seen two ways.

![Figure 6.5](https://complexsystemsintelligence.github.io/cocross/book/figures/ch06_layers_recorded.png)![Figure 6.5](https://complexsystemsintelligence.github.io/cocross/book/figures/ch06_layers_coordered.png)

Figure 6.5. The parts, machines and tools of the tiny star as a layered drawing, with a dot on every crossing. Left: the recorded orders. Right: the orders found by CoCross, in which the links form two bundles, one for each group of machines.

The whole algorithm fits in a few lines (algorithm [6.1]). Every iteration computes the barycentres of the centre from all attribute tables, sorts the centre, and then computes and sorts the barycentres of every attribute set. Computing all barycentres costs one pass over the links, and sorting costs O(nlog ⁡n) for a set of n elements, so an iteration costs O(|E|+∑ ⁡AnA log ⁡nA) for a schema with |E| links. Pigler and co-authors showed that this makes the algorithm log-linear in the size of the data, ran it on schemas with up to a million objects, and found that it usually converges in five to ten iterations [[1](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@pigler:2016)]. On a classical machine–part benchmark of fourteen machines and twenty-four parts it reduced the crossings of the recorded table from 674 to 95, against 256 for a hybrid heuristic of the cell formation literature.

![Algorithm](https://complexsystemsintelligence.github.io/cocross/book/main_web59x.svg)

The same sweep is a few lines of code with the building blocks of cocross.order. The listing below starts from the recorded orders and runs two sweeps; [sweep_schedule](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.sweep_schedule.html) returns the order in which the sets are visited and [barycenter_update](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.barycenter_update.html) sorts one set by the barycentres of its neighbours.

```
import numpy as np
import running_example as rx
from cocross import order, metrics

s = rx.star_schema()        # machines + parts, operators, tools
o = {k: np.arange(st.n) for k, st in s.sets.items()}
for sweep in (1, 2):
    for name in order.[sweep_schedule](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.sweep_schedule.html)(s):
        o[name] = order.[barycenter_update](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.barycenter_update.html)(s, name, o)
    cr = [metrics.[relation_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.relation_crossings.html)(r, o) for r in s.relations]
    print(sweep, [s.sets["machines"].labels[i]
                  for i in o["machines"]], cr)
```

```
1 [’M6’, ’M2’, ’M4’, ’M3’, ’M1’, ’M5’] [16.0, 3.0, 10.0]
2 [’M6’, ’M2’, ’M4’, ’M3’, ’M1’, ’M5’] [16.0, 3.0, 10.0]
```

The schedule of the star is machines, parts, operators, tools, operators, parts, machines: the centre, every leaf, and back again. The second visit of a leaf changes nothing, because a leaf depends only on the centre, so the schedule does exactly what algorithm [6.1] does. The package also differs from the hand trace in one detail. Instead of a mean of per-table barycentres it pools all links of all tables into one weighted average, in which every table is first scaled so that it brings the same total mass of links (chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007) discusses this and the other relation weightings, including the 1∕N rule of the 2016 paper). On the tiny star all three rules give the same machine order after the first centre update (true); on data with very different numbers of links per element they can differ.

#### 6.1.5 The star algorithm on realistic data

A star of eighty objects with three attribute sets of forty, thirty and thirty elements, four planted blocks and twelve per cent noise has 1952 links and is too large to trace by hand, but it shows how the sweeps behave in practice (fig. [6.6], left). The vertical axis is the objective of the package, the sum of the crossing ratios of the three tables (chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004)), which is about 1 per table for random orders and lower for better ones. From the shuffled order of the generator the 2016 rule starts at 2.98 and settles at 1.828 after 4 sweeps; random starts behave alike and end at different local optima, the grey curves. The joint spectral start of section [6.3] begins at 1.826, already better than where the other runs end, and the sweeps take it to 1.753. All of them end below the planted orders (1.915), because with this much noise the planted orders are not the orders with the fewest crossings.

![Figure 6.6](https://complexsystemsintelligence.github.io/cocross/book/figures/ch06_star_convergence.png)

Figure 6.6. The star algorithm on a star of eighty objects and three attribute sets. Left: the objective after every sweep for the 2016 rule from the shuffled order, for one random start, for the spectral start of the package and for ten further random starts (thin grey); the random starts begin near 3, above the plotted range, and the dashed line is the objective of the planted orders. Right: the time of one sweep against the number of links, on stars of 250 to 4000 objects, with a line of slope one for comparison.

The right panel of fig. [6.6] measures the cost of one sweep on stars of 250 to 4000 central objects with a constant number of links per element. On logarithmic axes the time per sweep follows a line of slope 0.87, close to one: doubling the links doubles the time, as the 2016 analysis predicts, and a sweep over 62561 links takes 0.07 s. The cost of a whole fit is this time multiplied by the number of sweeps and restarts, which is why the starting point and the stopping rule matter more for large data than the update itself.

### 6.2 From a star to any schema

The star algorithm has two ingredients that do not depend on the star: a barycentre that pools the pull of every table in which an element has links, and a schedule that says in which order the sets are updated. Replacing the fixed schedule “centre, then leaves” by one that follows the shape of the schema graph turns it into an algorithm for any collection of linked tables.

Why the barycentre is the right update for every schema was shown in section [4.6](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-850004.6). The links of all relations act as springs with the energy ([4.6](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-85002r6)), and with every coordinate fixed except those of one set A the energy is minimised by the pooled barycentre

| xi⋆=∑mλm∑jwijxj∑mλm∑jwij | (6.3) |
|---|---|

of every element i of A over all relations of its set, each weighted by λm (proposition [E.5](https://complexsystemsintelligence.github.io/cocross/book/e-proofs.html#x22-711001r5)). A sweep over the sets is therefore block-coordinate descent on one energy, whatever the shape of the schema; a one-mode relation turns the update of its set into a Jacobi step, because the elements of the set pull on each other. What makes the algorithm an ordering method rather than a placement method is the rank step after every update: the minimisers are sorted and replaced by equally spaced scaled positions. The rank step keeps the elements from collapsing onto one point, the trivial minimum of the energy, but the energy of the sorted positions can go up after an update, so the package measures progress by the crossings and keeps the best orders seen; the history of a run need not be monotone.

![Algorithm](https://complexsystemsintelligence.github.io/cocross/book/main_web60x.svg)

Algorithm [6.2] is what CoCross(method="barycenter") runs in every restart. Replacing the weighted mean by the weighted median gives method="median", the rule of Eades and Wormald [[40](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@eades:1994)] with weights, which is less sensitive to a few stray links. An element without active links keeps its place, negative links pull towards the mirrored position 1−xj (chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007)), and soft anchors add a pull towards a target position (chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008)). The building blocks are public: order.[set_pull](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.set_pull.html) returns the numerator and denominator of ([6.3]) for one set, order.[barycenter_update](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.barycenter_update.html) and order.[median_update](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.median_update.html) return the new order of one set, and order.[relation_scale](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.relation_scale.html) the factor λm by which a relation is balanced.

#### 6.2.1 Sweep schedules

The schedule decides in which order the sets are visited within one sweep. The package starts at the most connected set, visits the others breadth first, so that every set is updated after a neighbour that has just moved, and then returns in the opposite direction, a forward and a backward pass as in the layered drawing framework of Sugiyama, Tagawa and Toda [[34](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@sugiyama:1981)]. Sets with a fixed anchor are never updated, and sets reached only through supplementary relations are placed once after the sweeps.

![Figure 6.7](https://complexsystemsintelligence.github.io/cocross/book/main_web61x.svg)![Figure 6.7](https://complexsystemsintelligence.github.io/cocross/book/main_web62x.svg)![Figure 6.7](https://complexsystemsintelligence.github.io/cocross/book/main_web63x.svg)![Figure 6.7](https://complexsystemsintelligence.github.io/cocross/book/main_web64x.svg)

Figure 6.7. The sweep schedules of a star, a chain, a tree and a cycle. The vermilion numbers beside every set are the steps of one sweep at which the set is updated; a set visited twice carries two numbers. The sweep starts at the most connected set, spreads breadth first and comes back.

Figure [6.7] numbers the visits for the four basic shapes of chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002). The star is visited C, L1, L2, L3, L2, L1, C, which is the 2016 algorithm with a redundant second visit of the leaves. The chain starts at an inner set, B, because B and C have two neighbours each and B comes first; the schedule B, A, C, D, C, A, B spreads to both ends and comes back. The tree starts at X, its only set with three neighbours, and goes down to the leaves and up again in 9 steps. In the cycle all sets have two neighbours, so the schedule starts at A and runs A, B, D, C, D, B, A; the last set of the forward pass, C, is the one opposite the start, and it is updated after both of its neighbours have moved. The schedule of a generated schema is one call:

```
from cocross import order
from cocross.datasets import make_chain, make_cycle

chain, _ = make_chain((40, 50, 30, 40), random_state=1)
cycle, _ = make_cycle((30, 40, 30, 40), twist=True,
                      random_state=3)
for s in (chain, cycle):
    print(s.kind(), order.[sweep_schedule](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.sweep_schedule.html)(s))
```

```
chain [’B’, ’A’, ’C’, ’D’, ’C’, ’A’, ’B’]
cycle [’A’, ’B’, ’D’, ’C’, ’D’, ’B’, ’A’]
```

#### 6.2.2 Chains: the order travels along the chain

In a chain every set is linked to at most two others, and information about the structure of one end reaches the other end only through the sets in between. Figure [6.8] follows a chain of four sets, A–B–C–D, with four planted blocks and five per cent noise, from random orders through two sweeps. The horizontal axis lists the updates in the order of the schedule, the vertical axis shows the crossing ratio of every relation after the update. All three relations start near 1, the value of random orders. The first update moves B, which improves the two relations that contain B, A–B to 0.832 and B–C to 0.844, while C–D stays at 1.047, because neither C nor D has moved. C–D improves only when C and then D are updated, three steps later. Every relation improves exactly when one of its two sets moves, and after two sweeps the three ratios are close to each other, 0.42, 0.428 and 0.402.

![Figure 6.8](https://complexsystemsintelligence.github.io/cocross/book/figures/ch06_chain_propagation.png)

Figure 6.8. A chain of four sets co-ordered from random orders. Every point is the crossing ratio of one relation after the update of the set named on the horizontal axis; the dotted line separates the two sweeps. A relation improves only at the steps that move one of its two sets.

Two consequences follow for long chains. The sweeps need about as many passes as the chain has links to carry the structure of one end to the other, and a start that already knows the global structure, such as the spectral start of section [6.3], saves exactly these passes. The forward and backward passes matter too: a schedule that always ran from A to D would let D adapt to A, but never A to D.

#### 6.2.3 Cycles and damping

A cycle adds a new difficulty. In a chain every set has a side that is not pulled back, but in a cycle every set is pulled by two neighbours that are themselves moving, and a change can travel around the cycle and come back to where it started. The difficulty is clearest when the relations of the cycle do not agree. Figure [6.9] unrolls a cycle of four sets into a row of layers and repeats the first set at the right end. In a consistent cycle the blocks of A are linked to the same blocks of A after one round trip, and one order of every set removes all crossings between blocks. In a twisted cycle, which the generator make_cycle(twist=True) plants, the last relation links the first block of D to the second block of A; the repeated A at the right end would need the reverse of the order at the left end, so some relation must carry the crossings, and the sweeps can push them around the cycle.

![Figure 6.9](https://complexsystemsintelligence.github.io/cocross/book/main_web65x.svg)

Figure 6.9. A cycle of four sets unrolled into a row of layers, with the first set repeated at the right end; blue and vermilion mark the two planted blocks of every set. (a) In a consistent cycle the round trip brings every block back to itself. (b) In a twisted cycle the relation D–A links the first block of D to the second block of A, so no orders of the four sets avoid the crossings between the blocks; the dot marks where they appear in this drawing.

Damping slows every update down by mixing the current position into the barycentre, bi←(1−δ)bi+δxi, so that an element moves only part of the way towards its neighbours. Figure [6.10] tests it on twisted cycles of four sets. The left panel follows one cycle from a random start for twenty-five sweeps. Without damping the orders keep changing for a long time, 22 of the 25 sweeps change the objective, and the run reaches 1.736; damping 0.3 settles sooner, with 14 changes, at 1.76; damping 0.6 settles soonest but far higher, at 1.905, because every update moves too little to escape the start. The right panel repeats the experiment on 20 twisted cycles: the mean best objective is 1.84 without damping, 1.833 with 0.3 and 2.049 with 0.6, and the number of runs whose orders were still changing in the last five sweeps is 2, 1 and 4.

![Figure 6.10](https://complexsystemsintelligence.github.io/cocross/book/figures/ch06_cycle_damping.png)

Figure 6.10. Damping on twisted cycles of four sets. Left: the objective after every sweep of one run from a random start, for three values of the damping. Right: the mean of the best objective over twenty twisted cycles; the fraction above every bar is the number of runs, out of twenty, whose orders were still changing in their last five sweeps.

The measurements support a mild damping and warn against a strong one. A value of 0.3 costs nothing in quality and lets more runs settle, while 0.6 freezes the orders near their start. This is the reason for the default damping="auto", which uses δ=0.3 on cyclic and general schemas and no damping on stars, chains and trees, where a change cannot come back to its origin. Damping is no cure for a twisted cycle: the crossings it implies stay, and the restarts and the refinement of the next sections decide which relation carries them.

#### 6.2.4 One-mode and parallel relations

A one-mode relation links a set to itself, as a design structure matrix links components to components or the co-appearances of Les Misérables link characters to characters (chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003)). Its rows and columns are the same elements, so they share one order, and the table is drawn with the same order on both axes. In the barycentre ([6.3]) the neighbours of an element are then elements of its own set, and the element is pulled towards the average position of the elements it is linked to, together with the pull of its two-mode relations (fig. [6.11]). For a symmetric table the row and the column of an element carry the same links and pull alike; for an asymmetric one, such as a directed DSM, both directions pull.

![Figure 6.11](https://complexsystemsintelligence.github.io/cocross/book/main_web66x.svg)

Figure 6.11. The pull on an element of a set with a one-mode relation. Component C3 is linked to the functions F1 and F2 (two-mode links, blue) and to the components C4 and C5 (one-mode links, green arcs on the left of the layer); the grey numbers are scaled positions. Its barycentre averages the positions of all four neighbours, two of which are in its own set.

A one-mode relation alone is the classical problem of ordering a symmetric matrix, which chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005) treated with seriation methods. Inside a schema it is just one more relation of its set: a DSM of components joined to a table of components and functions, as in the multiple-domain matrices of Lindemann, Maurer and Braun [[21](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@lindemann:2009)], is co-ordered by the same sweeps, and the component order serves the DSM and the component–function table at once. Its crossings are those of chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) for one-mode tables, in which every pair of links of one row and one column is checked, and its crossing ratio enters the objective like that of any other relation.

Parallel relations are two or more tables between the same pair of sets, such as parts that a machine processes and parts that it can process after a set-up, or two survey waves between the same respondents and items. They need nothing new: every relation adds its own term to the numerator and denominator of ([6.3]), scaled by its own weight, so an element is pulled by the sum of the parallel tables. Giving the relations different weights, roles or couplings decides which of them dominates; chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007) discusses the weighting and section [6.6] the roles.

### 6.3 Starting points and restarts

Barycentre sweeps are a local method. Each update moves an element towards its current neighbours, so the sweeps find a fixed point near their start, and different starts lead to different fixed points, as the grey curves of fig. [6.6] showed. The two remedies are a start that already sees the global structure and several runs from different starts, of which the best is kept.

#### 6.3.1 Identity, random and spectral starts

Three starts are available through CoCross(init=...): "identity" keeps the recorded orders, which is the right choice when they already mean something, for instance a time order or a previous result; "random" draws a random permutation of every set; and "spectral", the default, computes a joint spectral start for the whole schema. The spectral start is the continuous relaxation of the energy ([4.6](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-85002r6)). All elements of all sets become the vertices of one graph whose edges are the links of every active relation, scaled by their relation weights; this is the structured block matrix of chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003). The eigenvector of the second smallest eigenvalue of its normalised Laplacian, the Fiedler vector [[42](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@fiedler:1973)], minimises the energy under the constraints that the coordinates have a degree-weighted mean of zero and a degree-weighted variance of one, and sorting it set by set gives the start orders (algorithm [6.3]). A disconnected schema gets one Fiedler vector per connected component, and the components are laid side by side.

![Algorithm](https://complexsystemsintelligence.github.io/cocross/book/main_web67x.svg)

Figure [6.12] shows what the start achieves on the chain of fig. [6.8]. Every row of squares is one set in a start order, and every square is an element coloured by its planted block. In the random start the colours are mixed in every set and the objective is 2.942, about one per relation. The spectral start sorts most of each set into runs of one colour, and the blocks appear in the same sequence in all four sets, because one eigenvector orders all of them together; the objective is 1.282 before a single sweep. The sweeps and restarts of the default fit take it to 1.117. The start is not perfect: elements with few links, and noisy links between blocks, leave colours out of place, which is exactly what the local sweeps then repair.

![Figure 6.12](https://complexsystemsintelligence.github.io/cocross/book/figures/ch06_spectral_start.png)

Figure 6.12. Two start orders of a chain of four sets with four planted blocks. Every row is one set, every square one element in its start order, coloured by its planted block. Left: a random start. Right: the joint spectral start, which places most of every block together and in the same sequence in all sets.

#### 6.3.2 Restarts

Like the alternation for one table (section [5.2.1](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1200005.2.1)), [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html) restarts its sweeps and makes n_init runs: the first starts from init, the following ones from random orders, and the run with the smallest objective is returned. Figure [6.13] shows on the noisy star of fig. [6.6] what restarts buy. The left panel places the final objectives of 40 runs from random starts: they spread from 1.751 to 1.832, with a median of 1.794, and only 4 of them end below the single run from the spectral start (1.753). The right panel resamples the forty runs to estimate the expected best of k random starts: it needs about eight runs to come within a few thousandths of the spectral start (1.756 for k=8). The diamonds are complete fits with n_init=k, the spectral start followed by k−1 random ones; on this star the extra runs do not improve the result (1.753 for 16 runs).

![Figure 6.13](https://complexsystemsintelligence.github.io/cocross/book/figures/ch06_multistart.png)

Figure 6.13. Restarts on a noisy star. Left: the final objective of forty runs from random starts (grey dots, vertical jitter only for visibility) and of one run from the spectral start (vertical line). Right: the expected best ofkrandom starts, the spectral start alone, and complete fits withkruns whose first run starts from the spectral orders.

A practical rule follows. One spectral start is usually worth many random ones, and the restarts are insurance for data on which the spectral start is misled: schemas whose relations disagree, such as the twisted cycle, schemas with many isolated or weakly linked elements, and signed relations, for which the Laplacian of the absolute values ignores the sign. The default of eight runs costs eight times one fit, which is little for tables of a few thousand elements and can be lowered for large ones.

#### 6.3.3 Atkins’ seriation as a start

Atkins, Boman and Hendrickson proved that the Fiedler vector of a suitable similarity matrix orders a table with the consecutive ones property exactly, when its eigenvalue is simple [[24](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@atkins:1998)]. The first edition of this book reported that the joint spectral start of the package recovered such tables less often than Atkins’ method (47 against 60 of 68 instances). That finding does not hold for the current code. After a correction of how ties and disconnected tables are handled, both the joint start order.[spectral_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.spectral_orders.html) and seriate(method="spectral"), which implements Atkins’ method for one table (chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005)), recover the consecutive ones order on all 68 noise-free instances of three generators, and as starts for barycentre sweeps on noisy tables the two differ by at most 0.003 in crossing ratio. [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html) therefore keeps the joint spectral start, which works on any schema, while init="atkins" is offered by cocross.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html) for experiments on a single table.

Atkins’ order can still be used as a start, because init accepts a dict of orders. The listing orders the machine–part table of the running example with seriate(method="spectral") and passes the row and column orders to [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html). Atkins’ order starts at a higher objective than the joint spectral start, 0.239 against 0.188, and one run of sweeps brings both to 11 crossings, fewer than the 13 of the planted order. For a schema with several relations the joint start is the natural one, since Atkins’ method orders one table at a time.

```
from cocross import CoCross, seriate
import running_example as rx

s = rx.schema(element_weights=False)      # machines -- parts
at = seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(s.relations[0].matrix.toarray(),
                     method="spectral")   # Atkins et al.
start = {"machines": at.row_order, "parts": at.col_order}
for name, init in (("joint", "spectral"), ("Atkins", start)):
    m = CoCross(init=init, n_init=1).fit(s)
    print(f"{name:7s} start {m.history_[0]:.3f}"
          f"  end {m.objective_:.3f}  {m.crossings_[’uses’]:.0f}")
```

```
joint   start 0.188  end 0.188  11
Atkins  start 0.239  end 0.188  11
```

### 6.4 Refinement and scale

Sweeps move many elements at once and stop when no global move helps. Local search moves one element at a time and can still find improvements, and at the other end of the scale the multilevel scheme lets the sweeps start from a coarse global solution. Both are options of the estimator and functions of their own.

#### 6.4.1 Local search after the sweeps

The two local searches of chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005), adjacent exchange and sifting [[49](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@matuszewski:1999)], work on one set with the orders of all other sets fixed. For a two-mode relation the change in crossings caused by moving an element is read from the crossing matrix of chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004), and for a set with several relations the crossing matrices of its relations are added with their weights, so that the search lowers the same objective as the sweeps. refine.[refine_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.refine_orders.html) applies the search to every free set of a schema in turn, CoCross(refine="adjacent") and refine="sifting" after the sweeps; the objective never increases. One-mode and signed relations do not have an exact pairwise cost, and for them the moves are evaluated directly within a budget. Sets with a soft anchor are left alone by default, because the crossing objective does not see the anchor and would move them away from their target.

![Figure 6.14](https://complexsystemsintelligence.github.io/cocross/book/figures/ch06_refine.png)

Figure 6.14. Local refinement after the sweeps on a noisy star, a noisy chain and a twisted cycle. Left: the change of the objective relative to the sweeps alone. Right: the change of the largest per-element crossing count. The min–max refinement of section [6.7.4]is applied after sifting.

Figure [6.14] and table [6.2] measure the gain on three generated schemas. Sifting lowers the objective by −0.9 % on the star, −1.4 % on the chain and −2.9 % on the twisted cycle, where the sweeps leave the most behind; adjacent exchange gets most of this gain. Both cost little next to the sweeps. The fourth bar is the min–max refinement of section [6.7.4], which pursues a different goal: it lowers the largest per-element crossing count, by −2.8, −1.6 and -4 %, in exchange for a total that may rise by a few tenths of a per cent, and it is much slower.

Table 6.2. Objective (sum of crossing ratios; lower is better) of the sweeps alone and with each refinement, and the time in seconds of a complete fit with eight runs, on the three schemas of fig. [6.14].

| schema | sweeps | adjacent | sifting | + min-max | t sweeps | t sifting | t min-max |
|---|---|---|---|---|---|---|---|
| star | 1.753 | 1.740 | 1.738 | 1.743 | 0.23 | 0.24 | 13.69 |
| chain | 1.595 | 1.576 | 1.573 | 1.575 | 0.16 | 0.19 | 2.80 |
| cycle | 1.751 | 1.704 | 1.699 | 1.705 | 0.23 | 0.24 | 3.48 |

refine.[refine_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.refine_orders.html)(schema, orders, method="adjacent", normalized=True, max_rounds=10, sets=None, include_anchored=False, max_size=3000, budget=20000, *, objective="sum", tolerance=0.02, groups=None)

Returns improved orders (a dict by set name) that never have a larger total objective than orders when objective="sum". method: "adjacent" or "sifting". normalized: refine the sum of crossing ratios (as [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html)) or the raw weighted crossings. sets: the sets to refine (default every free set); include_anchored: also refine sets with a soft anchor. max_size, budget: limits for the direct evaluation of one-mode and signed relations. objective="max": the min–max refinement of section [6.7.4], which may raise the total by at most tolerance (relative). groups: a dict of group labels per set; every element stays inside the run of its group.

#### 6.4.2 Multilevel co-ordering

The cost of a sweep is linear in the number of links (fig. [6.6]), but a large set that starts far from a good order needs many sweeps, because each sweep moves elements only towards their current neighbours. The multilevel scheme, borrowed from graph partitioning, lets a small problem do the global work (fig. [6.15]). Every large set is cut into runs of consecutive elements of its spectral order; the runs become the elements of a coarse schema whose tables are the sums of the fine tables over the runs; the coarse schema is co-ordered; the runs are expanded back in the coarse order, with the elements of every run in their fine order; and a few sweeps on the full schema polish the result (algorithm [6.4]). order.[coarsen](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.coarsen.html) and order.[expand_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.expand_orders.html) are the two halves, and CoCross(multilevel=N) runs the scheme for every set with more than N elements (2000 with multilevel=True).

![Figure 6.15](https://complexsystemsintelligence.github.io/cocross/book/main_web68x.svg)

Figure 6.15. One multilevel step for a set of twelve elements. (a) The spectral order is cut into four runs of three; (b) the runs are the elements of a coarse set, whose tables are the sums of the fine tables over the runs, and the coarse schema is co-ordered; (c) the runs are expanded in the coarse order, every run keeping its fine order, and sweeps on the full schema polish the result.

![Algorithm](https://complexsystemsintelligence.github.io/cocross/book/main_web69x.svg)

Figure [6.16] compares three fits of a chain of three sets with many small blocks, one block per 25 elements, from 400 to 3200 elements per set (86530 links and 128 blocks per relation at the largest size). With a random start the sweeps settle at a mean crossing ratio of 0.144 at the largest size; the spectral start reaches 0.136, and the multilevel scheme the same 0.136, at about the same time. At these sizes the joint spectral start already does the global work that the coarse level is meant to do, so the multilevel scheme brings no gain; it is a safeguard for sets much larger than the default limit, for which the eigenvector of the whole schema is costly or poorly converged.

![Figure 6.16](https://complexsystemsintelligence.github.io/cocross/book/figures/ch06_multilevel.png)

Figure 6.16. Fits of a chain of three sets with one planted block per 25 elements, from 400 to 3200 elements per set, with a random start, the joint spectral start and the multilevel scheme (coarse sets of at most 200 elements), one run each. Left: the mean crossing ratio of the three relations. Right: the time of the fit.

### 6.5 Reading the fitted model

A fitted [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html) model is the result of the analysis, and its attributes answer the questions the reader asks about the orders. They follow the conventions of scikit-learn: names ending in an underscore exist only after fit. The apibox lists the parameters; the listing reads every attribute for the tiny star of section [6.1].

CoCross(method="barycenter", init="spectral", n_init=8, max_iter=30, patience=3, damping="auto", relation_weighting="equal_mass", objective="normalized", refine=None, multilevel=False, element_weights=True, random_state=None)

method: "barycenter" or "median". init: "spectral", "random", "identity" or a dict of start orders by set name; runs after the first start at random. n_init: number of runs, the best is kept. max_iter, patience: sweeps per run, and sweeps without improvement after which a run stops. damping: weight of the current position, or "auto" (0.3 on cyclic and general schemas, 0 otherwise). relation_weighting: "equal_mass", "inverse_size" (the 1∕N rule of the 2016 algorithm) or "none". objective: sum of crossing ratios ("normalized") or of weighted crossings ("weighted"), plus the cost of soft anchors. refine: None, "adjacent", "sifting" or "max" (sifting, then the min–max refinement). multilevel: True or a size above which sets are coarsened. element_weights: let the element weights of the sets shape the fit (chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007)). Fitted attributes: orders_, positions_, crossings_, crossing_ratios_, objective_, history_, n_iter_, schema_; methods reordered(relation), labels(set), summary().

```
from cocross import CoCross
import running_example as rx

m = CoCross(random_state=0).fit(rx.star_schema())
print(m.summary())
print(m.labels("machines"), m.orders_["machines"])
print(m.positions_["machines"])
print(round(m.objective_, 4), m.n_iter_,
      [round(h, 3) for h in m.history_])
print(m.reordered("runs"))
```

```
CoCross: schema star, objective 0.5921, sweeps 4
  uses                         core          crossings         11.0  ratio 0.188
  runs                         core          crossings          3.0  ratio 0.194
  needs                        core          crossings          8.0  ratio 0.211
[’M2’, ’M6’, ’M4’, ’M5’, ’M1’, ’M3’] [1 5 3 4 0 2]
[4 0 5 2 3 1]
0.5921 4 [0.609, 0.592, 0.592, 0.592, 0.592]
[[1. 0. 0. 0.]
 [1. 0. 0. 0.]
 [1. 0. 0. 0.]
 [0. 1. 1. 0.]
 [0. 1. 1. 0.]
 [0. 1. 1. 1.]]
```

The summary names the shape of the schema, the objective and the number of sweeps of the best run, and gives one line per relation with its role, its weighted crossings and its crossing ratio; ratios well below 1 mean that every table shows structure in the common orders, and a relation whose ratio stays near 1 does not share the structure of the others. orders_ lists the element indices of every set from first to last, labels the same as labels, and positions_ is the inverse permutation: machine M1 (index 0) is at position 4. history_ is the objective of the best run before the first sweep and after every sweep: here 5 values, the spectral start at 0.609 and four sweeps, of which the first reached 0.592 and the next three found no improvement, so the run stopped after patience=3 sweeps. reordered returns a table in the found orders, ready for any plotting tool; the mosaic view of chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012) draws all three tables in these orders, as in fig. [1.15](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-12005r15).

Three properties of the orders deserve a reminder before they are interpreted (chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001)). Neighbours in an order are similar in the sense of the tables, the ends of an order are the extremes of its main gradient, and the direction of an order is arbitrary: reversing every order of a schema leaves every crossing unchanged. A machine order M2, M6, M4, M5, M1, M3 and its reverse are the same result, and a ranking needs an orientation, which chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010) provides.

### 6.6 Targeted co-ordering

Plain co-ordering lets every table shape the orders equally. Often the analyst has a purpose that gives the tables different roles: a cell formation study is about machines and parts, and the operators should follow the machine groups, not change them; a ranking of suppliers should respect a known quality score. Targeted co-ordering expresses such purposes with four decisions, all of them properties of the schema, so that the same estimator serves every purpose. Figure [6.17] arranges the decisions as a flow for one table and one set at a time.

![Figure 6.17](https://complexsystemsintelligence.github.io/cocross/book/main_web70x.svg)

Figure 6.17. The decisions of targeted co-ordering. Left: the role of a table, asked for every relation. Right: the anchor of a set, asked for every set with a known target order. The outcomes are properties of the schema that CoCross reads.

The decisions use the roles and anchors of section [2.6](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-380002.6), and what matters here is how [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html) treats them. A supplementary table has no pull: the sets it reaches only through supplementary tables are placed once after the sweeps, by the barycentres of the finished orders, so that the table shows how an additional relation fits the structure found by the others. A context table pulls with its coupling κ<1, so that it breaks ties and refines the order without overriding the core tables. A soft anchor adds a pull of strength μ towards the target to every barycentre of its set, and a fixed anchor keeps the target order exactly and removes the set from the schedule. In code these are add_relation(..., role="context", coupling=0.3), role="supplementary" and schema.anchor(set, target=..., strength=..., fixed=...); chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008) develops each of them as a case study.

Figure [6.18] applies one decision at a time to the tiny star. With all tables core (a) the result is that of fig. [1.15](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-12005r15), 22 crossings. Making the tool table a context table with coupling 0.3 (b) gives the machine order M3, M1, M5, M4, M6, M2, the order of (a) reversed, and the same 22 crossings: since the direction of an order is arbitrary, the result is unchanged. The tools agree with the parts and the operators on this star, so lowering their pull changes nothing, and a context table matters only where it disagrees with the core. Making the operator table supplementary (c) lets machines, parts and tools alone decide; the operators are placed afterwards and their table has 5 crossings instead of 3, which measures how well the operator assignment fits a grouping it did not influence. Anchoring the machines softly to their capacities (d), largest first, puts M3, the machine with three shifts, at the top; the order becomes M3, M1, M5, M2, M4, M6 and the parts table pays with 17 crossings instead of 11. The anchor buys an order that a planner can read from the most to the least loaded machine at the price of a few crossings, and the crossing counts show the price.

![Figure 6.18](https://complexsystemsintelligence.github.io/cocross/book/figures/ch06_targeted.png)

Figure 6.18. The tiny star under four role settings: (a) all tables core; (b) the tool table as a context table with coupling 0.3; (c) the operator table supplementary, placed after the fit; (d) the machines softly anchored to their capacities, largest first. The number under every table is its count of crossings.

The decisions state the purpose of the analysis, and they should be written down with it rather than tuned until the picture pleases. A useful habit is to fit the plain model first, then the targeted one, and to report both crossing tables: the difference is the cost of the purpose, and a large cost means that the purpose and the data disagree, which is itself a finding.

### 6.7 Keeping modules whole

Co-ordering reveals blocks by ordering, and the cells of chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009) cut the orders into groups afterwards. For many tables this two-step route works well, but for some it does not, and the last part of the chapter presents two newer algorithms that bring the cells into the ordering itself and use co-ordering for a targeted purpose: keeping modules whole and relieving the most entangled element.

#### 6.7.1 Co-ordering as co-clustering

Ordering several linked tables so that their blocks appear is a form of co-clustering of multi-relational data, a problem with a rich literature of its own. For star-structured data Gao and co-authors partitioned the central set and the attribute sets consistently by spectral methods [[58](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@gao:2005)], Ienco and co-authors gave a parameter-free co-clustering of star schemas [[59](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@ienco:2012)], and Sun and co-authors integrated clustering with ranking in heterogeneous information networks with a star schema [[18](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@sun:2009b), [60](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@sun:2009a)]. For general schemas Long and co-authors proposed spectral clustering of multi-type relational data [[27](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@long:2006)], Bekkerman, El-Yaniv and McCallum multi-way distributional clustering [[61](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@bekkerman:2005)], Banerjee, Basu and Merugu multi-way clustering on relation graphs [[62](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@banerjee:2007)], and the factorisation methods of Singh and Gordon [[63](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@singh:2008)] and Žitnik and Zupan [[29](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@zitnik:2015)] fuse many relations into shared latent factors.

These methods return groups, usually with a fixed number of clusters per set. Co-ordering returns orders, from which groups of any number can be cut (chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009)), and it shows the evidence for the groups, the blocks, the exceptions and the bridges, in a picture the reader can check. The price is that the order optimises crossings, not the cells, and this is where the two goals can part.

#### 6.7.2 Why crossing minimisation can break modules

A design structure matrix (DSM) records which components of a product or which tasks of a project interact [[16](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@steward:1981), [25](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@eppinger:2012)]. Engineers look for modules, groups of densely interacting components that can be designed together, and for buses, components such as a frame or a power supply that interact with almost all modules [[17](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@browning:2016)]. Figure [6.19] shows a generated DSM of 40 components in four modules with 2 buses, drawn with one order on both axes; the coloured strips mark the planted module of every component, grey for the buses. In the planted order (a) the modules are dense squares on the diagonal and the buses are the full rows and columns at the end. CoCross (b) finds an order with far fewer crossings, a crossing ratio of 0.458 against 0.762 for the planted order, but the colour strips show that it interleaves modules: only 0.444 of the planted structure is contiguous, in the sense of datasets.[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html), the share of every module that forms one unbroken run, averaged over the modules.

![Figure 6.19](https://complexsystemsintelligence.github.io/cocross/book/figures/ch06_dsm_breakup.png)

Figure 6.19. A design structure matrix of forty components in four planted modules with two buses (grey). The coloured strips on the left and on top mark the planted module of every component. (a) The planted order. (b) The order of CoCross, which has far fewer crossings but splits and interleaves the modules.

The breakup is not a failure of the search. In a one-mode table every link of a module crosses many links of the buses and of the noise, and placing a bus in the middle of a module, or pulling the edge of one module into its neighbour, saves crossings. Crossing minimisation answers the question ‘which order shows the fewest crossings?’, and for a DSM with buses that order is not the one with whole modules. When the purpose is modules, the ordering must know about them.

#### 6.7.3 Cell-preserving co-ordering

cells.[cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html) gives up a few crossings for cells that are runs of the order. Starting from the orders of a fitted model, every round alternates three steps for every segmented set (fig. [6.20] and algorithm [6.5]). First, the current order is cut into cells by the exact dynamic programme of chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009), applied jointly to all relations of the set, and single elements move to the cell where the cell objective gains most, so that an element the order left among the wrong neighbours joins its own module; with n_cells="auto" cells are also merged and split while the objective improves, and elements densely linked to more than half of the cells are taken out as a bus cell of their own. Second, the cells are ordered as units by block-level barycentres, the average position of the neighbours of all members of a cell, followed by adjacent swaps of whole cells while the crossings fall. Third, the members of every cell are ordered inside it by local barycentres and by sifting restricted to the cell, using the groups option of [refine_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.refine_orders.html). Sets that are not segmented follow by barycentre updates. Among the rounds whose crossing objective is at most a tolerance (5 % by default) above the start, the one with the best cell objective is returned.

![Figure 6.20](https://complexsystemsintelligence.github.io/cocross/book/main_web71x.svg)

Figure 6.20. The three steps of one round of the cell-preserving co-ordering on a small one-mode table of four modules, a to d. 1: the order is cut into cells (frames), and b1 and d1, which the order left among the wrong neighbours, move to the cells of their modules; 2: the cells are reordered as units by block-level barycentres; 3: the members of every cell are reordered inside their cell, which brings the links a3–b1 and c2–d1 next to the diagonal. Every cell remains a run of the order throughout.

![Algorithm](https://complexsystemsintelligence.github.io/cocross/book/main_web72x.svg)

The cell objective decides what a good cell is. Grouping efficacy, the share of links inside cells penalised by the voids [[11](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@kumar:1990)], rewards small dense cells; modularity, the excess of links inside cells over their expectation [[64](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@newman:2006), [65](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@barber:2007)], rewards cells that are denser than chance. Figure [6.21] applies both to the DSM of fig. [6.19], with the cells framed. With efficacy (a) the contiguity rises from 0.444 to 0.8, and the result has 7 cells: efficacy cuts one module into two dense pieces. With modularity (b) every module is one run, contiguity 1, the result has 5 cells, the four modules and the bus cell, and the two planted buses are found exactly (true). The crossing ratio hardly moves, 0.443 and 0.446 against 0.458 for CoCross, and each run takes a fraction of a second.

![Figure 6.21](https://complexsystemsintelligence.github.io/cocross/book/figures/ch06_cohesive.png)

Figure 6.21. The design structure matrix of fig. [6.19]after the cell-preserving co-ordering, with the cells framed in vermilion. (a) Grouping efficacy as the cell objective; (b) modularity, which keeps every planted module in one run and puts the two buses into a cell of their own.

One DSM can be lucky, so table [6.3] repeats the comparison on ten generated DSMs, with two buses and without buses. With buses, CoCross keeps a mean of 0.547 of the modules contiguous, efficacy 0.784 and modularity 0.907, and the worst case improves from 0.333 to 0.667; the crossing ratio stays within a few thousandths of CoCross. Without buses the crossing ratio of the cohesive orders is even lower than that of CoCross, 0.257 against 0.267, because sifting inside the cells removes crossings the sweeps left behind. Modularity kept or improved the contiguity on every DSM tried. Efficacy over-segments sparse modules: it scores small dense pieces higher than whole modules, so the shortfall is in the objective, not in the search, and modularity is the better choice for modules. The function accepts any fitted model, so the same steps keep the groups of a star or a chain whole; the worked example of section [6.10] measures this.

Table 6.3. Mean crossing ratio and contiguity of the planted modules (mean and minimum over ten generated DSMs of forty components and four modules) for the planted order, CoCross and the cell-preserving co-ordering with two cell objectives.

| DSM | order | crossing ratio | contiguity, mean | contiguity, min |
|---|---|---|---|---|
| 2 buses | planted | 0.827 | 1.00 | 1.00 |
|  | CoCross | 0.467 | 0.55 | 0.33 |
|  | cohesive, efficacy | 0.466 | 0.78 | 0.44 |
|  | cohesive, modularity | 0.467 | 0.91 | 0.67 |
| 0 buses | planted | 0.420 | 1.00 | 1.00 |
|  | CoCross | 0.267 | 0.61 | 0.25 |
|  | cohesive, efficacy | 0.261 | 0.73 | 0.43 |
|  | cohesive, modularity | 0.257 | 0.86 | 0.60 |

cells.[cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html)(model, *, on=None, n_cells=None, rounds=5, objective="modularity", buses=True, max_cells=20, min_size=1, relation_weighting="equal_mass", sweeps=5, tolerance=0.05, random_state=None)

model: a fitted [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html) (its orders are the start) or a schema, which is fitted first. on: the sets to segment (default every set with an active relation). n_cells: a number, "auto" or a dict by set; with a number cells are not merged. objective: "modularity" (the default, recommended for modules), "efficacy" or "density". buses: take out bus elements. tolerance: largest relative increase of the crossing objective that a returned round may have (None for no limit). Returns a [CohesiveOrder](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.CohesiveOrder.html) that behaves like a fitted model: orders_, positions_, cells_ (a [Cells](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html) result per segmented set), buses_, history_ (one row per round), objective_, score_, crossings_, crossing_ratios_, n_iter_, reordered() and labels().

#### 6.7.4 Min–max refinement

The crossing objective is a sum, and a sum can hide a single element whose links cross almost everything. In a drawing that element is the knot the eye stops at, and in an application it may be the part that does not fit any cell or the criterion that conflicts with all others. The min–max refinement, refine_orders(objective="max"), attacks the largest per-element crossing count instead of the total. It takes the element with the largest count, as given by refine.[element_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.element_crossings.html), tries its best slots, moves elements of its own set whose links cross its links to its other side, and sifts its neighbours in the linked sets. It accepts the move that gives the smallest largest count, then the fewest elements at that count, then the smallest total, as long as the total objective stays within tolerance (2 % by default) of the start. CoCross(refine="max") runs sifting and then this refinement.

![Figure 6.22](https://complexsystemsintelligence.github.io/cocross/book/figures/ch06_minmax.png)

Figure 6.22. The min–max refinement on the noisy star. Left: the per-object crossing counts of the 25 most entangled objects after sifting and after the min–max refinement. Right: the largest per-element count in every set before and after.

Figure [6.22] applies it to the noisy star after sifting. The left panel sorts the objects by their crossing counts: the refinement lowers the two most entangled objects, so that the largest count falls from 0.067 to 0.065 (−2.8 %), and leaves the rest of the profile almost unchanged. The right panel shows that the largest count of every set falls or stays. The total objective rises by 0.3 %, from 1.738 to 1.743, and the refinement took 13 s, far more than the fit. The gains are modest on random noise and larger where a few elements carry the structure: on three generated DSMs without buses, starting from the orders of [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html), the largest count falls by −5.2, −7.3 and −6.6 %, while the total rises by 0.4, 0.1 and 1.7 %. On a DSM with buses nothing changes, because a bus is linked to every module and its count cannot be lowered, which is the correct answer: the bus is entangled by nature, not by a bad order.

Which settings when

- Start with CoCross() and read the summary; ratios well below 1 for every relation mean the tables share their structure.
- If the restarts end at different objectives (look at history_ or fit with several seeds), add refine="sifting"; on cycles keep the automatic damping.
- Give tables a role before tuning anything else: core, context, supplementary, and anchors for known target orders.
- When the purpose is modules or groups rather than the fewest crossings, follow the fit with cells.[cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html)(model, objective="modularity").
- When one element dominates the crossings, try refine="max" and compare the per-element counts.

### 6.8 Worked example: co-ordering a star, from the 2016 rule to the defaults

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch06a_star.ipynb)[This example in the gallery, with its notebook and script: `ch06a_star.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html)

A star schema has one central set linked to several attribute sets, the shape for which the co-ordering algorithm of this chapter was first written. This example builds a noisy star of eighty objects and three attribute sets, computes one centre update by hand with the building blocks of cocross.order, compares the 2016 settings with the defaults of [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html), studies the relation weighting, the start and the number of runs in one table, and reads the fitted model.

The example is the script examples/book/ch06a_star.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html) shows it with its outputs and offers it as a notebook.

#### 6.8.1 The data

[make_star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_star.html) plants four blocks that run through the centre and every attribute set and adds twelve per cent noise. The truth holds the planted block of every element, which lets us measure how well an order keeps the blocks together with [block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html) (1 means every block is one unbroken run).

```
import time

import numpy as np

from cocross import CoCross, datasets, metrics, order, viz

s, truth = datasets.[make_star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_star.html)(
    80, (40, 30, 30), n_blocks=4, noise=0.12, random_state=0
)
print(s)
for r in s.relations:
    print(f"{r.name:13s} {r.matrix.shape}  links {r.matrix.nnz}")


def contiguity(orders):
    """Mean block contiguity over all sets."""
    return np.mean(
        [
            datasets.[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html)(orders[nm], truth["labels"][nm])
            for nm in s.sets
        ]
    )
```

```
Schema(sets=[object(80), attr1(40), attr2(30), attr3(30)], relations=[object-att ...
object-attr1  (80, 40)  links 782
object-attr2  (80, 30)  links 583
object-attr3  (80, 30)  links 587
```

#### 6.8.2 One centre update by hand

order.[set_pull](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.set_pull.html) returns the numerator and the denominator of the pooled barycentre of every element of a set from the scaled positions of all other sets. Dividing and sorting is the centre update of the star algorithm; order.[barycenter_update](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.barycenter_update.html) does both in one call. The relation scales of the three weightings show how the package balances tables of different size.

```
o = {nm: np.arange(st.n) for nm, st in s.sets.items()}
x = {nm: v / (len(v) - 1) for nm, v in o.items()}
num, den = order.[set_pull](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.set_pull.html)(s, "object", x)
b = num / den
print("first five barycentres:", np.round(b[:5], 3))
new = order.[barycenter_update](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.barycenter_update.html)(s, "object", o)
print("same as sorting them:", np.array_equal(new, np.argsort(b)))
for how in ("equal_mass", "inverse_size", "none"):
    sc = [order.[relation_scale](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.relation_scale.html)(r, s, how) for r in s.relations]
    print(f"{how:13s}", np.round(sc, 4))
```

```
first five barycentres: [0.58  0.466 0.42  0.477 0.518]
same as sorting them: True
equal_mass    [0.1535 0.1887 0.1874]
inverse_size  [0.025  0.0333 0.0333]
none          [1. 1. 1.]
```

#### 6.8.3 The 2016 settings and the defaults

The 2016 algorithm starts from the given orders, weights the attribute tables by one over their size and runs once. The defaults start from the joint spectral order, balance the tables by equal mass and keep the best of eight runs. The summary gives the objective (the sum of the crossing ratios) and one line per relation. Both end below the planted orders: with this much noise the planted orders are not the orders with the fewest crossings.

```
m2016 = CoCross(
    init="identity", n_init=1, relation_weighting="inverse_size"
).fit(s)
mdef = CoCross(random_state=0).fit(s)
print(m2016.summary())
print(mdef.summary())
planted = metrics.[total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html)(s, truth["orders"])
print("planted orders: objective", round(planted, 3))
print(
    "contiguity:",
    round(contiguity(m2016.orders_), 2),
    round(contiguity(mdef.orders_), 2),
)
```

```
CoCross: schema star, objective 1.8280, sweeps 7
  object-attr1                 core          crossings      85686.0  ratio 0.583
  object-attr2                 core          crossings      51446.0  ratio 0.635
  object-attr3                 core          crossings      50201.0  ratio 0.611
CoCross: schema star, objective 1.7530, sweeps 12
  object-attr1                 core          crossings      88593.0  ratio 0.602
  object-attr2                 core          crossings      48602.0  ratio 0.600
  object-attr3                 core          crossings      45292.0  ratio 0.551
planted orders: objective 1.915
contiguity: 0.49 0.37
```

#### 6.8.4 A parameter study

Twelve settings: three relation weightings, two starts and one or eight runs. The table gives the objective, the number of sweeps of the best run, the time and the mean contiguity of the planted blocks. On the objective the start and the restarts matter more than the weighting, because the attribute tables have similar sizes and densities: one spectral start beats eight random ones. The contiguity column tells a different story. With twelve per cent noise the orders with the fewest crossings are not the planted ones, and fewer crossings do not always mean more contiguous blocks; when whole blocks are the purpose, the cell-preserving co-ordering of this chapter is the tool.

```
print("weighting     init      runs  objective  sweeps  time  contig")
for how in ("equal_mass", "inverse_size", "none"):
    for init in ("random", "spectral"):
        for n_init in (1, 8):
            t0 = time.perf_counter()
            m = CoCross(
                init=init,
                n_init=n_init,
                relation_weighting=how,
                random_state=0,
            ).fit(s)
            dt = time.perf_counter() - t0
            print(
                f"{how:13s} {init:8s}  {n_init:4d}  {m.objective_:9.3f}"
                f"  {m.n_iter_:6d}  {dt:4.2f}  "
                f"{contiguity(m.orders_):6.2f}"
            )
```

```
weighting     init      runs  objective  sweeps  time  contig
equal_mass    random       1      1.813      14  0.04    0.29
equal_mass    random       8      1.775       8  0.22    0.48
equal_mass    spectral     1      1.753      12  0.04    0.37
equal_mass    spectral     8      1.753      12  0.23    0.37
inverse_size  random       1      1.814      11  0.03    0.29
inverse_size  random       8      1.776       9  0.22    0.48
inverse_size  spectral     1      1.752       6  0.02    0.39
inverse_size  spectral     8      1.752       6  0.19    0.39
none          random       1      1.813      12  0.03    0.31
none          random       8      1.774       7  0.23    0.48
none          spectral     1      1.764      10  0.03    0.51
none          spectral     8      1.764      10  0.20    0.51
```

#### 6.8.5 Barycentre or median

The weighted median of the neighbour positions is less sensitive to a few stray links than the mean. order.[median_update](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.median_update.html) is the update of one set; CoCross(method="median") uses it in every sweep. A single update from the recorded orders differs in most slots, because many elements have barycentres close to each other, yet the complete fits of the two rules end at the same objective on this star.

```
med = order.[median_update](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.median_update.html)(s, "object", o)
print(
    "median and mean agree on", int(np.sum(med == new)), "of 80 slots"
)
for method in ("barycenter", "median"):
    m = CoCross(method=method, random_state=0).fit(s)
    print(f"{method:10s} objective {m.objective_:.3f}")
```

```
median and mean agree on 4 of 80 slots
barycenter objective 1.753
median     objective 1.753
```

#### 6.8.6 The history of the runs

history_ holds the objective after every sweep of the best run. The convergence view draws several models together: the spectral start begins where random starts end.

```
runs = [
    m2016,
    CoCross(init="random", n_init=1, random_state=1).fit(s),
    CoCross(init="spectral", n_init=1, random_state=0).fit(s),
]
fig = viz.[convergence](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.convergence.html)(
    runs,
    names=["2016 settings", "random start", "spectral start"],
    title="",
)
fig.set_size_inches(5.0, 2.4)
```

![Figure 6.23](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch06a_1.png)

Figure 6.23. Objective after every sweep for the 2016 settings and for runs from a random and from the spectral start on the noisy star.

#### 6.8.7 The co-ordered star

The mosaic view draws the three tables with the shared object order on the rows. The four planted blocks appear along a staircase in every table; the noise is scattered around them.

```
fig = viz.[mosaic](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html)(mdef, title="", figsize=(5.0, 3.2))
```

![Figure 6.24](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch06a_2.png)

Figure 6.24. The noisy star co-ordered with the default settings.

#### 6.8.8 What to do next

The groups can be cut from the orders with cells.[segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html) (chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009)); a table that should only follow the others can be made a context or supplementary table (chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008)); and the relation weighting is discussed in chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007). For a star whose blocks must stay whole, follow the fit with cells.[cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html), as the third example of this chapter does for a design structure matrix.

### 6.9 Worked example: co-ordering chains and cycles

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch06b_chain_cycle.ipynb)[This example in the gallery, with its notebook and script: `ch06b_chain_cycle.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html)

A chain passes the structure of one end to the other through the sets in between, and a cycle can send a change around and back to where it started. This example co-orders a chain of four sets and a consistent and a twisted cycle, prints their sweep schedules, compares a random with the spectral start, studies the damping on twisted cycles, measures the local refinements, and runs one multilevel step by hand.

The example is the script examples/book/ch06b_chain_cycle.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html) shows it with its outputs and offers it as a notebook.

#### 6.9.1 The data

Three generated schemas with four planted blocks: a chain A-B-C-D, a cycle A-B-C-D-A whose relations agree, and a twisted cycle whose closing relation links the first block of D to the second block of A. The kind of a schema decides the default damping.

```
import time

import numpy as np

from cocross import CoCross, datasets, order, refine, viz

chain, ct = datasets.[make_chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_chain.html)(
    (40, 50, 30, 40), noise=0.08, random_state=1
)
cyc, yt = datasets.[make_cycle](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cycle.html)(
    (30, 40, 30, 40), noise=0.05, random_state=3
)
twist, tt = datasets.[make_cycle](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cycle.html)(
    (30, 40, 30, 40), twist=True, noise=0.05, random_state=3
)
for name, s in (("chain", chain), ("cycle", cyc), ("twist", twist)):
    print(f"{name:6s} {s.kind():6s}", order.[sweep_schedule](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.sweep_schedule.html)(s))
```

```
chain  chain  [’B’, ’A’, ’C’, ’D’, ’C’, ’A’, ’B’]
cycle  cycle  [’A’, ’B’, ’D’, ’C’, ’D’, ’B’, ’A’]
twist  cycle  [’A’, ’B’, ’D’, ’C’, ’D’, ’B’, ’A’]
```

#### 6.9.2 Random and spectral starts on the chain

order.[random_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.random_orders.html) and order.[spectral_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.spectral_orders.html) produce the two starts. The table gives the objective of the start itself and after the sweeps of one run, and the mean contiguity of the planted blocks.

```
def contig(model_orders, truth):
    return np.mean(
        [
            datasets.[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html)(
                model_orders[k], truth["labels"][k]
            )
            for k in model_orders
        ]
    )


starts = {
    "random": order.[random_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.random_orders.html)(chain, np.random.default_rng(0)),
    "spectral": order.[spectral_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.spectral_orders.html)(chain),
}
for name, o in starts.items():
    m = CoCross(init=o, n_init=1).fit(chain)
    print(
        f"{name:8s} start {m.history_[0]:.3f}  end {m.objective_:.3f}"
        f"  contiguity {contig(m.orders_, ct):.2f}"
    )
```

```
random   start 2.987  end 1.484  contiguity 0.41
spectral start 1.432  end 1.367  contiguity 0.54
```

#### 6.9.3 Which relation carries the twist

In the consistent cycle every relation can show its blocks. In the twisted cycle no orders avoid the crossings between blocks in every relation. The per-relation ratios show that the fit does not leave the twist to one relation: it spreads the extra crossings over all four, and every ratio is a few hundredths higher than in the consistent cycle.

```
for name, s in (("cycle", cyc), ("twist", twist)):
    m = CoCross(random_state=0).fit(s)
    ratios = {k: round(v, 2) for k, v in m.crossing_ratios_.items()}
    print(f"{name:6s} objective {m.objective_:.3f}", ratios)
```

```
cycle  objective 1.574 {’A-B’: 0.39, ’B-C’: 0.43, ’C-D’: 0.36, ’D-A’: 0.4}
twist  objective 1.745 {’A-B’: 0.43, ’B-C’: 0.48, ’C-D’: 0.41, ’D-A’: 0.42}
```

#### 6.9.4 A damping study

Damping mixes the current position into every barycentre. On ten twisted cycles, single runs from random starts with four damping values: the mean best objective, the mean number of sweeps that still changed the objective, and the runs still moving in their last five sweeps. On these cycles a mild damping changes little, and a strong one ends worse, because every update moves too little to leave the neighbourhood of the start.

```
print("damping  best   changes  still moving")
for d in (0.0, 0.15, 0.3, 0.5):
    best, changes, moving = , , 0
    for seed in range(10):
        s, _ = datasets.[make_cycle](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cycle.html)(
            (30, 40, 30, 40), twist=True, noise=0.05, random_state=seed
        )
        m = CoCross(
            init="random",
            n_init=1,
            damping=d,
            max_iter=25,
            patience=25,
            random_state=seed,
        ).fit(s)
        h = np.array(m.history_)
        best.append(h.min())
        changes.append(int(np.sum(np.abs(np.diff(h)) > 1e-9)))
        moving += int(np.any(np.abs(np.diff(h[-6:])) > 1e-9))
    print(
        f"{d:7.2f}  {np.mean(best):.3f}  {np.mean(changes):7.1f}"
        f"  {moving:12d}"
    )
```

```
damping  best   changes  still moving
   0.00  1.865     11.1             1
   0.15  1.868     10.6             0
   0.30  1.873     11.5             1
   0.50  1.922     15.8             2
```

#### 6.9.5 Local refinement

The refinements run after the sweeps of every fit. The objective never rises with adjacent exchange or sifting; the min-max refinement lowers the largest per-element count (refine.[element_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.element_crossings.html)) and may raise the total a little.

```
print("refine     objective  worst element  time")
for ref in (None, "adjacent", "sifting", "max"):
    t0 = time.perf_counter()
    m = CoCross(refine=ref, random_state=0).fit(twist)
    dt = time.perf_counter() - t0
    ec = refine.[element_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.element_crossings.html)(twist, m.orders_, normalized=True)
    worst = max(float(v.max()) for v in ec.values())
    print(f"{ref!s:9s}  {m.objective_:9.3f}  {worst:13.4f}  {dt:4.2f}")
```

```
refine     objective  worst element  time
None           1.745         0.0930  0.27
adjacent       1.713         0.0917  0.28
sifting        1.701         0.0938  0.29
max            1.709         0.0894  3.83
```

#### 6.9.6 One multilevel step by hand

order.[coarsen](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.coarsen.html) merges runs of consecutive elements of the spectral order into groups and sums the tables over the groups; the coarse schema is co-ordered, and order.[expand_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.expand_orders.html) lists the groups in their coarse order with the members in their fine order. A few sweeps on the full schema would finish the job, as CoCross(multilevel=...) does.

```
start = order.[spectral_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.spectral_orders.html)(chain)
coarse, groups = order.[coarsen](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.coarsen.html)(chain, start, max_size=10)
print(coarse)
cm = CoCross(random_state=0).fit(coarse)
fine = order.[expand_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.expand_orders.html)(cm.orders_, groups, start)
print("contiguity after expanding:", round(contig(fine, ct), 2))
ml = CoCross(multilevel=10, n_init=1, random_state=0).fit(chain)
print("multilevel fit:", round(ml.objective_, 3))
```

```
Schema(sets=[A(10), B(10), C(10), D(10)], relations=[A-B[core], B-C[core], C-D[c ...
contiguity after expanding: 0.22
multilevel fit: 1.367
```

#### 6.9.7 The co-ordered chain

With 160 elements and several thousand links a layered drawing is a tangle, so the chain view lays the three tables out as a staircase of heat maps: each set keeps one order, and the planted blocks run down the diagonal of every table.

```
m = CoCross(random_state=0).fit(chain)
fig = viz.[chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.chain.html)(m, list(chain.sets), title="", figsize=(5.0, 3.6))
```

![Figure 6.25](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch06b_1.png)

Figure 6.25. The chain of four sets co-ordered with the default settings, drawn as a staircase of its three tables.

#### 6.9.8 Convergence with and without damping

```
runs = [
    CoCross(
        init="random",
        n_init=1,
        damping=d,
        max_iter=25,
        patience=25,
        random_state=3,
    ).fit(twist)
    for d in (0.0, 0.3, 0.6)
]
fig = viz.[convergence](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.convergence.html)(
    runs, names=["damping 0", "damping 0.3", "damping 0.6"], title=""
)
fig.set_size_inches(5.0, 2.4)
```

![Figure 6.26](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch06b_2.png)

Figure 6.26. Objective after every sweep on the twisted cycle without damping and with damping 0.3 and 0.6, from the same random start.

#### 6.9.9 What to do next

On a twisted cycle a better optimiser cannot remove the conflict, only move it. Deciding which relation may carry the crossings is a targeted choice: give that relation the context role or a smaller weight (chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008)), and the fit puts the crossings there.

### 6.10 Worked example: keeping the modules of a DSM whole

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch06c_dsm_modules.ipynb)[This example in the gallery, with its notebook and script: `ch06c_dsm_modules.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html)

A design structure matrix (DSM) records which components of a product interact. Engineers look for modules, dense groups of components, and for buses, components linked to almost every module. Crossing minimisation alone tends to interleave the modules. This example measures the breakup, repairs it with cells.[cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html), studies its cell objective and tolerance over several DSMs, applies it to a star, and finishes with the min-max refinement.

The example is the script examples/book/ch06c_dsm_modules.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html) shows it with its outputs and offers it as a notebook.

#### 6.10.1 The data

[make_dsm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_dsm.html) plants four modules among forty components, two buses and three per cent noise, and shuffles the components. The truth gives the planted module of every component (the buses get a label of their own).

```
import numpy as np

from cocross import CoCross, cells, datasets, metrics, refine, viz

s, truth = datasets.[make_dsm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_dsm.html)(random_state=0)
lab = truth["labels"]["component"]
rel = s.relations[0]
print(s, "links:", rel.matrix.nnz // 2, "buses:", truth["buses"])
planted = {"component": truth["orders"]["component"]}
print("planted ratio:", round(metrics.[total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html)(s, planted), 3))
```

```
Schema(sets=[component(40)], relations=[component-component[core]], kind=’pair’) ...
planted ratio: 0.762
```

#### 6.10.2 The breakup

CoCross finds far fewer crossings than the planted order, but only part of every module stays one run. cells.[segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html) cuts the order into cells and cells.[cell_metrics](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cell_metrics.html) measures them.

```
m = CoCross(random_state=0).fit(s)
o = m.orders_["component"]
print("CoCross ratio:", round(m.objective_, 3))
print("contiguity:", round(datasets.[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html)(o, lab), 2))
seg = cells.[segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html)(m, objective="modularity")
cm = cells.[cell_metrics](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cell_metrics.html)(m, seg)
print(
    "cells:",
    cm["n_cells"],
    " modularity:",
    round(cm["modularity"], 3),
    " efficacy:",
    round(cm["grouping_efficacy"], 3),
)
```

```
CoCross ratio: 0.458
contiguity: 0.44
cells: 4  modularity: 0.372  efficacy: 0.376
```

#### 6.10.3 Cell-preserving co-ordering

[cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html) starts from the fitted model and alternates the segmentation, the ordering of whole cells and the ordering inside the cells. Its history has one row per round; round 0 is the start, and a round is accepted only if its crossing objective stays within tolerance (5 per cent by default) of the start.

```
for objective in ("efficacy", "modularity"):
    res = cells.[cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html)(m, objective=objective)
    oc = res.orders_["component"]
    print(
        f"{objective:10s} ratio {res.objective_:.3f}"
        f"  contiguity {datasets.[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html)(oc, lab):.2f}"
        f"  cells {res.cells_[’component’].n_cells}"
        f"  buses {sorted(res.buses_[’component’].tolist())}"
    )
print(res.history_.round(3).to_string())
```

```
efficacy   ratio 0.443  contiguity 0.80  cells 7  buses [17, 33]
modularity ratio 0.446  contiguity 1.00  cells 5  buses [17, 33]
   round  objective  score  n_cells  n_buses  accepted
0      0      0.458  0.575        4        2      True
1      1      0.446  0.587        5        2      True
2      2      0.446  0.587        5        2     False
3      3      0.446  0.587        5        2     False
4      4      0.446  0.587        5        2     False
5      5      0.446  0.587        5        2     False
```

#### 6.10.4 Five DSMs

One DSM can be lucky. Over five seeds, with and without buses, the mean contiguity of CoCross and of the two cell objectives, and the mean crossing ratio.

```
print("buses  order        ratio  contiguity")
for buses in (2, 0):
    acc = {"CoCross": , "efficacy": , "modularity": }
    for seed in range(5):
        sd, td = datasets.[make_dsm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_dsm.html)(random_state=seed, buses=buses)
        ld = td["labels"]["component"]
        md = CoCross(random_state=0).fit(sd)
        acc["CoCross"].append(
            (
                md.objective_,
                datasets.[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html)(md.orders_["component"], ld),
            )
        )
        for objective in ("efficacy", "modularity"):
            r = cells.[cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html)(md, objective=objective)
            acc[objective].append(
                (
                    r.objective_,
                    datasets.[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html)(
                        r.orders_["component"], ld
                    ),
                )
            )
    for k, v in acc.items():
        v = np.array(v)
        print(
            f"{buses:5d}  {k:11s}  {v[:, 0].mean():.3f}"
            f"  {v[:, 1].mean():10.2f}"
        )
```

```
buses  order        ratio  contiguity
    2  CoCross      0.472        0.46
    2  efficacy     0.470        0.68
    2  modularity   0.471        0.81
    0  CoCross      0.274        0.46
    0  efficacy     0.266        0.66
    0  modularity   0.263        0.77
```

#### 6.10.5 The same steps on a star

[cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html) accepts any fitted model. On a noisy star the planted blocks of every set become runs more often, at a tiny cost in crossings.

```
st, tst = datasets.[make_star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_star.html)(
    60, (30, 20, 25), noise=0.1, random_state=0
)
ms = CoCross(random_state=0).fit(st)
rs = cells.[cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html)(ms, objective="modularity", n_cells=4)


def star_contig(orders):
    return np.mean(
        [
            datasets.[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html)(orders[k], tst["labels"][k])
            for k in st.sets
        ]
    )


print(
    "CoCross  ratio",
    round(ms.objective_, 3),
    " contiguity",
    round(star_contig(ms.orders_), 2),
)
print(
    "cohesive ratio",
    round(rs.objective_, 3),
    " contiguity",
    round(star_contig(rs.orders_), 2),
)
```

```
CoCross  ratio 1.529  contiguity 0.73
cohesive ratio 1.512  contiguity 1.0
```

#### 6.10.6 Min-max refinement

On a DSM without buses the most entangled component can often be relieved. refine_orders(objective="max") lowers the largest per-element count while the total stays within two per cent; with buses nothing changes, because a bus is linked to every module.

```
for buses in (0, 2):
    sd, _ = datasets.[make_dsm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_dsm.html)(random_state=1, buses=buses)
    md = CoCross(refine="sifting", random_state=0).fit(sd)
    o2 = refine.[refine_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.refine_orders.html)(sd, md.orders_, objective="max")
    e1 = refine.[element_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.element_crossings.html)(sd, md.orders_, normalized=True)
    e2 = refine.[element_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.element_crossings.html)(sd, o2, normalized=True)
    print(
        f"buses {buses}: worst {e1[’component’].max():.4f}"
        f" -> {e2[’component’].max():.4f},  total"
        f" {metrics.[total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html)(sd, md.orders_):.3f}"
        f" -> {metrics.[total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html)(sd, o2):.3f}"
    )
```

```
buses 0: worst 0.0695 -> 0.0684,  total 0.261 -> 0.262
buses 2: worst 0.2455 -> 0.2455,  total 0.465 -> 0.465
```

#### 6.10.7 The repaired DSM

```
res = cells.[cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html)(m, objective="modularity")
fig = viz.[heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html)(
    res,
    cells=res.cells_["component"],
    labels=False,
    title="",
    figsize=(3.4, 3.4),
)
```

![Figure 6.27](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch06c_1.png)

Figure 6.27. The design structure matrix after the cell-preserving co-ordering with modularity, with the cells framed.

#### 6.10.8 What to do next

The cells of the result are a [Cells](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html) object (chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009)): its table lists the members, the exceptional links and the voids of every module. For a product with several domains (components, functions, teams), put the DSM into a schema with the other tables and segment all sets at once with cohesive_order(on=[...]).

In a nutshell: Co-ordering many tables

- The star algorithm of Pigler, Fogarassy-Vathy and Abonyi orders a central set by the barycentres of all its attribute tables, one vote per table, and every attribute set by the centre; on the tiny star one sweep reaches a fixed point.
- The barycentre minimises a quadratic energy over one set, so a sweep is block-coordinate descent; a breadth-first schedule with a backward pass generalises the star to chains, trees and cycles, damping helps cycles settle, and one-mode and parallel relations simply add their pull.
- The joint spectral start sees the whole schema and is worth many random starts; restarts, adjacent exchange and sifting polish the result; the multilevel scheme coarsens very large sets.
- The fitted model reports orders, positions, crossings, ratios, objective and history; targeted co-ordering decides which tables are core, context or supplementary and which sets are anchored.
- Cell-preserving co-ordering keeps modules whole at almost no cost in crossings, best with modularity as the cell objective, and the min–max refinement relieves the most entangled element.
