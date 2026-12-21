# 12 A catalogue of views

> The orders found in the previous chapters are made to be looked at, and this chapter is a catalogue of the pictures that cocross.viz draws from them.

Source: https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html

## Chapter 12
A catalogue of views

The orders found in the previous chapters are made to be looked at, and this chapter is a catalogue of the pictures that cocross.viz draws from them. After reading it you will be able to choose a view for a schema and a question, call it with the right parameters, read what it shows, and recognise when it misleads. The views come in families: two-layer drawings of one table ([bipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.bipartite.html), [bipartite_compare](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.bipartite_compare.html), [sweep_steps](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.sweep_steps.html)), matrix views of one or many tables ([heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html), [mosaic](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html), [block_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.block_matrix.html), [chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.chain.html), [star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.star.html)), layered drawings of many sets ([multipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.multipartite.html), [parallel_lists](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.parallel_lists.html), [radial](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.radial.html)), diagnostic views ([schema_graph](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.schema_graph.html), [convergence](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.convergence.html), [before_after](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.before_after.html)), views of rankings and decisions ([rank_bump](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.rank_bump.html), [rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html), [alluvial](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.alluvial.html), [conflict_map](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.conflict_map.html)), goal-oriented component maps, views for time and size ([small_multiples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.small_multiples.html), [aggregated](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.aggregated.html)), and the self-contained interactive page of [to_html](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.to_html.html). A last section covers themes, captions and the pitfalls common to all views.

### 12.1 One order, many pictures

Every view in this chapter is drawn from the same two things, a schema and the orders of its sets, so the reader can move from one picture to another and find every element in the same place. The views differ in what they put next to what. A matrix view shows the entries of a table as cells and is good at blocks, bands and holes; a node-link view shows the links as lines and is good at following one element through several tables and at seeing crossings; a summary view shows numbers about the tables, such as their crossing ratios, and is good at diagnosis. Figure [12.1] shows the idea on the smallest possible example: a table of three machines and four parts, drawn once as a matrix and once as two layers of nodes. The machine M2 is the second row of the matrix and the second node of the left layer, and its two links are the two dark cells of its row and the two lines that leave its node. Moving M2 to the top would move a row in one picture and a node in the other; the two pictures are one object.

![Figure 12.1](https://complexsystemsintelligence.github.io/cocross/book/main_web100x.svg)

Figure 12.1. One table in three pictures. The matrix shows the links of machine M2 as two dark cells of its framed row; the two-layer drawing shows the same links as the two highlighted lines from its node; the schema graph shows only that machines and parts are linked by one relation.

The choice of view follows from the schema and the question, and fig. [12.2] turns this into a small decision diagram. For one small table that someone must understand from scratch, the two-layer drawing is the best start, because it shows what a crossing is. For one table of any size the heat map is the workhorse. For several tables the mosaic is the general answer, with the chain and the star as special layouts for paths and stars, and the multipartite drawing as the node-link alternative. When the question is about the result rather than the data (did the method converge, which table resists the compromise), the diagnostic views answer it; when the order is read as a ranking, the rank views; when the data change over time or are too large, the small multiples and the aggregated view. The interactive page combines a mosaic and a multipartite drawing with linked highlighting and is the right medium for exploration and teaching.

![Figure 12.2](https://complexsystemsintelligence.github.io/cocross/book/main_web101x.svg)

Figure 12.2. Which view for which question. The left column names what the reader wants to see, the right column the functions of cocross.vizthat show it.

All views share a few conventions, which the rest of the chapter takes for granted. Every function accepts a fitted [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html), a cell-preserving result of [cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html) (chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006)), or a pair of a schema and a dictionary of orders, so that the same picture can be drawn for a recorded, a planted or a hand-made order. Every function returns a matplotlib figure, except [to_html](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.to_html.html), which writes a page and returns its path. The size of the printed figure is given with figsize, in inches (only [bipartite_compare](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.bipartite_compare.html) and [sweep_steps](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.sweep_steps.html) size themselves by their number of panels), and the view lays its content out to fill that size, so that a figure is drawn for its final width instead of being shrunk afterwards; the views that draw a single panel also accept ax, an existing matplotlib axes, so that several views can share one composite figure. Views that can show cells accept the [Cells](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html) object of chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009), so the same cell frames appear in every picture. Every label size is computed from the space the label gets at that size, at most eight points and at least five; a label that would be smaller is hidden, or written for every second or third element, rather than overlapped, and the reader zooms in the interactive page instead. Colours come from a theme (section [12.11]), safe for colour-blind readers by default. The explanatory sentence that every view composes is not printed inside the figure but kept on it, for the caption of a report (viz.[caption](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.caption.html)).

### 12.2 Two layers of nodes

The two-layer drawing is the picture behind the whole book: the rows of a table as one column of nodes, the columns as another, every link as a straight line, and a crossing wherever two lines cross. It is the view to use when a reader must see what the method minimises, and it is drawn by viz.[bipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.bipartite.html). Figure [12.3] draws the running example of Part I, six machines and seven parts, in its recorded order and in the order found by co-ordering. Every crossing is marked with a vermilion dot and the count is in the title: 51 crossings in the recorded order, 11 after co-ordering. The small numbers next to the nodes are the per-element crossing counts (annotate="crossings"), which add up to four times the total, since each crossing involves two links and each link two nodes. In the recorded order M6 and M4 carry most of the tangle; after co-ordering the two groups of machines sit above each other, and the largest per-element counts belong to M6 and M4, the latter being the machine of the exceptional link to P6.

![Figure 12.3](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_bipartite_pair.png)

Figure 12.3. The running example as two layers of nodes, in the recorded order (left) and co-ordered (right). Every crossing is a vermilion dot; the numbers next to the nodes count the crossings of each element’s links.

The function draws more than plain links, and fig. [12.4] shows four of its options on the co-ordered example. With link values (the counts version of the table) the line width and shade follow the value, and with element weights (machine capacity and part volume, stored in the schema) the node size follows the weight; the title then adds the weighted crossing number, 84, in which every crossing counts with the product of the two link values (panel a). Highlighting an element (highlight=["P6"]) draws its links in green and dots only their crossings, which answers the question “what does this part cost the picture” (panel b). The barycentres of the next half-step of the sweep can be written next to the nodes (panel c), and signed links are drawn dashed in the second colour, with only the positive–positive crossings dotted because negative links follow the mirror rule of chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007) (panel d). A horizontal orientation, rows on top and columns below, suits wide tables and slides (fig. [12.5]); there annotate="positions" writes the 1-based positions, the coordinates used in every barycentre.

![Figure 12.4](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_bipartite_options.png)

Figure 12.4. Options of the two-layer drawing on the co-ordered running example: (a) line width from link values and node size from element weights, (b) one part highlighted with only its crossings dotted, (c) barycentres written next to the nodes, (d) a small signed table, negative links dashed.

![Figure 12.5](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_bipartite_horizontal.png)

Figure 12.5. The co-ordered running example drawn horizontally, with the positions of the machines (top) and the parts (bottom).

viz.[bipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.bipartite.html)(obj, row_order=None, col_order=None, *, relation=None, orientation="vertical", highlight="crossings", annotate=None, weights="width", element_weights=None, labels="auto", cells=None, ax=None, signed=None, one_mode=None, max_links=4000, ...)

obj: a model, a (schema, orders) pair, a schema, a [Relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html), an array, a sparse matrix or a data frame (index and columns give the labels). relation: which relation of a schema. orientation: "vertical" (rows left) or "horizontal" (rows on top). highlight: "crossings" dots every crossing, a list of labels emphasises their links and dots only their crossings, None draws no dots. annotate: "positions", "barycentres" or "crossings". weights: "width", "shade", "both" or None for the link values. element_weights: node sizes from the schema weights, "degree", a dictionary or a pair of arrays. one_mode: draws a one-mode relation as the set against its own copy. Dots are drawn up to 2500 crossings and links up to max_links; above that only counts are shown. Also row_labels, col_labels, title, figsize, theme.

Several orders of the same table are best compared side by side with the same layout, and viz.[bipartite_compare](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.bipartite_compare.html) draws them as small multiples with the crossing count in every panel title. Figure [12.6] compares four orders of the running example. Sorting by degree, a natural first idea, makes the picture worse than the recorded order (66 crossings), because it puts the busiest machines together regardless of which parts they use; the planted order has 13 and co-ordering 11. The figure makes a point that numbers alone do not: the planted and the co-ordered orders differ only inside the second group, and the two crossings saved are a matter of which of two equally good parts comes first. The function takes a dictionary from names to pairs of row and column orders, so any orders can be compared, including those of the seriation methods of chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005).

![Figure 12.6](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_compare.png)

Figure 12.6. Four orders of the running example in one layout: recorded, by degree, planted and co-ordered, each with its number of crossings.

The third two-layer view, viz.[sweep_steps](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.sweep_steps.html), is didactic: it draws the barycentre sweep of chapters [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005) and [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) one half-step per panel, so that every number can be checked by hand. Figure [12.7] starts from the recorded order. The start panel writes the barycentres of the machines (the mean position of their parts) next to them before anything moves; step 1 sorts the machines by these values (green layer) and keeps the parts fixed (their positions are written); step 2 computes the barycentres of the parts in the new machine order and sorts the parts; step 3 sorts the machines again. The crossings fall from 51 to 44, 24 and 17 in the three half-steps, which is the typical shape of a sweep: a large gain in the first two half-steps, then small corrections. The plain sweep stops at 17, above the 11 that the estimator finds with its spectral start, several starts and refinements; the view is a teaching device and does not replace [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html).

![Figure 12.7](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_sweep.png)

Figure 12.7. The barycentre sweep on the running example, one half-step per panel. The green layer has just been sorted by the barycentres written next to it; the black layer is fixed and shows its positions.

viz.[bipartite_compare](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.bipartite_compare.html)(matrix, orders, ncols=3, *, annotate=None, labels="auto", weights="width", element_weights=None, highlight="crossings", ...) viz.[sweep_steps](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.sweep_steps.html)(matrix, *, n_steps=4, start=None, method="barycenter", first="rows", ncols=None, ...)

orders: a dictionary from panel names to pairs (row_order, col_order). n_steps: number of half-steps after the start panel; start: a pair of orders, default the recorded one; method: "barycenter" or "median"; first: which layer moves first, "rows" or "cols". Up to four panels go in one row, otherwise two rows; ncols overrides. Ties keep their order and isolated elements keep their place, so the view does not match the multi-start estimator exactly.

The two-layer drawing has clear limits. It is unreadable beyond a few dozen elements per layer and a few hundred links, because the dots merge into a grey band; the heat map takes over there. It also hides the size of blocks: a dense block and a sparse block both look like bundles of lines, and only the matrix shows that one is full and the other half empty. For one-mode tables the drawing of a set against its own copy doubles every link, which is correct for counting but confusing for a newcomer, so a one-mode table is better shown as a heat map with one order on both axes.

### 12.3 One relation as a matrix

The heat map is the view of one relation as a matrix: rows and columns in their orders, every link a filled cell, its shade the link value. It is the right view for any single table larger than a few dozen elements, and viz.[heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html) is the view the other matrix views delegate to when a schema has only one relation. Figure [12.8] shows a machine–part table of 16 machines and 30 parts, co-ordered and cut into 4 cells by the exact segmentation of chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009). The cell frames are green; links outside the cells, the exceptional elements, are outlined in vermilion (8 of them); with highlight_exceptions="all" the voids, empty entries inside a cell, are marked with small circles (21). The grouping efficacy of the cells is 0.773 and the crossing ratio of the order 0.163. What the figure shows that the numbers do not is where the defects are: machine M3 has many voids in its cell and two exceptional links into the last cell, which makes it a candidate for a different cell or a duplicated machine.

![Figure 12.8](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_heatmap_cells.png)

Figure 12.8. A co-ordered machine–part table with its cells (green frames), exceptional links (vermilion outlines) and voids (circles).

The heat map adapts to the data. For a small weighted table the values are written into the cells (annotate="auto" writes them when the table is small and the values are not all equal), and a colour bar labelled with the link weight is added; for binary data the cells are drawn in a strong middle tone instead of the darkest end of the ramp, which reads better in print (fig. [12.9]a). A one-mode relation is drawn with one order on both axes, and a signed relation with two colours, blue for positive and vermilion for negative links, with a two-entry key instead of a colour bar when the values are ±1 (fig. [12.9]b). The signed table of panel (b) shows the mirror rule at work: the positive links stay close to the diagonal, and the negative links, which pull their two elements apart, lie further from it; the mean distance between the two elements of a pair is 1.75 positions for positive and 5.3 for negative links. Chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014) studies a signed table of this kind in detail.

![Figure 12.9](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_heatmap_small.png)

Figure 12.9. Two heat maps: (a) the running example with link values written into the cells, (b) a signed one-mode table with one order on both axes, positive links blue and negative links vermilion.

viz.[heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html)(obj, row_order=None, col_order=None, *, relation=None, cells=None, signed=None, labels="auto", highlight_exceptions=True, colorbar=True, ax=None, one_mode=None, annotate="auto", max_elements=1200, ...)

obj: as for [bipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.bipartite.html). cells: a [Cells](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html) object or a dictionary of labels per set. highlight_exceptions: outline exceptional links (True), also mark voids ("all"), or nothing (False). labels: "auto" writes labels that fit at five points or more, True or False forces them. annotate: write values into the cells. max_elements: above this size rows and columns are binned into equal groups of the order. ax: draw into an existing axes, for composite figures; figsize: the printed size of a new figure. The title gives the crossings (weighted when the values differ) and the crossing ratio.

The heat map is honest about density but can mislead in two ways. A heavy-tailed weight distribution makes all but the largest links nearly white; a transform such as log1p (chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007)) applied to the relation before drawing fixes the picture without changing the order. And a binned heat map of a large table shows the average density of every pair of bins, which can hide a single strong link in a weak region; the aggregated view of section [12.9] has the same property and the same remedy, a look at the unbinned table of the interesting region.

### 12.4 Many relations as matrices

A schema with several relations needs a view that shows all of them in their shared orders, and the mosaic is the general one. Every set gets its order once, every relation is drawn in a block, and blocks that share a set share its order along a common axis. The default compact layout (layout="compact") draws only the blocks that hold a relation: it decides for every set whether it runs along the rows, along the columns or both, so that a star becomes one row of blocks sharing the centre’s order, a chain becomes a staircase, and a schema with a one-mode relation gets it as a square block. The layout is chosen by trying all assignments for up to eight sets and keeping the one with the least empty area and the fewest transposed relations. Figure [12.10] shows a star: machines with parts (the routing table) and with operators (the qualification table), cells cut on the machines. Both blocks are drawn against the same machine order, so a cell of machines can be read across both tables: every cell of machines uses its own run of parts and is run mostly by its own small group of operators, which the operator order places next to each other. The crossing ratios are written under the blocks, 0.151 for the qualification table.

![Figure 12.10](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_mosaic_star.png)

Figure 12.10. The compact mosaic of a star: machines by parts and machines by operators in one machine order, with the machine cells framed in both blocks.

Figure [12.11] is a harder case: a star of machines with parts, operators and tools, and a one-mode relation among the parts, a bill of materials that says which parts are assembled together. No single row of blocks can hold this schema, because the parts must appear once against the machines and once against themselves. The compact layout therefore puts the machines and the parts as row bands and the parts, operators and tools as column bands: the top band holds the three relations of the machines side by side, all in one machine order, and the bill of materials sits below the machine–part block, in the same part order as its columns, so that the eye can drop from a block of parts used by a group of machines to the assemblies of the same parts. The slot below the operators and tools stays empty, the only empty area of the layout. Every block is labelled with its relation and its crossing ratio (0.249 for the bill of materials), and a relation drawn with its two sets swapped is marked “transposed”. When the relations of a schema have different scales, the shared colour bar is scaled per relation (“link weight / strongest of its relation”), so that all of them can be read in one picture.

![Figure 12.11](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_mosaic_trace.png)

Figure 12.11. The compact mosaic of a star with a one-mode relation: the three relations of the machines in one row band, the bill of materials among the parts below the machine–part block, one empty slot.

The block matrix is the full, symmetric alternative: every set on both axes, every relation in the block of its two sets and its transpose in the mirrored block, one-mode relations on the diagonal. It is the structured supra-adjacency matrix B of chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003) drawn in the co-ordered orders, and its shape tells the shape of the schema: a star gives an arrowhead, a chain a block tridiagonal matrix, a cycle a block cyclic one. Figure [12.12] shows both modes of viz.[block_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.block_matrix.html): the links of a chain of four sets in their co-ordered orders, where the staircase of blocks continues across the diagonal because each middle set has one order in two relations, and the pattern of a star of machines (M) with parts (P), operators (O) and tools (T) and a bill of materials among the parts (mode="blocks"). The pattern shows only which blocks are filled and by which relation: the arrowhead of the star in the first block row and column, and the one-mode relation as a block on the diagonal. It is the picture to draw when a schema is introduced. mosaic(layout="full") draws the same full layout with the transposes in a pale tone, so that the original relation and its mirror can be told apart.

![Figure 12.12](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_block_links.png)
![Figure 12.12](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_block_pattern.png)

Figure 12.12. The block matrix: the links of a co-ordered chain of four sets with every set on both axes (top), and the block pattern of a star of machines with parts, operators and tools and a bill of materials among the parts (bottom).

The difference between the compact and the full layout is a matter of area. Figure [12.13] draws the chain of fig. [12.12] once more in the compact layout. The three relations now fill three blocks of a staircase and no area is spent on empty blocks or on transposes; the price is that set B appears once as the columns of the first block and once as the rows of the second (drawn transposed, as the label says), so the eye must turn by ninety degrees between them. The full layout keeps every set in one place on each axis and wastes three quarters of its area on a chain; the compact layout is the default because it reads better for the sparse schemas of practice, and the full layout is the one to use for multiple-domain matrices in the sense of Lindemann [[21](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@lindemann:2009)], whose readers expect it.

![Figure 12.13](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_mosaic_chain.png)

Figure 12.13. The chain of fig. [12.12]in the compact mosaic: three blocks in a staircase, set B as columns of the first block and as rows of the second.

viz.[mosaic](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html)(model, cells=None, sets=None, *, mirror=True, labels="auto", max_elements=1200, layout="compact", figsize=None, ...) viz.[block_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.block_matrix.html)(model_or_schema, *, orders=None, cells=None, sets=None, mode="links", symmetric=True, labels="auto", figsize=None, ...)

sets: the sets to draw, default all with a relation. layout: "compact" (only filled blocks, a single relation delegates to [heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html)) or "full" (every set on both axes, transposes pale when mirror). mode: "links" draws the links, "blocks" only the pattern with relation names. symmetric: draw transposes at full strength. orders: orders for a schema without a model. figsize: the cell size is solved from it together with the labels, set names and ratio tags, and the column labels of a narrow block are turned upright or left out when they do not fit. One axes per block; labels only at five points or more; one shared colour bar.

Two special layouts follow the shape of the schema exactly. The chain view (viz.[chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.chain.html)) lays out the tables of a path one after the other and turns every second one, so that the shared axes meet: the columns of the first table are the columns of the second, whose rows are the rows of the third, and so on. It is the layout of the houses of quality of quality function deployment, of bills of materials and of traceability, where a reader follows an element from one end of the chain to the other. Figure [12.14] draws the traceability model of an electric bicycle drive, a schema of 5 sets and 6 relations studied in chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014), along its path from requirements through functions and components to tests, with short codes as labels (R01 for a requirement, F01 for a function, K01 for a component, T01 for a test), with 4 cells cut jointly on the components. A requirement is followed to its functions in the top block, down to the components realising them, and right to the tests that verify them; the component cells frame both blocks of the components and show that the cells continue from realisation to verification.

![Figure 12.14](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_chain.png)

Figure 12.14. The staircase of the traceability chain: allocation (requirements by functions), realisation (components by functions) and verification (components by tests), with the component cells framed.

The star view (viz.[star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.star.html)) is the special layout of a star: the centre set as rows, every leaf table beside it as a block of columns. It is the layout of production flow analysis, where machines are the centre and parts, operators and tools the leaves, and of profiles, where units are the centre and variables of several kinds the leaves. Figure [12.15] shows the machine star of fig. [12.10] in this layout. For a star, the compact mosaic and the star view coincide up to labels and titles; the star view is the explicit choice when the centre must be on the left whatever the sizes of the leaves, and it ignores relations between the leaves.

![Figure 12.15](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_star.png)

Figure 12.15. The star view: the machines as the centre and their routing and qualification tables beside them, machine cells framed.

viz.[chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.chain.html)(model, path, cells=None, *, title=None, figsize=None, theme=None) viz.[star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.star.html)(model, centre, cells=None, *, sets=None, title=None, figsize=None, theme=None)

path: the sets of the chain in order; consecutive sets must share a relation. centre: the centre set of a star; sets: the leaves to draw, default all neighbours. cells: frames in every block that contains the segmented set. figsize: the unit cell, the block titles and the set names are fitted to it.

The matrix views share one weakness: long labels. A label longer than the block it belongs to cannot be drawn at five points, and the views then hide it; the traceability model of fig. [12.14] is drawn with short codes (R01, F01, K01, T01) for that reason, and the full names belong in a table or in the tooltips of the interactive page. A second weakness is scale: a mosaic with more than a few hundred elements per set has more cells than pixels, which is the moment to switch to the aggregated view.

### 12.5 Many layers of nodes

The node-link counterpart of the mosaic draws every set as a vertical list of nodes in its order and the links between neighbouring lists, the multi-layer drawing of Sugiyama and co-authors [[34](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@sugiyama:1981)] applied to a schema. viz.[multipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.multipartite.html) chooses the order of the layers so that as many relations as possible link neighbouring layers, draws parallel relations in different colours, draws one-mode relations as arcs beside their layer, and writes the crossings of every relation in the margin. Figure [12.16] draws the chain of the running example: materials, parts, machines, operators. The margin gives 0 crossings for the materials, 13 for the machine–part table and 3 for the operators. The picture shows something that the mosaic does not: polymer, the material used by parts of both groups, sits between steel and aluminium, and its two links go to P2 and P6, which are the parts at the border between the groups.

![Figure 12.16](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_multipartite_chain.png)

Figure 12.16. The multipartite drawing of the running example’s chain: materials, parts, machines and operators in their co-ordered orders, with the crossings of each relation above its gap.

A schema with one-mode relations and with sets that cannot all be neighbours is the general case, and fig. [12.17] shows one generated with [make_multipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_multipartite.html): features implemented by modules, modules owned by developers, developers in teams, and two one-mode relations, dependencies between features and calls between modules. The one-mode relations are the green arcs on the left of their layers, with their crossings counted at the bottom (10 and 36); the two-mode relations have 40, 49 and 6 crossings. The three planted blocks of the generator appear as bundles of nearly parallel lines that run from left to right, and most arcs join nodes that are close in their layer, so the dependencies and the calls follow the same blocks as the two-mode relations. A relation whose two sets are not neighbouring layers is not drawn and is named in the caption returned by viz.[caption](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.caption.html); a set may be repeated in layers to bring it next to a second neighbour.

![Figure 12.17](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_multipartite_trace.png)

Figure 12.17. A four-layer drawing with two one-mode relations drawn as arcs (feature dependencies and module calls), generated with three planted blocks.

viz.[multipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.multipartite.html)(model, *, layers=None, one_mode="arcs", show_crossings=True, cells=None, labels="auto", weights="width", element_weights=None, max_links=3000, orientation="vertical", figsize=None, ...)

layers: the sets from left to right (a set may repeat), default the path that links the most relations. one_mode: "arcs" or "none". show_crossings: counts per relation in the margin. cells: colour the nodes of segmented sets by cell. weights, element_weights: as for [bipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.bipartite.html). figsize: the element spacing follows it, and the crossing counts above the gaps are shrunk, staggered in two rows or reduced to the counts when the names do not fit; viz.[caption](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.caption.html) always lists them.

Parallel lists are the older node-link view of the package, kept for its two special modes. viz.[parallel_lists](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.parallel_lists.html) draws the sets as columns of labels and the links as lines; with bundles=cells the lines are coloured by the cell of a chosen set, and with sankey=True the lines become bands whose width is the link weight, as in Parallel Sets [[46](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@kosara:2006)] and Sankey diagrams [[45](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@zarate:2018)]. Figure [12.18] shows both on a chain of three sets, bundled by the cells of the middle set. The bundles make it easy to see that most lines of a cell stay in one region of the next list, and the few lines that leave their bundle are the links that cross most. Visual analytics systems such as BiSet [[88](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@sun:2016)], SightBi [[89](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@sun:2022)], StratomeX [[90](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@lex:2012)] and Domino [[91](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@gratzl:2014)] arrange heterogeneous lists in columns in the same spirit; parallel lists are their static, algorithmically ordered counterpart.

![Figure 12.18](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_parallel_bundles.png)![Figure 12.18](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_parallel_sankey.png)

Figure 12.18. Parallel lists of a chain of three sets, links coloured by the cells of the middle set (left) and drawn as Sankey bands (right).

A cyclic schema has no first and last set, and a row of layers would have to cut the cycle somewhere. The radial view (viz.[radial](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.radial.html)) places the sets as axes around a circle and draws the links as arcs between neighbouring axes, so that the cycle closes, as in the cyclic level drawings of Bachmaier and co-authors [[92](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@bachmaier:2009)]. Figure [12.19] compares two cycles of four sets, drawn so small that the view writes only every second element label and shortens the labels near the centre, where the neighbouring axis leaves no room. In the left one the blocks agree around the cycle and the arcs form fans in every quadrant; the objective is 0.818 and no relation has a crossing ratio above 0.272. In the right one the generator has twisted the blocks (twist=True), so that going once around the cycle reverses the order: no assignment of orders can make all four relations clean, the objective rises to 1.152, and the relation C-D carries the conflict with a ratio of 0.392. At this size the two drawings look alike, and the difference is in the denser crossing of the arcs in the C–D quadrant; the radial view shows where a frustrated cycle breaks, but the numbers of the schema graph say how much.

![Figure 12.19](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_radial.png)![Figure 12.19](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_radial_twist.png)

Figure 12.19. The radial view of two cycles of four sets: blocks that agree around the cycle (left) and twisted blocks, which no order can untangle in every quadrant (right).

viz.[parallel_lists](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.parallel_lists.html)(model, sets, bundles=None, sankey=False, max_edges=3000, *, labels="auto", ax=None, figsize=None, ...) viz.[radial](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.radial.html)(model, sets=None, cells=None, *, labels="auto", max_edges=3000, ax=None, figsize=None, ...)

sets: the columns from left to right (parallel lists) or the axes around the circle (radial, default all sets in schema order). bundles: a [Cells](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html) object whose labels colour the lines. sankey: bands with widths from link weights. max_edges: above this number links are sampled. ax, figsize: draw into a given axes or a new figure of this size; the label fonts follow the element spacing, and the radial view thins the labels to every second or third element when they would be closer than five points.

Node-link views fail earlier than matrix views. Beyond about thirty nodes per layer the labels overlap, and beyond a few hundred links per gap the lines merge; the multipartite drawing then keeps the margin counts and drops the dots, and the reader should switch to the mosaic. They are also sensitive to the order of the layers: two sets that are linked but not neighbours cannot be drawn, so the layer order is part of the message and should be stated in the caption.

### 12.6 Diagnostic views

Some questions are about the result rather than the data: which relations fit the shared orders well, which fight them, whether the sweeps converged, and how much the picture changed. The schema graph (viz.[schema_graph](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.schema_graph.html)) answers the first two. It draws the sets as nodes with their sizes and the relations as edges coloured by a metric: the crossing ratio by default (blue for clean, vermilion for random), or with metric="tension" the tension of chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008), the share of the objective carried by a relation divided by its share of the weight, so that values above one mark relations served worse than average. One-mode relations are drawn as loops, context relations dashed. Figure [12.20] shows a star of machines with parts, operators and tools and a bill of materials among the parts, generated with three planted blocks and some noise. The qualification table (runs) is the cleanest relation with a ratio of 0.163, the tool table (needs) the least clean with 0.283; in the tension view the same two relations have tensions of 0.694 and 1.202. On the traceability model of chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014) (five sets, six relations, one of them a signed roof among the engineering characteristics) the roof has a ratio of 0.809 and a tension of 2.93, which says before any table is drawn that the roof will look untidy. The schema graph is the first picture to draw for a large schema: it tells which tables will look good and which will not.

![Figure 12.20](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_schema_ratio.png)

Figure 12.20. The schema graph of a star with a one-mode relation: sets as boxes with their sizes, relations as edges coloured and labelled by their crossing ratio, the bill of materials among the parts as a loop.

The convergence view (viz.[convergence](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.convergence.html)) plots the objective after every sweep of the best run of one or several fits, which is how the methods of chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) are compared and taught. Figure [12.21] compares three settings on a chain of four sets of 50 to 80 elements. Both spectral starts begin near the final value and gain little (final objectives 1.477 for the barycentre and 1.478 for the median); a random start begins at twice the value, falls steeply in the first sweep and settles above them (1.518). The view makes the role of the start visible, and the small labels give the final values. Its pitfall is the scale: objectives of different schemas are not comparable, and the view should only compare fits of one schema.

![Figure 12.21](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_convergence.png)

Figure 12.21. Convergence of three fits of one chain schema: the objective (sum of weighted crossing ratios) after every sweep of the best run.

The before-and-after view (viz.[before_after](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.before_after.html)) puts one relation in the recorded order next to the same relation co-ordered, which is often the most convincing picture for a reader who has never seen a reordered matrix. Figure [12.22] shows the machine–part table of fig. [12.8]: 2914 crossings in the recorded order, 425 after co-ordering. The view has no options beyond the relation, on purpose: it is the picture for the first slide of a talk, and anything more belongs to the heat map.

![Figure 12.22](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_before_after.png)

Figure 12.22. The machine–part table before (left) and after (right) co-ordering, with the crossings and crossing ratios in the panel titles.

viz.[schema_graph](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.schema_graph.html)(schema_or_model, values=None, metric="ratio", *, pos=None, legend=None, ax=None, figsize=None, ...) viz.[convergence](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.convergence.html)(model_or_models, names=None, *, ax=None, figsize=None, ...) viz.[before_after](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.before_after.html)(schema, model, relation=None, *, figsize=None, ...)

metric: "ratio" (crossing ratio) or "tension"; values: any number per relation instead, for example a test statistic of chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013). pos: positions of some or all sets, the others placed around them (a tree is laid out level by level from its centre by default); legend: the key of the relation roles, drawn by default only when a context or supplementary relation exists. model_or_models: one or several fitted models; names: their legend entries. relation: which relation, default the first core relation. ax, figsize: as for the other views; the schema graph fills the figure and shrinks its font until no two set boxes overlap.

### 12.7 Views of rankings and decisions

When an order is read as a ranking (chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010)), or when tables are the criteria of a decision (chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011)), the questions change: how much do two rankings disagree, how sure is a place, how do places move over time, and which criteria conflict. Four views answer them, and they are illustrated here on a synthetic benchmark of 30 cities scored on eight indicators. The indicators are income, jobs, patents, tourism, green space (green), clean air (air), low rent (rent) and short commutes (commute), each oriented so that a larger value is better. They are driven by two hidden factors, economic strength and quality of life, so they agree in two groups and conflict across the groups; the data are generated in the chapter script and stand for any table of units and criteria.

The rank bump chart (viz.[rank_bump](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.rank_bump.html)) draws one column per ranking and one line per unit, from its place in one ranking to its place in the next, so that a crossing of two lines is a pair of units that two rankings order differently. Figure [12.23] compares four weightings of the indicators: equal weights, an economic weighting, a liveability weighting and a cost-of-living weighting. The highlighted lines are the cities that move most; the largest mover, C05, takes place 11 with equal weights, place 2 under the economic weighting, 26 under liveability and 28 under cost of living. The largest normalised Kendall distance between the equal-weight ranking and another is 0.267, that is, about a quarter of all pairs of cities change their order. A bump chart is readable up to about forty units; beyond that only the highlighted lines carry information.

![Figure 12.23](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_rank_bump.png)

Figure 12.23. A rank bump chart of 30 cities under four weightings of eight indicators; the cities that move most are highlighted.

The rank interval view (viz.[rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html)) draws, for every unit, the interval of places it takes when the data are perturbed, from the bootstrap of rank.[rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html) (chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010)): a bar from the lower to the upper percentile and a dot at the median place. Figure [12.24] shows the cities after 40 multiplicative perturbations of the scores. The median width is 6.05 places and the widest, C22, spans 10; overlapping bars are places that the data do not separate. With [leagues](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.leagues.html) the bars are coloured by the league of each unit, the cells of the oriented order, so that the reader sees whether the leagues are separated by more than the uncertainty.

![Figure 12.24](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_rank_intervals.png)

Figure 12.24. Rank intervals of the 30 cities: bars from the 5th to the 95th percentile of the place under perturbed scores, dots at the median place.

The alluvial view (viz.[alluvial](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.alluvial.html)) follows places over time: one column of boxes per period, smooth bands between them, and the number of swaps (pairs that changed order) between consecutive periods. Figure [12.25] draws the orders of 14 units over five periods of a drifting table, co-ordered with a weak temporal coupling (chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008)); unit 0 is highlighted and takes the places 5, 1, 1, 3, 4 in the five periods. The largest drift between two periods is 0.22 of all pairs. Orders can be given as indices or as label lists, and elements may enter and leave; they are labelled where they do, which is how the university case of chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014) shows the top fifteen of five periods.

![Figure 12.25](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_alluvial.png)

Figure 12.25. Rank flows of 14 units over five periods, with one unit highlighted and the number of swaps between consecutive periods.

The conflict map (viz.[conflict_map](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.conflict_map.html)) is the decision view: the conflict matrix of chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011), the share of pairs of alternatives that two criteria order differently, drawn as a heat map whose rows and columns are seriated so that compatible criteria are neighbours. Figure [12.26] shows it for the city indicators. The two groups appear as two light blocks on the diagonal, the quality-of-life indicators (rent, commute, air, green) and the economic ones (jobs, income, patents), with tourism between them. The largest conflict is between patents and rent, which order 85% of the pairs of cities differently, and the smallest between green and air (12%). A conflict map with one dark off-diagonal block says that a single composite indicator would mix two incompatible questions.

![Figure 12.26](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_conflict_map.png)

Figure 12.26. The conflict map of the eight city indicators: the share of pairs of cities that two indicators order differently, with the indicators seriated so that compatible ones are neighbours.

viz.[rank_bump](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.rank_bump.html)(orders_list, labels=None, *, names=None, highlight=6, ax=None, figsize=None, ...) viz.[rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html)(intervals, labels=None, *, point=None, leagues=None, percent=None, ax=None, figsize=None, ...) viz.[alluvial](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.alluvial.html)(orders_by_time, labels=None, highlight=None, *, names=None, groups=None, weights=None, ax=None, figsize=None, ...) viz.[conflict_map](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.conflict_map.html)(conflict_matrix, labels=None, order=None, *, annotate="auto", ax=None, figsize=None, ...)

orders_list: orders (first = best) of one set; highlight: the number of units that move most, or a list of units. intervals: the data frame of rank.[rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html), or an array of (lower, upper) rows; point: the dot positions; [leagues](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.leagues.html): one league per row. orders_by_time: a dictionary or list of orders, as indices or label lists; groups: colour the bands by group; weights: band widths. [conflict_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_matrix.html): from mcdm.[conflict_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_matrix.html); order: a given criterion order instead of the seriation. ax, figsize: all four views fit their label fonts to the row pitch or box height they get; below five points only the highlighted elements are named.

### 12.8 Goal-oriented component maps

A table of units and variables is often read one variable at a time. Component planes of self-organising maps put one small map per variable next to each other, and Vesanto showed that ordering the planes so that similar ones are neighbours makes the correlations between variables visible [[93](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@vesanto:1999), [94](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@kohonen:1997)]. A component map in cocross replaces the map by the co-ordered list of units: every panel is a bar chart of one variable with the units in the same order, so that variables that move together have panels that look alike. The panels are arranged around a goal. The goal variable, a quality measure or a key performance indicator, is the centre panel and its values decide the order of the units; the other panels are placed on the two sides by their sum of ranking differences (SRD) to the goal [[78](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@heberger:2010)], the closest ones next to it, following the angle-based placement of the SRD-based parallel coordinates of Ipkovich, Héberger and Abonyi [[4](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@ipkovich:2021)].

Figure [12.27] shows the component maps of the 30 cities around the goal income. Jobs and patents, the closest variables, stand next to the goal and show a similar decreasing profile; tourism is further away on the same side. The four quality-of-life indicators are on the other side, with rent, the most distant, at the edge, and their panels look like mirror images of the goal, long bars where the goal has short ones. The SRD values under the panels quantify the distances. Neighbouring panels are variables that order the units similarly, which is the same as saying that the lines between their axes in a parallel-coordinate plot would cross little. viz.[component_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.component_order.html) returns the arrangement without drawing it; its keys include order (the panel order), [srd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.srd.html) (the SRD of every variable), discordance and neighbour_discordance (the rank disagreement of all and of neighbouring panels) and xy (the panel positions).

![Figure 12.27](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_component_maps.png)

Figure 12.27. Component maps of eight indicators over 30 cities in one order, with the goal (income) in the centre and the other indicators placed by their SRD to it.

viz.[component_maps](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.component_maps.html)(X, labels=None, goal=None, row_order=None, cells=None, ncols=None, extra=None, *, on=None, second=None, object_labels=None, balance=True, max_panels=40, figsize=None, ...) viz.[component_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.component_order.html)(X, goal=None, labels=None, *, balance=True) viz.[srd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.srd.html)(values, reference, normalize=True)

X: units by variables (array or data frame) or a model with on naming the unit set. goal: the centre variable (name or index); without a goal the variables are seriated so that neighbouring panels have few crossings. row_order: a given unit order, default the model order, else the ranking by the goal. cells: bands across all panels. extra: context variables, drawn after the ordered panels. second: a second axis (time or another set) for each panel. balance: split the panels evenly around the goal. viz.[srd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.srd.html) computes the sums of ranking differences to a reference.

Component maps answer “which variables go with the goal and which against it” without a single correlation coefficient. Their pitfall is the single order: a variable that is related to the goal in a non-monotone way (high at both ends) looks unrelated in its panel, and the SRD, a rank measure, cannot detect it either.

### 12.9 Time and size

Data over time are shown as small multiples, one table per period in stable orders, a design whose virtue is that only the data change from panel to panel. viz.[small_multiples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.small_multiples.html) takes a list of fitted models, one per period, typically from [fit_sequence](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.fit_sequence.html) of chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008), and draws one heat map per period with its crossing ratio in the title and the share of pairs whose order changed since the previous period below it. Figure [12.28] shows four periods of a drifting unit–feature table co-ordered with a temporal coupling of 0.1: the three blocks stay recognisable, the orders change by about a fifth of the pairs per period, and the ratio of the last period is 0.329. With common="first" (or "last") all panels use the orders of one period, so that the drift of the data, not of the orders, becomes the only change (fig. [12.29]); the blocks then dissolve as the data drift away from the first period.

![Figure 12.28](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_small_multiples.png)

Figure 12.28. Small multiples of a drifting table over four periods, each period in its own orders, co-ordered with a temporal coupling of 0.1.

![Figure 12.29](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_small_multiples_first.png)

Figure 12.29. The same four periods, all in the orders of the first period.

The coupling deserves care, and the small multiples are where its effect is seen. With a coupling of 0.5 instead of 0.1 the same sequence froze: the orders did not change after the second period (drift 0) and the ratio of the last period rose to 0.629, because the orders of the first periods were imposed on data that no longer fitted them. A stable picture is then bought with a wrong one. The remedy is to draw the small multiples for two or three couplings and to keep the weakest one that gives readable transitions; chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014) does this for the supplier tables.

With thousands of elements a mosaic has more entries than pixels. The aggregated view (viz.[aggregated](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.aggregated.html)) sums every relation over equal bins of the orders, or over cells, and draws the link density of every pair of bins as a heat map with a colour bar. Figure [12.30] shows a chain of three sets with 1900 elements and 21214 links in 30 bins per set: five blocks run along the diagonal of both relations, and the bins at the block borders show the overlap of neighbouring blocks. The block structure survives aggregation because the orders put similar elements together; in the recorded order the same view would be uniform grey. The aggregated view is a focus-and-context device: it says where to look, and the interesting region is then drawn unbinned with the heat map.

![Figure 12.30](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_aggregated.png)

Figure 12.30. The aggregated view of a chain with 1900 elements: link density of every pair of 30 bins of the co-ordered orders, for both relations.

viz.[small_multiples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.small_multiples.html)(models, relation=None, names=None, *, common="own", ncols=None, figsize=None, ...) viz.[aggregated](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.aggregated.html)(model, cells=None, relations=None, n_bins=30, *, ncols=None, figsize=None, ...)

models: one fitted model per period with the same sets. common: "own" (every period in its orders), "first" or "last" (all in the orders of one period). cells: aggregate over cells instead of equal bins. relations: which relations, default all. n_bins: bins per set. figsize: the panel size follows it, and the notes under the panels are shortened or wrapped to fit.

### 12.10 The interactive page

A static figure answers one question; exploration needs a page in which the reader can point at an element and see where it goes. viz.[to_html](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.to_html.html)(model, path) writes one self-contained HTML file, with no server, no external libraries and nothing loaded from the network, that shows the schema in two linked views. The tables view is the full mosaic, every set on both axes in its order and every relation in its block; the layers view is the multipartite drawing, every set as a vertical list with links between neighbouring layers and one-mode relations as arcs. A bar on top selects the sets to show, switches the transposed copies and the click behaviour, and offers a search field and a zoom slider. Figure [12.31] shows the page of a machine–part–operator star at load, with three machine cells outlined in the tables and coloured on the part nodes; the screenshots in this section were taken in a headless Chromium browser by the chapter script.

![Figure 12.31](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_html_load.png)

Figure 12.31. The interactive page at load: (a) the tables view, every set on both axes with the cells outlined, and (b) the layers view of the same model.

Hovering over an element highlights it and its links in both views at once, as the linked views of MatrixExplorer and NodeTrix highlight a vertex in both of their representations [[95](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@henry:2006), [96](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@henry:2007)]. A tooltip gives the label, the set, the position, the number of links, the total link weight and the element weight; hovering over a link gives its relation, its two ends and its weight. Figure [12.32] shows the pointer on part P16: its row and column light up in the tables view, its 3 machines and their links in the layers view, and everything else fades (21 elements of the page carry the highlight).

![Figure 12.32](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_html_hover.png)

Figure 12.32. Linked highlighting: the pointer on one part highlights its row, its column and its partners in the tables view (a) and its links in the layers view (b); a tooltip describes the part.

Clicking an element pins it to the front of its set and re-runs a weighted barycentre sweep over all sets in the browser, with the relation strengths of the model and the mirror rule for negative links. Pinned elements keep the front positions in the order they were clicked; the rest are re-sorted around them. This is the human-in-the-loop use of co-ordering: the reader imposes a goal (this part first) and sees how the rest of the schema follows and what it costs. The crossings table under the views gives, for every relation, the crossings of the model and the current crossings, coloured better or worse, and the current ratio; the counts are computed in the browser and agree with the Python values at load (223 in the page, 223 in the model). Figure [12.33] shows the page after pinning P16: the part moved to the top, the machines that use it followed, and the total crossings rose to 362, almost all in the routing table, which says that this part does not belong at the top. “Reset orders” restores the model. Re-ordering is offered for unbinned schemas with at most 2000 elements; larger pages keep the highlighting only.

![Figure 12.33](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_html_pinned.png)

Figure 12.33. After a click: (a) the part pinned to the front of its set and the other elements re-sorted by a barycentre sweep in the browser, (b) the status line and the crossings of every relation before and after the pin.

viz.[to_html](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.to_html.html)(model, path, cells=None, title=None, *, sets=None, max_elements=600, max_links=60000, theme=None)

model: a fitted model, a (schema, orders) pair or a schema. path: the file to write; returns it. cells: outlined in every block for the model orders. sets: the sets offered on the page. max_elements: sets larger than this are binned. max_links: links beyond this are dropped from the drawing (the counts stay exact).

The page is meant for exploration and teaching: a student can follow a product through its tools and machines, a decision maker can see which criteria support an alternative, and an analyst can try a goal before fixing it with a soft anchor (chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008)). It is not a publication figure; the static views are. The browser sweep is a plain local barycentre sweep from the current orders, so a pin can raise the crossings of relations not involved in it, and the table shows this honestly rather than hiding it.

### 12.11 Themes, captions and labels

The colours of all views come from a [Theme](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.Theme.html), a small data class with categorical colours, an ink colour for text, muted and grid colours, a paper colour, a brand colour, a sequential ramp, and the colours of positive, negative and neutral values. viz.[get_theme](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.get_theme.html)(name) returns a theme by name: "default" uses the Okabe–Ito colours, safe for colour-blind readers, and "pe" the house colours of the University of Pannonia. A custom theme is made by replacing fields of an existing one with dataclasses.replace and passed to any view as theme=. Figure [12.34] draws the running example’s weighted table in the default theme, the PE theme and a custom theme with a purple ramp; only the colours change, never the layout.

![Figure 12.34](https://complexsystemsintelligence.github.io/cocross/book/figures/ch12_themes.png)

Figure 12.34. The same heat map in the default theme, the house theme of the University of Pannonia and a custom theme made by replacing the brand colour and the ramp.

Every view composes a sentence that explains what it shows (the relation, the crossings, the ratio, what the colours mean). Printing it inside the figure would duplicate the caption of a book or a report, so the views keep it on the figure instead: viz.[caption](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.caption.html)(fig) returns it, as a draft for the caption (for the weighted heat map it has 14 words), and viz.[show_captions](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.show_captions.html)(True) switches to printing it under every new figure, which is convenient in notebooks. Labels follow the rule stated at the start of the chapter, from five to eight points depending on the space; long labels should be shortened to codes before drawing (section [12.4]), and full names belong in a table or in the tooltips of the interactive page.

viz.[get_theme](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.get_theme.html)(theme=None) viz.[Theme](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.Theme.html)(name, categorical, ink, muted, grid, paper, surface, brand, accent, seq, pos, neg, mid, font) viz.[caption](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.caption.html)(fig) viz.[show_captions](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.show_captions.html)(show=True)

[get_theme](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.get_theme.html): "default", "pe" or a [Theme](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.Theme.html), returned unchanged. [caption](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.caption.html): the explanatory sentence of a figure drawn by cocross.viz. [show_captions](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.show_captions.html): print captions under new figures (returns the previous setting).

### 12.12 Choosing a view and avoiding its pitfalls

The views of this chapter are many, but the choice among them follows a few rules. Table [12.1] lists every function with what it shows, when to use it and its main pitfall. Three rules cover most situations. First, match the view to the number of elements: two-layer and multipartite drawings up to a few dozen elements per set, heat maps and mosaics up to a few hundred, aggregated views beyond. Second, match the view to the schema: a chain view for a path, a star view for a star, a radial view for a cycle, and the mosaic for everything else. Third, match the view to the reader: a before-and-after view or a two-layer drawing for someone who has never seen a co-ordered table, a mosaic with cells for an analyst, a conflict map or rank intervals for a decision maker.

Table 12.1. The views of cocross.viz: what each shows, when to use it, and what to watch for.

| Function | Shows | Use for | Watch for |
|---|---|---|---|
| [bipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.bipartite.html) | two layers, links, crossings | one small table, teaching | unreadable beyond 40 nodes |
| [bipartite_compare](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.bipartite_compare.html) | several orders, one layout | comparing methods | same table only |
| [sweep_steps](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.sweep_steps.html) | barycentre half-steps | teaching | plain sweep, not the estimator |
| [heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html) | one relation as cells | any single table | heavy tails need a transform |
| [mosaic](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html) | every relation in its block | any schema | long labels, large sets |
| [block_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.block_matrix.html) | supra-adjacency matrix | schema shape, MDM | empty area |
| [chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.chain.html), [star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.star.html) | tables of a path or star | QFD, BOM, cells | ignores other relations |
| [multipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.multipartite.html) | sets as layers, arcs | following elements | layer order matters |
| [parallel_lists](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.parallel_lists.html) | lists, bundles, Sankey | explanation | sampled links |
| [radial](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.radial.html) | sets around a circle | cycles | crowded labels |
| [schema_graph](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.schema_graph.html) | ratio or tension per relation | diagnosis | no element detail |
| [convergence](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.convergence.html) | objective per sweep | method comparison | one schema only |
| [before_after](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.before_after.html) | recorded vs co-ordered | first slide | one relation |
| [rank_bump](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.rank_bump.html) | places across rankings | weightings | 40 units at most |
| [rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html) | uncertainty of places | robustness | needs a bootstrap |
| [alluvial](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.alluvial.html) | places over time | drift, entries | many swaps clutter |
| [conflict_map](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.conflict_map.html) | conflicts of criteria | decisions | pairs only |
| [component_maps](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.component_maps.html) | one panel per variable | goal-oriented reading | monotone relations only |
| [small_multiples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.small_multiples.html) | one table per period | time | coupling can freeze orders |
| [aggregated](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.aggregated.html) | binned densities | thousands of elements | hides single links |
| [to_html](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.to_html.html) | linked views, pinning | exploration, teaching | not for print |
|  |

The pitfalls common to all views are worth stating once. The direction of an order is arbitrary, so a picture and its mirror image are the same result; a view never says that the first element is the best unless the order has been oriented (chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010)). A clean picture is not a proof of structure: a table with three blocks and a table of random noise can both be made to look tidy at the edges, and the structure test of chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013) says whether the crossing ratio is lower than chance. Cells drawn on a view are the cells of one segmentation, with its objective and its number of cells, and should be reported with them. Finally, labels hidden for lack of space are not missing data: the interactive page and the tables of the analysis carry them.

### 12.13 Worked example: one model, every family of view

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch12a_views.ipynb)[This example in the gallery, with its notebook and script: `ch12a_views.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html)

This chapter is a catalogue of views. This example draws one co-ordered model, a cell-formation star of machines, parts and operators, in a view of every family: a two-layer drawing, a heat map with cells, the compact and the full mosaic, a multipartite drawing and a schema graph. It then measures how far each view scales, by counting the labels a heat map can still print as the table grows, and ends with the aggregated view and the interactive page for a table too large for any static view.

The example is the script examples/book/ch12a_views.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html) shows it with its outputs and offers it as a notebook.

#### 12.13.1 The model

The generator plants four cells of machines and parts, adds voids and exceptional parts, and links every machine to the operators qualified for it. Co-ordering gives one order per set; the cells are cut on the machines, jointly for both relations of the machines.

```
import tempfile
import time
from pathlib import Path

import matplotlib.pyplot as plt

from cocross import CoCross, cells, datasets, viz

s, truth = datasets.[make_cell_formation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cell_formation.html)(
    n_machines=16, n_parts=30, n_cells=4, n_operators=8, random_state=3
)
model = CoCross(random_state=0).fit(s)
c = cells.[joint_segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.joint_segment.html)(model, on="machine")
for name, ratio in model.crossing_ratios_.items():
    print(f"{name:14s} crossing ratio {ratio:.3f}")
print(f"{c.n_cells} machine cells")
```

```
routing        crossing ratio 0.245
qualification  crossing ratio 0.130
4 machine cells
```

#### 12.13.2 Two layers of nodes

The qualification table is small enough for the two-layer drawing. Every crossing gets a dot, and annotate="crossings" writes the crossings of each element; their sum is four times the total.

```
fig = viz.[bipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.bipartite.html)(
    model,
    relation="qualification",
    annotate="crossings",
    figsize=(4.9, 3.6),
)
print(viz.[caption](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.caption.html)(fig))
```

```
Two-layer drawing: machine on the left layer, operator on the right layer, each  ...
```

![Figure 12.35](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch12a_1.png)

Figure 12.35. The qualification table (machines by operators) as two layers of nodes in the co-ordered orders, with the crossings of each element.

#### 12.13.3 One relation as a matrix

The routing table is drawn as a heat map with the machine cells. The cell metrics of chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009) say how good the cells are; the view says where the exceptional links and the voids are.

```
fig = viz.[heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html)(
    model,
    relation="routing",
    cells=c,
    highlight_exceptions="all",
    figsize=(4.9, 3.0),
)
m = cells.[cell_metrics](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cell_metrics.html)(model, c, relation="routing")
for key in ("exceptional", "voids", "grouping_efficacy", "modularity"):
    print(f"{key:18s} {m[key]:.3f}")
```

```
exceptional        11.000
voids              18.000
grouping_efficacy  0.779
modularity         0.652
```

![Figure 12.36](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch12a_2.png)

Figure 12.36. The routing table co-ordered, with the machine cells, exceptional links (outlined) and voids (circles).

#### 12.13.4 Many relations: compact against full mosaic

The compact mosaic draws only the blocks that hold a relation; the full layout puts every set on both axes in a single matrix. Counting the matrix axes of the two figures shows the difference.

```
fig = viz.[mosaic](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html)(model, cells=c, figsize=(4.9, 2.9))
full = viz.[mosaic](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html)(model, cells=c, layout="full", figsize=(4.9, 4.9))
n_compact = len([a for a in fig.axes if a.images])
n_full = len([a for a in full.axes if a.images])
print(f"compact: {n_compact} block axes, full: {n_full} matrix")
plt.close(full)
```

```
compact: 2 block axes, full: 1 matrix
```

![Figure 12.37](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch12a_3.png)

Figure 12.37. The compact mosaic of the star: routing and qualification in one machine order, cells framed in both blocks.

#### 12.13.5 Many layers of nodes

The multipartite drawing puts the machines in the middle, the parts on one side and the operators on the other, and counts the crossings of every relation above its gap. cells colours the machines by cell.

```
fig = viz.[multipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.multipartite.html)(
    model, cells={"machine": c.labels["machine"]}, figsize=(4.9, 3.6)
)
print(viz.[caption](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.caption.html)(fig))
```

```
Each layer lists a set in its order (first at the top); straight lines join neig ...
```

![Figure 12.38](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch12a_4.png)

Figure 12.38. The star as a three-layer drawing, machines coloured by cell.

#### 12.13.6 Diagnosis

The schema graph colours every relation by its crossing ratio. With metric="tension" it shows the share of the objective carried by a relation over its share of the weight, so values above one mark the relation that the shared orders serve worse than average.

```
fig = viz.[schema_graph](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.schema_graph.html)(model, title="", figsize=(4.9, 2.8))
from cocross.context import tension

for name, value in tension(s, model.orders_).items():
    print(f"{name:14s} tension {value:.2f}")
```

```
routing        tension 1.31
qualification  tension 0.69
```

![Figure 12.39](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch12a_5.png)

Figure 12.39. The schema graph of the model, relations coloured by their crossing ratio.

#### 12.13.7 How far a heat map scales

Labels are printed only when they fit at five points or more, and above max_elements rows and columns are binned. Drawing the routing table of growing instances at a fixed size shows where labels stop and where binning starts.

```
rows = 
for n in (10, 20, 40, 80, 160, 320):
    big, _ = datasets.[make_cell_formation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cell_formation.html)(
        n_machines=n, n_parts=2 * n, n_cells=4, random_state=0
    )
    mdl = CoCross(n_init=2, random_state=0).fit(big)
    t0 = time.perf_counter()
    f = viz.[heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html)(mdl, figsize=(4.9, 3.0), max_elements=400)
    dt = time.perf_counter() - t0
    ax = f.axes[0]
    shown = sum(1 for t in ax.get_yticklabels() if t.get_text())
    shown += sum(1 for t in ax.get_xticklabels() if t.get_text())
    binned = ax.images[0].get_array().shape[:2] != (n, 2 * n)
    rows.append((n, 2 * n, shown, binned, dt))
    plt.close(f)
print(" rows  cols  labels  binned  seconds")
for n, k, shown, binned, dt in rows:
    print(f"{n:5d} {k:5d} {shown:7d}  {str(binned):6s} {dt:7.2f}")
```

```
 rows  cols  labels  binned  seconds
   10    20      30  False     0.03
   20    40      60  False     0.21
   40    80       0  False     0.01
   80   160       0  False     0.01
  160   320       0  True      0.02
  320   640       0  True      0.06
```

Up to a few dozen elements per set every label is printed; beyond that the view hides them rather than overlapping them, and above max_elements it bins the table. Labels hidden for lack of space are not lost: the interactive page shows them in its tooltips.

#### 12.13.8 The aggregated view

For the largest instance the aggregated view sums the table over 20 equal bins of each order. The diagonal blocks survive because the orders put similar machines and parts together.

```
fig = viz.[aggregated](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.aggregated.html)(mdl, n_bins=20)
fig.set_size_inches(4.9, 2.6)
print(f"{mdl.schema_.relations[0].matrix.nnz} links in the large table")
```

```
47092 links in the large table
```

![Figure 12.40](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch12a_6.png)

Figure 12.40. The aggregated view of the routing table of 320 machines and 640 parts in 20 bins per set.

#### 12.13.9 The interactive page

[to_html](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.to_html.html) writes one self-contained file: the mosaic and the layered drawing with linked highlighting, tooltips and click-to-pin re-ordering. Re-ordering in the browser is offered for unbinned schemas of at most 2000 elements, so the small model can be pinned and the large one only explored.

```
out = Path(tempfile.mkdtemp())
for label, mdl_, cc in (("small", model, c), ("large", mdl, None)):
    path = viz.[to_html](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.to_html.html)(mdl_, out / f"{label}.html", cells=cc)
    text = Path(path).read_text(encoding="utf-8")
    pin = ’"canPin": true’ in text or ’"canPin":true’ in text
    size = len(text.encode()) / 1024
    print(f"{label:6s} {size:8.0f} kB  re-ordering offered: {pin}")
```

```
small        32 kB  re-ordering offered: True
large       358 kB  re-ordering offered: False
```

#### 12.13.10 What next

The views that a report needs follow from the questions: the heat map with cells for the analyst, the multipartite drawing to follow an operator through machines and parts, the schema graph to explain why the qualification table looks cleaner than the routing table. For the readers of the report the captions come from viz.[caption](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.caption.html), and the interactive page goes with it as an attachment.

In a nutshell: A catalogue of views

- All views are drawn from one schema and one set of orders, so every element is in the same place in every picture; they accept fitted models, cell-preserving results and (schema, orders) pairs.
- Two-layer drawings ([bipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.bipartite.html), [bipartite_compare](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.bipartite_compare.html), [sweep_steps](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.sweep_steps.html)) show what a crossing is and how the sweep removes crossings; they suit small tables and teaching.
- Matrix views ([heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html), the compact [mosaic](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html), [block_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.block_matrix.html), [chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.chain.html), [star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.star.html)) show blocks, exceptions and voids; layered views ([multipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.multipartite.html), [parallel_lists](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.parallel_lists.html), [radial](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.radial.html)) show crossings and let the reader follow elements across tables.
- Diagnostic views ([schema_graph](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.schema_graph.html), [convergence](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.convergence.html), [before_after](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.before_after.html)) describe the result; rank and decision views ([rank_bump](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.rank_bump.html), [rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html), [alluvial](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.alluvial.html), [conflict_map](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.conflict_map.html), [component_maps](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.component_maps.html)) read the orders as rankings and the crossings as conflicts.
- Small multiples and the aggregated view handle time and size; the interactive page links a mosaic and a layered drawing, with tooltips and click-to-pin re-ordering in the browser.
