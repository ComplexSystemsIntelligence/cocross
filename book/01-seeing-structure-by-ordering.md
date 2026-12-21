# 1 Seeing structure by ordering

> A table whose rows and columns are listed in an unlucky order hides its structure; the same table in a good order shows groups, gradients and exceptions at a glance.

Source: https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html

## Chapter 1
Seeing structure by ordering

A table whose rows and columns are listed in an unlucky order hides its structure; the same table in a good order shows groups, gradients and exceptions at a glance. This chapter introduces the ideas on which the whole book rests, each on a small table that can be checked by hand. After reading it you will be able to draw a table as a two-layer graph and count its crossings, compare orders of the same table by their crossings, say what link values and element weights are and how they enter the picture, recognise a star schema of several tables that share a set, carry out one barycentre sweep with pencil and paper, and read the result of ordering and of cutting the orders into cells. The chapter ends with a first real table, Davis’ Southern Women, and a map of the book.

### 1.1 A table that hides its structure

A machine shop with twelve machines makes fifteen parts. For every part the routing sheet lists the machines it visits, and the production engineer copies these lists into a table with one row per machine and one column per part, in the order in which machines and parts happen to be numbered. The left panel of fig. [1.1] shows that table, with a filled square wherever a part visits a machine. It looks like noise. The right panel shows the same table, with the same 47 entries, after its rows and its columns have been put in a different order. Three groups of machines appear, each serving its own family of parts, and three squares fall outside the groups: parts that visit one machine of another group. A cell layout of the shop would have to handle these parts by moving material between cells, and the ordered table names them.

![Figure 1.1](https://complexsystemsintelligence.github.io/cocross/book/figures/ch01_bertin.png)

Figure 1.1. A machine–part table as recorded (left) and after co-ordering its rows and columns (right). Both panels contain the same entries; only the order of the rows and of the columns differs. The ordered table shows three groups of machines with their families of parts and three entries outside the groups.

Nothing was added and nothing was removed. The structure was in the table all along, and the only thing that changed is where each row and each column is drawn. This is the idea of the reorderable matrix, which Jacques Bertin made into a working method of graphical analysis [[5](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@bertin:1983)]. Bertin printed each row of a table on a strip of card, threaded the strips on rods, and moved them by hand until similar rows lay next to each other; then he did the same with the columns. The method is much older than its name and has been reinvented in many fields: in archaeology, where graves are put in the order that makes their artefact types appear in contiguous runs [[6](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@robinson:1951)]; in operations research, where the bond energy algorithm reorganised data tables [[7](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@mccormick:1972)]; in production engineering, where machines and parts are grouped into manufacturing cells [[8](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@king:1980)]; and in ecology, psychology and bioinformatics. Liiv [[9](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@liiv:2010)] traces this history, and Behrisch and co-authors [[10](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@behrisch:2016)] survey the algorithms that find such orders automatically.

The table of fig. [1.1] is too large to reorder by hand on a page, so the rest of the chapter works with a smaller one that the reader can check line by line: six machines M1–M6 and seven parts P1–P7, with 18 entries. It is the running example of the first two parts of the book, and every chapter returns to it. Figure [1.2] repeats Bertin’s procedure on it. The left matrix is the table as recorded. In the middle matrix the rows have been moved so that machines which make the same parts are neighbours: M2, M6 and M4 first, then M3, M1 and M5; the columns are still in their recorded order, and the filled squares already gather in two horizontal bands. In the right matrix the columns have been moved as well, and two blocks appear: the first group of machines makes the parts P4, P2, P7 and P5, the second group the parts P1, P6 and P3. Two irregularities remain visible. Machine M4 of the first group also makes part P6 of the second group, an entry outside both blocks, and machine M2 does not make part P5 although the rest of its block does, a hole inside a block.

![Figure 1.2](https://complexsystemsintelligence.github.io/cocross/book/main_web0x.svg)

Figure 1.2. Bertin’s reorderable matrix on the running example of six machines and seven parts. Moving the rows (middle) gathers the entries of similar machines in horizontal bands; moving the columns as well (right) turns the bands into two blocks, framed. One entry lies outside both blocks and one hole lies inside the first block.

Ordering, in this book, means choosing a permutation of the rows and a permutation of the columns and drawing the table in these orders; the entries themselves never change. Even the small table has 3 628 800 pairs of row and column orders, far too many to try by eye. Two things are therefore needed before a computer can do what Bertin did with his strips: a number that says how good an order is, and a procedure that finds a good order without trying them all. The following sections introduce both on the running example.

### 1.2 What a good order reveals

An order helps because the eye reads neighbourhoods. Two rows drawn next to each other are compared without effort; two rows at opposite ends of a table are hardly compared at all. A good order puts similar rows next to each other and similar columns next to each other, so that the entries that belong together form solid areas. Which areas appear depends on what the table contains, and four patterns cover most of what one meets in practice.

Figure [1.3] shows the four patterns on generated tables of twenty rows and twenty-eight columns with a few entries flipped at random. The upper row shows each table shuffled, the lower row the same table after ordering. In the first column the rows and columns fall into groups, and the ordered table shows blocks along the diagonal: this is the pattern of the machine shop. In the second column every row is linked to a stretch of neighbouring columns, as when parts pass through a sequence of operations or species replace each other along a gradient, and the ordered table shows a band. In the third column the tables are nested: the columns of a sparse row are a subset of the columns of a denser row, as in a hierarchy of skills or of product variants, and the ordered table shows a triangle. In the fourth column the rows come in two kinds that alternate in the shuffled table, like the black and white squares of a chessboard; ordering simply puts the two kinds together, and the checkerboard becomes two blocks.

![Figure 1.3](https://complexsystemsintelligence.github.io/cocross/book/figures/ch01_patterns.png)

Figure 1.3. Four kinds of structure, each shown as a shuffled table (top) and after ordering its rows and columns (bottom): blocks of groups, a band of a gradient, a triangle of a nested hierarchy, and a checkerboard that turns into two blocks. Each table has twenty rows, twenty-eight columns and a few entries flipped at random.

The order does not decide which pattern is present. It only gives every pattern that is present a chance to become visible, and a table without structure stays a grey mess in every order. Two further remarks will be useful throughout the book. An order has no preferred direction: reading all rows and all columns backwards shows the same blocks, bands and triangles. And a good order is rarely unique: inside a block the order of rows can often change without making the picture worse. Chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003) returns to these kinds of structure, adds others, and asks how much of each can be seen in the best order.

### 1.3 A table is a drawing

There is a second way to draw the same table, and it gives the number that measures the quality of an order. Place the machines as points on a vertical line, in their order from top to bottom, and the parts as points on a second vertical line to the right of the first, also in their order. Then draw a straight segment from a machine to a part for every filled entry of the table. The result is a two-layer drawing of the table, also called a drawing of its bipartite graph: the machines and the parts are the nodes, and the entries are the links. The table and the drawing contain exactly the same information, and ordering the rows of the table is the same as ordering the nodes of the left layer.

Figure [1.4] shows the running example in its recorded order both ways. The matrix on the left has a filled square for each of the 18 entries; the drawing on the right has a link for each of them. Many links cross, and each crossing is marked with a dot. Two links cross exactly when their machines and their parts lie in opposite orders. The two highlighted links are an example: machine M1 lies above machine M2, but part P6, linked to M1, lies below part P4, linked to M2, so the two links must cross. In the matrix the same pair of entries is easy to recognise: one of them lies above and to the right of the other. Every such pair of entries is a crossing of the drawing, and every crossing is such a pair. Of the 153 pairs of links, 51 cross in the recorded order.

![Figure 1.4](https://complexsystemsintelligence.github.io/cocross/book/main_web1x.svg)

Figure 1.4. The running example in its recorded order as a table (left) and as a two-layer drawing (right). Every entry of the table is a link of the drawing, and every crossing of two links is marked with a dot. The two highlighted links cross because their machines and their parts lie in opposite orders; in the table, the corresponding entries (framed) lie one above and to the right of the other.

Crossings are a good measure of how readable an order is because they count the places where the order works against the structure. When a machine and its parts lie at the same height in both layers, its links run almost horizontally and cross few others; when they lie far apart, its links cut across the drawing and cross many. In the matrix, the entries of a well-ordered table run from the top left to the bottom right, and an entry that lies above and to the right of another breaks this direction. Crossings come from two sources. Links inside a group cross each other however the group is ordered, because a machine with three parts and another machine with three of the same parts cannot both have horizontal links; a dense block always keeps some crossings. Links between groups, by contrast, are avoidable only if the groups are placed well, and an exceptional entry that links two groups crosses many links on its way. Counting the crossings by hand is tedious but needs nothing more than the definition; chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) shows how to count them fast.

A single exchange of two neighbours already shows how an order improves. Figure [1.5] starts from the order of the right matrix of fig. [1.2], in which the two groups are already together; it has 13 crossings. Exchanging the neighbouring machines M3 and M1 changes only the crossings between the links of these two machines, because every other pair of machines keeps its relative position. The links of these two machines cross each other 3 times when M3 lies above M1 and only 1 when M1 lies above M3, so the exchange removes 2 crossings and the drawing on the right has 11. No pair of orders of this table has fewer: an exact search of the package, which uses a bound to avoid trying all 3 628 800 pairs, confirms in a fraction of a second that 11 is the minimum. That a swap affects only the pair of exchanged elements is the observation on which all the algorithms of chapters [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) and [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005) build: the cost of an order is a sum over pairs, and each pair contributes according to which of its two elements comes first.

![Figure 1.5](https://complexsystemsintelligence.github.io/cocross/book/main_web2x.svg)

Figure 1.5. One exchange of neighbours. Left: the two groups placed together, with machine M3 above M1. Right: M1 and M3 exchanged. Only crossings between the links of the two exchanged machines (highlighted) can change; here they fall from three to one, and the right drawing has the fewest crossings that any order of this table can have.

### 1.4 Many orders, one table

With a number for the quality of an order, different orders of the same table can be compared side by side. Figure [1.6] draws the running example in six orders and fig. [1.7] shows the same six orders as tables; table [1.1] lists the orders with their crossings. The recorded order comes first. The random order was drawn by shuffling the machines and the parts. The order by degree puts the elements with the most links first, a rule that is easy to explain and often used in reports. The order of the planted groups is the right matrix of fig. [1.2]. The barycentre sweep is the order that the simple procedure of section [1.7] reaches from the recorded order in four steps, and the optimal order is the one found by the exact search of the previous section.

![Figure 1.6](https://complexsystemsintelligence.github.io/cocross/book/figures/ch01_orders_drawings.png)

Figure 1.6. The running example in six orders, drawn as two-layer graphs with every crossing dotted; the number of crossings is in each title. The recorded, random and degree orders look like tangles, the three orders that respect the groups show two bundles of links with a few crossings inside each.

![Figure 1.7](https://complexsystemsintelligence.github.io/cocross/book/figures/ch01_orders_heatmaps.png)

Figure 1.7. The same six orders as tables. Few crossings mean that the entries gather in blocks along the diagonal; many crossings mean that they are scattered.

| order | machines | parts | crossings | ratio |
|---|---|---|---|---|
| recorded | M1 M2 M3 M4 M5 M6 | P1 P2 P3 P4 P5 P6 P7 | 51 | 0.87 |
| random | M2 M3 M1 M6 M5 M4 | P2 P1 P5 P3 P6 P4 P7 | 60 | 1.03 |
| by degree | M4 M6 M2 M3 M1 M5 | P6 P2 P7 P1 P3 P4 P5 | 66 | 1.13 |
| planted groups | M2 M6 M4 M3 M1 M5 | P4 P2 P7 P5 P1 P6 P3 | 13 | 0.22 |
| barycentre sweep | M3 M1 M5 M2 M4 M6 | P1 P3 P6 P4 P2 P7 P5 | 17 | 0.29 |
| optimal | M2 M6 M4 M1 M5 M3 | P4 P2 P7 P5 P6 P1 P3 | 11 | 0.19 |

Table 1.1. Six orders of the running example: the order of the machines and of the parts, the number of crossings and the crossing ratio, which divides the crossings by the number expected when both orders are random.

Reading the figures from left to right and top to bottom, the drawings get cleaner as the crossings fall. The recorded order has 51 crossings and the random one 60. How many crossings should one expect from an order that knows nothing about the table? The answer depends only on how many links each machine and each part has, and for random orders of the running example it is 58.5 (chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) derives the formula). Dividing the crossings of an order by this expectation gives the crossing ratio, the second column of numbers in table [1.1]. A ratio near one means that the order shows no more structure than a random one; the recorded order, with 0.87, is of that kind. The order by degree is worse than random, with a ratio of 1.13: putting the busiest machines and parts first brings together elements that have many links but not necessarily the same partners, and their links fan out across the drawing. The three orders that respect the groups have ratios between 0.19 and 0.29, and their tables show the two blocks.

Because the ratio is free of the size of the table, it also compares tables with each other. The shuffled tables of fig. [1.3] all have ratios close to one. After ordering, the table of blocks has a ratio of 0.2 and the band one of 0.24, while the nested table keeps a ratio of 0.64: in a hierarchy the dense rows share columns with almost every other row, so many crossings cannot be avoided in any order. A high ratio after ordering is therefore not always a failure of the algorithm; it can be a property of the structure.

The lesson of this section is that crossings measure readability. Orders with few crossings show the blocks; orders with many show noise. Two caveats belong to the lesson. Different orders can have the same number of crossings, as the planted and the optimal order nearly do: they differ only inside the second group. And the number of crossings says nothing about the direction of an order, because reversing both layers keeps every crossing. With these two caveats in mind, the problem of seeing the structure of a table becomes the problem of finding an order with few crossings, and the rest of the book is about solving it for one table and for many, and about reading the result.

The package computes the numbers of this section directly. The table is typed row by row, and an order is a list of row or column indices, counted from zero:

```
import numpy as np
from cocross import metrics

W = np.array([[1, 0, 0, 0, 0, 1, 0],     # M1
              [0, 1, 0, 1, 0, 0, 1],     # M2
              [1, 0, 1, 0, 0, 1, 0],     # M3
              [0, 1, 0, 0, 1, 1, 1],     # M4
              [0, 0, 1, 0, 0, 1, 0],     # M5
              [0, 1, 0, 1, 1, 0, 1]])    # M6, columns P1..P7
rows = [1, 5, 3, 2, 0, 4]                # M2 M6 M4 M3 M1 M5
cols = [3, 1, 6, 4, 0, 5, 2]             # P4 P2 P7 P5 P1 P6 P3
print(metrics.[crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html)(W), metrics.[expected_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.expected_crossings.html)(W))
print(metrics.[crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html)(W, rows, cols))
print(round(metrics.[crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html)(W, rows, cols), 2))
```

The output gives the crossings of the recorded order and their expectation, then the crossings and the ratio of the order of the planted groups:

```
51.0 58.5
13.0
0.22
```

### 1.5 Values on links, weights on elements

So far an entry of the table was either there or not. Most real tables carry more information, and it comes in two kinds that must be kept apart from the start, because they enter the picture and the algorithms in different ways. A value on a link describes the pair: how strongly a machine and a part belong together. A weight on an element describes the element alone: how much a machine or a part matters, whatever it is linked to.

Link values come in four common forms, drawn in fig. [1.8]. Binary links only say whether a pair is linked, as in the routing sheets. Counts say how often, for example how many operations a part needs on a machine each week. Intensities are values between zero and one, such as the share of a machine’s time spent on a part or the strength of an association estimated from data. Signed links can be positive or negative: in a table of goals, a positive link says that pursuing one goal supports another and a negative link says that it hinders it. The matrix shows a link value as the shade of its square (and, in small tables, as a number written on it), with negative values in a second colour; the drawing shows it as the width of the line, with negative links dashed. The notation of the book writes wij for the value of the link between element i of the row set and element j of the column set, and W for the whole table.

![Figure 1.8](https://complexsystemsintelligence.github.io/cocross/book/main_web3x.svg)

Figure 1.8. Four kinds of link values on the same small pattern of three rows and three columns, each as a table (left) and as a drawing (right). Binary links are drawn alike; counts and intensities set the shade of the square and the width of the line; negative links are drawn in the second colour and dashed.

Element weights are numbers attached to the rows or the columns themselves. In the machine shop the capacity of a machine (shifts per day) and the weekly volume of a part are such weights; in a table of products and customers, the turnover of a product or the size of a customer would be. The book writes vi for the weight of row i and uj for the weight of column j. A drawing shows element weights as the size of the nodes. Figure [1.9] draws the running example with both kinds of information: the counts of operations per week as numbers and shades in the table and as line widths in the drawing, and the capacities of the machines and the volumes of the parts as node sizes. Part P2, with a volume of 120 units per week, is the largest node on the right; part P5, with 20, the smallest.

![Figure 1.9](https://complexsystemsintelligence.github.io/cocross/book/figures/ch01_weights.png)

Figure 1.9. The running example with link values and element weights, in the order found by co-ordering. Left: the number of operations per week of each part on each machine, written in the squares and shown by their shade. Right: the same counts as line widths, and the capacity of each machine and the weekly volume of each part as node sizes.

Link values and element weights

A link value wij says how strongly two elements belong together; an element weight vi or uj says how much one element matters. A link value of zero means that there is no link. A missing value is not a zero: it means that the value is unknown, and the book treats such entries as masked rather than absent (chapters [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002) and [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007)).

Both kinds of numbers change what a good order is, because they change what a crossing costs. When two links with values a and b cross, the crossing counts a⋅b instead of one: a crossing of two heavy links is a serious defect of the picture, a crossing of two faint ones hardly matters. Chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) discusses this product rule and its alternatives. Element weights enter in the same way, by multiplying the value of every link of an element with the weight of the element, so that the links of important elements are kept straight first.

Figure [1.10] shows the effect on the smallest table where it can be seen. Row A is linked to columns 1 and 3, row B to column 2. With binary links both orders of the rows have one crossing: with A above B the link A–3 crosses B–2, with B above A the link B–2 crosses A–1. The table cannot decide. Now give the link A–3 the value 3. With A above B the crossing costs 3⋅1=3, with B above A it still costs 1, and B should come first. The heavy link pulls row A towards column 3, below row B. A heavy element works the same way: if column 3 had the weight 3 instead of the link, the result would be identical.

![Figure 1.10](https://complexsystemsintelligence.github.io/cocross/book/main_web4x.svg)

Figure 1.10. How a link value breaks a tie. With binary links (left) both orders of the rows A and B have one crossing. When the link from A to column 3 has the value 3 (right, drawn wider), the crossing in the order A, B costs three and the one in the order B, A still costs one, so B comes first.

On the running example the same thing happens on a larger scale. Many orders have the minimum of 11 crossings when the links are counted as binary, and fig. [1.11] shows two of them, both with the counts as line widths. The left order is the optimum of the binary table, the right one the optimum of the table of counts. Both have 11 crossings of binary links, but weighted by the counts the left one costs 113 and the right one only 84. The difference lies in the second group. On the left, the heaviest links of that group, M5–P3 and M3–P1 with five operations each, cross each other; on the right they run side by side, because machine M5 and part P3 have moved to the top of the group. The link values have chosen, among the orders that are equally good for the binary table, the one that keeps the heavy links apart. The order found by co-ordering with the element weights of fig. [1.9] is M2 M6 M4 M5 M3 M1 for the machines, the same as the right panel; chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007) shows when element weights change an order more strongly and how to balance them against the links.

![Figure 1.11](https://complexsystemsintelligence.github.io/cocross/book/figures/ch01_weighted_orders.png)

Figure 1.11. Two orders of the running example, with the counts of operations as line widths. Both have the minimum number of crossings for binary links. Weighted by the counts, the order on the right costs less, because the heaviest links of the second group run side by side instead of crossing.

### 1.6 Several tables that share their sets

The machine shop does not stop at one table. Operators are trained on some machines and not on others, and every machine needs a set of tools in its magazine. Each of these relations is a table of its own, and each shares a set with the first one: the machines appear in all three. A cell layout must respect all of them at once. A group of machines that shares parts but needs operators from two groups is not a good cell, and a tool that is needed in two cells must be bought twice or moved between them.

A collection of such tables is described by its schema graph, drawn in fig. [1.12]. Its nodes are the entity sets, here machines, parts, operators and tools, with their sizes; its edges are the relations, here the tables named uses (machines and parts), runs (machines and operators) and needs (machines and tools). Because one set is shared by all relations, the schema is a star with the machines at its centre. Other collections form chains, trees or cycles, and some contain tables of a set with itself; chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002) introduces these shapes and chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003) the matrices that represent them.

![Figure 1.12](https://complexsystemsintelligence.github.io/cocross/book/main_web5x.svg)

Figure 1.12. The schema graph of the machine shop: four entity sets as nodes and three tables as edges. The machines are shared by every table, so the schema is a star with the machines at its centre.

Figure [1.13] shows the three tables in their recorded orders, side by side so that the machines form the common rows. Each table looks disordered on its own, with 51, 19 and 51 crossings. Ordering each table alone is easy, but each table then asks for its own order of the machines, and the three requests differ. Figure [1.14] lines up the machine orders requested by the three tables and the order found by ordering all three together. Each column of boxes is one order of the machines, a band joins the positions of a machine in neighbouring columns, and crossing bands are pairs of machines whose order differs; the number under each gap counts these exchanged pairs. The directions have been aligned, because an order and its reverse are equally good. All orders agree that M2, M6 and M4 form one group and M1, M3 and M5 the other, but inside the groups they disagree.

![Figure 1.13](https://complexsystemsintelligence.github.io/cocross/book/figures/ch01_star_recorded.png)

Figure 1.13. The three tables of the machine shop in their recorded orders, with the machines as the common rows: machines and parts (left), machines and operators (middle), machines and tools (right). The title of each table gives its number of crossings.

![Figure 1.14](https://complexsystemsintelligence.github.io/cocross/book/figures/ch01_star_alone.png)

Figure 1.14. The order of the machines requested by each table of the star when it is ordered alone, and the order found by co-ordering all three tables. Boxes are machines, coloured by group; crossing bands are pairs of machines in a different order, counted under each gap.

The disagreements matter as soon as one order has to serve all tables, as it must when the three tables are drawn side by side. Table [1.2] takes the machine order requested by each table, orders the other set of every table as well as possible for it, and counts the crossings of all three tables. The operator table cannot tell machines M2, M4 and M6 apart, since all three are run by operator O1 only, and its arbitrary choice among them costs the parts table 16 crossings instead of 11. The order requested by the tool table costs the parts table 13. Co-ordering, the subject of this book, looks for one order of every set that is used in every table in which the set appears and keeps the crossings of all tables together small. Here it reaches the optimum of each of the three tables at the same time, 22 crossings in total. In this small star the machine–part table alone happens to request an order that also suits the other two, because it is the most informative of the three; with several tables of comparable weight no single table can speak for all of them, and chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) shows how the algorithm balances them.

| order requested by | machines | uses | runs | needs | total |
|---|---|---|---|---|---|
| uses alone | M2 M6 M4 M1 M5 M3 | 11 | 3 | 8 | 22 |
| runs alone | M6 M2 M4 M3 M1 M5 | 16 | 3 | 10 | 29 |
| needs alone | M2 M6 M4 M3 M5 M1 | 13 | 3 | 8 | 24 |
| co-ordered | M2 M6 M4 M5 M1 M3 | 11 | 3 | 8 | 22 |
| each table alone | – | 11 | 3 | 8 | 22 |

Table 1.2. Crossings of the three tables of the star when the machines follow the order requested by one table (the other set of each table ordered as well as possible for that machine order), when all sets are co-ordered, and when each table is ordered alone with its own order of the machines (last row).

Figures [1.15] and [1.16] show the co-ordered star in two ways. In fig. [1.15] the three tables share the co-ordered machine rows, and each table shows its blocks: the first group of machines with parts P4, P7, P2 and P5, operator O1 and tools T1 to T3; the second group with parts P6, P3 and P1, operators O2, O3 and O4 and tools T4 and T5. Machine M4 stands at the border in every table: it makes part P6 of the other group and needs tool T4 of the other group, so it is the machine that ties the two cells together. Figure [1.16] draws the same orders as a multi-layer graph. Because a star cannot be drawn on a line with every leaf next to its centre, the machines appear twice, once between parts and operators and once between operators and tools; the crossings of each table are written above its gap. The tables, the drawing and the crossing counts tell the same story, and chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012) presents the other views that the package offers.

![Figure 1.15](https://complexsystemsintelligence.github.io/cocross/book/figures/ch01_star_mosaic.png)

Figure 1.15. The co-ordered star as three tables that share the order of the machines. Each table is drawn in the co-ordered orders of its two sets, with its crossing ratio below it.

![Figure 1.16](https://complexsystemsintelligence.github.io/cocross/book/figures/ch01_star_coordered.png)

Figure 1.16. The co-ordered star as a multi-layer drawing. The machines appear twice so that every table lies between neighbouring layers; the number of crossings of each table is written above its gap.

The co-ordered star of the figures comes from a few lines of code. With the table W of the listing in section [1.4], the schema gets four labelled sets and three relations, each relation a table between two sets, and the estimator orders all four sets at once:

```
from cocross import CoCross, Schema

R = [[0, 1, 0, 1], [1, 0, 0, 0], [0, 1, 1, 1],          # runs
     [1, 0, 0, 0], [0, 1, 0, 1], [1, 0, 0, 0]]
T = [[0, 0, 0, 1, 1], [0, 1, 1, 0, 0], [0, 0, 0, 1, 1],  # needs
     [1, 1, 1, 1, 0], [0, 0, 0, 1, 1], [1, 1, 1, 0, 0]]
s = Schema()
s.add_set("machines", labels=[f"M{k}" for k in range(1, 7)])
s.add_set("parts", labels=[f"P{k}" for k in range(1, 8)])
s.add_set("operators", labels=["O1", "O2", "O3", "O4"])
s.add_set("tools", labels=["T1", "T2", "T3", "T4", "T5"])
s.add_relation("machines", "parts", W, name="uses")
s.add_relation("machines", "operators", np.array(R), name="runs")
s.add_relation("machines", "tools", np.array(T), name="needs")
model = CoCross(random_state=0).fit(s)
print(s.kind(), model.labels("machines"))
print(model.crossings_)
```

The schema is recognised as a star, the machines come in the order of fig. [1.15], and every table has its own minimum of crossings:

```
star [’M2’, ’M6’, ’M4’, ’M5’, ’M1’, ’M3’]
{’uses’: 11.0, ’runs’: 3.0, ’needs’: 8.0}
```

### 1.7 The barycentre in one picture

How can a good order be found without trying millions of them? The oldest and still the most useful idea is to place every element at the average position of its partners. If machine M4 makes the parts in positions 2, 5, 6, 7, it belongs roughly in the middle of them, at (2+5+6+7)∕4=5. Think of the parts as equal masses fixed at their positions on a ruler: the average is the point where the ruler with M4’s parts balances, the centre of mass or barycentre of M4’s partners. A machine placed at the barycentre of its parts makes the sum of the squared vertical spans of its links as small as possible, and links that are short and point in the same direction rarely cross.

Figure [1.17] carries out this step on the running example, with positions counted from 1 in this hand example. On the left the parts are in their recorded order, and each part carries its position. Each machine carries its barycentre: M1 makes the parts in positions 1, 6 and gets 3.5; M2 makes those in positions 2, 4, 7 and gets 4.33; and so on down to M6 with 4.5. On the right the machines have been sorted by their barycentres and drawn in green, the colour of the layer that has just moved. Machines M5 and M6 have the same barycentre, and a tie keeps the order the two machines had before. The sorted order M3 M1 M2 M5 M6 M4 has 44 crossings instead of 51.

![Figure 1.17](https://complexsystemsintelligence.github.io/cocross/book/main_web6x.svg)

Figure 1.17. The first half-step of the barycentre heuristic by hand. Left: the parts carry their positions (counted from 1) and every machine carries the average position of its parts, its barycentre. Right: the machines sorted by their barycentres (green, the layer that moved), with the parts unchanged.

One sort is only half of the step. Next the machines stay where they are and the parts are sorted by the average position of their machines; then the machines again, then the parts, and so on, until nothing changes. Figure [1.18] shows four of these half-steps, as drawn by the package. The first panel repeats the start with its barycentres; in each further panel the moved layer is green and carries its new barycentres, while the fixed layer carries its positions, so that every number can be checked by hand. The crossings fall from 51 to 44, 24 and 17, and the fourth half-step changes nothing, so the sweep has converged. Its result, the barycentre order of table [1.1], puts the two groups together but keeps 17 crossings, more than the optimum of 11: the barycentre is a heuristic, fast and good but not exact. The package runs it from several starting orders, keeps the best result and can refine it by local exchanges like the one of fig. [1.5]; with these additions it finds 11 crossings on the running example, the optimum.

![Figure 1.18](https://complexsystemsintelligence.github.io/cocross/book/figures/ch01_sweep.png)

Figure 1.18. The barycentre sweep on the running example, starting from the recorded order. In every half-step one layer stays fixed and carries its positions, and the other layer (green) is sorted by its barycentres, written next to its nodes. The title of each panel gives the crossings after the half-step.

The positions used for the barycentres can be put on any scale without changing the sort. The book scales them to the interval from 0 to 1, xj=p(j)∕(n−1) with p(j) counted from 0, and calls the result the barycentric coordinate of an element; M4’s barycentre on this scale is 0.667, two thirds of the way down the parts. With link values the average becomes a weighted average,

| bi=∑jwijxj∑jwij, | (1.1) |
|---|---|

in which heavy links pull an element more strongly towards their partners. With the counts of operations, M4’s links to the parts in positions 2, 5, 6 and 7 have the values 2, 4, 1, 3, and its barycentre on the scale of positions moves from 5 to 5.1: the distant part P2 now pulls with two operations against the three of part P7 at the other end. The same rule orders any number of tables: an element of a shared set averages over its partners in all tables at once. Chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) explains why sorting by barycentres reduces crossings and what it minimises exactly, chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005) compares it with other methods for one table, and chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) turns it into the co-ordering algorithm for many tables.

### 1.8 From an order to cells, and how to read both

Ordering is the first step of an analysis, not the last. Figure [1.19] shows the whole workflow that the book follows. It starts from data, one or several tables that share sets. The tables are described by a schema of sets and relations, which says what is linked with what. Co-ordering finds one order for every set, and the orders are the first result to be read. Cutting the orders into consecutive runs gives cells, groups of elements of several sets that belong together, and the cells are the second result to be read. Both results then feed views of the data, rankings of the elements and decision support. Each block of the diagram corresponds to chapters of the book, named under it.

![Figure 1.19](https://complexsystemsintelligence.github.io/cocross/book/main_web7x.svg)

Figure 1.19. The workflow of the book. Linked tables are described by a schema, co-ordered, cut into cells and passed on to views, rankings and decisions; the orders and the cells are the two results to be read along the way. The chapters that treat each step are named next to it.

An order is read in four ways, which fig. [1.20] marks on the co-ordered running example. Neighbours are similar: machines M2, M6 and M4 next to each other share most of their parts, and so do the neighbouring parts. The ends are the extremes: the first and the last machine, M2 and M3, have no part in common, and the same holds for the first and the last part, P4 and P3. A gap between neighbours in which few links continue marks a border between groups; here it lies between M4 and M1 and between P5 and P6. Elements at a border that are linked to both sides are bridges: machine M4 with its link to part P6, highlighted, is the bridge of the running example. Finally, the direction of an order carries no meaning by itself. Reversing both layers gives a drawing with the same crossings, so whether a group appears at the top or at the bottom is an accident of the algorithm; only when one set has a natural direction, such as importance or time, does the direction become informative (chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010)).

![Figure 1.20](https://complexsystemsintelligence.github.io/cocross/book/main_web8x.svg)

Figure 1.20. Reading the co-ordered running example. Neighbours in each layer share partners, the first and the last element of each layer are the most different, the dashed line marks the gap between the two groups, and the highlighted link from M4 to P6 is the bridge between them.

Cells make this reading explicit. A cell is a run of consecutive machines together with a run of consecutive parts, and a segmentation cuts both orders at the same places so that the cells line up along the diagonal of the table. The package chooses the cuts by dynamic programming so as to maximise a quality measure of the cells; the default measure, grouping efficacy, rewards links inside the cells and penalises both links outside them and empty squares inside them [[11](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@kumar:1990)]. Chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009) defines this and other measures and the algorithm. The listing below orders the running example alone and cuts it into cells, again with the table W of section [1.4]. The schema has two sets with labels and one relation; the estimator returns the orders as labels and the crossings of every relation; the segmentation returns a table of cells, with the positions of their first and last machine, their sizes and their empty squares, and the list of links that fall outside every cell:

```
from cocross import CoCross, Schema, cells

s1 = Schema()
s1.add_set("machines", labels=[f"M{k}" for k in range(1, 7)])
s1.add_set("parts", labels=[f"P{k}" for k in range(1, 8)])
s1.add_relation("machines", "parts", W, name="uses")
model = CoCross(random_state=0).fit(s1)
print(model.labels("machines"), model.labels("parts"))
print(model.crossings_)
c = cells.[segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html)(model)
print(c.table[["first", "last", "size", "n_parts", "voids"]])
ex = c.exceptional["uses"]
print([(f"M{i + 1}", f"P{j + 1}") for i, j in zip(ex.source, ex.target)])
```

```
[’M2’, ’M6’, ’M4’, ’M1’, ’M5’, ’M3’] [’P4’, ’P2’, ’P7’, ’P5’, ’P6’, ’P1’, ’P3’]
{’uses’: 11.0}
   first  last  size  n_parts  voids
0      0     2     3        4      2
1      3     5     3        3      2
[(’M4’, ’P6’)]
```

Figure [1.21] shows the result as a table in the co-ordered orders, with the two cells framed, the link outside both cells outlined and the empty squares inside the cells circled, and table [1.3] lists the cells. The reading is the same as for the drawing, but now it is a list of decisions. Each cell is a group: a machine cell with the family of parts it makes, here machines M2 M6 M4 with parts P4 P2 P7 P5, and machines M1 M5 M3 with parts P6 P1 P3. An exceptional element is a link outside every cell, here the single link from M4 to P6; in the shop it is a part that has to travel to a machine of the other cell, and the analyst decides whether to accept the transport, duplicate the machine or reroute the part. A void is an empty square inside a cell, here 4 of them, among them the hole of M2 and P5 already seen in fig. [1.2]; a few voids are harmless, but many mean that a cell is too loose and should be split. The grouping efficacy, 0.77, condenses these counts into one number: the 17 links inside the cells divided by the total of all links and voids.

![Figure 1.21](https://complexsystemsintelligence.github.io/cocross/book/figures/ch01_cells.png)

Figure 1.21. The co-ordered running example cut into two cells (framed). The link outside both cells is outlined and the empty squares inside the cells are circled.

| cell | machines | parts | links | voids | density |
|---|---|---|---|---|---|
| 1 | M2 M6 M4 | P4 P2 P7 P5 | 10 | 2 | 0.83 |
| 2 | M1 M5 M3 | P6 P1 P3 | 7 | 2 | 0.78 |

Table 1.3. The two cells of the running example: their machines and parts, the links inside each cell, the empty squares (voids) and the share of filled squares (density).

The orders and the cells are the inputs of the last part of the workflow. A co-ordered table can be drawn in many ways, and chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012) collects the views. When one set is ordered by importance or by time, an order of another set becomes a ranking, and chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010) reads it as one. When one layer holds criteria in order of priority and the other alternatives, every crossing is a pair of alternatives that two criteria judge differently, and chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011) turns the remaining crossings into a map of conflicts. Chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013) asks whether a single link is surprising and whether a table has any structure at all.

### 1.9 A first real table: the Southern Women

The running example was made up so that its structure is known. The first real table of the book is one of the most studied tables of social science. In the 1930s Allison Davis, Burleigh Gardner and Mary Gardner recorded which of eighteen women of a town in the American South took part in which of fourteen social events over nine months [[12](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@davis:1941)]. The table has 18 rows, 14 columns and 89 attendances. Breiger [[13](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@breiger:1974)] used it to show the duality of persons and groups: women are similar when they attend the same events, and events are similar when the same women attend them. That is exactly the double reading that co-ordering offers.

Figure [1.22] shows the table twice. On the left the women are listed alphabetically by surname and the events by date, as a clerk might record them; the table has 1625 crossings and a crossing ratio of 0.96, no better than a random order. On the right the same table is co-ordered and cut into two cells. It has 605 crossings and a ratio of 0.36. Two social circles appear. The first group of women, from Charlotte to Pearl, attends the early events E1 to E6; the second group, from Dorothy to Katherina, attends the later events E9 to E14. Events E7 and E8 are attended by both circles and stand between the two blocks, and 14 of the 15 attendances outside the cells fall on them and on E9. The cut between the two groups of women coincides with the split that Davis and his co-authors described from their fieldwork. They printed the table in an order of their own, arranged by hand, which has 728 crossings (ratio 0.43); the co-ordered table shows the same circles with fewer crossings.

![Figure 1.22](https://complexsystemsintelligence.github.io/cocross/book/figures/ch01_davis_heatmaps.png)

Figure 1.22. Davis’ Southern Women: eighteen women and fourteen social events. Left: women alphabetically by surname, events by date. Right: both co-ordered and cut into two cells, framed; attendances outside the cells are outlined.

The women at the border of the two circles are the interesting ones. Ruth and Pearl, at the end of the first group, attend event E9, which the cut gives to the second circle; Dorothy and Verne, at the start of the second group, attend event E8, and Verne also E7, which the cut gives to the first. These women bridge the circles, as machine M4 bridged the two cells of the running example. The two-layer drawing of fig. [1.23] makes their role visible in another way. The links of each circle form a fan from its women to its events, and most crossings lie where the two fans meet, around E7, E8 and E9. A crossing there is a pair of attendances that pulls a woman or an event towards both circles at once; the crossings that no order can remove are the overlap of the circles. The worked example at the end of this chapter repeats the analysis in code, compares several ways of ordering the table and prints the groups.

![Figure 1.23](https://complexsystemsintelligence.github.io/cocross/book/figures/ch01_davis_drawing.png)

Figure 1.23. The co-ordered Southern Women as a two-layer drawing, women on top and events below, every crossing dotted. The links of the two circles form two fans, and the crossings concentrate where the fans meet, around events E7, E8 and E9.

### 1.10 Worked example: a first look at the Southern Women

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch01a_first_look.ipynb)[This example in the gallery, with its notebook and script: `ch01a_first_look.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch01a_first_look.html)

Davis, Gardner and Gardner recorded in the 1930s which of eighteen women of a Southern town attended which of fourteen social events. This example takes the table from the shipped data, measures how readable it is in two given orders, co-orders it, compares the co-ordered result with other ways of ordering one table, cuts it into cells and reads the groups and the women who bridge them. It repeats in code the analysis of the last section of this chapter.

The example is the script examples/book/ch01a_first_look.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch01a_first_look.html) shows it with its outputs and offers it as a notebook.

#### 1.10.1 Loading the table

The data set is a schema with two entity sets, woman and event, and one relation, attends. The women are listed in the order in which Davis and his co-authors printed them, the events by date.

```
import numpy as np
import pandas as pd

from cocross import CoCross, cells, datasets, metrics, seriate

s = datasets.[davis_southern_women](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.davis_southern_women.html)()
rel = s.relations[0]
W = rel.matrix.toarray()
women = [w.split()[0] for w in s.sets["woman"].labels]
events = list(s.sets["event"].labels)
print(s)
print("attendances:", int(W.sum()), " density:", round(W.mean(), 3))
```

```
Schema(sets=[woman(18), event(14)], relations=[attends[core]], kind=’pair’)
attendances: 89  density: 0.353
```

#### 1.10.2 A first inspection

Before ordering anything it helps to know how busy each element is. The number of events of a woman and the number of guests of an event are the degrees of the two sets; a few very busy elements would dominate any picture, and elements without links could not be placed.

```
deg_w = pd.Series(W.sum(1), index=women).sort_values(ascending=False)
deg_e = pd.Series(W.sum(0), index=events).sort_values(ascending=False)
print("events per woman:", deg_w.head(4).to_dict(), "...")
print("guests per event:", deg_e.head(4).to_dict(), "...")
print("smallest degrees:", int(deg_w.min()), int(deg_e.min()))
```

```
events per woman: {’Evelyn’: 8.0, ’Theresa’: 8.0, ’Nora’: 8.0, ’Laura’: 7.0} ...
guests per event: {’E8’: 14.0, ’E9’: 12.0, ’E7’: 10.0, ’E5’: 8.0} ...
smallest degrees: 2 3
```

#### 1.10.3 How readable are the given orders?

The crossings of the two-layer drawing measure how far an order is from showing the structure, and the crossing ratio divides them by their expectation under random orders. The published order is compared with an alphabetical order of the women by surname.

```
names = list(s.sets["woman"].labels)
alpha = np.array(sorted(range(18), key=lambda i: names[i].split()[1]))
cols = np.arange(W.shape[1])
print("expected crossings:", metrics.[expected_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.expected_crossings.html)(W))
for label, rows in [
    ("published", np.arange(18)),
    ("alphabetical", alpha),
]:
    c = metrics.[crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html)(W, rows, cols)
    r = metrics.[crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html)(W, rows, cols)
    print(f"{label:>12}: {c:5.0f} crossings, ratio {r:.2f}")
```

```
expected crossings: 1690.0
   published:   728 crossings, ratio 0.43
alphabetical:  1625 crossings, ratio 0.96
```

#### 1.10.4 Co-ordering the table

The estimator orders both sets. With one relation it alternates barycentre sorts of the two sets from several starts and keeps the best result. The orders are returned as indices in orders_ and as labels by labels.

```
import textwrap

model = CoCross(random_state=0).fit(s)
ro, co = model.orders_["woman"], model.orders_["event"]
print("crossings:", model.crossings_["attends"])
print("ratio:", round(metrics.[crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html)(W, ro, co), 3))
print(textwrap.fill("women: " + " ".join(women[i] for i in ro), 70))
print("events:", " ".join(events[j] for j in co))
```

```
crossings: 605.0
ratio: 0.358
women: Charlotte Brenda Evelyn Laura Theresa Frances Eleanor Ruth
Pearl Dorothy Verne Olivia Flora Helen Myra Nora Sylvia Katherina
events: E4 E1 E3 E2 E5 E6 E7 E8 E9 E11 E12 E10 E14 E13
```

#### 1.10.5 Other ways to order one table

seriate.[compare](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.compare.html) runs several single-table methods on the same table and reports the crossings and ratio of each, the bond energy (the sum of products of neighbouring entries, which the bond energy algorithm maximises) and the time. The crossing minimisers find the fewest crossings; the classical methods optimise other criteria, and chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005) explains each of them.

```
methods = ["identity", "random", "degree", "barycenter"]
methods += ["spectral", "ra", "bea", "olo"]
table = seriate.[compare](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.compare.html)(W, methods, random_state=0)
print(table[["crossings", "ratio", "bond_energy"]].round(2))
```

```
            crossings  ratio  bond_energy
method
identity       728.00   0.43       116.00
random        1594.33   0.94        59.67
degree        2036.00   1.20        92.00
barycenter     605.67   0.36       115.00
spectral       731.00   0.43       115.00
ra             619.00   0.37       118.00
bea            736.00   0.44       125.00
olo           1176.00   0.70       118.00
```

#### 1.10.6 Does the result depend on the start?

The barycentre heuristic can end in different local optima from different starting orders. Running the estimator with one start and with eight starts for five seeds shows how stable the result is. A single start is the spectral order, whatever the seed, and stops a few crossings above the best result; eight starts reach the same order for every seed.

```
study = {}
for n_init in (1, 8):
    fits = [CoCross(n_init=n_init, random_state=k) for k in range(5)]
    study[n_init] = [f.fit(s).crossings_["attends"] for f in fits]
seeds = [f"seed {k}" for k in range(5)]
print(pd.DataFrame(study, index=seeds).T.rename_axis("n_init"))
```

```
        seed 0  seed 1  seed 2  seed 3  seed 4
n_init
1        610.0   610.0   610.0   610.0   610.0
8        605.0   605.0   605.0   605.0   605.0
```

#### 1.10.7 Cutting the orders into cells

A segmentation cuts both orders at the same places, so that every cell is a run of women with a run of events. Trying two to four cells shows the trade-off: more cells are tighter, with fewer empty squares inside them (voids), but cut off more attendances (exceptional elements). The grouping efficacy weighs both and rises slightly with three or four cells; the two-cell cut is the one that matches the two circles of the fieldwork, and the rest of the example uses it.

```
rows = {}
for k in (2, 3, 4):
    c = cells.[segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html)(model, n_cells=k)
    rows[k] = {
        "sizes": c.sizes,
        "efficacy": round(c.efficacy, 3),
        "exceptional": len(c.exceptional["attends"]),
        "voids": c.voids["attends"],
    }
print(pd.DataFrame(rows).T.rename_axis("cells"))
```

```
              sizes efficacy exceptional voids
cells
2            [9, 9]    0.525          15    52
3         [7, 6, 5]    0.566          25    24
4      [8, 3, 3, 4]    0.571          25    23
```

#### 1.10.8 Reading the two circles

With two cells the women split into the two social circles. The data set keeps the groups that Davis and his co-authors described from their fieldwork in meta, so the cut can be checked against them.

```
c2 = cells.[segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html)(model, n_cells=2)
lab_w, lab_e = c2.labels["woman"], c2.labels["event"]
for k in range(2):
    who = " ".join(women[i] for i in ro if lab_w[i] == k)
    what = " ".join(events[j] for j in co if lab_e[j] == k)
    print(textwrap.fill(f"circle {k + 1}: {who}", 70))
    print("  events:", what)
truth = s.meta["groups"]["woman"]
print("same split as Davis:", len(set(zip(truth, lab_w))) == 2)
```

```
circle 1: Charlotte Brenda Evelyn Laura Theresa Frances Eleanor Ruth
Pearl
  events: E4 E1 E3 E2 E5 E6 E7 E8
circle 2: Dorothy Verne Olivia Flora Helen Myra Nora Sylvia Katherina
  events: E9 E11 E12 E10 E14 E13
same split as Davis: True
```

#### 1.10.9 Where do the crossings sit?

Every crossing involves two links, and each link has a woman at one end and an event at the other. Counting, for every element, the crossings in which its links take part shows where the remaining crossings sit. Among the events, the shared events in the middle of the order carry the most, also per attendance: the circles meet there. Among the women the counts follow the number of events, so the busiest women carry the most.

```
pw, pe = metrics.[per_element_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.per_element_crossings.html)(W, ro, co)
ev = pd.DataFrame(
    {"crossings": pe, "per_link": pe / W.sum(0)}, index=events
)
print(ev.sort_values("per_link", ascending=False).head(5).round(1))
wo = pd.Series(pw, index=women).sort_values(ascending=False)
print(wo.head(4).astype(int).to_dict())
```

```
    crossings  per_link
E7      202.0      20.2
E6      134.0      16.8
E8      233.0      16.6
E9      176.0      14.7
E5      108.0      13.5
{’Evelyn’: 127, ’Theresa’: 127, ’Nora’: 121, ’Laura’: 101}
```

#### 1.10.10 The co-ordered table with its cells

The heat map draws the table in the co-ordered orders with the two cells framed and the attendances outside the cells outlined. A data frame with the first names as row labels keeps the labels short.

```
from cocross import viz

frame = pd.DataFrame(
    W,
    index=pd.Index(women, name="woman"),
    columns=pd.Index(events, name="event"),
)
size = (4.9, 4.6)
fig = viz.[heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html)(frame, ro, co, cells=c2, title="", figsize=size)
```

![Figure 1.24](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch01a_1.png)

Figure 1.24. The Southern Women co-ordered and cut into two cells. The attendances outside the cells are outlined; most of them fall on the events in the middle, which both circles attend.

#### 1.10.11 What to do next

The same steps work for any table of two sets: load it as a schema (chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002)), co-order it, compare the order with a few alternatives, cut it into cells and read the groups, the exceptions and the bridges. Chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) explains what the crossings and the ratio measure, chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009) how the cells are chosen, and chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014) returns to the Southern Women as a full case study.

### 1.11 How the book is organised

The book has four parts that follow the workflow of the previous sections, from the description of linked tables to their co-ordering and to the reading of the results; fig. [1.25] shows them with their chapters.

![Figure 1.25](https://complexsystemsintelligence.github.io/cocross/book/main_web9x.svg)

Figure 1.25. The four parts of the book and their chapters. Part I builds the vocabulary, Part II the algorithms, Part III the extensions and the readings of the results, and Part IV applies and evaluates the method.

Part I lays the foundations. Chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002) shows how linked tables are described as sets and relations, how they are read from data frames, spreadsheets, graphs and RDF knowledge graphs, and which shapes their schemas take. Chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003) catalogues the kinds of structure that a table can contain and the structured block matrices of collections of tables. Chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) defines crossings precisely, counts them, weights them, explains barycentric coordinates and the energy behind them, and derives the expected number of crossings used in the crossing ratio.

Part II turns the ideas into algorithms. Chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005) orders a single table, with the barycentre and its relatives and with the classical seriation methods, and compares them. Chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) co-orders many tables, starting from the star algorithm and extending it to chains, trees, cycles and tables of a set with itself, including an ordering that keeps cells whole.

Part III extends the method and reads its results. Chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007) treats weights, signs and uncertainty, chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008) context tables, anchors and orders that change over time, chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009) the cutting of orders into cells, chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010) orders as rankings, chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011) crossings as conflicts in multi-criteria decisions, chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012) the catalogue of views, and chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013) anomalies and statistical tests.

Part IV applies and evaluates. Chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014) works through case studies from manufacturing, systems engineering, university rankings, social networks, knowledge graphs and supply chains, and chapter [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015) reports benchmarks, discusses the situations in which co-ordering is the wrong tool and describes the design of the software. The appendices give an overview of the software, every public function, the data sets and generators, the parameters and the proofs.

In a nutshell: Seeing structure by ordering

- The order of the rows and the columns decides whether a table shows its blocks, bands, triangles and exceptions; reordering adds nothing and removes nothing.
- A table is a two-layer drawing. Two links cross when their elements lie in opposite orders, and the number of crossings measures how far an order is from showing the structure; divided by its value for random orders it gives the crossing ratio.
- A link value says how strongly two elements belong together, an element weight how much one element matters; both make some crossings more costly than others and choose among orders that are equally good for binary links.
- Tables that share sets form a schema, a star when one set is shared by all; co-ordering gives every set one order that serves every table in which it appears.
- The barycentre places each element at the average position of its partners; alternating such sorts reduces crossings quickly.
- An order is read by its neighbours, ends, gaps and bridges, never by its direction alone; cells cut from the orders give groups, exceptional elements and voids.
