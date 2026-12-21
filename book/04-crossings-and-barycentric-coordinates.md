# 4 Crossings and barycentric coordinates

> Chapter 1 used crossings as an informal measure of how readable an order is, and chapter 3 showed which structures tables of linked sets can hold.

Source: https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html

## Chapter 4
Crossings and barycentric coordinates

Chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001) used crossings as an informal measure of how readable an order is, and chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003) showed which structures tables of linked sets can hold. This chapter makes the measure precise and builds the tools that every algorithm of the book uses. After it the reader can count the crossings of any drawing by hand and explain why the package counts them in near-linear time; choose how a crossing of two weighted links should be charged; write the one-sided problem as a linear ordering problem and read its crossing matrix; explain the barycentre of an element as the centre of mass of its neighbours and say when the median is the better summary; derive the barycentre from a quadratic energy and relate it to the Fiedler vector and to correspondence analysis; judge a crossing count against its expectation under random orders; count crossings of one-mode tables, chains, records and uncertain links; and say what is hard about crossing minimisation and what is not. Proofs are collected in chapter [E](https://complexsystemsintelligence.github.io/cocross/book/e-proofs.html#x22-707000E).

### 4.1 When two links cross

A two-layer drawing, introduced in section [1.3](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-90001.3), places the elements of one set on a line in some order and the elements of a second set on a parallel line in another order, and draws every link of the table between them as a straight segment. Whether two segments cross depends only on the relative order of their four ends. Figure [4.1] lists the four situations that two links can be in. If they share a row, they leave from the same point and fan out without crossing; if they share a column, they meet at the same point; if their rows and their columns come in the same order, the segments run side by side. Only when the rows come in one order and the columns in the opposite order do the segments cross, and then exactly once.

![Figure 4.1](https://complexsystemsintelligence.github.io/cocross/book/main_web26x.svg)

Figure 4.1. The four situations of two links in a two-layer drawing. Rows are circles on the upper layer, columns rounded squares on the lower layer. Two links cross only when their rows and their columns come in opposite orders; links that share an end never cross.

Write the table as a matrix W with entries wij, the rows in an order π and the columns in an order σ, and let pπ(i) be the position of row i in π (in hand examples the first element has position 1). A link is a pair (i,j) with wij≠0. Two links (i,j) and (k,l) cross when pπ(i)<pπ(k) and pσ(j)>pσ(l), or the other way round, and the crossing number of the drawing adds a cost for every crossing pair,

| C(π,σ)=∑{(i,j),(k,l)}wijwkl[(pπ(i)−pπ(k))(pσ(j)−pσ(l))<0], | (4.1) |
|---|---|

where the sum runs over unordered pairs of links and the bracket is one when the condition holds and zero otherwise. The product of the signs is negative exactly in the fourth situation of fig. [4.1]; a shared row or a shared column makes it zero. With binary links every crossing costs one and C is the classical crossing number of the drawing; with link values a crossing of two strong links costs more than a crossing of two weak ones, a choice that section [4.3] discusses.

The definition can be checked by hand on the running example. Figure [4.2] shows the table of six machines and seven parts in its planted order, the order in which the two groups of machines face their groups of parts, as a matrix on the left and as a two-layer drawing on the right. Every crossing carries a number. The first group, machines M2, M6 and M4 with parts P4, P2, P7 and P5, produces crossings 1 to 7, because the three machines share their parts only partly; the second group produces crossings 10 to 13; and the exceptional link from M4 to P6, the one link that joins the groups, adds crossings 8 and 9. The total is 13. In the order in which the table was recorded the same 18 links cross 51 times, and the best order of all, found in section [4.4], has 11.

![Figure 4.2](https://complexsystemsintelligence.github.io/cocross/book/main_web27x.svg)

Figure 4.2. The running example in its planted order, as a matrix (left) and as a two-layer drawing (middle) with all crossings numbered. The exceptional link from M4 to P6 is drawn in vermilion. Grouped by the pair of machines whose links cross (right), the crossings add up to the crossing number of the drawing.

The list on the right of fig. [4.2] groups the crossings by the pair of machines whose links take part, and this grouping is more than bookkeeping. Whether a link of M2 crosses a link of M6 depends only on which of the two machines comes first and on the fixed order of the parts, not on where the other machines are. The crossing number of any machine order is therefore a sum of pairwise costs, one for each pair of machines, and this observation turns the problem of ordering one layer into the linear ordering problem of section [4.4]. The same list shows that pairs of machines from different groups contribute nothing at all, except through the exceptional link: the groups are separated in the drawing, and the crossings that remain are those inside each group, which no order can remove entirely.

### 4.2 Counting crossings fast

Counting by looking at every pair of links takes time proportional to the square of the number of links E, which is fine for the 18 links of the running example and hopeless for a table with a hundred thousand. A much faster count follows from a different reading of the drawing. List the links in the order of their rows, and within one row in the order of their columns, and write down the column position of each link. For the planted order of the running example this gives the sequence

1 2 3 1 2 3 4 2 3 4 6 5 6 7 5 6 6 7,

in which the first three entries are the parts of M2, the next four those of M6, and so on. Two links cross exactly when the one that comes earlier in this sequence has the larger column position, because the earlier link has the earlier row. A pair of entries out of order is called an inversion of the sequence, and so the crossing number is the number of inversions of the sequence of column positions (proposition [E.1](https://complexsystemsintelligence.github.io/cocross/book/e-proofs.html#x22-708001r1)). Equal entries are not inversions, which is what links sharing a column require, and links sharing a row never form an inversion because their entries are sorted within the row.

![Figure 4.3](https://complexsystemsintelligence.github.io/cocross/book/main_web28x.svg)

Figure 4.3. Crossings as inversions. The links of the running example in its planted order are listed row by row (machines above the brackets), each by the position of its part. Under every entry is the number of earlier entries that are larger; each such pair is a crossing, and the numbers add up to the crossing number. The arcs show the three inversions of the first link of M4, which runs to P2 and crosses one link of M2 and two links of M6.

Figure [4.3] counts the inversions entry by entry: under every entry stands the number of earlier entries that are larger, and the arcs show the three for the first link of M4. These per-entry counts add up to 13, the number found in fig. [4.2]. Counting inversions is a classical task with an O(Elog ⁡E) solution, the merge step of merge sort: when two sorted halves are merged and an element of the right half is placed while a elements of the left half are still waiting, those a elements are larger and earlier, so a inversions are added. Barth, Mutzel and Jünger turned this idea into the accumulator tree that counts two-layer crossings in O(Elog ⁡n) time for n columns [[33](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@barth:2004)], and their method made the count a routine step of the layered drawing framework of Sugiyama, Tagawa and Toda [[34](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@sugiyama:1981)]. With weighted links each entry carries its weight, and a merge step adds the product of the weight of the placed element and the total weight of the waiting larger ones, which gives the weighted count of ([4.1]).

![Algorithm](https://complexsystemsintelligence.github.io/cocross/book/main_web29x.svg)

Algorithm [4.1] is the version that the package uses. It works bottom-up, block size doubling at every level, and handles all block pairs of one level at once with array operations: one binary search places every element of a right block among the elements of its left block, and one cumulative sum gives the weight of the larger left elements. The cost is O(Elog ⁡2E) array work without a loop in Python, a little more than the accumulator tree in theory and much faster in practice. metrics.[crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html) counts the crossings of a table under given orders, metrics.[weighted_inversions](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.weighted_inversions.html) exposes the inner count, and metrics.[crossings_bruteforce](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings_bruteforce.html) is the quadratic count over all pairs that the tests use as a reference. On the running example:

```
import running_example as rx
from cocross import metrics

W, machines, parts = rx.table()
rows, cols = rx.planted_orders()
print(metrics.[crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html)(W))               # recorded order
print(metrics.[crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html)(W, rows, cols))   # planted order
r, c = metrics.[per_element_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.per_element_crossings.html)(W, rows, cols)
print(" ".join(f"{machines[i]}:{r[i]:.0f}" for i in rows))
print(" ".join(f"{parts[j]}:{c[j]:.0f}" for j in cols))
```

```
51.0
13.0
M2:4 M6:6 M4:6 M3:5 M1:4 M5:1
P4:2 P2:5 P7:5 P5:2 P1:4 P6:5 P3:3
```

The first two lines are the counts of the recorded and the planted order. The last two split the planted count over the elements: [per_element_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.per_element_crossings.html) charges every crossing to both rows and both columns whose links take part, so that each list adds up to twice the crossing number. Machine M4 takes part in 6 crossings, four inside its group and two caused by its exceptional link, and machine M5 in 1, crossing 13 of fig. [4.2].

metrics.[crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html)(matrix, row_order=None, col_order=None, signed=False, weighted=True, row_weights=None, col_weights=None, pair="product")

matrix: array, sparse matrix or DataFrame. row_order, col_order: element indices from first to last (default: the given order). signed: draw negative links to the mirror position of their column (section [4.3]). weighted: False charges every crossing 1 (the same as pair="unit"). row_weights, col_weights: element weights that multiply the links of a row or column. pair: "product", "min", "max" or "unit", the cost of one crossing. Returns the crossing number as a float. metrics.[per_element_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.per_element_crossings.html) takes the same arguments (keyword-only after the orders) and returns one array for the rows and one for the columns, each summing to 2C.

![Figure 4.4](https://complexsystemsintelligence.github.io/cocross/book/figures/ch04_per_element.png)

Figure 4.4. Crossings per element of the running example in the order in which it was recorded (left) and in an optimal order (right). The number next to each machine and part is the number of crossings its links take part in; every crossing is marked by a dot.

Per-element counts locate the elements that make a drawing hard to read. Figure [4.4] writes them next to every element of the running example, once in the recorded order and once in an optimal order. In the recorded order part P6 takes part in 27 crossings and machine M6 in 23: their links run across the whole drawing. In the optimal order the largest count is 6, for machine M6, and the counts of each layer add up to 22 instead of 102. The min–max refinement of chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) lowers the largest of these counts, and the element scores of chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013) compare them with their expectation to flag elements whose links do not fit the order.

![Figure 4.5](https://complexsystemsintelligence.github.io/cocross/book/figures/ch04_timing.png)

Figure 4.5. Time to count the crossings of random weighted tables against the number of links: the package count by sorting and merging (circles) and the count over all pairs of links (squares). Both axes are logarithmic.

The difference between the two ways of counting is large in practice. Figure [4.5] times both on random weighted tables with up to a hundred thousand links. The pairwise count grows with the square of the number of links and needs 45.4 ms for two thousand links, where the inversion count needs 0.91 ms, a factor of about 50; a hundred thousand links take 0.06 s. Since every algorithm of the book evaluates crossings many times, this speed is what makes multi-start, local search and the statistical tests of chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013) affordable.

### 4.3 Weighted and signed crossings

Link values change what a crossing should cost. A count table records how often a machine works on a part, an intensity table how strongly two elements are related, and in both a crossing of two strong links hides more than a crossing of two weak ones. Definition ([4.1]) charges the product wewf of the two link values we and wf, but this is a choice, and three others are natural. Figure [4.6] shows them on two small cases. The product rule charges wewf, the minimum rule min ⁡(we,wf), the maximum rule max ⁡(we,wf), and the unit rule charges every crossing one whatever the values.

![Figure 4.6](https://complexsystemsintelligence.github.io/cocross/book/main_web30x.svg)

Figure 4.6. The cost of one crossing under the four pair rules. Left: a link of value 3 crosses a link of value 1. Right: a link of value 3 crosses a link of value 2. Line width shows the link value.

Each rule answers a different question. The product treats a link of value 3 as three parallel links of value 1, so a crossing of a 3-link with a 2-link counts as the six crossings of their parallel copies; it is the rule that matches the spring energy of section [4.6] and that Çakıroğlu and co-authors studied as the weighted crossing number [[35](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@cakiroglu:2007)], and it is the default of the package. The minimum rule charges what the weaker link loses: a strong link crossed by a weak one is barely disturbed, and the crossing costs the weak value. The maximum rule charges what the stronger link loses and so protects strong links from being crossed at all. The unit rule ignores the values in the count, so that the values still guide the algorithm through the barycentres but the reported quality is the plain crossing number. On the count table of the running example in its planted order the four rules give

```
W, machines, parts = rx.table("counts")
rows, cols = rx.planted_orders()
for rule in metrics.PAIR_RULES:
    c = metrics.[crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html)(W, rows, cols, pair=rule)
    e = metrics.[expected_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.expected_crossings.html)(W, pair=rule)
    print(f"{rule:8s} {c:6.0f} {e:7.1f} {c / e:6.3f}")
```

```
product      94   664.5  0.141
min          26   156.5  0.166
max          47   238.5  0.197
unit         13    58.5  0.222
```

with the crossing count in the first column of numbers, its expectation under random orders (section [4.7]) in the second and their ratio in the third. The raw counts are on different scales, which is why only the ratios can be compared across rules. The product rule gives the smallest ratio here, because the crossings that remain in the planted order are between lighter links than an average pair: under the product rule they cost 7.23 on average, against 11.36 for a crossing under random orders.

![Figure 4.7](https://complexsystemsintelligence.github.io/cocross/book/figures/ch04_pair_orders.png)

Figure 4.7. One table of five rows and six fixed columns with link values 1, 2 and 5 (line width), ordered optimally under each pair rule. Each panel gives the cost of its order under its own rule; the four optimal row orders are all different.

The rule can change the best order, although on tables with clear groups it rarely does. On the running example the optimal order of the machines for the optimal part order is the same under all four rules. Figure [4.7] shows a table on which the rules disagree completely, five rows with 13 links of values 1, 2 and 5 against six columns in a fixed order; each panel shows the row order that is optimal for one rule, found by trying all orders. The product rule puts the rows in the order c a d b e and keeps the two heavy links of value 5, from row a to column 4 and from row b to column 5, free of crossings with each other. The unit rule, blind to the values, prefers c b a e d, which has the fewest crossings, 16, but lets the heavy links cross. Table [4.1] evaluates every one of the four orders under every rule. Each column has its smallest entry in the row of its own optimal order, and the off-diagonal entries show what one gives up by optimising for the wrong rule: the product-optimal order has 21 plain crossings instead of 16.

Table 4.1. The four optimal row orders of fig. [4.7]evaluated under each pair rule. Each column is minimal in the row of the order that is optimal for it.

| row order | product | min | max | unit |
|---|---|---|---|---|
| best for product (c a d b e) | 45 | 21 | 45 | 21 |
| best for min (c a b e d) | 48 | 19 | 41 | 17 |
| best for max (c a e b d) | 51 | 21 | 39 | 18 |
| best for unit (c b a e d) | 71 | 22 | 44 | 16 |

Negative links need a different drawing rather than a different cost. In a signed table a negative entry says that two elements repel each other, for example a part that a machine must never process or a criterion that works against a goal, and a good order puts the ends of such a link far apart, the opposite of what it wants for a positive link. The package handles this with the mirror rule: a negative link (i,j) is drawn from i to the mirror position of j, the position n−1−pσ(j) counted from the other end of the column layer, and is then counted like a positive link. A negative link whose ends are close in the real drawing lands far away in the mirrored one and crosses many links, while a negative link whose ends are far apart lands close and crosses few. Figure [4.8] shows the rule on a three-by-three table with one negative entry, from row r1 to column c3. Counted like a positive link, the negative link would cross both other links that pass under it, and the drawing would have 3 crossings. Drawn to the mirror position of c3, which is the first position, it crosses nothing, and the count is 1: the ends of the repulsive link are as far apart as they can be, and the order is rewarded for it. The option signed=True of every crossing function applies the rule, and chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007) discusses signed tables, their drawings and their pitfalls in detail.

![Figure 4.8](https://complexsystemsintelligence.github.io/cocross/book/main_web31x.svg)

Figure 4.8. The mirror rule for a negative link (dashed). Left: counted like a positive link, the link fromr1to c3would cross both links that pass under it (open dots). Right: the rule draws it to the mirror position ofc3, the first position, where it crosses nothing; one crossing of positive links remains.

### 4.4 The crossing matrix and the linear ordering problem

Fix the order of the columns and look at two rows a and b alone. Whether a link of a crosses a link of b depends only on which of the two rows comes first, as the grouping of fig. [4.2] showed. Write cab for the cost of the crossings between the links of a and the links of b when a is placed before b. Placing a first, a link (a,j) crosses a link (b,l) when j comes after l, so

| cab=∑j∑lwajwbl[pσ(j)>pσ(l)], | (4.2) |
|---|---|

and placing b first costs cba, the same sum with the inequality reversed. The pairs with j=l appear in neither sum, so cab+cba is the product of the row sums of a and b minus their shared weight. The matrix C=[cab] of all these costs is the crossing matrix of the free layer, and the crossing number of any row order π is the sum of the costs of the pairs in the order in which π puts them,

| C(π)=∑a,b:pπ(a)<pπ(b)cab. | (4.3) |
|---|---|

Finding the order that minimises a sum of this kind is the linear ordering problem, one of the classical problems of combinatorial optimisation [[36](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@marti:2011)]. In matrix terms: reordering the rows and columns of C by π and adding the entries above the diagonal gives C(π), so the best order is the one that moves the small entries above the diagonal and the large ones below it.

![Figure 4.9](https://complexsystemsintelligence.github.io/cocross/book/main_web32x.svg)

Figure 4.9. The crossing matrix of four free rows against seven fixed columns. (a) The table, with the barycentre of every row. (b) Rowsuand xalone: placing ufirst costs two crossings, placing xfirst three. (c) The crossing matrix: entrycabis the cost of placing row abefore row b; the smaller entry of every pair is circled. (d) The preferences: an arrow fromato bmeans that awants to come before b, labelled with the two costs. The vermilion arrows form a cycle, so no order can follow every preference.

Figure [4.9] works through a small case by hand. Four rows u, v, x and y have their links among seven columns in a fixed order (panel a). Panel (b) draws rows u and x alone in both orders: with u first, the link from u to column 7 crosses both links of x, which gives cux=2; with x first, the links of x to columns 3 and 4 cross the links of u to columns 2 and 3 three times, which gives cxu=3, while the shared column 3 contributes nothing in either order. Repeating this for all six pairs fills the crossing matrix of panel (c). Every pair has a preferred order, the one with the smaller of its two entries, circled in the matrix and drawn as an arrow in panel (d). Row v is easy: every other row wants to come before it. The other three are not: u wants to precede x, x wants to precede y, and y wants to precede u. This cycle of preferences is what makes the linear ordering problem hard. Adding the smaller entry of every pair gives a lower bound of 14 crossings that no order can beat, and because of the cycle no order reaches it; the best orders pay one crossing more, 15, by giving up one preference of the cycle, each of which is worth exactly one crossing here. There are 3 such orders, u x y v; x y u v; y u x v, one for each preference of the cycle that is given up. Sorting the rows by their barycentres (panel a) gives y x u v, which breaks two preferences and pays 16; section [4.5] explains why.

The package computes the crossing matrix and solves the linear ordering problem exactly for small sets:

```
import numpy as np
from cocross import exact

W = np.array([[0, 1, 1, 0, 0, 0, 1],    # u
              [0, 0, 1, 0, 1, 1, 1],    # v
              [0, 0, 1, 1, 0, 0, 0],    # x
              [1, 0, 0, 1, 1, 0, 0]])   # y
cols = np.arange(7)                     # columns 1..7, fixed
C = exact.[crossing_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.crossing_matrix.html)(W, cols)
np.fill_diagonal(C, 0)                  # the diagonal is not used
print(C.astype(int))
print(exact.[one_sided_exact](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.one_sided_exact.html)(W, cols))   # x y u v, 15 crossings
print(exact.[solve_lop](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.solve_lop.html)(C))               # order, cost, proved optimal
```

```
[[0 3 2 5]
 [7 0 6 9]
 [3 1 0 2]
 [4 2 3 0]]
, 15.0)
, 15.0, True)
```

The matrix is that of panel (c). [one_sided_exact](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.one_sided_exact.html) builds the crossing matrix of a table for a fixed order of the other layer and solves the linear ordering problem as a mixed-integer program; [solve_lop](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.solve_lop.html) solves it for any cost matrix and also reports whether optimality was proved within its time limit. Both found the optimal order x,y,u,v, which gives up the preference of u over x.

exact.[crossing_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.crossing_matrix.html)(matrix, fixed_order, side="row", signed=False)

matrix: the table. fixed_order: order of the fixed layer. side: "row" when the rows are free, "col" when the columns are. Returns the square matrix C with cab the crossing cost of placing a before b (product rule); the diagonal is not used. exact.[one_sided_exact](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.one_sided_exact.html)(matrix, fixed_order, side="row", signed=False, time_limit=60.0, return_status=False) returns the optimal order of the free side and its crossings (and whether optimality was proved); exact.[solve_lop](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.solve_lop.html)(cost, time_limit=60.0) returns order, cost and the proof flag for any cost matrix; exact.[order_cost](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.order_cost.html)(order, cost) evaluates ([4.3]).

![Figure 4.10](https://complexsystemsintelligence.github.io/cocross/book/figures/ch04_cmatrix.png)

Figure 4.10. Crossing matrices with the parts in their optimal order. Left and middle: the six machines of the running example in the recorded order and in the optimal order; the crossing number is the sum of the entries above the diagonal. Right: a table of sixteen rows in three noisy blocks; the shade is the net cost of placing the row of an entry before its column, blue where that is cheaper. In the optimal order every entry above the diagonal is blue or white.

Figure [4.10] shows what a solved linear ordering problem looks like. The left and middle panels are the crossing matrix of the six machines of the running example, with the parts fixed in their optimal order. In the recorded machine order the entries above the diagonal add up to 70, in the optimal order to 11: the large entries have moved below the diagonal, and above it remain the small costs of the pairs inside each group, such as c=3 for M2 before M6 against 6 the other way round. The right panel shows the same structure for a table of sixteen rows in three noisy blocks, drawn as the net matrix cab−cba, which is negative (blue) when a should come first. In the optimal order not one of the 120 entries above the diagonal is positive: every pairwise preference is followed, the order costs 1016, and that equals the lower bound ∑ ⁡a<b min ⁡(cab,cba)=1016. Tables with clear groups often behave like this, without cycles among the preferences; the hard instances are those with weak or overlapping structure, where cycles like the one in fig. [4.9] abound.

The linear ordering view has three consequences that the rest of the book uses. First, it gives exact solutions for small free layers. Jünger and Mutzel solved the one-sided problem in this form by branch and cut, concluded that with one layer fixed heuristics are not needed at the sizes they tested, and found that for two free layers the iterated barycentre method was the heuristic of choice among those they compared with the optima [[37](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@junger:1997)]; the exact solver of Jünger, Jünger and Mutzel for the PACE 2024 challenge on one-sided crossing minimisation also starts from this formulation [[38](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@junger:2024)]. Second, it supplies the lower bound ∑ ⁡min ⁡(cab,cba), which tells how far any order can be from the optimum without knowing the optimum. Third, it connects crossing minimisation to rank aggregation. The Kemeny consensus of several rankings minimises the number of pairwise disagreements with them, which is again a linear ordering problem whose costs count, for every pair, the rankings that put it the other way round; Biedl, Brandenburg and Deng studied crossing minimisation for sets of permutations and its close relation to Kemeny aggregation [[39](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@biedl:2006)], and chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010) uses this relation to read co-ordered tables as consensus rankings.

### 4.5 Barycentric coordinates

Exact solutions are out of reach for large layers, and the method that every chapter of this book relies on instead is the barycentre heuristic of Sugiyama, Tagawa and Toda [[34](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@sugiyama:1981)]: place every free element at the average position of its neighbours on the fixed layer and sort. Section [1.7](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-130001.7) introduced it as the balance point of a ruler and carried out one sweep on the running example. The idea is more than a recipe: sorting by the barycentre removes crossings for a reason that also shows when it goes wrong, and the barycentre minimises an energy that carries over from one table to a whole schema.

Recall the definitions of section [1.7](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-130001.7). The fixed layer has its elements at the scaled positions xj=pσ(j)∕(n−1), with positions counted from 0, so that the first element sits at 0 and the last at 1. A free element i linked to some of them with link values wij has the barycentre, or barycentric coordinate,

| bi=∑jwijxj∑jwij, | (4.4) |
|---|---|

the centre of mass of masses wij placed at the coordinates xj of its neighbours on a weightless rod. The barycentre lies on the same line as the fixed layer, so it can be compared with the positions of the fixed elements and with the barycentres of the other free elements. Any increasing affine rescaling of the positions gives the same sort, and the hand examples of this section therefore use the positions 1,…,n directly.

Figure [4.11] draws this for machine M4 of the running example with the parts in their planted order. M4 works on P2, P7, P5 and P6, at positions 2, 3, 4 and 6. With binary links all four masses are equal and the rod balances at their mean, 3.75. With the counts of the count table as masses, 2, 3, 4 and 1, the heavy link to P5 and the light exceptional link to P6 move the balance point to 3.5. The barycentre therefore summarises where an element belongs on the fixed layer, and the link values say how much each neighbour has to say about it.

![Figure 4.11](https://complexsystemsintelligence.github.io/cocross/book/main_web33x.svg)

Figure 4.11. The barycentre as a centre of mass. The parts of the running example lie on a rod at their positions in the planted order, and machine M4 hangs a mass at each of its four parts. With binary links (top) all masses are equal and the rod balances at the mean position; with the counts as masses (bottom) the heavy link to P5 pulls the balance point to the right of the light one to P6, and the rod balances at the weighted mean.

![Figure 4.12](https://complexsystemsintelligence.github.io/cocross/book/figures/ch04_bary_running.png)

Figure 4.12. Barycentres of the six machines of the running example with the parts in their planted order. Every machine has a line; its parts are dots whose size is the count of the link; the vertical bar is the barycentre with binary links and the triangle the barycentre with the counts. The numbers on the right are the two barycentres.

Figure [4.12] does the same for all six machines. Every machine has a line on which its parts appear as dots, sized by the count; the bar marks the binary barycentre and the triangle the weighted one. The machines of the first group have their barycentres between 1.82 and 3.75, those of the second between 5.5 and 6.71, and so the barycentres alone separate the groups. Within the groups they also decide the order: sorting the machines by their binary barycentres gives M2 M6 M4 M1 M3 M5, which differs from the planted order by the swap of M3 and M1 and has 11 crossings instead of 13. One half-step of the barycentre heuristic thus reaches the optimal crossing number from the planted order. With the counts the order is M2 M6 M4 M1 M3 M5 too, and the weighted crossings fall from 94 to 86.

Why should sorting by barycentres remove crossings? Take two free elements a and b and compare the cost of the two orders, cab−cba, with the difference of their barycentres. From ([4.2]), every pair of a neighbour j of a and a neighbour l of b adds wajwbl to cab when j comes after l and to cba when it comes before, so

| cab−cba=∑j∑lwajwblsign⁡(xj−xl),dadb(ba−bb)=∑j∑lwajwbl(xj−xl), | (4.5) |
|---|---|

where da=∑ ⁡jwaj is the weighted degree of a (proposition [E.3](https://complexsystemsintelligence.github.io/cocross/book/e-proofs.html#x22-709002r3)). Both sums run over the same pairs of neighbours. The crossings look only at the sign of each difference of positions, the barycentres also at its size. Placing a first is right when the left sum is negative, and sorting by barycentres places a first when the right sum is negative. The two agree whenever all differences have the same sign, that is, when the neighbours of a all lie on one side of those of b; then one order has no crossings between the two elements and the barycentres find it. They also agree for elements with a single link each, so the barycentre heuristic is exact when every free element has degree one. They can disagree when the neighbours interleave and one difference is much larger than the others.

![Figure 4.13](https://complexsystemsintelligence.github.io/cocross/book/main_web34x.svg)

Figure 4.13. Signs against sizes. Elementais linked to columns 1, 2 and 7, elementbto column 3. With afirst one crossing remains, with bfirst two. The table lists the differences of positions for every pair of neighbours: the crossings follow the sum of their signs, which favoursafirst, the barycentres follow the sum of their values, which the far link to column 7 tips in favour ofb.

Figure [4.13] shows the smallest such case. Element a is linked to columns 1, 2 and 7, element b to column 3. With a first, only the link from a to column 7 crosses the link of b; with b first, the link of b crosses the links of a to columns 1 and 2. So cab=1 and cba=2, and a should come first. The table on the right lists the three differences of positions: two are negative and one positive, which is what the crossings count, but the positive one is large, and it tips the sum of the values to +1. The barycentre of a is 3.33, that of b is 3, and sorting by barycentres puts b first, at a cost of 2 crossings instead of 1. A single far link pulls the average of a further than the crossings justify. The same mechanism explains the suboptimal barycentre order of fig. [4.9], where the link of u to column 7 pushes u behind x and y.

The remedy for outliers is the median. Instead of the mean of the neighbours’ positions, take their median, the position with half of the neighbours on each side (with link values: half of the total weight on each side). Moving a single neighbour, however far, shifts the median at most to the next neighbour. Figure [4.14] shows the difference on an element with neighbours at positions 1, 2, 2 and 3 and one outlier at 7: the outlier moves the barycentre from 2 to 3 and leaves the median at 2. In fig. [4.13] the median of a is 2, smaller than the 3 of b, and the median order puts a first, which is optimal.

![Figure 4.14](https://complexsystemsintelligence.github.io/cocross/book/main_web35x.svg)

Figure 4.14. Barycentre and median of an element with neighbours at positions 1, 2, 2 and 3. One more neighbour far away at position 7 (top) moves the barycentre (triangle) by one position and leaves the median (bar) where it was.

seriate.[one_sided](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.one_sided.html)(matrix, fixed_order, method="barycenter", *, side="row", weighting=None, signed=False, random_state=None, **method_kw)

Orders the free side of a table against a fixed order of the other side. method: "barycenter", "median", or one of the other one-sided methods of chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005) ("exact" solves the linear ordering problem). side: "row" when the rows are free. weighting: a transform of the link values used only for ordering. signed: apply the mirror rule. Returns the order of the free side. For a whole schema, order.[set_pull](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.set_pull.html)(schema, name, x, relation_weighting="equal_mass") returns the numerator and the denominator of ([4.7]) for every element of set name, given scaled coordinates x of all sets.

The two rules have complementary strengths, and both are approximations. Eades and Wormald proved that the median rule never produces more than three times the optimal number of crossings of the one-sided problem, while the barycentre rule can be worse than the optimum by a factor that grows with the square root of the number of elements [[40](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@eades:1994)]. On typical tables the picture is the reverse. In 300 random tables of eight free rows and ten fixed columns, sorting by barycentres found an optimal order in 54% of the cases and was on average 1.2% above the optimum, at worst 12%; the median rule found the optimum in 7% of the cases and was on average 7.5% above it, at worst 33%. The median loses information through ties, because many elements of a small table share the same median, and through its blindness to everything but the middle neighbour. The barycentre uses all links and pays for it only when a few far links pull an element out of its group. This is why the package uses barycentres by default, offers the median as an option (method="median" in seriate.[one_sided](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.one_sided.html) and seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)), and repairs the remaining mistakes by local search (chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005)).

### 4.6 An energy for every schema

The barycentre has a second derivation, and it is the one that carries over from a single table to a whole schema. Imagine every link as a spring of rest length zero between its two ends, with stiffness equal to the link value. Figure [4.15] draws this for machine M4: the parts are fixed on the lower layer, M4 can slide along the upper layer, and its four springs pull it towards its parts. A spring of rest length zero between points at horizontal distance d and vertical distance h stores the energy 12w(d2+h2), and the vertical part is the same for every placement. The element comes to rest where the horizontal pulls wij(xj−xi) cancel, which is exactly its barycentre.

![Figure 4.15](https://complexsystemsintelligence.github.io/cocross/book/main_web36x.svg)

Figure 4.15. Links as springs. Machine M4 slides on the upper layer and is held by springs of rest length zero to its four parts, with stiffness equal to the count of the link (line width). The springs pull it to the point where their horizontal pulls cancel, the weighted barycentre of its parts.

Adding the springs of all links of all relations gives the energy of a placement. A placement x assigns a coordinate xu to every element u of every set, each spring contributes its stiffness times the squared horizontal distance of its ends, and the weight λm of a relation scales all springs of its table, so that

| E(x)=∑mλm∑(u,v)∈Rmwuv(xu−xv)2, | (4.6) |
|---|---|

where the outer sum runs over the relations Rm of the schema and the inner one over their links. The energy is small when linked elements sit close to each other, and an order with few crossings is of this kind: every block of rows faces its block of columns. Holding all coordinates but xu fixed, the energy is a parabola in xu, and setting its derivative to zero gives

| ∂E∂xu=2∑mλm∑vwuv(xu−xv)=0⟹xu=∑mλm∑vwuvxv∑mλm∑vwuv, | (4.7) |
|---|---|

the weighted average of the coordinates of all neighbours of u over all relations in which u takes part (proposition [E.5](https://complexsystemsintelligence.github.io/cocross/book/e-proofs.html#x22-711001r5)). With one relation this is ([4.4]); with several it is the barycentre over all tables that share the set of u, each table weighted by λm.

![Figure 4.16](https://complexsystemsintelligence.github.io/cocross/book/figures/ch04_energy_curves.png)

Figure 4.16. The energy of the links of machine M4 as a function of its coordinate, with all parts fixed in the planted order (dotted lines mark the four parts of M4). Left: the sum of squared distances, a parabola whose minimum (dot) is the barycentre. Right: the sum of absolute distances, a broken line whose minimum (thick segment) is the median. Dashed: binary links; solid: counts as weights.

Figure [4.16] plots this parabola for M4, whose parts sit at P2 (2), P7 (3), P5 (4), P6 (6) in the planted order. The left panel is the squared energy of the links of M4 as a function of its coordinate, dashed for binary links and solid with the counts; the minima are the barycentres 3.75 and 3.5. The right panel replaces squared distances by absolute ones. The sum ∑ ⁡vwuv|xu−xv| is a broken line whose slope changes at every neighbour, and it is smallest at the median: between 3 and 4 with binary links, where it is flat, so that every point of the segment is a median. The two summaries are therefore the minimisers of two energies, squared and absolute distances, and the robustness of the median is the familiar robustness of absolute against squared errors.

Moving every element of one set to its barycentre at once minimises the energy over the coordinates of that set with all other sets fixed, because in a two-mode relation the elements of one set are not linked to each other and their updates do not interact. Sweeping the sets in turn is therefore block coordinate descent on ([4.6]), the Gauss–Seidel method. This is the sense in which the star algorithm of chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) and all its generalisations to chains, trees and cycles are one algorithm: a star, a chain and a cycle differ only in which terms appear in the energy and in the order in which the sets are visited. A one-mode relation puts elements of one set on both ends of a spring; its update then uses the current coordinates of the other elements of the same set, a Jacobi step rather than an exact minimisation over the set.

![Figure 4.17](https://complexsystemsintelligence.github.io/cocross/book/figures/ch04_ra.png)

Figure 4.17. Iterated barycentres on a noise-free banded table of twenty rows and twenty-six columns, started from random column coordinates; one line per row, coloured by its planted position along the band. Left: plain averaging pulls all coordinates together towards the trivial minimum of the energy. Right: centring and scaling after every half-step (reciprocal averaging) keeps them apart, and they converge to coordinates that recover the planted order of the rows.

The energy has a flaw that every practical method must deal with: it is smallest when all coordinates are equal, because then no spring is stretched. Figure [4.17] shows what happens when barycentres are iterated without any precaution, on a banded table whose rows have a natural order along the band. In the left panel each half-step replaces the row coordinates by the averages of their columns and the column coordinates by the averages of their rows. Averages of averages contract, and after 25 iterations the spread of the row coordinates has shrunk from 0.247 to 0.0135; continued, all coordinates collapse to one value. Two remedies keep the coordinates apart. The first, used by the barycentre heuristic, replaces the coordinates of the updated set by their ranks scaled to [0,1] after every step. This keeps the elements spread out but is a projection that the energy does not see, so the energy is no longer guaranteed to fall from sweep to sweep, and the package therefore monitors the crossings themselves and keeps the best orders seen. The second remedy centres the coordinates to mean zero and scales them to unit spread after every half-step. This is reciprocal averaging, the iterative form of correspondence analysis [[41](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@hill:1973)], and the right panel shows its coordinates converging: the rows end up in exactly their planted order along the band (Kendall distance 0), the order that seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(W, "ra") computes directly from the first correspondence axis.

What reciprocal averaging converges to can be written down. Minimising the energy subject to a centring and a scaling constraint, min ⁡E(x) subject to ∑ ⁡uduxu=0 and ∑ ⁡uduxu2=1 with du the weighted degree of element u, is a generalised eigenvalue problem,

| Lf=λDf,L=D−A, | (4.8) |
|---|---|

where A is the matrix of the spring stiffnesses of the whole schema, the structured block matrix of chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003) with each relation scaled by λm, D is the diagonal matrix of the weighted degrees and L the Laplacian. The smallest eigenvalue is zero with a constant eigenvector, the collapsed placement, which the centring constraint excludes; the solution is the eigenvector of the second smallest eigenvalue, the degree-normalised Fiedler vector [[42](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@fiedler:1973)] (proposition [E.7](https://complexsystemsintelligence.github.io/cocross/book/e-proofs.html#x22-712001r7)). For a single two-mode table it gives the first axis of correspondence analysis, and sorting it is a close relative of the spectral seriation of Atkins, Boman and Hendrickson, which sorts the Fiedler vector of a similarity matrix of one set [[24](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@atkins:1998)]. For a schema it places the elements of all sets on one line at once.

![Figure 4.18](https://complexsystemsintelligence.github.io/cocross/book/figures/ch04_fiedler.png)

Figure 4.18. The spectral relaxation of a noisy table with three blocks of rows and columns (colours). Left: the Fiedler coordinates of all rows and columns on one line; the blocks occupy separate intervals. Right: the position of every row when the rows are sorted by their Fiedler coordinates against its position after barycentre sweeps.

Figure [4.18] shows the relaxation on a noisy block table. In the left panel the rows and the columns of the three blocks have their Fiedler coordinates on one common line, and each block occupies its own interval on both sets: the continuous relaxation already sees the groups. The right panel compares the row order obtained by sorting the Fiedler vector with the order found by barycentre sweeps from several starts. The two agree on the groups and differ only by small moves inside them; the crossing ratios are 0.394 for the sorted Fiedler vector and 0.392 after the sweeps, against 0.997 for random orders. On the running example the sorted Fiedler vector alone has 11 crossings, the optimum. This is why the package starts its sweeps from the sorted Fiedler vector of the whole schema (order.[spectral_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.spectral_orders.html)), and why chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) can treat the spectral start, the sweeps and the refinement as three stages of minimising one energy.

The energy view also explains how the extensions of later chapters enter the algorithm. A relation weight λm makes the springs of one table stiffer, a context coupling softens them, and a supplementary relation has no springs at all. An anchor adds a spring from an element to a fixed target coordinate (chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008)), and a negative link becomes a spring to the mirror position (chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007)). What changes from one schema to another is only which springs exist and in which order the sets are updated.

### 4.7 How many crossings to expect

A crossing number means little on its own. The running example has 11 crossings in its best order, a table of thirty rows and forty columns may have thousands in its best order, and both may be well ordered. What makes a count small or large is a comparison with the count that orders carrying no information would give. Let both layers be ordered uniformly at random and independently, and take two links e=(i,j) and f=(k,l) that share neither a row nor a column. Figure [4.19] lists the four equally likely arrangements of their ends: i before or after k, and j before or after l. In two of them the orders agree and the links do not cross; in the other two they disagree and the links cross. Two disjoint links therefore cross with probability one half, whatever the size of the table, and links that share an end never cross.

![Figure 4.19](https://complexsystemsintelligence.github.io/cocross/book/main_web37x.svg)

Figure 4.19. Two links(i,j)and(k,l)without a shared end under random orders of both layers. The four arrangements of their ends are equally likely, and in two of them the links cross.

Linearity of expectation turns this into a closed form. Summing the probability one half times the cost wewf over all pairs of disjoint links, and counting those pairs by inclusion and exclusion, gives

| 𝔼[C]=12∑{e,f}disjointwewf=14(S2−∑iri2−∑jsj2+∑i,jwij2), | (4.9) |
|---|---|

with S the total link weight and ri, sj the row and column sums (proposition [E.8](https://complexsystemsintelligence.github.io/cocross/book/e-proofs.html#x22-713001r8)). In the second form S2 counts all ordered pairs of links, ∑ ⁡iri2 the pairs that share a row, ∑ ⁡jsj2 those that share a column, and the pairs of a link with itself, subtracted in both, are added back once; halving turns ordered into unordered pairs, and the probability one half gives the second factor of one half. For the running example S=18, ∑ ⁡iri2=58, ∑ ⁡jsj2=50 and ∑ ⁡wij2=18, so 𝔼[C]=58.5. The formula needs one pass over the links; metrics.[expected_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.expected_crossings.html) evaluates it, with the same pair argument as [crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html), and for the minimum and maximum rules it uses the analogous closed forms obtained from the sorted link values.

![Figure 4.20](https://complexsystemsintelligence.github.io/cocross/book/figures/ch04_null.png)

Figure 4.20. Crossings under random orders. Left: the crossing numbers of the running example for 20000 pairs of random orders, with the closed-form expectation (solid line) and the recorded, planted and optimal orders (dashed). Right: crossings of a thirty-by-forty count table with four noisy blocks for 4000 random order pairs, divided by the expectation, and the ratio of the table after ordering.

Figure [4.20] checks the formula and shows the spread around it. The left panel is the distribution of the crossing number of the running example over 20000 pairs of random orders. Its mean is 58.56, against the closed form 58.5, and its standard deviation 10.7. The recorded order, with 51 crossings, lies in the bulk of the distribution: it is a typical random order, and nothing in it helps the reader. The planted order with 13 crossings matches the smallest value seen in all the samples, reached by 0.01% of them, and no random order came down to the optimal 11. The right panel does the same for a table of thirty rows and forty columns with count values. The closed form, 143216, and the mean of the samples, 143219, agree to within 0.002%, the spread is narrow, 5.1% of the mean, and the ordered table at 0.196 times the expectation is far outside anything chance produces.

The ratio of the observed crossings to their expectation,

| ρ(π,σ)=C(π,σ)𝔼[C], | (4.10) |
|---|---|

is the crossing ratio that metrics.[crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html) returns and that the package reports for every relation. It is free of the scale of the link values and of the size of the table: a ratio near one means that the orders show no more structure than random orders would, a ratio near zero a clean block or band structure. The running example has a ratio of 0.872 in its recorded order, 0.222 in the planted order and 0.188 in the optimal one. Because the ratios of different relations are comparable, the objective of co-ordering adds them, each multiplied by the weight of its relation,

| F({πA})=∑mλmCm(πAm,πBm)𝔼[Cm], | (4.11) |
|---|---|

where relation m links the sets Am and Bm; metrics.[total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html) evaluates it, and normalized=False adds the raw crossing numbers instead.

metrics.[expected_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.expected_crossings.html)(matrix, weighted=True, pair="product")

Closed-form expectation ([4.9]) of the crossings under independent uniform random orders of both sides, for any pair rule. metrics.[crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html)(matrix, row_order=None, col_order=None, signed=False, weighted=True, row_weights=None, col_weights=None, pair="product") returns C∕𝔼[C] with the arguments of [crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html). metrics.[total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html)(schema, orders, normalized=True, include="active", element_weights=False) returns ([4.11]); include="all" also counts supplementary relations, and element_weights=True multiplies every link by the weights of its two elements.

![Figure 4.21](https://complexsystemsintelligence.github.io/cocross/book/figures/ch04_ratio_size.png)

Figure 4.21. Crossing ratio after ordering against the size of the table, for random tables (circles) and for tables with four noisy blocks (squares); mean of three tables per size. Random orders have ratio one (dotted line).

A ratio must still be read against what ordering alone achieves, because any order found by an algorithm is chosen to have few crossings, even on a table without structure. Figure [4.21] plots the ratio after barycentre ordering against the size of the table for random tables and for tables with planted blocks. A random table of 8 rows ordered by the algorithm has a ratio of 0.15, because with few links there is always an order that avoids most crossings; at 120 rows the ratio of a random table rises to 0.8. The block tables stay well below, from 0.1 to 0.4. A small ratio on a small table is therefore weak evidence of structure, and the honest comparison is with random tables of the same size and density, which is what the permutation tests of chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013) do.

For a one-mode table the formula is only an approximation. Its rows and columns are the same elements in the same random order, so the two orders are not independent, and a link and its mirror image always cross (section [4.8]). For the five-element table of fig. [4.22] the closed form gives 16.5, while the mean over all orders, enumerated exhaustively, is 21; proposition [E.9](https://complexsystemsintelligence.github.io/cocross/book/e-proofs.html#x22-713002r9) gives the exact expectation. The package uses the closed form for every relation nonetheless, because the expectation serves to put relations on a common scale, not to test them.

### 4.8 Crossings beyond two layers

The two-layer crossing is the building block, and six other kinds of crossing have a meaning in linked tables: the crossings of one-mode tables, of a whole schema, of paths through a chain and of records with more than two parts, the expected crossings of uncertain links, and the crossings between two orders of one set.

A one-mode table relates a set to itself, like the design structure matrix of a product or the co-occurrence of characters in a novel, and it is drawn with the same order on both layers. Figure [4.22] draws a five-element table this way. Each symmetric pair of entries becomes two links, from a above to b below and from b above to a below, and these two always cross, whatever the order. The vermilion dots mark these mirror crossings: there are 5 of them, one per pair of linked elements, and no order removes them. The other crossings come in mirror pairs as well, because the drawing is symmetric under exchanging the two layers, so the crossing number of a symmetric one-mode table without links on its diagonal is the number of its linked pairs plus an even number (proposition [E.10](https://complexsystemsintelligence.github.io/cocross/book/e-proofs.html#x22-714001r10)). In the order a,b,c,d,e the table has 9 crossings, the minimum over all orders, reached by 4 of them; the worst order has 31. The package counts a one-mode relation with the same order on both layers (metrics.[relation_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.relation_crossings.html)), and its blocks then fall on the diagonal of the heat map.

![Figure 4.22](https://complexsystemsintelligence.github.io/cocross/book/main_web38x.svg)

Figure 4.22. A one-mode table of five elements (left) drawn with the same order on both layers (right). Every pair of linked elements gives two links, which always cross (vermilion dots); the remaining crossings (dark dots) come in mirror pairs.

A schema has one order for every set and one crossing number for every relation, and its quality is the weighted sum ([4.11]) of the crossing ratios. The package evaluates the parts and the whole with [relation_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.relation_crossings.html) and [total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html). On the chain of the running example, operators–machines–parts–materials, co-ordered with [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html):

```
from cocross import CoCross

s = rx.chain_schema()                   # a chain of four sets
orders = CoCross(random_state=0).fit(s).orders_
for r in s.relations:
    print(r.name, metrics.[relation_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.relation_crossings.html)(r, orders))
path = ["operators", "machines", "parts", "materials"]
print(metrics.[path_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.path_crossings.html)(s, orders, path))
print(round(metrics.[total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html)(s, orders), 3))
```

```
uses 13.0
runs 3.0
madeof 0.0
87.0
0.416
```

The machine–part table has 13 crossings here rather than its optimal 11, because the machine order must also suit the operators and the part order the materials; the sum of the three ratios, the objective of the chain, is 0.416. The fifth line is a different kind of count, explained next.

In a chain of tables an element of the first set reaches the last one through paths, such as an operator through the machines that the operator runs to the parts they make and on to the materials. Drawn across all layers, every path is a polyline, and two paths cross wherever their segments cross. The path crossing number counts these crossings over all gaps, and it differs from the sum of the relation crossings because a link that carries many paths counts once for every path. Figure [4.23] shows the smallest example. Between the first two layers the links a1b2 and a2b1 cross once; but b1 has two links to the third layer, so the link a2b1 carries two paths, and the one crossing of the relation becomes 2 crossings of paths. Swapping a1 and a2 removes both. The path crossings of the chain above, 87, are far more than the 16 relation crossings because many paths share every crossed link. They are the quantity that storyline and Sankey layouts minimise [[43](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@tanahashi:2012), [44](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@gronemann:2016), [45](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@zarate:2018)], and metrics.[path_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.path_crossings.html)(schema, orders, path) counts them.

![Figure 4.23](https://complexsystemsintelligence.github.io/cocross/book/main_web39x.svg)

Figure 4.23. Relation crossings and path crossings in a chain of three sets. Left: one crossing between the first two layers, but the thick link carries two paths (toc1and to c2), so two paths cross there. Right: swappinga1and a2removes the crossing of the relation and both crossings of paths.

Records with more than two parts, such as an event with its case, activity and resource, are hyperedges. Drawn as polylines across ordered axes, as in categorical parallel coordinates and Parallel Sets [[46](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@kosara:2006)], two records cross between two neighbouring axes when they swap order there. Figure [4.24] draws four events of a small process across three axes. In the given orders of the axes the polylines cross 3 times between cases and activities and 3 times between activities and resources; with the activities in the order check receive ship and the resources in the order Ann Cyd Bob, 1 crossing remains. Between two axes the crossings of the polylines equal the weighted crossings of the contingency table of the two columns, because records with the same pair of values never cross and two crossing records count with the product of their weights. metrics.[hyperedge_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.hyperedge_crossings.html) counts them per gap or in total:

```
import pandas as pd

rec = pd.DataFrame({"case":     [0, 1, 2, 3],
                    "activity": [1, 0, 2, 0],    # receive, check, ship
                    "resource": [0, 2, 1, 1]})   # Ann, Bob, Cyd
orders = {"case": np.arange(4), "activity": np.arange(3),
          "resource": np.arange(3)}
print(metrics.[hyperedge_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.hyperedge_crossings.html)(rec, orders, per_gap=True))
orders = {"case": np.arange(4), "activity": np.array([1, 0, 2]),
          "resource": np.array([0, 2, 1])}
print(metrics.[hyperedge_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.hyperedge_crossings.html)(rec, orders))
```

```
{(’case’, ’activity’): 3.0, (’activity’, ’resource’): 3.0}
1.0
```

context.[records_schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.records_schema.html) turns a table of records into a chain of contingency tables between neighbouring axes, so that co-ordering the chain orders the values on every axis to keep the polylines apart (chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008)).

![Figure 4.24](https://complexsystemsintelligence.github.io/cocross/book/main_web40x.svg)

Figure 4.24. Four events (case, activity, resource) as polylines across three axes. Left: with the activities and resources in their given orders the polylines cross 6 times. Right: reordering the activities and the resources leaves one crossing, between the cases c3 and c4, which no order of the activities can avoid while the cases keep their order.

When a link exists only with a probability, as a link predicted by a model or observed with error, the crossing number of given orders becomes a random variable. If link e is present with probability pe, independently of the others, its expectation is

| 𝔼[C(π,σ)]=∑{e,f}pepfwewf[eand fcross], | (4.12) |
|---|---|

the ordinary crossing number of the table with link values pewe, because two distinct links are both present with probability pepf (section [E.8](https://complexsystemsintelligence.github.io/cocross/book/e-proofs.html#x22-715000E.8)). metrics.[probabilistic_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.probabilistic_crossings.html) computes it. Figure [4.25] applies it to the running example: the 18 observed links are taken to be present with probability 0.9, and three links that a model suggests between the groups with probability 0.3. In the optimal orders the certain table has 11 crossings; with the uncertain links the expected number is 16.2, and the mean over 20000 sampled tables, 16.16, confirms it. The histogram is wide and has two humps, because each suggested link that does appear adds several crossings at once: uncertainty about a few links between groups is uncertainty about the readability of the whole drawing.

```
from cocross import seriate

W, machines, parts = rx.table()
res = seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(W, "exact")         # proved optimal orders
P = np.where(W > 0, 0.9, 0.0)             # observed links
for i, j in [(1, 0), (2, 1), (4, 6)]:     # M2-P1, M3-P2, M5-P7
    P[i, j] = 0.3                         # suggested links
print(metrics.[crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html)(W, res.row_order, res.col_order))
print(round(metrics.[probabilistic_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.probabilistic_crossings.html)(P, res.row_order,
                                            res.col_order), 2))
```

```
11.0
16.2
```

![Figure 4.25](https://complexsystemsintelligence.github.io/cocross/book/figures/ch04_prob.png)

Figure 4.25. Uncertain links on the running example in its optimal orders. Left: the observed links (dark, probability 0.9) and three links suggested by a model (light, probability 0.3). Right: crossing numbers of 20000 tables sampled from these probabilities, and the expected number computed in closed form (vertical line).

A last kind of crossing joins two orders of the same set, for example the orders of the machines in two consecutive months. Drawing the set twice, once in each order, and joining every element to itself gives a two-layer drawing whose crossings are the pairs of elements that swapped places. Their number is the Kendall distance between the two orders [[47](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@kendall:1938)], metrics.[kendall_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.kendall_distance.html) computes it in normalised form, and chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008) uses it to measure how much the orders of a time series of tables drift.

metrics.[path_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.path_crossings.html)(schema, orders, path, max_paths=2000000)

Crossings of the walks through the sets of path, a walk weighing the product of its link values; refuses when there are more than max_paths walks. metrics.[hyperedge_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.hyperedge_crossings.html)(records, orders, axes=None, weight=None, per_gap=False): crossings of records (rows of a DataFrame holding element codes) drawn as polylines across the axes, in total or per gap. metrics.[probabilistic_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.probabilistic_crossings.html)(probabilities, row_order=None, col_order=None, weights=None, signed=False): expected crossings ([4.12]) of independent links. metrics.[relation_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.relation_crossings.html)(relation, orders, normalized=False): crossings or crossing ratio of one relation of a schema. metrics.[kendall_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.kendall_distance.html)(order1, order2, undirected=False): share of pairs in opposite order.

### 4.9 How hard crossing minimisation is

Minimising crossings is NP-hard already in the simplest setting. Garey and Johnson showed that deciding whether a graph can be drawn with at most a given number of crossings is NP-complete [[48](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@garey:1983)], and Eades and Wormald proved that the two-layer problem stays NP-hard even when the order of one layer is fixed [[40](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@eades:1994)]. Co-ordering a schema contains this one-sided problem as a special case, a star with one free set, so no polynomial algorithm can be expected for it either unless P equals NP. The linear ordering form of section [4.4] shows where the difficulty lies: in the cycles among the pairwise preferences, which force every order to give up some of them.

![Figure 4.26](https://complexsystemsintelligence.github.io/cocross/book/figures/ch04_exact_time.png)

Figure 4.26. Time to solve the one-sided problem exactly (circles) and by sorting barycentres (squares) on random tables with thirty fixed columns, against the number of free rows; median of three tables, logarithmic time axis. The numbers above the squares are the average excess of the barycentre order over the optimum.

NP-hardness does not mean that every instance is hard, and three facts make the problem manageable in practice. First, small free layers can be solved exactly. Figure [4.26] times the exact solver of the package, the linear ordering problem as a mixed-integer program, on random tables with thirty fixed columns: 0.02 s for twenty free rows and 1.3 s for 80; the time grows quickly with the size and with the number of preference cycles, but the free layers of many real tables, criteria, functions or departments, are within reach. seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(W, "exact") even proves the two-sided optimum when the smaller side has at most eight elements and the larger at most twenty-four, as for the running example. Second, the heuristics come close on the instances that matter: on the same tables sorting by barycentres was never more than 0.5% above the optimum, at a fraction of a millisecond. Third, tables with strong structure have few cycles among their preferences, as fig. [4.10] showed, and then the lower bound ∑ ⁡min ⁡(cab,cba) is close to the optimum and certifies the quality of a heuristic order. The algorithms of chapters [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005) and [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) combine these facts: a spectral start from the relaxation of section [4.6], barycentre or median sweeps, local search on the crossing matrix, and exact solutions wherever a free set is small.

### 4.10 Worked example: counting crossings and checking the heuristics

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch04a_counting.ipynb)[This example in the gallery, with its notebook and script: `ch04a_counting.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04a_counting.html)

This example walks through the measures of this chapter on one small count table and on many random ones. It counts crossings in several orders, splits them over the elements, compares the four pair rules, builds the crossing matrix of one layer and solves its linear ordering problem exactly, measures how far the barycentre and median rules stay from the optimum as the tables get denser, and checks the closed-form expectation of the crossings against random orders.

The example is the script examples/book/ch04a_counting.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04a_counting.html) shows it with its outputs and offers it as a notebook.

#### 4.10.1 The table

The table is the running example of the book: six machines, seven parts, and how often each machine works on each part, in the order in which the data were recorded. A zero means no link.

```
import numpy as np
import pandas as pd

from cocross import exact, metrics, seriate

W = np.array(
    [
        [4, 0, 0, 0, 0, 4, 0],
        [0, 5, 0, 4, 0, 0, 2],
        [5, 0, 2, 0, 0, 3, 0],
        [0, 2, 0, 0, 4, 1, 3],
        [0, 0, 5, 0, 0, 2, 0],
        [0, 5, 0, 3, 2, 0, 4],
    ],
    dtype=float,
)
machines = [f"M{k}" for k in range(1, 7)]
parts = [f"P{k}" for k in range(1, 8)]
B = (W > 0).astype(float)
print(pd.DataFrame(W.astype(int), index=machines, columns=parts))
```

```
    P1  P2  P3  P4  P5  P6  P7
M1   4   0   0   0   0   4   0
M2   0   5   0   4   0   0   2
M3   5   0   2   0   0   3   0
M4   0   2   0   0   4   1   3
M5   0   0   5   0   0   2   0
M6   0   5   0   3   2   0   4
```

#### 4.10.2 Counting in three orders

The recorded order, the planted order in which the two groups face each other, and the proved optimum of the binary table found by seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(..., "exact"). The brute-force count over all pairs of links confirms the fast count.

```
rows_pl = np.array([1, 5, 3, 2, 0, 4])
cols_pl = np.array([3, 1, 6, 4, 0, 5, 2])
best = seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(B, "exact")
orders = {
    "recorded": (np.arange(6), np.arange(7)),
    "planted": (rows_pl, cols_pl),
    "optimal": (best.row_order, best.col_order),
}
for name, (ro, co) in orders.items():
    fast = metrics.[crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html)(B, ro, co)
    slow = metrics.[crossings_bruteforce](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings_bruteforce.html)(B, ro, co)
    print(f"{name:9s} {fast:4.0f} {slow:4.0f}")
print("proved optimal:", best.info["optimal"])
```

```
recorded    51   51
planted     13   13
optimal     11   11
proved optimal: True
```

#### 4.10.3 Crossings per element

Every crossing is charged to both of its rows and both of its columns, so the machine counts of every order add up to twice the crossing number, and so do the part counts. The elements with the largest counts are the ones whose links run across the drawing.

```
table = {}
for name, (ro, co) in orders.items():
    r, c = metrics.[per_element_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.per_element_crossings.html)(B, ro, co)
    table[name] = list(r) + list(c)
pe = pd.DataFrame(table, index=machines + parts).astype(int)
print(pe.T)
```

```
          M1  M2  M3  M4  M5  M6  P1  P2  P3  P4  P5  P6  P7
recorded  10  19  16  21  13  23   4  17  13  13  12  27  16
planted    4   4   5   6   1   6   4   5   3   2   2   5   5
optimal    2   4   3   4   3   6   3   5   2   2   2   3   5
```

#### 4.10.4 Pair rules

With link values a crossing can cost the product, the minimum or the maximum of the two values, or one. The raw counts are on different scales; the ratio to the expectation under random orders is comparable across rules.

```
ro, co = orders["optimal"]
rows = 
for rule in metrics.PAIR_RULES:
    rec = metrics.[crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html)(W, pair=rule)
    opt = metrics.[crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html)(W, ro, co, pair=rule)
    exp = metrics.[expected_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.expected_crossings.html)(W, pair=rule)
    rows.append([rule, rec, opt, exp, opt / exp])
cols = ["rule", "recorded", "optimal", "expected", "ratio"]
print(pd.DataFrame(rows, columns=cols).round(3).to_string(index=False))
```

```
   rule  recorded  optimal  expected  ratio
product     557.0    113.0     664.5  0.170
    min     134.0     28.0     156.5  0.179
    max     200.0     42.0     238.5  0.176
   unit      51.0     11.0      58.5  0.188
```

#### 4.10.5 The crossing matrix of the machines

With the parts fixed in their optimal order, entry C[a, b] is the cost of placing machine a before machine b. The crossing number of a machine order is the sum of the entries above the diagonal after reordering, and the smaller entry of every pair gives a lower bound.

```
C = exact.[crossing_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.crossing_matrix.html)(W, co)
np.fill_diagonal(C, 0)
print(pd.DataFrame(C.astype(int), index=machines, columns=machines))
order, cost = exact.[one_sided_exact](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.one_sided_exact.html)(W, co)
bound = sum(
    min(C[a, b], C[b, a]) for a in range(6) for b in range(a + 1, 6)
)
print("optimal machine order:", [machines[i] for i in order])
print("cost", cost, "lower bound", bound)
```

```
    M1   M2  M3  M4  M5   M6
M1   0   88  12  76   8  112
M2   0    0   0   4   0   31
M3  36  110   0  97  14  140
M4   0   90   0   0   0   92
M5  40   77  40  68   0   98
M6   0   78   0  18   0    0
optimal machine order: [’M2’, ’M6’, ’M4’, ’M1’, ’M3’, ’M5’]
cost 87.0 lower bound 87.0
```

#### 4.10.6 Barycentre and median against the optimum

A parameter study: random tables of eight free rows and twelve fixed columns, with link density from sparse to dense. For each table the exact one-sided optimum is compared with the orders of the barycentre and the median rules: the share of tables on which a rule is optimal and its mean excess over the optimum.

```
rng = np.random.default_rng(0)


def excess(table, method):
    """Excess (per cent) of a rule over the one-sided optimum."""
    fixed = np.arange(table.shape[1])
    _, opt = exact.[one_sided_exact](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.one_sided_exact.html)(table, fixed)
    o = seriate.[one_sided](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.one_sided.html)(table, fixed, method)
    return (
        100 * (metrics.[crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html)(table, o, fixed) - opt) / max(opt, 1)
    )


study = 
for density in (0.15, 0.25, 0.35, 0.5):
    tables = [
        (rng.random((8, 12)) < density).astype(float) for _ in range(60)
    ]
    row = {"density": density}
    for meth, short in (("barycenter", "bary"), ("median", "median")):
        ex = np.array([excess(t, meth) for t in tables])
        row[f"{short} opt %"] = 100 * np.mean(ex == 0)
        row[f"{short} excess %"] = ex.mean()
    study.append(row)
study = pd.DataFrame(study)
print(
    study.round(1)
    .assign(density=study["density"])
    .to_string(index=False)
)
```

```
 density  bary opt %  bary excess %  median opt %  median excess %
    0.15        73.3            1.6          35.0              9.5
    0.25        51.7            1.3          10.0              8.8
    0.35        56.7            0.6           1.7              5.8
    0.50        55.0            0.3           1.7              4.6
```

#### 4.10.7 Reading the study

The barycentre rule is optimal on more than half of the tables at every density and stays within two per cent of the optimum on average. The median rule is optimal far less often and several per cent behind: it looks only at the middle neighbour, and in small tables many rows share the same median. Both excesses shrink as the tables get denser, because every order then has many unavoidable crossings. This is why the package sweeps with barycentres and repairs the rest by local search (chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005)).

```
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(4.6, 2.6))
ax.plot(
    study["density"], study["bary excess %"], "o-", label="barycentre"
)
ax.plot(
    study["density"], study["median excess %"], "s--", label="median"
)
ax.set_xlabel("link density")
ax.set_ylabel("mean excess over optimum (%)")
ax.legend(frameon=False)
fig.tight_layout()
```

![Figure 4.27](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch04a_1.png)

Figure 4.27. Mean excess of the barycentre and median orders over the exact one-sided optimum on random tables of eight free rows and twelve fixed columns, against the density of the links.

#### 4.10.8 Checking the expectation

Under independent random orders of both layers two disjoint links cross with probability one half. The mean over random order pairs should match the closed form for every pair rule.

```
n_samples = 4000
check = 
for rule in metrics.PAIR_RULES:
    vals = [
        metrics.[crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html)(
            W, rng.permutation(6), rng.permutation(7), pair=rule
        )
        for _ in range(n_samples)
    ]
    exp = metrics.[expected_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.expected_crossings.html)(W, pair=rule)
    check.append(
        [rule, exp, np.mean(vals), 100 * abs(np.mean(vals) - exp) / exp]
    )
cols = ["rule", "closed form", "simulated", "difference %"]
print(pd.DataFrame(check, columns=cols).round(2).to_string(index=False))
```

```
   rule  closed form  simulated  difference %
product        664.5     668.99          0.68
    min        156.5     157.43          0.60
    max        238.5     237.19          0.55
   unit         58.5      58.17          0.56
```

#### 4.10.9 What to do next

The optimal orders have crossing ratios far below one under every pair rule, so the table has strong structure. The next steps are to order larger tables with the methods of chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005), to co-order the machine-part table with its operators and tools (chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006)), and to cut the orders into cells (chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009)).

### 4.11 Worked example: crossings of chains, records and uncertain links

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch04b_beyond.ipynb)[This example in the gallery, with its notebook and script: `ch04b_beyond.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html)

This example counts the kinds of crossings of this chapter that go beyond one table: the crossings of every relation of a chain and their weighted sum, the crossings of the paths that run through the chain, the crossings of records drawn as polylines across parallel axes, and the expected crossings of links that exist only with a probability. Each part ends with a small parameter study.

The example is the script examples/book/ch04b_beyond.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html) shows it with its outputs and offers it as a notebook.

#### 4.11.1 A chain of three sets

A generated chain supplier - part - product with three aligned blocks, as in a small bill of materials. The rows of every table are shuffled, so the identity orders carry no information.

```
import numpy as np
import pandas as pd

from cocross import CoCross, context, datasets, metrics, seriate

names = ["supplier", "part", "product"]
s, truth = datasets.[make_chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_chain.html)(
    (12, 15, 10), n_blocks=3, random_state=1, names=names
)
for r in s.relations:
    print(r.name, r.matrix.shape, r.matrix.nnz, "links")
```

```
supplier-part (12, 15) 36 links
part-product (15, 10) 39 links
```

#### 4.11.2 Relation crossings and the objective

[relation_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.relation_crossings.html) counts one relation under a dict of orders, with normalized=True its crossing ratio; [total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html) adds the ratios (or, with normalized=False, the raw counts).

```
identity = {n: np.arange(s.sets[n].n) for n in names}
fitted = CoCross(random_state=0).fit(s).orders_
rows = 
for label, orders in (("identity", identity), ("co-ordered", fitted)):
    for r in s.relations:
        c = metrics.[relation_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.relation_crossings.html)(r, orders)
        q = metrics.[relation_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.relation_crossings.html)(r, orders, normalized=True)
        rows.append([label, r.name, c, q])
    total = metrics.[total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html)(s, orders)
    raw = metrics.[total_objective](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html)(s, orders, normalized=False)
    rows.append([label, "objective", raw, total])
cols = ["orders", "relation", "crossings", "ratio"]
print(pd.DataFrame(rows, columns=cols).round(3).to_string(index=False))
```

```
    orders      relation  crossings  ratio
  identity supplier-part      319.0  1.154
  identity  part-product      313.0  0.986
  identity     objective      632.0  2.140
co-ordered supplier-part       76.0  0.275
co-ordered  part-product       65.0  0.205
co-ordered     objective      141.0  0.480
```

#### 4.11.3 Paths through the chain

Every supplier reaches products through parts. A path crossing counts a pair of supplier-part-product walks whose polylines cross; a link that carries many walks counts once per walk. The table compares the path crossings with the plain sum of the relation crossings for the identity orders, for random orders and for the co-ordered ones.

```
rng = np.random.default_rng(0)
random_orders = {n: rng.permutation(s.sets[n].n) for n in names}
rows = 
for label, orders in (
    ("identity", identity),
    ("random", random_orders),
    ("co-ordered", fitted),
):
    rel = sum(
        metrics.[relation_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.relation_crossings.html)(r, orders) for r in s.relations
    )
    path = metrics.[path_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.path_crossings.html)(s, orders, names)
    rows.append([label, rel, path, path / rel])
cols = ["orders", "relation crossings", "path crossings", "ratio"]
print(pd.DataFrame(rows, columns=cols).round(2).to_string(index=False))
```

```
    orders  relation crossings  path crossings  ratio
  identity               632.0          4532.0   7.17
    random               613.0          4768.0   7.78
co-ordered               141.0          1274.0   9.04
```

#### 4.11.4 Reading the chain

Co-ordering removes most crossings of both relations and most of the path crossings too, but the last column grows: the crossings that remain lie on links inside the blocks, which carry many walks, so each of them costs more path crossings than an average crossing of a random order. When a chain is shown as a storyline or a Sankey diagram, the path crossings are what the reader sees, while the algorithm optimises the relation crossings; the ratio says how far the two views differ.

#### 4.11.5 Records on parallel axes

Two hundred synthetic orders of a shop, each with a customer segment, a product category and a carrier. Most records follow the pattern segment -> two categories -> one carrier; a share of them is random. context.[records_schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.records_schema.html) turns the records into a chain of contingency tables between neighbouring axes and returns the records as element codes.

```
segments = np.array(["office", "workshop", "garden"])
categories = np.array(
    ["paper", "toner", "drill", "saw", "seed", "hose"]
)
carriers = np.array(["post", "courier", "freight"])


def make_records(noise, n=200, seed=0):
    """Records that follow the pattern except for a share ‘‘noise‘‘."""
    g = np.random.default_rng(seed)
    seg = g.integers(0, 3, n)
    cat = np.where(
        g.random(n) < noise,
        g.integers(0, 6, n),
        2 * seg + g.integers(0, 2, n),
    )
    car = np.where(g.random(n) < noise, g.integers(0, 3, n), cat // 2)
    return pd.DataFrame(
        {
            "segment": segments[seg],
            "category": categories[cat],
            "carrier": carriers[car],
        }
    )


axes = ["segment", "category", "carrier"]
rec = make_records(0.15)
schema, codes = context.[records_schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.records_schema.html)(rec, axes)
print(rec.head(4).to_string(index=False))
for a in axes:
    print(a, schema.sets[a].labels)
```

```
 segment category carrier
  garden     hose freight
workshop    drill courier
workshop    drill courier
  office    toner    post
segment [’garden’, ’office’, ’workshop’]
category [’drill’, ’hose’, ’paper’, ’saw’, ’seed’, ’toner’]
carrier [’courier’, ’freight’, ’post’]
```

#### 4.11.6 Hyperedge crossings

In the alphabetical orders of the values the polylines cross many times on both gaps; fitting the chain of contingency tables orders the values of every axis so that the polylines run in bundles.

```
sorted_orders = {a: np.arange(schema.sets[a].n) for a in axes}
model = CoCross(random_state=0).fit(schema)
for label, orders in (
    ("alphabetical", sorted_orders),
    ("fitted", model.orders_),
):
    gaps = metrics.[hyperedge_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.hyperedge_crossings.html)(codes, orders, per_gap=True)
    print(f"{label:12s}", {f"{a}-{b}": v for (a, b), v in gaps.items()})
for a in axes:
    print(a, [schema.sets[a].labels[i] for i in model.orders_[a]])
```

```
alphabetical {’segment-category’: 6877.0, ’category-carrier’: 3696.0}
fitted       {’segment-category’: 830.0, ’category-carrier’: 612.0}
segment [’office’, ’garden’, ’workshop’]
category [’paper’, ’toner’, ’hose’, ’seed’, ’drill’, ’saw’]
carrier [’post’, ’freight’, ’courier’]
```

#### 4.11.7 How much noise the order tolerates

A parameter study over the share of random records. For every noise level the records are fitted, and the hyperedge crossings of each gap are divided by the expected crossings of its contingency table under random orders, so that the levels compare. Without noise the polylines can be drawn without a single crossing; the ratios grow with the share of random records and approach those of random orders only when most records are random.

```
study = 
for noise in (0.0, 0.15, 0.3, 0.5, 0.8):
    sch, cod = context.[records_schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.records_schema.html)(make_records(noise), axes)
    orders = CoCross(random_state=0).fit(sch).orders_
    gaps = metrics.[hyperedge_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.hyperedge_crossings.html)(cod, orders, per_gap=True)
    expected = [
        metrics.[expected_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.expected_crossings.html)(r.matrix) for r in sch.relations
    ]
    ratios = [v / e for v, e in zip(gaps.values(), expected)]
    study.append([noise, *np.round(ratios, 3)])
cols = ["noise", "ratio segment-category", "ratio category-carrier"]
print(pd.DataFrame(study, columns=cols).to_string(index=False))
```

```
 noise  ratio segment-category  ratio category-carrier
  0.00                   0.000                   0.000
  0.15                   0.133                   0.097
  0.30                   0.247                   0.230
  0.50                   0.338                   0.501
  0.80                   0.595                   0.807
```

#### 4.11.8 Uncertain links

A noisy block table whose links are certain, plus forty candidate links suggested by a model between the blocks. If every candidate exists with probability p, the expected crossings of given orders are the crossings of the table of probabilities. Ordering the certain links alone ignores the candidates; ordering the probability table minimises the expectation itself.

```
W, _ = datasets.[bipartite_pattern](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.bipartite_pattern.html)(
    "blocks", 20, 24, k=3, noise=0.0, random_state=4
)
cand = (rng.random(W.shape) < 0.1) & (W == 0)
order_certain = seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(W, "barycenter", random_state=0)
rows = 
for p in (0.1, 0.3, 0.5, 0.7, 0.9):
    P = np.where(W > 0, 1.0, 0.0) + p * cand
    order_p = seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(P, "barycenter", random_state=0)
    e_certain = metrics.[probabilistic_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.probabilistic_crossings.html)(
        P, order_certain.row_order, order_certain.col_order
    )
    e_p = metrics.[probabilistic_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.probabilistic_crossings.html)(
        P, order_p.row_order, order_p.col_order
    )
    moved = metrics.[kendall_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.kendall_distance.html)(
        order_certain.row_order, order_p.row_order, undirected=True
    )
    rows.append([p, e_certain, e_p, moved])
cols = [
    "p",
    "E[C] certain order",
    "E[C] expected order",
    "row distance",
]
study_p = pd.DataFrame(rows, columns=cols)
print(study_p.round(3).to_string(index=False))
```

```
  p  E[C] certain order  E[C] expected order  row distance
0.1              454.45               457.53         0.221
0.3              700.45               629.53         0.411
0.5              969.25               779.50         0.405
0.7             1260.85               941.75         0.411
0.9             1575.25              1121.55         0.421
```

#### 4.11.9 A Monte Carlo check

Sampling tables from the probabilities and counting their crossings confirms the closed form for one probability level.

```
P = np.where(W > 0, 1.0, 0.0) + 0.5 * cand
ro, co = order_certain.row_order, order_certain.col_order
samples = [
    metrics.[crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html)((rng.random(P.shape) < P).astype(float), ro, co)
    for _ in range(3000)
]
print(
    "closed form", round(metrics.[probabilistic_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.probabilistic_crossings.html)(P, ro, co), 1)
)
print("simulated  ", round(float(np.mean(samples)), 1))
```

```
closed form 969.2
simulated   968.6
```

#### 4.11.10 Reading the uncertain links

For a low probability the order of the probability table brings nothing, and the heuristic may even find a slightly worse order. As the candidates become likely, that order moves away from the order of the certain links (the Kendall distance in the last column) and saves a growing share of the expected crossings. When some links are uncertain, it pays to order the table of probabilities rather than the certain part alone.

```
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(4.6, 2.6))
ax.plot(
    study_p["p"],
    study_p["E[C] certain order"],
    "o-",
    label="order of the certain links",
)
ax.plot(
    study_p["p"],
    study_p["E[C] expected order"],
    "s--",
    label="order of the probability table",
)
ax.set_xlabel("probability of the candidate links")
ax.set_ylabel("expected crossings")
ax.legend(frameon=False)
fig.tight_layout()
```

![Figure 4.28](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch04b_1.png)

Figure 4.28. Expected crossings of a block table with forty uncertain candidate links against their probability, for the order fitted to the certain links and for the order fitted to the probability table.

#### 4.11.11 What to do next

Chains are co-ordered in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006), records and time series of tables in chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008), and signed and uncertain weights are treated in chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007).

In a nutshell: Crossings and barycentric coordinates

- Two links cross when their rows and their columns come in opposite orders; links that share an end never cross. The crossing number adds a cost for every crossing pair.
- Read row by row, the column positions of the links form a sequence whose inversions are the crossings; counting them by merging takes near-linear time.
- A crossing of two weighted links costs their product by default; the minimum, maximum and unit rules answer other questions and can change the best order. Negative links are drawn to the mirror position.
- With one layer fixed, the crossings are a sum of pairwise costs cab, and minimising them is the linear ordering problem; cycles among the pairwise preferences make it hard, and ∑ ⁡min ⁡(cab,cba) bounds it from below.
- The barycentre of an element is the centre of mass of its neighbours; sorting by barycentres follows the sizes of the position differences where the crossings follow their signs. The median is robust to far links.
- The barycentre minimises a quadratic spring energy, the median an absolute one; the energy treats every schema alike, and its constrained relaxation is the Fiedler vector, its iterated form correspondence analysis.
- Under random orders two disjoint links cross with probability one half, which gives the expected crossings in closed form and the crossing ratio as a scale-free quality.
- One-mode tables, schemas, paths through chains, records on parallel axes, uncertain links and pairs of orders each have their own crossings, and the package counts all of them.
