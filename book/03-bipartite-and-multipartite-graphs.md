# 3 Bipartite and multipartite graphs

> Chapter 2 described linked tables as entity sets, relations and a schema. This chapter looks at the graphs behind them.

Source: https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html

## Chapter 3
Bipartite and multipartite graphs

Chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002) described linked tables as entity sets, relations and a schema. This chapter looks at the graphs behind them. After reading it you will be able to name the typical structures of a single two-mode table (complete, blocks, bicliques, nested, banded, staircase, checkerboard, random, power law) and of a one-mode table (Robinson, modular), and say how many crossings each leaves in its best order; to see how tables that share sets merge into one multipartite graph; to draw such a graph in three ways, as layers, as a schema graph and as a structured block matrix; to predict the block pattern of the matrix from the shape of the schema; to recognise the multipartite graphs behind bills of materials, traceability chains, quality function deployment, bibliographic data, event logs, knowledge graphs and ecological tables; and to generate test data for all of them.

A single table can hide many different structures, and a collection of tables can be arranged in many different shapes. Both questions matter before any algorithm is run. The structure of a table decides what a good order can show at all: a table made of separate groups becomes a staircase of blocks, a table whose rows are nested inside each other becomes a triangle, and a random table stays a cloud however it is ordered. The shape of a collection decides how the orders of the sets depend on each other and what a picture of the whole collection looks like. The kinds of two-mode and one-mode tables come first; collections of tables then merge into multipartite graphs, represented by the structured block matrix, and the families of applications and the generators that plant every pattern for testing close the chapter.

### 3.1 Kinds of bipartite graphs

A two-mode table is a bipartite graph (section [2.1](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-300002.1)), and bipartite graphs come in a small number of recurring kinds. The kinds are best seen on tiny examples that can be checked by hand. Figure [3.1] draws six tables of six rows and six columns, each in the order that shows its structure, and writes under each the number of crossings of its two-layer drawing in that order and the smallest number that any order achieves, computed by the exact method of chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005).

![Figure 3.1](https://complexsystemsintelligence.github.io/cocross/book/main_web21x.svg)

Figure 3.1. Six kinds of bipartite graph as six-by-six tables, each in the order that shows its structure. Under each table: the crossings of its two-layer drawing in the order shown, and the smallest number of crossings over all orders. Only the checkerboard is drawn in an order that is far from the best; reordering turns it into two blocks.

The complete bipartite graph links every row to every column. It has no structure to reveal, and every order gives the same picture and the same number of crossings: every pair of rows and every pair of columns cross exactly once, so a table of nA rows and nB columns has (nA2)(nB2) crossings, 225 for the six-by-six table. A complete table is the worst case of the crossing count and the reason why the crossing ratio of chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004), which divides by the expected count, is a better yardstick than the raw number.

A table of blocks consists of groups of rows that link only to their own group of columns; within a block, links may be dense or sparse. When every block is complete, the groups are bicliques, complete bipartite subgraphs, and the graph falls apart into separate components. In the right order the blocks line up along the diagonal, and the only crossings left are those inside the blocks, 18 for the two complete three-by-three blocks. Blocks are what the cell formation problem of the machine shop looks for, and they are the main target of co-ordering.

A nested table has rows whose sets of columns are contained in each other: the row with the fewest links uses a subset of the columns of the next row, and so on. Ecologists know the pattern from species that occur on islands, where poor islands hold subsets of the species of rich ones. In a good order the ones form a triangle. The triangle can be drawn with its right angle in any corner, and the crossing count is not indifferent to the choice: the lower-left triangle of fig. [3.1] has 35 crossings, the same table with its rows reversed, an upper-left triangle, 105. Crossing minimisation prefers the orientation in which the links lie close to the main diagonal; a nested order that puts the richest row first is not a crossing-minimal one.

A banded table has its ones in a band along the diagonal: each row links to a run of consecutive columns, and the runs move steadily from left to right. The general form, in which every row is one run of ones but the runs may have different lengths, is a table with the consecutive ones property, and a staircase is a band whose steps are wide. Banded tables arise wherever rows and columns follow one hidden scale: archaeological graves and artefact types ordered by time, or genes and probes ordered along a chromosome [[24](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@atkins:1998)]. In the right order the band has very few crossings, 5 in the example, all between neighbouring rows.

A checkerboard interleaves two groups: odd rows link to odd columns and even rows to even columns. Drawn in that order it has 54 crossings; sorted by group it becomes two complete blocks with 18. The checkerboard is the standard example of a table that looks structured to a human eye but hides blocks in disguise.

A random table, finally, places its links without any pattern. Even a random table has a best order, and for a small table the best order looks deceptively tidy: the six-by-six table of the figure has 8 crossings in its best order, against 35.5 expected in a random order. With many rows and columns the effect fades, and the crossing ratio of a large random table stays well above that of any structured one. A power-law table, in which a few rows and columns hold most of the links, is a random table with very unequal degrees; it is common in real data, from customer purchases to citations, and its best order puts the heavy elements in the middle, where their many links cross least.

#### 3.1.1 The kinds on realistic tables

The generator datasets.[bipartite_pattern](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.bipartite_pattern.html) draws tables of every kind at any size, with optional noise, and returns the planted structure with them. It hides the structure by shuffling the rows and columns and returns the planted orders in truth, so that a method can be judged by how well it recovers them.

```
from cocross import datasets
from cocross.metrics import crossing_ratio
w, truth = datasets.[bipartite_pattern](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.bipartite_pattern.html)("banded", 20, 24, noise=0.05)
print(w.shape, int(w.sum()), truth["kind"], truth["one_mode"])
print(sorted(truth))
print(crossing_ratio(w), crossing_ratio(w, truth["row_order"],
                                        truth["col_order"]))
```

```
 122 banded False
[’col_labels’, ’col_order’, ’kind’, ’labels’, ’one_mode’, ’orders’, ’params’, ’planted_crossings’, ’row_labels’, ’row_order’]
0.9081542537533117 0.29496614659994114
```

The shuffled table has a crossing ratio close to one, as a random order should; in the planted order the ratio falls to below a third. The five per cent of flipped entries keep it from falling further.

![Figure 3.2](https://complexsystemsintelligence.github.io/cocross/book/figures/ch03_gallery_blocks.png)

Figure 3.2. Block-like kinds of bipartite graph, twenty rows by twenty-four columns. Top row: the table shuffled; middle row: in the planted order; bottom row: co-ordered. The number under each panel is the crossing ratio of the order shown (zero for a perfect order, one for a random one).

Figure [3.2] shows the block-like kinds at a realistic size. Read it column by column. The complete table is the same in all three rows and keeps a ratio of one: it has nothing to reveal. Blocks and bicliques are invisible in the shuffled table and clear in the planted order; co-ordering recovers them, and for the blocks it even finds fewer crossings than the planted order, because it also sorts the rows inside each block. With eight per cent noise the blocks are still found, but the scattered noise links keep the ratio at 0.28. The checkerboard shows why the planted order is not always the best one: its planted order is the interleaved checkerboard, with a ratio of 0.89, while co-ordering sorts it into two blocks with a ratio of 0.34. The random table has no planted order at all, yet co-ordering pushes its ratio down to 0.43; this is the residual tidiness of the previous paragraph, and a warning that a moderately low ratio alone does not prove structure.

![Figure 3.3](https://complexsystemsintelligence.github.io/cocross/book/figures/ch03_gallery_orders.png)

Figure 3.3. Order-like kinds of bipartite graph: nested, power law, banded, staircase, a band with eight per cent noise, and a one-mode Robinson table. The rows are as in the previous figure: shuffled, planted order, co-ordered; the numbers are crossing ratios.

The order-like kinds of fig. [3.3] tell a different story. Banded and staircase tables are recovered exactly, with the same crossings as the planted order, and the noisy band nearly so. The nested table is turned from the planted upper triangle, with a ratio of 1.38, above one, into a lower triangle with 0.62; this is the orientation effect of the six-by-six example at full size. The power-law table is planted in the order of decreasing degree, which is no better than random; co-ordering brings the ratio down to 0.34 by gathering the light elements around the heavy ones. The Robinson table, a one-mode kind discussed in section [3.2], is recovered with its band of similarities along the diagonal.

Table 3.1. The kinds of bipartite graph of figs. [3.2]and [3.3]: number of links, expected crossings in a random order, and crossings and crossing ratio in the planted order and in the co-ordered order.

| kind | size | links | expected | planted | ratio | found | ratio |
|---|---|---|---|---|---|---|---|
| complete | 20×24 | 480 | 52440 | 52440 | 1.00 | 52440 | 1.00 |
| blocks | 20×24 | 79 | 1426 | 228 | 0.16 | 141 | 0.10 |
| bicliques | 20×24 | 120 | 3300 | 600 | 0.18 | 600 | 0.18 |
| noisy blocks | 20×24 | 92 | 1922 | 798 | 0.42 | 547 | 0.28 |
| checkerboard | 20×24 | 185 | 7801 | 6912 | 0.89 | 2680 | 0.34 |
| random | 20×24 | 96 | 2074 | 2105 | 1.02 | 892 | 0.43 |
| nested | 20×24 | 241 | 12808 | 17697 | 1.38 | 7920 | 0.62 |
| power law | 20×24 | 58 | 724 | 775 | 1.07 | 248 | 0.34 |
| banded | 20×24 | 114 | 2976 | 297 | 0.10 | 297 | 0.10 |
| staircase | 20×24 | 144 | 4702 | 943 | 0.20 | 943 | 0.20 |
| noisy band | 20×24 | 134 | 4088 | 1651 | 0.40 | 1497 | 0.37 |
| Robinson | 20×20 | 144 | 4659 | 1596 | 0.34 | 1596 | 0.34 |

Table [3.1] lists the numbers behind the two figures. Three groups stand out. For blocks, bicliques, banded and staircase tables the planted order is essentially optimal and co-ordering matches or beats it. For the checkerboard, the nested and the power-law tables the planted order is not a crossing-minimal one, and co-ordering finds a different, better order. For the complete and the random table there is nothing to plant, and the ratio of the best order is a measure of how much structure is not there. The tables of this chapter suggest a rule of thumb: a ratio below about 0.2 signals strong structure, a ratio between about 0.3 and 0.5 is what noise, overlap or a random table of moderate size can produce, and a ratio near one means that the table has no order to show. The rule depends on the size of the table, as section [4.7](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-860004.7) shows, and the permutation tests of chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013) replace it with a proper comparison.

![Figure 3.4](https://complexsystemsintelligence.github.io/cocross/book/figures/ch03_pattern_drawings.png)

Figure 3.4. Small tables of six kinds, seven rows by eight columns, drawn as two-layer graphs in their co-ordered orders. Dots mark the crossings that remain; their number is written above each drawing.

The same kinds look different as drawings. Figure [3.4] shows small tables of seven rows and eight columns in their co-ordered orders. Blocks become separate bundles of links with crossings only inside each bundle, 12 in all; bicliques become dense bundles, whose 54 crossings are unavoidable; the banded table becomes a ladder whose rungs cross only their neighbours. The nested table keeps 70 crossings even in its best order, because its heavy rows fan out over all columns, and the random table, 56 crossings, shows no bundles at all. The drawing makes plain what the ratio summarises: crossings that remain in the best order are a property of the data, not a failure of the method.

![Figure 3.5](https://complexsystemsintelligence.github.io/cocross/book/figures/ch03_noise.png)

Figure 3.5. Crossing ratio as noise is added to four kinds of table of thirty rows and forty columns, averaged over three random tables per level. Solid lines: the co-ordered order; dashed lines: the planted order. The dotted line at one is the level of a random order.

Real tables are never clean, and fig. [3.5] shows how quickly structure fades under noise. The horizontal axis is the share of entries flipped from zero to one or from one to zero; the vertical axis is the crossing ratio. For blocks and bands the ratio rises from 0.14 and 0.12 without noise to about 0.47 at ten per cent noise and 0.64 at twenty, and the co-ordered order stays at or below the planted one: once noise is present, the planted order is no longer the best order, and a method that minimises crossings will find a slightly different one. The checkerboard behaves like blocks once it is sorted, and its dashed planted line stays near one. The nested table starts high, at 0.64, because even its best order has many crossings, and its planted line lies above one. The figure gives a sense of scale for real data: a ratio of about 0.47 can still hide clear blocks if one entry in ten is noise.

### 3.2 One-mode tables

A one-mode table is ordered by one order on both axes (section [2.1](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-300002.1)), and its typical structures differ from those of two-mode tables. A Robinson matrix is a symmetric table of similarities whose entries decrease, or at least do not increase, when one moves away from the diagonal along a row or a column [[6](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@robinson:1951)]. It is the one-mode counterpart of a band: elements lie on a hidden line, and each is most similar to its neighbours on that line. Robinson matrices were introduced for the chronological ordering of archaeological deposits, and seriation in the narrow sense is the search for an order that makes a similarity table as close to Robinson form as possible. A modular one-mode table, such as a design structure matrix of a product with several subsystems, consists of dense blocks on the diagonal, possibly joined by a few bus elements that interact with everything [[16](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@steward:1981), [17](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@browning:2016), [25](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@eppinger:2012)]. A co-occurrence table counts how often two elements appear together, such as characters in the same chapter of a novel, and usually mixes both structures: tight groups, a few central elements, and chains between groups.

![Figure 3.6](https://complexsystemsintelligence.github.io/cocross/book/figures/ch03_onemode.png)

Figure 3.6. Three one-mode tables in their recorded order (top) and co-ordered (bottom): a Robinson matrix of thirty elements on a hidden line, a design structure matrix of thirty components in four modules with two bus components, and the co-appearance table of the seventy-seven characters of Les Misérables. Numbers are crossing ratios.

Figure [3.6] shows one table of each kind. The Robinson matrix, generated with bipartite_pattern("robinson"), is a cloud in the recorded order, with ratio 1.03, and becomes a clean band with ratio 0.39 after co-ordering. The design structure matrix of datasets.[make_dsm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_dsm.html) has four modules and two bus components; co-ordering brings the ratio down from 1.06 to 0.52 and gathers the modules, but the two buses, whose links run through every module, pull some modules apart: the share of modules kept in one piece is only 0.5. This is the known weakness of pure crossing minimisation on modular tables, which chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) repairs with a cell-preserving variant. The co-appearance table of Les Misérables [[26](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@knuth:1993)], loaded with datasets.[les_miserables](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.les_miserables.html), is already partly ordered in its recorded form, the order in which the characters enter the novel, with ratio 0.5; co-ordering halves it to 0.26 and shows the groups of characters around Valjean, the Thénardiers and the students of the barricade as dense squares along the diagonal.

### 3.3 Collections of bipartite graphs

Most data sets of this book consist of several tables that share their sets. Each table is a bipartite graph between two sets, and the tables are glued together at the sets they share: the elements of a shared set are the same nodes in every table that contains them. The result is a single graph whose nodes fall into k classes, the entity sets, and whose edges join nodes of two classes, or of the same class when a table is one-mode. A graph whose nodes are split into k classes with edges only between different classes is called k-partite or multipartite; with one-mode tables the graph also has edges inside some classes, and we keep the name for this more general case, as the literature on multi-type relational data does [[27](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@long:2006)].

![Figure 3.7](https://complexsystemsintelligence.github.io/cocross/book/main_web22x.svg)

Figure 3.7. Three tables that share the set B (left) merge into one 4-partite graph (right). The four elements of B are the same nodes in all three tables; in the merged graph every edge still joins two different sets, and the order of B must serve all three tables at once.

Figure [3.7] glues three small tables. On the left, the table A × B, the table B × C and the table B × D each have their own copy of the four elements b1 to b4. On the right the copies are merged into one layer, and the twelve edges of the three tables become one graph of twelve nodes in four classes. The merge changes nothing in the tables, but it changes the ordering problem: each table alone would choose its own order of B, and the merged graph allows only one. This is the reason why co-ordering is more than ordering each table separately, and the reason why a multipartite graph, not a list of tables, is the natural object of this book.

Formally, a multipartite graph of k sets V1,…,Vk with np=|Vp| elements has one relation matrix Wpq∈ℝnp×nq for every pair of sets that are linked, and possibly a one-mode matrix Wpp for a set with internal links. Its schema graph GS (section [2.5](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-370002.5)) has an edge between p and q whenever Wpq exists. The schema graph is the skeleton of the multipartite graph: it says which pairs of sets may be linked, while the matrices say which elements are.

### 3.4 Three ways to draw a multipartite graph

A multipartite graph can be drawn in three complementary ways, and each answers a different question. The layered drawing places every set on its own line and draws every link; it shows individual elements and their links, and its crossings measure how well the orders fit. The schema graph draws every set as one node and every relation as one edge; it shows which sets are linked and nothing about the elements. The block matrix stacks all sets along both axes of one large matrix and fills a block for every relation; it shows all links of all relations at once, with no crossings to worry about, and the pattern of its blocks shows the schema.

![Figure 3.8](https://complexsystemsintelligence.github.io/cocross/book/main_web23x.svg)

Figure 3.8. One small multipartite graph drawn three ways. The layered drawing (a) shows every element and link of the two relations R and S; the schema graph (b) shows only the sets and relations; the block matrix (c) holds both relations twice, as R and S above the diagonal and as their transposes (pale) below it, with thin lines between the sets.

Figure [3.8] draws one tiny graph in the three ways. The graph has two elements in A, three in B and two in C, the relation R between A and B and the relation S between B and C, four links each. The layered drawing (a) needs three lines and shows that the given orders produce no crossings. The schema graph (b) is a chain of three sets. The block matrix (c) is a seven-by-seven matrix with 16 non-zero entries: R occupies the block of rows a1, a2 and columns b1 to b3, S the block of rows b1 to b3 and columns c1, c2, and their transposes the mirrored blocks. The blocks A × C and the diagonal blocks are empty, because there is no relation between A and C and no one-mode relation. In code the block matrix is one method call.

```
import numpy as np
from cocross import Schema
s = Schema()
s.add_relation("A", "B", np.array([[1, 1, 0], [0, 1, 1]]), name="R")
s.add_relation("B", "C", np.array([[1, 0], [1, 1], [0, 1]]), name="S")
B, offsets = s.block_matrix()
print(offsets)
print(B.toarray().astype(int))
```

```
{’A’: (0, 2), ’B’: (2, 5), ’C’: (5, 7)}
[[0 0 1 1 0 0 0]
 [0 0 0 1 1 0 0]
 [1 0 0 0 0 1 0]
 [1 1 0 0 0 1 1]
 [0 1 0 0 0 0 1]
 [0 0 1 1 0 0 0]
 [0 0 0 1 1 0 0]]
```

The offsets say where each set starts and stops along the axes, so that every block can be cut out again.

The three views scale differently. A layered drawing of a realistic multipartite graph is readable only when the orders are good and the number of links is moderate. The data set used in the next figures is a generated bill of materials (datasets.[make_multipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_multipartite.html)) with five sets, products, assemblies, parts, materials and suppliers, 62 elements in all, and five relations, among them a one-mode table of interfaces between parts; three groups of elements are planted across all sets.

![Figure 3.9](https://complexsystemsintelligence.github.io/cocross/book/figures/ch03_bom_multipartite.png)

Figure 3.9. A generated bill of materials, co-ordered, drawn in four layers: products, assemblies, parts and suppliers. Numbers above the gaps count the crossings of each relation; the green arcs beside the part layer are the one-mode interface table, whose crossings are counted below.

The layered drawing of fig. [3.9] shows four of the five sets in their co-ordered orders. The three planted groups appear as three bands running from left to right: assemblies A12 to A1, parts Pt18 to Pt6 and suppliers S2 to S9 form the first band, and the other two follow below. The assemblies, parts and suppliers each fall into exactly one run per group. The products do not quite: their block contiguity is 0.5, because product Pr6 of the first group has a noise link to assembly A6 of the third group; the average position of its two assemblies, A1 and A6, falls among the assemblies of the second group, and the product lands there, next to Pr2. The relations differ in how well the common orders suit them: the product–assembly table has a crossing ratio of 0.09, the assembly–part table 0.2 and the part–supplier table 0.16. The interface arcs, drawn beside the parts, stay inside the groups. The material layer is missing because a line of layers can hold only a path through the schema; the package lists the relations it could not draw, and the next two views show everything.

![Figure 3.10](https://complexsystemsintelligence.github.io/cocross/book/figures/ch03_bom_blocks.png)

Figure 3.10. The block pattern of the bill of materials: every set on both axes, a filled block for every relation (dark) and its transpose (pale), the one-mode interface table on the diagonal (green), and grey blocks for pairs of sets without a relation.

Figure [3.10] is the schema graph written as a matrix. Each set takes a band of rows and the same band of columns, as wide as its number of elements; each relation fills its block and the mirrored block; the interface table is the green diagonal block of the parts. The pattern is that of a tree: the product row band touches only the assemblies, the assembly band the products and parts, and the part band everything else. The view is drawn by viz.[block_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.block_matrix.html) with mode="blocks", which draws the pattern and the relation names instead of the links.

![Figure 3.11](https://complexsystemsintelligence.github.io/cocross/book/figures/ch03_bom_block_links.png)

Figure 3.11. The block matrix of the co-ordered bill of materials with every link drawn. Every set is in its found order along both axes, so the planted groups form staircases in all blocks at once.

With the links drawn in, the block matrix of fig. [3.11] becomes the most complete single picture of the data. All 382 non-zero entries are visible, none hides another, and because each set has one order on both axes, the same element occupies the same row band and column band in every block. The three groups therefore appear as three steps of a staircase in every filled block, and the interface table on the diagonal shows three dense squares. The price of completeness is that every two-mode relation is drawn twice and the empty blocks take space; for schemas with many sets and few relations the compact mosaic of chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012) is often the better choice.

### 3.5 Structured block matrices

The block matrix of a multipartite graph has a name in several fields: it is a supra-adjacency matrix in the sense of multilayer networks [[28](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@kivela:2014)], whose layers here are the entity sets, engineers who work with multiple-domain matrices call it an MDM [[21](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@lindemann:2009)], and in data fusion it is the block matrix of all relations that is factorised at once [[29](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@zitnik:2015)]. For k sets in a fixed sequence it is the symmetric matrix

| B=(W11W12⋯W1kW12TW22⋯W2k⋮⋱⋮)∈ℝN×N,N=∑p=1knp, | (3.1) |
|---|---|

where Wpq is the relation between sets p and q (the sum of all parallel relations between them), Wpp a one-mode relation of set p, and every missing relation a block of zeros. The structure of B is fixed by the schema graph: block (p,q) is non-zero only if GS has an edge between p and q, and diagonal block (p,p) only if GS has a loop at p. In other words, the pattern of non-zero blocks of B is the adjacency matrix of the schema graph, loops included.

Co-ordering acts on B in a particular way. An order of set p is a permutation matrix Pp, and the orders of all sets together form the block-diagonal permutation P= diag ⁡(P1,… ⁡,Pk). The reordered block matrix is

| PBPT,with blocks PpWpqPqT. | (3.2) |
|---|---|

Every block is reordered by the orders of its own two sets, and one order acts on all the blocks of its row band and of its column band at once. This is co-ordering stated as a matrix operation: a permutation of the rows and columns of B that may move elements within their set but never across sets, and that keeps the rows and columns of one-mode blocks in the same order. An ordinary permutation of B that mixed the sets would destroy the block pattern; fig. [3.15] below shows that such a permutation can nevertheless be useful as a second view.

Schema.block_matrix(orders=None, sets=None, symmetric=True)

Returns (B, offsets): the block matrix of eq. ([3.1]) as a SciPy sparse matrix and a dictionary from set names to (start, stop) along the axes. orders: a dictionary of orders per set or a fitted model; default the input orders. sets: the sets and their sequence along the axes; default the schema order. symmetric: also fill the transposed block of every two-mode relation (with False only the block of the relation’s own direction is filled). One-mode relations sit on the diagonal and parallel relations add up. The view viz.[block_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.block_matrix.html)(model_or_schema, *, orders=None, cells=None, sets=None, mode="links", symmetric=True, labels="auto", max_elements=1200, title=None, figsize=None, theme=None) draws it, every link with mode="links" or only the block pattern with the relation names with mode="blocks".

#### 3.5.1 Which schemas give which matrix

Because the block pattern of B is the adjacency matrix of GS, each shape of schema gives a characteristic matrix, and the sequence of the sets along the axes decides how compact the pattern looks. Figure [3.12] draws the patterns for the shapes of fig. [2.14](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-37001r14).

![Figure 3.12](https://complexsystemsintelligence.github.io/cocross/book/main_web24x.svg)

Figure 3.12. The block pattern of the supra-adjacency matrix for five shapes of schema. Above: the schema graph; below: one square per pair of sets, dark for a relation, pale for its transpose, green for a one-mode relation on the diagonal, white for no relation. The sets are listed in the sequence that gives the most compact pattern.

The patterns of fig. [3.12] can be read off the schema graphs. A star with its centre listed first gives an arrowhead: a full first block row and block column and nothing else, the shape that sparse-matrix theory calls a bordered block-diagonal matrix with empty diagonal blocks. A chain listed along its path gives a block tridiagonal matrix: every set is linked only to its neighbours in the sequence, so all blocks lie next to the diagonal. A tree gives a pattern without any cycle of blocks; listing the sets in the order of a depth-first walk keeps the blocks of each subtree together. A cycle gives a block cyclic matrix: the tridiagonal band of the chain plus the two corner blocks that close the loop. One-mode relations sit on the diagonal, so a schema of one-mode tables only would give a block-diagonal matrix, and a multiple-domain matrix in the sense of Lindemann and co-authors [[21](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@lindemann:2009)] has design structure matrices on the diagonal and domain mapping matrices [[22](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@danilovic:2007)] off the diagonal.

The sequence of the sets along the axes is a choice, and it is itself an ordering problem, one level up. The block bandwidth of a sequence is the largest distance, counted in sets, between two linked sets; all non-zero blocks lie within that distance of the diagonal. A chain is exactly the connected schema that can reach block bandwidth one. A cycle cannot, but it never needs more than two: for the cycle A–B–C–D–A the sequence A, B, D, C puts every pair of linked sets at distance one or two, which turns the corner blocks of the block-cyclic form into a band of width two. A star with m leaves needs a bandwidth of at least ⌈m∕2⌉, reached by placing the centre in the middle; the arrowhead, with the centre first, has bandwidth m but is easier to read. These bandwidths are proved in chapter [E](https://complexsystemsintelligence.github.io/cocross/book/e-proofs.html#x22-707000E) (proposition [E.11](https://complexsystemsintelligence.github.io/cocross/book/e-proofs.html#x22-716001r11)). Choosing the sequence of the sets is the bandwidth problem of the small graph GS; choosing the orders within the sets is co-ordering.

![Figure 3.13](https://complexsystemsintelligence.github.io/cocross/book/figures/ch03_block_shapes.png)

Figure 3.13. The block matrices of six generated schemas with three planted groups and ten elements per set, shuffled (top) and co-ordered (bottom). Dark dots are links; grey lines separate the sets. The kind reported by the package is in brackets.

Figure [3.13] shows the same patterns on real block matrices, computed with Schema.block_matrix from schemas generated by [make_multipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_multipartite.html). In the top row the elements are shuffled: the blocks are already in place, because the block pattern depends only on the schema, but each block is a cloud. In the bottom row every set is in its co-ordered order, and every filled block becomes a staircase of three steps, the planted groups. The arrowhead of the star, the tridiagonal band of the chain, the corner blocks of the cycle and the diagonal one-mode block of the star with a design structure matrix are all visible. The last column has two parallel relations between A and B, which add up in one block, and a third relation between B and C; the package reports this schema as a star, with B in the centre.

![Figure 3.14](https://complexsystemsintelligence.github.io/cocross/book/figures/ch03_mdm.png)

Figure 3.14. A multiple-domain matrix: a design structure matrix of eighteen components and a dependency table of twelve functions on the diagonal, the component–function and component–team tables off the diagonal, all co-ordered. The empty function–team blocks are grey.

A multiple-domain matrix in the engineering sense is shown in fig. [3.14]. The diagonal holds two one-mode tables, the interfaces between components and the dependencies between functions; the off-diagonal blocks hold the domain mapping matrices that say which component realises which function and which team designs which component. After co-ordering, the component modules are dense squares on the diagonal, each module realises a contiguous group of functions, and each is designed by a contiguous group of teams: the three planted modules are all in one piece (contiguity 1). The figure is the kind of picture that engineering management reads to align product architecture with organisation [[25](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@eppinger:2012)].

![Figure 3.15](https://complexsystemsintelligence.github.io/cocross/book/figures/ch03_bom_by_cluster.png)

Figure 3.15. Two permutations of the same supra-adjacency matrix of the bill of materials. Left: sorted by set, every set in its co-ordered order (a block-diagonal permutation). Right: sorted by planted group across all sets, the sets within a group marked by the colour strips; the vermilion lines separate the groups.

The block matrix also admits a permutation that ignores the sets. Figure [3.15] sorts the 62 rows and columns of the bill of materials first by the planted group and only then by set. On the left, the familiar view sorted by set shows the schema: the tree of blocks, each with a staircase inside. On the right the same matrix, sorted by group, becomes block diagonal: 3 dense squares, one per group, each containing elements of all five sets, with the few links between groups outside the squares. The two pictures are two readings of one multipartite graph. The left one answers how the sets relate and in what orders; the right one answers which elements of different sets belong together. Co-ordering produces the left one directly, and the cells of chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009) turn it into the right one.

### 3.6 What multipartite graphs represent

The same structure appears in very different fields under different names. Figure [3.16] draws the schema graphs of seven families of applications that recur in this book; the domain is only an example in each case, and the methods do not depend on it.

![Figure 3.16](https://complexsystemsintelligence.github.io/cocross/book/main_web25x.svg)

Figure 3.16. Schema graphs of seven families of multipartite data. Boxes are entity sets, lines relations, loops one-mode relations: interfaces between components, the roof of a house of quality, citations between papers, substitutes between components.

A bill of materials breaks products into assemblies, parts and materials and names the suppliers of the parts; it is a tree, or a chain when the supplier table is left out, and its tables are the product structure that cell formation and supplier management read. A V-model traceability chain links requirements to functions, functions to components and components to tests, with a design structure matrix of the components and a direct link from tests back to the requirements they verify; the extra link closes a cycle, which is typical of engineering data. Quality function deployment translates customer needs into technical characteristics, part characteristics and process steps through a sequence of houses of quality [[30](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@chan:2002)]; the houses are a chain of two-mode tables, and the roof of each house, the correlations between technical characteristics, is a one-mode loop that may carry negative entries. Bibliographic data link authors, papers, venues and concepts, with citations between papers as a loop; the schema is a star around the papers, the network schema of section [2.3](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-340002.3) [[18](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@sun:2009b)].

An object-centric event log records events that touch several objects of several types at once, such as an order, its items and the package that ships them; counting how often two objects, or an object and an activity, occur in the same event gives a general schema with several cycles (section [2.7](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-390002.7)). A knowledge graph gives a schema with one set per class and one relation per predicate, as the product knowledge graph of section [2.4.1](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-360002.4.1) showed. In ecology, finally, the three tables of the RLQ analysis link sites to environmental variables (R), sites to species (L) and species to their traits (Q) [[31](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@doledec:1996)]; the chain environment–site–species–trait is the classical setting of the fourth-corner problem, which asks how traits relate to the environment through the sites and species that connect them [[32](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@dray:2008)].

![Figure 3.17](https://complexsystemsintelligence.github.io/cocross/book/figures/ch03_ocel_block.png)

Figure 3.17. The block matrix of a generated object-centric event log of an online shop, co-ordered: customers, items, orders, packages and activities on both axes. The large item set dominates the matrix; the item–item block on its diagonal links items that share events.

The event log of section [2.7](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-390002.7) shows what a general schema looks like as a block matrix. In fig. [3.17] all 199 objects and activities lie on both axes, and 9 relations fill most of the blocks. The co-ordered orders turn the item–order and item–package blocks into thin diagonal lines, because every item belongs to one order and one package, and the item–item block into small squares along the diagonal, the items that share events, mostly the items of one order. The activity band is narrow, eight activities, but its blocks are full: every object takes part in several activities. Such a picture is a quick check of an event log: an order whose items were shipped in packages of another customer would appear as a dot off the diagonal lines.

### 3.7 Generators for every pattern and schema

Testing a method needs data whose structure is known. The package contains generators for every kind of table and every shape of schema of this chapter, and each returns, besides the schema or the matrix, a truth dictionary with the planted structure. Table [3.2] lists them.

Table 3.2. The generators of cocross.datasetsand what they plant. Every generator shuffles the elements by default and returns the planted orders and group labels in its truth.

| generator | what it plants |
|---|---|
| [bipartite_pattern](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.bipartite_pattern.html) | one table of a given kind: blocks, biclique, complete, nested, banded, staircase, checkerboard, random, power law, Robinson; noise, link values |
| [make_star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_star.html) | a centre set with several attribute tables, aligned groups |
| [make_chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_chain.html) | a chain of sets with aligned groups |
| [make_cycle](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cycle.html) | a cycle of sets, optionally twisted so that the groups do not close |
| [make_dsm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_dsm.html) | a one-mode design structure matrix with modules and bus elements |
| [make_multipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_multipartite.html) | aligned groups on any schema given as an edge list or a networkx graph; loops become one-mode tables, parallel edges parallel relations |
| [make_signed](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_signed.html) | a signed table (or one-mode table) with positive blocks and negative links between them |
| [make_overlapping](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_overlapping.html) | blocks that share part of their rows and columns |
| [make_ocel_log](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_ocel_log.html) | an object-centric event log of an online shop |

The most general generator is [make_multipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_multipartite.html). It takes the schema as a list of edges between set names, with an optional relation name, plants k groups that are aligned across all sets, so that group g of one set links mostly to group g of its neighbours, and adds noise. The planted group labels make it possible to measure what a method recovers: datasets.[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html) gives the share of groups that form one run in an order, and datasets.[order_agreement](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.order_agreement.html) the absolute Kendall correlation between a found and a planted order, for structures such as bands where the order within the groups matters.

```
from cocross import CoCross, datasets
from cocross.datasets import block_contiguity
spec = [("product", "assembly"), ("assembly", "part"),
        ("part", "material"), ("part", "part")]
s, truth = datasets.[make_multipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_multipartite.html)(spec, k=3, sizes=12, noise=0.02)
print(s)
print(sorted(truth), truth["n_blocks"])
model = CoCross(random_state=0).fit(s)
for name in s.sets:
    print(name, block_contiguity(model.orders_[name],
                                 truth["labels"][name]))
```

```
Schema(sets=[product(12), assembly(12), part(12), material(12)], relations=[product-assembly[core], assembly-part[core], part-material[core], part-part[core]], kind=’chain’)
[’cells’, ’edges’, ’labels’, ’n_blocks’, ’orders’, ’params’] 3
product 1.0
assembly 1.0
part 1.0
material 1.0
```

datasets.[make_multipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_multipartite.html)(schema_spec, *, k=3, density=0.5, noise=0.05, random_state=0, shuffle=True, sizes=20, weights="binary")

schema_spec: edges (a, b) or (a, b, name), or a networkx graph or multigraph whose nodes may carry a size and whose edges a name; a loop (a, a) gives a symmetric one-mode table and repeated edges give parallel relations. k: number of aligned groups. density: link probability inside a group. noise: share of flipped entries. sizes: elements per set, one number or a dictionary. weights: "binary" or counts. Returns (schema, truth) with truth["labels"], truth["orders"], truth["cells"], n_blocks, edges and params. The single-table generator datasets.[bipartite_pattern](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.bipartite_pattern.html)(kind, n_rows=30, n_cols=40, *, k=4, noise=0.0, weights="binary", random_state=0, shuffle=True, density=None) returns (matrix, truth); the kinds are listed in datasets.PATTERN_KINDS.

![Figure 3.18](https://complexsystemsintelligence.github.io/cocross/book/figures/ch03_generators.png)

Figure 3.18. Star, chain and cycle schemas generated with four groups and increasing noise, co-ordered, averaged over three data sets per level. Left: total crossing ratio of the found orders (solid) and of the planted orders (dashed). Right: block contiguity of the found orders, the share of planted groups that form one run.

Figure [3.18] uses the generators for a small study that every user of the package can repeat. Star, chain and cycle schemas with four planted groups are generated with noise from zero to twenty per cent and co-ordered. Without noise every group of every set is found in one piece. As noise grows, the crossing ratio of the found orders stays below that of the planted orders, about 0.48 against 0.6 for the chain at ten per cent: co-ordering finds orders with fewer crossings than the truth. Yet the block contiguity falls quickly, to 0.38 for the chain and 0.49 for the star at ten per cent. The two curves together state a fact that the rest of the book takes seriously: with noisy data, the order with the fewest crossings breaks some groups into pieces to save a few crossings at their borders. The orders are still useful, neighbours are still similar, but the cells must be cut with care (chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009)), and chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) introduces a variant of co-ordering that keeps groups whole.

### 3.8 Worked example: structured block matrices of generated schemas

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch03a_structured_matrices.ipynb)[This example in the gallery, with its notebook and script: `ch03a_structured_matrices.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch03a_structured_matrices.html)

This example generates multipartite graphs of three shapes, a star, a chain and a cycle, writes each as a supra-adjacency (block) matrix, checks that the pattern of non-zero blocks is the adjacency matrix of the schema graph, co-orders the schemas and measures how well the planted groups are recovered as the noise grows. It ends with the permutation by groups that turns a co-ordered block matrix into a block-diagonal one.

The example is the script examples/book/ch03a_structured_matrices.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch03a_structured_matrices.html) shows it with its outputs and offers it as a notebook.

#### 3.8.1 Three schemas from one generator

[make_multipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_multipartite.html) takes the schema as a list of edges between set names and plants k groups that are aligned across all sets. The same call gives a star, a chain or a cycle; a loop would add a one-mode table.

```
import numpy as np

from cocross import CoCross, datasets, viz
from cocross.datasets import block_contiguity

SPECS = {
    "star": [("A", "B"), ("A", "C"), ("A", "D")],
    "chain": [("A", "B"), ("B", "C"), ("C", "D")],
    "cycle": [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A")],
}
schemas = {}
for name, spec in SPECS.items():
    s, truth = datasets.[make_multipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_multipartite.html)(
        spec, k=3, sizes=15, density=0.6, noise=0.03, random_state=1
    )
    schemas[name] = (s, truth)
    print(
        f"{name:6s} kind={s.kind():6s}",
        {k: v.n for k, v in s.sets.items()},
    )
```

```
star   kind=star   {’A’: 15, ’B’: 15, ’C’: 15, ’D’: 15}
chain  kind=chain  {’A’: 15, ’B’: 15, ’C’: 15, ’D’: 15}
cycle  kind=cycle  {’A’: 15, ’B’: 15, ’C’: 15, ’D’: 15}
```

#### 3.8.2 The block pattern is the schema graph

Schema.block_matrix returns the sparse supra-adjacency matrix and the offsets of the sets. Summing the links of every block gives a small matrix, one entry per pair of sets: its non-zero pattern is the adjacency matrix of the schema graph, an arrowhead for the star, a tridiagonal matrix for the chain and a band with two corners for the cycle.

```
for name, (s, truth) in schemas.items():
    B, off = s.block_matrix()
    sets = list(off)
    pattern = np.zeros((len(sets), len(sets)), dtype=int)
    for p, a in enumerate(sets):
        for q, b in enumerate(sets):
            block = B[off[a][0] : off[a][1], off[b][0] : off[b][1]]
            pattern[p, q] = int(block.nnz > 0)
    print(name, B.shape, "non-zeros:", B.nnz)
    print(pattern)
```

```
star (60, 60) non-zeros: 302
[[0 1 1 1]
 [1 0 0 0]
 [1 0 0 0]
 [1 0 0 0]]
chain (60, 60) non-zeros: 296
[[0 1 0 0]
 [1 0 1 0]
 [0 1 0 1]
 [0 0 1 0]]
cycle (60, 60) non-zeros: 392
[[0 1 0 1]
 [1 0 1 0]
 [0 1 0 1]
 [1 0 1 0]]
```

#### 3.8.3 Co-ordering is a block-diagonal permutation

A fitted model gives one order per set. Passing it to [block_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.block_matrix.html) permutes every block by the orders of its two sets; the number of links and the block pattern do not change, only the positions inside blocks.

```
s, truth = schemas["chain"]
model = CoCross(random_state=0).fit(s)
B0, off = s.block_matrix()
B1, _ = s.block_matrix(orders=model)
print(
    "same links:",
    B0.nnz == B1.nnz,
    " same total:",
    B0.sum() == B1.sum(),
)
for name in s.sets:
    contig = block_contiguity(
        model.orders_[name], truth["labels"][name]
    )
    print(f"  {name}: contiguity {contig:.2f}")
```

```
same links: True  same total: True
  A: contiguity 1.00
  B: contiguity 1.00
  C: contiguity 1.00
  D: contiguity 1.00
```

#### 3.8.4 The co-ordered chain as a picture

viz.[block_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.block_matrix.html) draws the matrix with every set on both axes. The planted groups appear as a staircase in every filled block.

```
fig = viz.[block_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.block_matrix.html)(model, title=" ", figsize=(4.4, 4.3))
```

![Figure 3.19](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch03a_1.png)

Figure 3.19. Block matrix of the co-ordered chain schema; every set is in its found order on both axes and the empty blocks are grey.

#### 3.8.5 A parameter study: noise

The generator adds a share of flipped entries. For each shape and noise level the table gives the mean block contiguity over the four sets (1 means every planted group is one run) and the total crossing ratio of the found orders, averaged over three data sets.

```
def study(spec, noise, seed):
    """Mean contiguity and crossing ratio of one generated schema."""
    s, truth = datasets.[make_multipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_multipartite.html)(
        spec, k=3, sizes=15, density=0.6, noise=noise, random_state=seed
    )
    m = CoCross(random_state=seed).fit(s)
    lab = truth["labels"]
    con = [block_contiguity(m.orders_[k], lab[k]) for k in s.sets]
    return np.mean(con), np.mean(list(m.crossing_ratios_.values()))


print(f"{’noise’:>5s} " + " ".join(f"{n:>13s}" for n in SPECS))
for noise in (0.0, 0.03, 0.06, 0.1, 0.15):
    row = 
    for spec in SPECS.values():
        res = np.array([study(spec, noise, seed) for seed in range(3)])
        con, ratio = res.mean(axis=0)
        row.append(f"{con:5.2f} / {ratio:4.2f}")
    print(f"{noise:5.2f} " + " ".join(f"{x:>13s}" for x in row))
```

```
noise          star         chain         cycle
 0.00   1.00 / 0.13   1.00 / 0.13   1.00 / 0.15
 0.03   0.96 / 0.18   1.00 / 0.21   1.00 / 0.23
 0.06   0.74 / 0.27   0.85 / 0.26   0.96 / 0.29
 0.10   0.74 / 0.36   0.76 / 0.37   0.87 / 0.38
 0.15   0.40 / 0.47   0.52 / 0.47   0.54 / 0.48
```

Without noise every group is recovered in all three shapes. With noise the contiguity falls faster than the crossing ratio rises: the orders stay good in the sense of crossings, but groups are split at their borders. Chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) returns to this with a cell-preserving variant.

#### 3.8.6 Sorting by group instead of by set

A permutation that ignores the sets and sorts all rows and columns by planted group turns the block matrix into a block-diagonal one: each diagonal square holds the elements of one group from every set. The share of links inside the squares measures how separate the groups are.

```
s, truth = schemas["cycle"]
m = CoCross(random_state=0).fit(s)
B, off = s.block_matrix(orders=m)
labels = np.concatenate(
    [np.asarray(truth["labels"][k])[m.orders_[k]] for k in off]
)
perm = np.argsort(labels, kind="stable")
D = B[perm][:, perm].toarray()
same = labels[perm][:, None] == labels[perm][None, :]
inside = D[same].sum() / D.sum()
print(f"links inside the group squares: {inside:.3f}")
sizes = np.bincount(labels)
print("group sizes across all sets:", sizes.tolist())
```

```
links inside the group squares: 0.934
group sizes across all sets: [20, 20, 20]
```

#### 3.8.7 When the order inside the groups matters

Contiguity is the right yardstick for blocks, whose inner order is arbitrary. For a band the whole order is the structure, and [order_agreement](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.order_agreement.html) compares a found order with the planted one by the absolute Kendall correlation (1 means equal or reversed).

```
from cocross import Schema
from cocross.datasets import order_agreement

for noise in (0.0, 0.05, 0.1):
    w, t = datasets.[bipartite_pattern](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.bipartite_pattern.html)("banded", 30, 40, noise=noise)
    band = Schema()
    band.add_relation("rows", "cols", w)
    m = CoCross(random_state=0).fit(band)
    agree = order_agreement(m.orders_["rows"], t["row_order"])
    print(f"noise {noise:4.2f}: row order agreement {agree:.3f}")
```

```
noise 0.00: row order agreement 1.000
noise 0.05: row order agreement 0.862
noise 0.10: row order agreement 0.720
```

#### 3.8.8 What to do next

The planted labels are unknown in real data; chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009) cuts the orders into cells and recovers such groups from the co-ordered matrix alone.

```
print("sets:", list(off), " elements:", B.shape[0])
```

```
sets: [’A’, ’B’, ’C’, ’D’]  elements: 60
```

In a nutshell: Bipartite and multipartite graphs

- A two-mode table can be complete, made of blocks or bicliques, nested, banded or staircase, a checkerboard, random or power law; the crossings left in its best order measure how much structure there is, and the crossing ratio puts them on a common scale.
- The best order is not always the planted one: a checkerboard becomes two blocks, a nested table turns into a lower triangle, and noise makes slightly different orders better than the truth.
- One-mode tables are Robinson (a band of similarities), modular (blocks on the diagonal, perhaps with buses) or co-occurrence tables; they are ordered by one order on both axes.
- Tables that share sets merge into one multipartite graph, drawn as layers, as a schema graph or as a block (supra-adjacency) matrix.
- The block pattern of the supra-adjacency matrix is the adjacency matrix of the schema graph: a star gives an arrowhead, a chain a block-tridiagonal matrix, a cycle a block-cyclic one, one-mode tables diagonal blocks; co-ordering is a block-diagonal permutation of it (Schema.block_matrix, viz.[block_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.block_matrix.html)).
- Bills of materials, traceability chains, quality function deployment, bibliographic data, event logs, knowledge graphs and ecological tables are all multipartite graphs; datasets generates every pattern and schema with its planted truth.
