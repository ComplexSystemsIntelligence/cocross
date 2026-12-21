# 14 Case studies

> Seven case studies bring the methods of the book together, each on data of the kind met in practice: tools assigned to the magazines of a flexible manufacturing cell, requirements traced to tests through a house of quality, a…

Source: https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html

## Chapter 14
Case studies

Seven case studies bring the methods of the book together, each on data of the kind met in practice: tools assigned to the magazines of a flexible manufacturing cell, requirements traced to tests through a house of quality, a university ranking read through the conflicts of its indicators, a product knowledge graph read from RDF, the co-appearance network of Les Misérables, a signed table of interactions between goals, and supplier–part tables that change over time. Every case is told in the same order, as running prose: the task, the data, the algorithm and its settings, the implementation, the results with their figures and tables, an evaluation with metrics and a sensitivity study, and the lessons. After the chapter you will be able to set up such an analysis for your own linked tables, choose the settings that matter, and say how far the result can be trusted. Three of the cases are repeated as worked examples at the end of the chapter.

### 14.1 How the cases are told

The cases differ in their field but share a pattern. Each starts from a question that somebody outside the method would ask (which products share a magazine, which requirement is not tested, which indicators disagree), turns the data into a schema of linked tables, co-orders it, and reads the result through one or two of the analyses of Parts II and III: cells under a capacity, defects of a chain, rankings and conflicts, families of a graph, communities and bridges, signed blocks, drift over time. Figure [14.1] draws the seven schemas side by side. They cover every shape of chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002): two stars (tools, ranking), a chain with two one-mode relations (traceability), a tree with a one-mode relation (the knowledge graph), a single one-mode table (Les Misérables), a signed one-mode table (the interaction table), and a sequence of pairs over time (suppliers).

![Figure 14.1](https://complexsystemsintelligence.github.io/cocross/book/main_web105x.svg)

Figure 14.1. The schemas of the seven case studies. Solid edges are core relations, dashed edges context relations, the dotted edge a supplementary relation; loops are one-mode relations, vermilion loops signed ones.

Table [14.1] summarises what each case uses. The data come from the generators and data sets of cocross.datasets: synthetic instances built to have the shape of real data (the tools, the traceability model, the ranking, the knowledge graph, the interaction table and the suppliers) and two classical real data sets (Les Misérables, used here, and Davis’ Southern Women, used in chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001)). Synthetic data have one advantage for a book: the truth is known, so every result can be checked against it, and the evaluation can say not only that a picture looks good but how much of the planted structure it recovers. Every number in the chapter is computed by the chapter script with the package, and the code shown is the code that produced it.

Table 14.1. The seven case studies: schema, data, the analyses they use and what a remaining crossing means in each.

| Case | Schema | Analyses | A crossing is |
|---|---|---|---|
| Tools | star, context | capacity cells, Pareto front, tool switches | a tool change |
| Traceability | chain, two loops | joint cells, defects, QFD, cell-preserving DSM | a cross-effect |
| Ranking | star, context, supplementary | conflict map, rank aggregation, intervals, leagues | a trade-off |
| Knowledge graph | tree, one loop | RDF input, families | a cross-family link |
| Les Misérables | one-mode | seriation methods, communities, bridges | a bridging scene |
| Signed table | signed one-mode | mirror rule, signed cells | a conflict kept close |
| Suppliers | pairs over time | temporal coupling, drift | a change of partner |
|  |

### 14.2 Assigning tools to magazines in a flexible manufacturing cell

A flexible manufacturing cell has a few machines, each with a tool magazine of fixed size, and a portfolio of products, each needing a set of cutting tools. The task is to group the products so that the tools of a group fit into one magazine, and to sequence them so that few tools are exchanged between consecutive products. A good grouping keeps the number of groups small and duplicates few tools across magazines; a good sequence keeps the tools of consecutive products alike. Darányi and co-authors approached the grouping with a multi-objective hierarchical clustering [[3](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@daranyi:2023)]; the sequencing is the tool switching problem, whose cost for a fixed sequence is computed exactly by the Keep Tool Needed Soonest policy of Tang and Denardo [[73](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@tang:1988)]. Co-ordering offers one picture for both: the order of the products is a sequence, its cells are the groups, and the crossings of the product–tool table are tool changes waiting to happen.

The instance datasets.[tool_assignment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.tool_assignment.html) reproduces the structure of such a cell synthetically. It has 60 products, 120 tools and 6 machines with magazines of 40 tools. The products come in 8 families that share a tool kit; a few common tools are used by about half of all products (2 of them by at least half), special tools by one or two products, and products sometimes borrow a tool from a neighbouring family. The usage table has 803 links, and the annual volumes of the products are element weights. A second table links every tool to the machines whose spindle interface it fits.

The schema is a star around the tools, and the settings follow from the question. The product–tool table is the core relation, because the product families should decide the order of the tools. The tool–machine table is a context relation with a weak coupling (0.1), because the holder type of a tool cuts across the families and should not pull the tool order away from them. Co-ordering runs with the defaults of chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) (barycentre sweeps, spectral start, eight starts). The groups are cut with the exact segmentation of chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009), with the magazine as capacity on the number of distinct tools per group (capacity=40, capacity_relation="uses"). The implementation is short:

```
s, truth = datasets.[tool_assignment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.tool_assignment.html)(random_state=0)
model = CoCross(random_state=0).fit(s)
groups = cells.[segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html)(model, on="product", capacity=40,
                       capacity_relation="uses")
print(groups.n_cells, "groups")
print(cells.[tool_switches](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.tool_switches.html)(model, on="product", relation="uses",
                          capacity=40))
```

```
11 groups
{’switches’: 80, ’initial’: 40, ’breaks’: 316, ’capacity’: 40}
```

Figure [14.2] shows the co-ordered schema as a compact mosaic: products by tools above, tools by machines (transposed) below, the tools in one order in both. The usage table has a crossing ratio of 0.35: the families appear as dense blocks along the diagonal, the common tools as a band of columns that every block touches, and the borrowed tools as short runs next to the blocks. The fit table has a ratio of 0.798, close to random, as it should be: with its weak coupling it follows the tool order chosen by the products, and its own structure (tools of one holder type) is not visible in that order. This is the context role working as intended.

![Figure 14.2](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_tools_mosaic.png)

Figure 14.2. The tool assignment schema co-ordered: products by tools (top) and machines by tools (bottom), with the tools in one order.

The capacity cut gives 11 groups whose loads lie between 10 and 38 distinct tools, all within the magazine. Figure [14.3] draws the usage table alone with the groups, and shows where the cost of the grouping lies: the common tools in the middle of the tool order are exceptional links of almost every group (outlined), and they are the tools that must be loaded into every magazine. The 11 groups load 259 tools in total, more than twice the 120 distinct tools.

![Figure 14.3](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_tools_cells.png)

Figure 14.3. The usage table with the capacity groups of the products; exceptional links, mostly of the common tools, are outlined.

The 11 groups are what the efficacy-optimal segmentation chooses under the capacity, but fewer groups are feasible, and the Pareto front of cells.[pareto_front](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.pareto_front.html) shows the trade-off between the number of groups and the magazine they need. Figure [14.4] plots, for every number of groups, the smallest magazine that a contiguous cut of the product order can achieve (left) and the number of tools loaded more than once (right); table [14.2] lists the first ten points. Two groups already need a magazine of 69; the magazine of 40 is first reached with 6 groups, at the price of 56 duplicated tools. Every further group lowers the magazine by one to three tools and duplicates about ten more. A planner who can buy larger magazines reads the left panel; a planner who pays for duplicated tools reads the right one.

![Figure 14.4](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_tools_pareto.png)

Figure 14.4. The Pareto front of the product groups: the smallest magazine that a cut of the product order into a given number of groups needs (left) and the tools loaded into more than one magazine (right). The dashed line is the magazine of the cell.

Table 14.2. The first ten points of the Pareto front: number of groups, the smallest magazine that suffices, the tools loaded in total and more than once, and whether the point is Pareto optimal.

| groups | smallest magazine | tools loaded | duplicated | Pareto |
|---|---|---|---|---|
| 1 | 120 | 120 | 0 | yes |
| 2 | 69 | 131 | 11 | yes |
| 3 | 56 | 140 | 20 | yes |
| 4 | 47 | 152 | 32 | yes |
| 5 | 41 | 162 | 42 | yes |
| 6 | 39 | 176 | 56 | yes |
| 7 | 38 | 186 | 66 | yes |
| 8 | 36 | 197 | 77 | yes |
| 9 | 33 | 207 | 87 | yes |
| 10 | 32 | 217 | 97 | yes |

The evaluation asks whether the co-ordered sequence of products is a good production sequence, and the tool switching count answers it. Figure [14.5] compares five sequences at four magazine sizes: the recorded order, random orders (mean of twenty), the planted families, the co-ordered order and the cell-preserving order of [cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html) (chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006)). With the magazine of 40, the recorded sequence needs 259 switches and random sequences 254; the planted, co-ordered and cell-preserving sequences all need 80, which is the lower bound: every one of the 120 tools must enter the magazine once, and 40 of them are loaded at the start. With a magazine of 30 the bound is no longer reached, and the sequences separate: 96 switches for the co-ordered order, 90 for the cell-preserving one, the same as the planted families. Table [14.3] adds the number of broken tool runs, the switches of a magazine that keeps only the tools of the current product; it separates the sequences most clearly, with the cell-preserving order best of all.

![Figure 14.5](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_tools_switches.png)

Figure 14.5. Tool switches of five product sequences under the Keep Tool Needed Soonest policy, for magazines of 30 to 60 tools.

Table 14.3. Tool switches of five product sequences for magazines of 30 and 40 tools, and the number of broken tool runs (a tool used by two products that are not consecutive).

| product sequence | switches, 30 | switches, 40 | tool runs broken |
|---|---|---|---|
| recorded | 343 | 259 | 553 |
| random (mean of 20) | 335 | 254 | 527 |
| planted families | 90 | 80 | 258 |
| co-ordered | 96 | 80 | 316 |
| cell-preserving | 90 | 80 | 245 |

A single instance proves little, so the sensitivity study repeats the analysis on five instances of the generator (table [14.4]). The capacity cut gives 11 to 14 groups; co-ordering saves on average 69% of the switches of the recorded order and reaches the lower bound in 4 of the five instances. The contiguity of the planted families along the co-ordered product order, however, is only 0.361 on average: co-ordering minimises crossings, and to do so it splits some families and interleaves them with neighbours that share tools. The cell-preserving order repairs this completely (contiguity 1 on every instance) at the same crossing ratio, which is the behaviour chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) promised for modular data. For a production planner the difference matters: a family split in two is two set-ups of the fixture, even when the tool count does not see it.

Table 14.4. Sensitivity over five instances: capacity groups, switches of the recorded and the co-ordered sequence (magazine 40), contiguity of the planted families along the co-ordered and the cell-preserving order, and the crossing ratios of the two orders.

| seed | groups | sw. recorded | sw. co-ordered | contig. | contig. cells | ratio | ratio cells |
|---|---|---|---|---|---|---|---|
| 0 | 11 | 259 | 80 | 0.44 | 1.00 | 0.35 | 0.35 |
| 1 | 14 | 246 | 80 | 0.27 | 1.00 | 0.39 | 0.38 |
| 2 | 12 | 253 | 82 | 0.25 | 1.00 | 0.38 | 0.37 |
| 3 | 12 | 265 | 80 | 0.41 | 1.00 | 0.37 | 0.38 |
| 4 | 13 | 264 | 80 | 0.44 | 1.00 | 0.35 | 0.34 |

The case teaches three lessons. A crossing of the product–tool table is literally a tool change waiting to happen, so a co-ordered product list is a good production sequence; the magazine-limited switch count confirms it. The capacity segmentation and the Pareto front turn the picture into a decision with an explicit price, the duplicated tools. And when the families matter as wholes, the cell-preserving order should be used: it keeps the families together without giving up crossings. The worked example of section [14.10] repeats the analysis with a parameter study over the magazine size.

### 14.3 Tracing requirements to tests through a house of quality

Systems engineering keeps track of why every part of a design exists. Requirements are allocated to functions, functions are realised by components, components are verified by tests, and the components interact through interfaces recorded in a design structure matrix [[16](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@steward:1981), [17](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@browning:2016), [25](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@eppinger:2012), [97](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@pimmler:1994)]. On the customer side, a house of quality links the requirements to engineering characteristics, and its roof records which characteristics support or conflict with each other [[30](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@chan:2002)]. The task of this case is a traceability review: show the subsystems from requirements to tests, find requirements that no test covers and tests that verify nothing, and explain the crossings that remain, because each of them is a cross-effect, a requirement of one subsystem realised or verified in another.

The data set datasets.[traceability_qfd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.traceability_qfd.html) is a small, hand-built model of an electric bicycle drive with 12 requirements, 11 engineering characteristics, 11 functions, 16 components and 15 tests, grouped into four subsystems (energy, drive, control and display, structure and safety). Requirements carry the customer importance as element weights. Figure [14.6] draws its schema: a chain from requirements to tests, the house of quality as a second relation of the requirements, a signed roof as a context relation among the characteristics, and the interface matrix as a one-mode relation of the components. Two defects are planted in the model, as they occur in real traceability data: a component that no test verifies, which leaves the requirement it realises without a path to any test, and a test of a part that is no longer in the design. The interface matrix also contains a planted bus, the wiring harness.

The algorithm is the co-ordering of chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) with weighted median sweeps instead of barycentres (method="median"), which are robust to the few long links of a sparse chain (the worked example of section [14.11] compares the two and finds slightly lower ratios with barycentres on this small model), followed by a joint segmentation of the components over all their relations into four cells, the number of subsystems. The roof is signed, so its negative links follow the mirror rule of chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007): two conflicting characteristics are pulled to opposite ends of the characteristic order. The implementation and the crossing ratio of every relation:

```
s, truth = datasets.[traceability_qfd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.traceability_qfd.html)(random_state=0)
model = CoCross(method="median", random_state=0).fit(s)
comp = cells.[joint_segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.joint_segment.html)(model, on="component", n_cells=4)
for name, ratio in model.crossing_ratios_.items():
    print(f"{name:13s} {ratio:.3f}")
```

```
qfd           0.174
roof          0.809
allocation    0.244
realisation   0.080
interfaces    0.472
verification  0.144
```

![Figure 14.6](https://complexsystemsintelligence.github.io/cocross/book/main_web106x.svg)

Figure 14.6. The schema of the traceability model: a chain from requirements to tests, the house of quality and its signed roof on the customer side, and the interface matrix of the components.

Figure [14.7] shows the whole model as a block matrix, every set on both axes in its co-ordered order, the labels shortened to codes. The realisation and verification blocks are nearly diagonal (ratios 0.08 and 0.144): every function is realised by a few components and every component verified by a few tests, in one consistent order. The allocation block (0.244) and the house of quality (0.174) are less clean, because some requirements involve two subsystems at once. The roof (0.809) and the interface matrix (0.472) are the least block-like: synergies, conflicts and interfaces cut across subsystems by nature. Their high ratios are not a failure of the method; they are the cross-effects that a design review exists to discuss.

![Figure 14.7](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_trace_block.png)

Figure 14.7. The traceability model as a block matrix: every set on both axes in its co-ordered order; the signed roof (characteristics) and the interfaces (components) on the diagonal.

The layered drawing of fig. [14.8] is the picture for following one requirement. Each set is a column in its order, characteristics on the left with the roof as arcs (conflicts dashed), then requirements, functions, components with the interface arcs, and tests. The four component cells of the joint segmentation are K15, K14, K06, K13, K07; K05, K01, K02, K10; K03, K16, K04; K09, K08, K12, K11: the frame, brakes, gear, chain and lock (structure and drive mechanics); the battery cells, battery management, hub motor and motor controller (the power path); the charger, charging port and seals; and the sensors, the wiring harness and the display. They follow the interfaces and the power flow more than the nominal subsystems, which is a finding in itself: the battery management belongs with the motor controller in the realisation of the design, whatever the organisation chart says.

![Figure 14.8](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_trace_layers.png)

Figure 14.8. The traceability model as five layers: characteristics with the signed roof as arcs, requirements, functions, components with the interface arcs, and tests, with the crossings of every relation in the margin.

The defects are found by following blocks from table to table. Figure [14.9] shows the allocation and the verification tables as heat maps in their co-ordered orders. Requirement R11 (R11 Theft protection) is allocated to function F10, which is realised only by component K15 Frame lock, and that component has 0 tests: its row in the verification table is empty. Test T15 (T15 Kickstand load test) is linked to no component at all, because the kickstand is no longer part of the design: its column is empty. Both are found mechanically by the product of the three tables, which says for every requirement whether some path leads to a test; the co-ordered tables put the gaps at the edges of the blocks, where a reviewer sees them without computing anything.

![Figure 14.9](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_trace_gaps.png)

Figure 14.9. The allocation table (requirements by functions) and the verification table (components by tests) in their co-ordered orders; the untested requirement and the unverified component sit at the edges of the blocks.

The house of quality adds a weighting. Propagating the customer importance of the requirements through the house (mcdm.[qfd_propagate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.qfd_propagate.html), chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011)) gives the technical importance of every characteristic, drawn in fig. [14.10] in the co-ordered characteristic order. The most important characteristic is C01 (battery capacity), followed by C03 (motor torque, 0.831 of the largest) and C07 (total mass); all three stand in the middle of the co-ordered order, among the characteristics of the energy and drive subsystems, so the bars read as a profile of importance along the subsystems rather than as a list.

![Figure 14.10](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_trace_qfd.png)

Figure 14.10. Technical importance of the engineering characteristics, propagated from the customer importance of the requirements through the house of quality, in the co-ordered order of the characteristics.

The interface matrix deserves a second look, because a design structure matrix is the classic case in which crossing minimisation breaks modules (chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006)). Figure [14.11] compares the interface matrix in the co-ordered order (ratio 0.472) with the cell-preserving order of [cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html) with the modularity objective (ratio 0.516, 6 cells). The cell-preserving order costs some crossings and in exchange shows the modules as square blocks on the diagonal with their few interfaces outside; no component qualified as a bus (none). For an architect deciding on module boundaries the right panel is the useful one.

![Figure 14.11](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_trace_dsm.png)

Figure 14.11. The interface matrix of the components in the co-ordered order (a) and in the cell-preserving order with its cells (b); links between cells are outlined.

The evaluation compares the result with what was planted. Both defects are found, together with the untested requirement that the first one causes, and the crossing ratios separate the relations that follow the subsystems (realisation and verification, below 0.15) from those that cut across them (roof and interfaces, above 0.45), which is the information a review needs to plan its time. The cells deserve a closer look, because the model also records the nominal subsystem of every component. Table [14.5] compares five cuts of the components with these subsystems by the adjusted Rand index, which is 1 for identical groupings and near 0 for groupings that agree only by chance. The joint cells reach 0.343, the same as a cut of the realisation table alone, and cuts of the verification or the interface table alone reach less (0.192 and 0.248). The cells of the chain are therefore not the organisation chart, as the layered drawing already suggested: they follow the power path from the battery to the motor, which runs through three of the four subsystems.

Table 14.5. Agreement of five cuts of the components with their planted subsystems, measured by the adjusted Rand index.

| component cells | cells | ARI |
|---|---|---|
| joint, all relations | 4 | 0.34 |
| realisation alone | 4 | 0.34 |
| verification alone | 4 | 0.19 |
| interfaces alone | 4 | 0.25 |
| cell-preserving order, modularity | 6 | 0.53 |

The nominal subsystems are closest to the modules of the interface matrix kept whole. The cell-preserving order cuts it into 6 cells with an index of 0.526: the structure, the drive mechanics, the battery, the motor with its controller, the charging parts with the seals, and the sensors with the display. The planted bus is not separated. The wiring harness has 6 interfaces, the second largest number among the components, but they reach only 2 of the four subsystems, the energy and the control parts, so in the interface data of this model the harness is a well-connected member of the control cell rather than a component that serves every module. A bus that the documentation declares but the interfaces do not show is itself a finding for the architect. Finally, the result does not depend on the order in which the data happen to be listed: over five presentation orders of the model the crossing ratio of the realisation table lies between 0.046 and 0.08, and the index of the joint cells stays at 0.343.

The shared orders have a price, and table [14.6] measures it by ordering every relation alone with the same estimator. Alone, the three tables of the chain are almost free of crossings, with ratios of 0.016 for the allocation, 0.011 for the realisation and 0.01 for the verification, far below their ratios in the co-ordering. The price buys consistency. The three tables that contain the components order them, each alone, in three ways that are 0.358 to 0.375 apart in normalised Kendall distance with the direction ignored, close to the 0.425 of two random orders, and the two tables of the requirements disagree as much (0.409). Ordered one by one, the tables are clean but cannot be read together, because a component stands in a different place in every table; co-ordered, a requirement can be followed through the whole chain, at the cost of more crossings in every table. The two answer different questions: the individual orders show what each table looks like, the co-ordering how the tables fit together.

Table 14.6. Crossing ratio of every relation of the traceability model ordered alone and in the co-ordering of the whole schema.

| relation | role | ratio alone | ratio co-ordered |
|---|---|---|---|
| qfd | core | 0.069 | 0.174 |
| roof | context | 0.471 | 0.809 |
| allocation | core | 0.016 | 0.244 |
| realisation | core | 0.011 | 0.080 |
| interfaces | core | 0.407 | 0.472 |
| verification | core | 0.010 | 0.144 |

The lessons are two. A traceability chain is read best as a chain or a layered drawing, in which a requirement can be followed to its tests; a crossing in it is a cross-effect to be explained, not noise. And the one-mode relations of a chain (the roof, the interfaces) are better shown in a cell-preserving order than in the crossing-minimal one. The worked example of section [14.11] repeats the analysis and studies the effect of the roof coupling: up to a coupling of 0.5 the house of quality stays clean and the roof near random, while at full coupling the two compete for one order of the characteristics.

### 14.4 Reading a university ranking through its conflicts

Bibliometric rankings score universities on indicators of size, impact, collaboration and openness, field by field and period by period, in the style of the Leiden Ranking. The task of this case is not to produce another ranking but to read one: which universities have similar profiles, which indicators disagree, how much a place depends on the weighting chosen by a stakeholder, and how places move over time. The instance datasets.[university_ranking](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.university_ranking.html) imitates the shape of such a ranking with 60 synthetic universities, 9 indicators and 5 periods; no value comes from a real ranking. Every university has a profile (comprehensive, medical, social, technical), a size and a latent impact that drifts slowly, so the indicators agree only in part. Size-dependent indicators (the number of publications P and of top publications P_top1, P_top10) and size-independent ones (their shares PP_top1, PP_top10, and the collaboration and open-access shares PP_collab, PP_int_collab, PP_industry, PP_OA) are built to conflict.

The schema is a star around the universities. The performance table (universities by indicators, rescaled to [0,1]) is the core relation; the publication shares by field are a context relation, so that the profiles nudge the order of the universities without dominating it; the indicator weights of four stakeholders (prospective student, research funder, industry partner, policy maker) are a supplementary relation, which is drawn in the same orders but does not influence them. Co-ordering runs with the defaults. The conflict analysis of chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011) uses the performance table alone, and the leagues of chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010) are cells cut on the university order. The implementation shows a choice that matters, the objective of the segmentation:

```
s, truth = datasets.[university_ranking](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.university_ranking.html)(random_state=0)
model = CoCross(random_state=0).fit(s)
perf = s.relations[0].matrix.toarray()
print(f"conflict index {mcdm.[conflict_index](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_index.html)(perf):.3f}")
for obj in ("efficacy", "msr"):
    c = cells.[segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html)(model, on="university", relation="performance",
                      n_cells=5, objective=obj)
    print(obj, [len(c.members(k)) for k in range(c.n_cells)])
```

```
conflict index 0.823
efficacy [1, 1, 1, 1, 56]
msr [5, 11, 3, 21, 20]
```

Figure [14.12] shows the co-ordered performance and profile tables. The performance table has a crossing ratio of 0.848, which is high, and should be: rescaled indicator values form a dense table without blocks, and what the order shows is gradients. The order follows the size-independent impact: the rank correlation between a university’s position and its share of top publications (PP_top10) is −0.651, while the correlation with the number of publications (P) is only −0.072, and the industry and open-access shares run weakly the other way (0.334 and 0.259). The profile table on the right has a ratio of 0.629; as a context relation it nudges universities of one profile together without overriding the performance. A dense table is the case where the crossing ratio says little about quality, and the picture must be read for gradients and runs, not blocks.

![Figure 14.12](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_rank_heat.png)

Figure 14.12. The university ranking co-ordered: performance on nine indicators (a) and publication profile by field (b), with the universities in one order.

The conflict map is the more informative picture (fig. [14.13]). It is the share of pairs of universities that two indicators order differently, seriated so that compatible indicators are neighbours. The size-dependent indicators P, P_top10 and P_top1 form one light block (the smallest conflict is between P_top10 and P_top1, 6%), the shares of top publications a second one, and the collaboration and openness shares stand apart from both. The largest conflict is between P and PP_top10, which order 51% of the pairs of universities differently: as much as two unrelated rankings. Size and size-independent impact are different questions, and a single ranking that mixes them answers neither. The conflict index of the whole table is 0.823 (chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011)), and the axis order that minimises the conflict between neighbouring indicators is PP_industry, PP_OA, PP_int_collab, PP_collab, P, P_top10, P_top1, PP_top1, PP_top10.

![Figure 14.13](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_rank_conflict.png)

Figure 14.13. The conflict map of the nine indicators: the share of pairs of universities that two indicators order differently, with the indicators seriated so that compatible ones are neighbours.

Each stakeholder weights the indicators differently, and fig. [14.14] draws the four resulting rankings as a bump chart. The industry partner disagrees most with the others (mean normalised Kendall distance 0.256, against 0.177 for the most typical stakeholder); 6 universities move by thirty places or more between two rankings, the largest move being 39 places. A consensus can be computed with the rank aggregation methods of chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010), and table [14.7] compares six of them by their Kemeny cost, the number of pairwise disagreements with the four stakeholder rankings, out of 1770 pairs per ranking. The Kemeny search (an insertion search from Borda for 60 items, since the exact method stops at 12) has the lowest cost, 847; Copeland and MC4 come close; the median rank is worst (919). All six agree on the first place, U17, so the consensus is robust at the top and uncertain in the middle.

![Figure 14.14](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_rank_bump.png)

Figure 14.14. Rankings of the universities under the indicator weights of four stakeholders; the universities that move most are highlighted.

Table 14.7. Six aggregations of the four stakeholder rankings: total Kemeny cost (pairwise disagreements), mean and largest Kendall distance to a stakeholder ranking, the first university, and the Kendall distance to the Kemeny consensus.

| method | Kemeny cost | mean Kendall | max Kendall | first | to Kemeny |
|---|---|---|---|---|---|
| borda | 883 | 220.8 | 327 | U17 | 35 |
| copeland | 861 | 215.2 | 351 | U17 | 23 |
| median | 919 | 229.8 | 364 | U17 | 88 |
| mc4 | 869 | 217.2 | 359 | U17 | 31 |
| kemeny | 847 | 211.8 | 340 | U17 | 0 |
| serialrank | 879 | 219.8 | 332 | U17 | 38 |

How sure is a place? The rank intervals of fig. [14.15] come from 40 bootstrap perturbations of the performance values (rank.[rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html)); the bars are coloured by league. The median interval spans 14.675 places over all universities and 8.6 over the top ten, so places in the middle of the ranking are hardly supported by the data. The leagues are the 5 cells of the university order, and here the objective of the segmentation decides everything, as the listing above showed. Grouping efficacy, the right objective for sparse binary tables, cuts the dense table into four single universities and one league of 56 (sizes 1, 1, 1, 1, 56); the mean squared residue, which rewards cells of similar values, gives leagues of 5, 11, 3, 21, 20 universities, which the figure uses. Leagues of comparable universities are more honest than places, and the figure shows how far they are separated: the intervals of neighbouring leagues overlap at their borders, so a league is a statement about a group, not about every member.

![Figure 14.15](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_rank_intervals.png)

Figure 14.15. Rank intervals of the top 30 universities under perturbed performance values, coloured by league; the leagues are cells of the university order cut by the mean squared residue.

The periods of the data set show which universities move. Figure [14.16] follows the top fifteen of the oriented co-ordered order over the five periods, each period co-ordered on its own and oriented by the mean of the indicators (rank.[oriented](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.oriented.html)). Universities enter and leave the top fifteen and are labelled where they do; the swaps between periods are counted below the columns, and the mean drift of the full order is 0.11 of all pairs per period, a slow drift, as the generator intends. A temporal coupling (chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008)) would smooth the flows further, at the risk discussed in the supplier case below.

![Figure 14.16](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_rank_alluvial.png)

Figure 14.16. The top fifteen universities over five periods, each period co-ordered and oriented by the mean indicator value; universities are labelled where they enter or leave the top fifteen.

Because the data are generated, the readings can be checked against what was planted. The generator gives every university a latent impact, and table [14.8] measures every ranking by its Kendall correlation with that impact. A single size-independent indicator recovers it almost perfectly: ranking by PP_top10 reaches τ=0.922, as the left panel of fig. [14.17] shows, while the number of publications P is unrelated to it (0.001). The stakeholder rankings reach from 0.226 (industry partner) to 0.58 (research funder), every consensus of them lies in between, with 0.418 for the Kemeny consensus of the right panel, and the co-ordered order, oriented by the mean indicator, reaches 0.446. This is what the conflict map announced. A consensus of stakeholders who ask different questions is a compromise between the questions and measures none of the hidden qualities well; when the question is impact, the indicator made for impact answers it, and the conflict map is the tool that tells which indicators belong to which question.

Table 14.8. Kendall correlation of every ranking of the universities with the latent impact planted by the generator: four single indicators, the four stakeholders, three consensus rankings and the oriented co-ordered order.

| ranking | Kendall τwith the latent impact |
|---|---|
| indicator PP_top10 | 0.92 |
| indicator PP_top1 | 0.89 |
| indicator P_top1 | 0.35 |
| indicator P | 0.00 |
| stakeholder: prospective student | 0.52 |
| stakeholder: research funder | 0.58 |
| stakeholder: industry partner | 0.23 |
| stakeholder: policy maker | 0.29 |
| consensus: borda | 0.43 |
| consensus: kemeny | 0.42 |
| consensus: median | 0.46 |
| co-ordered order, oriented | 0.45 |

![Figure 14.17](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_rank_truth.png)

Figure 14.17. The latent impact of the universities against their place when ranked by the share of top publications alone (a) and in the Kemeny consensus of the four stakeholders (b).

The lessons of the case are about reading rather than computing. A co-ordered dense table shows gradients and profiles, and its high crossing ratio is no defect. The conflict map shows which indicators a single ranking cannot reconcile; the bump chart and the aggregation table show how much the stakeholders’ choices matter; rank intervals and leagues say which places are supported; and the planted impact shows that a consensus of different questions answers none of them as well as the indicator made for one. For dense value tables, the segmentation objective must be the mean squared residue rather than an efficacy made for binary blocks. The worked example of section [14.12] varies the stakeholder weights and the number of leagues.

### 14.5 Ordering a product knowledge graph read from RDF

Knowledge graphs store linked data as triples of subject, predicate and object, and many enterprise data sets (product catalogues, bills of materials, supplier networks) are published in RDF [[20](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@cyganiak:2014)]. The task of this case is to see the structure of such a graph without writing a query: which products, components and suppliers belong together, and which links cross between families. Chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002) showed how a typed graph becomes a schema; this case runs the whole pipeline on the product knowledge graph shipped with the package, a synthetic graph of 250 triples. A manufacturer makes four families of products (bicycles, electric scooters, kitchen appliances and garden tools); products have components, components are made of materials and bought from suppliers, products comply with standards and are sold in markets, and interchangeable components are linked by a symmetric substitutes predicate. The Turtle file begins like this:

```
ex:CityBike a ex:Product ;
    ex:annualVolume 12000 ;
    ex:hasComponent ex:BikeFrame, ex:ChainSet, ex:DiscBrake,
                    ex:ComfortSaddle ;
    ex:compliesWith ex:CycleSafety ;
    ex:soldIn ex:Netherlands, ex:Denmark .
```

The algorithm is the RDF reader of chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002) followed by co-ordering with the defaults. Every class reached by rdf:type becomes a set, every (class, predicate, class) combination a relation, and numeric literals of ex:annualVolume become element weights; the reverse function io.[to_triples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_triples.html) writes the fitted positions back as triples, so the result can be stored in the same triple store:

```
triples = datasets.[product_knowledge_graph](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.product_knowledge_graph.html)(as_triples=True)
s = io.[from_triples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_triples.html)(triples, literal_weights=["ex:annualVolume"],
                    label="rdfs:label")
print(s.kind(), {k: v.n for k, v in s.sets.items()})
model = CoCross(random_state=0).fit(s)
back = io.[to_triples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_triples.html)(model, prefix="ex:")
print(len(triples), "triples in,", len(back), "triples out")
```

```
tree {’Product’: 14, ’Component’: 20, ’Material’: 8, ’Supplier’: 10,
      ’Standard’: 5, ’Market’: 6}
250 triples in, 293 triples out
```

The schema is a tree of six classes with one one-mode relation, and fig. [14.18] shows its schema graph with the crossing ratio of every relation. Four relations are almost perfectly clean: madeOf (0.024), soldIn (0.029), suppliedBy (0.031) and compliesWith (0.093). The product–component relation (0.241) and the substitutes among components (0.286) carry the cross-family links, because the e-cargo bike uses the scooter’s hub motor and battery, the commuter scooter the bicycle’s disc brake, and the leaf blower the power cord of the kitchen appliances.

![Figure 14.18](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_kg_schema.png)

Figure 14.18. The schema graph of the product knowledge graph: six classes, five two-mode relations named after their predicates and the substitutes among components as a loop, coloured by crossing ratio.

Figure [14.19] shows the co-ordered graph as a compact mosaic. The products run along the rows of the top band with their components, standards and markets; below, the components appear as rows of their substitutes, and the materials and suppliers as rows against the components. The four families are four blocks that continue across all blocks of the mosaic, and the few links outside the blocks are the cross-family links named above, each at the border between two neighbouring families. The layered drawing of fig. [14.20] (markets, products and components) shows the same as four bundles of lines; the relations of the standards, the materials and the suppliers, which a row of three layers cannot hold, are seen in the mosaic.

![Figure 14.19](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_kg_mosaic.png)

Figure 14.19. The product knowledge graph co-ordered, as a compact mosaic: every relation in the orders of its two classes, the substitutes as a one-mode block.

![Figure 14.20](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_kg_layers.png)

Figure 14.20. The product knowledge graph as three layers: markets, products and components in their co-ordered orders, with the substitutes as arcs beside the components.

The evaluation uses the planted families stored in the graph’s metadata. Table [14.9] gives, for every class, the contiguity of the families along three orders: the order of the file, random orders (mean of 50) and the co-ordered order; elements shared by two families are left out. The file order is already grouped for most classes because the Turtle file was written family by family, but the materials are listed in an order that mixes the families. Co-ordering reaches 1.00 for every class, so every family is one run in every set, from markets to suppliers.

Table 14.9. Contiguity of the planted product families along the order of the Turtle file, random orders and the co-ordered order, for every class; shared elements (linked to two families) are left out.

| class | elements | shared | file order | random | co-ordered |
|---|---|---|---|---|---|
| Product | 14 | 0 | 1.00 | 0.30 | 1.00 |
| Component | 20 | 2 | 1.00 | 0.23 | 1.00 |
| Material | 8 | 3 | 0.50 | 0.65 | 1.00 |
| Supplier | 10 | 1 | 1.00 | 0.50 | 1.00 |
| Standard | 5 | 1 | 1.00 | 1.00 | 1.00 |
| Market | 6 | 0 | 1.00 | 0.72 | 1.00 |

One fit proves little, and fig. [14.21] repeats it with ten seeds of the estimator and with ten runs from a single random start each. Of the 10 default fits, 9 end at the same objective, 1.587, with every family whole. The remaining fit reaches a slightly lower objective, 1.57, and splits the families of the components (contiguity 0.6): fewer crossings do not guarantee whole families, the effect that chapter [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015) studies on design structure matrices. Runs from a single random start end between 1.725 and 3.367, with a mean contiguity between 0.679 and 0.892; the spectral start and the restarts of the default are what make the result repeatable.

![Figure 14.21](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_kg_seeds.png)

Figure 14.21. Objective and mean contiguity of the product families for ten default fits of the knowledge graph (squares, nine of them on one point) and for ten runs from a single random start (circles).

The low crossing ratios of the schema graph need the caution of chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013), and table [14.10] applies the structure test to every relation fitted alone. Only the product–component relation is clearly structured (p=0.01, effect 0.337). The relations madeOf and suppliedBy reach a ratio of zero alone and in every shuffle, because every component has one material and one supplier, and a relation whose rows have a single link each can always be drawn without crossings; the test then has nothing to tell apart and returns p=1. Their low ratios in the schema carry information of a different kind: there the order of the components is set by the products, and a ratio near zero says that the components of one material or of one supplier stand together in that order. The standards and the markets are not significant on their own (p=0.57 and 0.25), and the test says nothing about the substitutes, eight entries in symmetric pairs whose mirror crossings no order removes and which the row shuffle destroys. The low ratios of the many-to-one relations are therefore statements about the shared orders, not evidence of structure in those tables.

Table 14.10. The structure test applied to every relation of the knowledge graph fitted alone, with 99 row shuffles: number of links, crossing ratio in the co-ordered schema and alone,p-value, and effect (the observed ratio as a share of the mean ratio of the shuffled tables).

| relation | links | ratio in the schema | ratio alone | p | effect |
|---|---|---|---|---|---|
| hasComponent | 59 | 0.241 | 0.119 | 0.01 | 0.34 |
| compliesWith | 20 | 0.093 | 0.093 | 0.57 | 1.03 |
| soldIn | 19 | 0.029 | 0.029 | 0.25 | 0.48 |
| madeOf | 20 | 0.024 | 0.000 | 1.00 | – |
| suppliedBy | 21 | 0.031 | 0.000 | 1.00 | – |
| substitutes | 8 | 0.286 | 0.286 | 1.00 | 11.98 |

The cross-family links are the facts that a data steward wants to see, and the crossing scores of chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013) offer one way to list them. Of the 147 links of the graph, 13 join two different families, and only 2 of them are among the 13 links with the largest crossing ratio: SeatedScooter–ComfortSaddle (ratio 0.808) and CargoBike–HubMotor (0.4). The others have been accommodated by the order, which puts the families they join next to each other, and 4 of them have ratios below 0.05. The lesson of chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013) holds here as well: a crossing score finds the links that the order could not make short, while a complete list of cross-family links comes from comparing the families or the cells of the two ends of every link.

The lessons of the case concern the data pipeline. RDF data need no reshaping to be co-ordered: the classes are the sets, the predicates the relations, the numeric literals the element weights, and the result goes back as triples. The schema graph is the first view of an unknown graph, because it shows at once which predicates follow the structure of the graph and which cross it. And a crossing in a knowledge graph is a link between families, which is often exactly the fact a data steward wants to see: a shared component, a common supplier, a substitute across product lines.

### 14.6 Finding communities and bridges in Les Misérables

The co-appearance network of the characters of Victor Hugo’s Les Misérables, compiled by Knuth [[26](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@knuth:1993)], is a classical test of community detection and of matrix reordering. It is a single one-mode table, and the task is the one of every one-mode table: find the groups of characters who appear together, and find the characters who bridge the groups. The data set datasets.[les_miserables](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.les_miserables.html) has 77 characters and 254 weighted pairs (the number of chapters in which two characters appear together); the recorded order is the order of first appearance in the novel. The algorithm is co-ordering of a one-mode relation (one order for rows and columns, chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006)), compared with the classical seriation methods of chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005), followed by the cell-preserving order with the modularity objective for the communities and the per-element crossings of chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013) for the bridges.

```
s = datasets.[les_miserables](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.les_miserables.html)()
model = CoCross(random_state=0).fit(s)
coh = cells.[cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html)(model, objective="modularity",
                           random_state=0)
print(coh.cells_["character"].n_cells, "cells,",
      f"ratio {model.objective_:.3f} -> {coh.objective_:.3f}")
ec = refine.[element_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.element_crossings.html)(s, model.orders_)["character"]
lab = s.sets["character"].labels
print([lab[i] for i in ec.argsort()[::-1][:3]])
```

```
6 cells, ratio 0.260 -> 0.259
[’Valjean’, ’Marius’, ’Enjolras’]
```

Figure [14.22] compares the order of first appearance with the co-ordered order. The order of the novel already shows some blocks, because characters of one episode are introduced together, but the episodes are scattered and the crossing ratio is 0.503. Co-ordering halves it to 0.26 (163334 weighted crossings against 316192) and gathers the episodes into blocks along the diagonal, with the main characters as long rows and columns that link them.

![Figure 14.22](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_lesmis_heat.png)

Figure 14.22. The co-appearance table of Les Misérables in the order of first appearance (a) and co-ordered (b); darker cells are pairs that appear together in more chapters.

Table [14.11] compares eight orders of the table with seriate.[compare](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.compare.html): the order of first appearance, sorting by degree, spectral seriation, reciprocal averaging, the bond energy algorithm, optimal leaf ordering, the barycentre co-ordering and sifting from it. Sifting has the fewest crossings (ratio 0.255), the barycentre and reciprocal averaging follow closely; spectral seriation is at 0.365, and optimal leaf ordering, which optimises the similarity of neighbours along a dendrogram, at 0.501, no better than the novel. The bond energy algorithm has the highest bond energy (13472 against 7866 for the barycentre) and the highest Moran’s I, as it should: it maximises the similarity of adjacent rows, which is a different goal from few crossings. The table is the reminder of chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005) in one line: there is no best order, only orders that are best for a criterion.

Table 14.11. Eight orders of the Les Misérables table compared: weighted crossings, crossing ratio, bond energy, Moran’s I and time.

| method | crossings | ratio | bond energy | Moran’s I | time (s) |
|---|---|---|---|---|---|
| identity | 316192 | 0.503 | 8832 | 0.349 | 0.00 |
| degree | 523332 | 0.833 | 7198 | 0.281 | 0.00 |
| spectral | 229260 | 0.365 | 7354 | 0.284 | 0.00 |
| ra | 165052 | 0.263 | 7900 | 0.309 | 0.00 |
| bea | 365552 | 0.582 | 13472 | 0.554 | 0.01 |
| olo | 314690 | 0.501 | 8884 | 0.352 | 0.00 |
| barycenter | 163334 | 0.260 | 7866 | 0.307 | 0.05 |
| sifting | 160028 | 0.255 | 8902 | 0.353 | 0.38 |

The communities come from the cell-preserving order (fig. [14.23]). With the modularity objective it finds 6 cells with a modularity of 0.485, at a crossing ratio of 0.259, the same as the plain co-ordering. The cells are the episodes of the novel: the bishop Myriel and his household; Fantine with Tholomyès and his friends; the trial of Champmathieu; the students of the barricade with Gavroche and the street children; the largest cell of 31 characters, Marius with the Gillenormand family, the Thénardiers and their gang; and a cell of 2, Valjean and Javert, which the method marks as a bus, because their links reach more than half of all cells. This is a faithful summary of the novel’s structure: the hero and his pursuer are the threads that tie the episodes together.

![Figure 14.23](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_lesmis_cells.png)

Figure 14.23. Les Misérables in the cell-preserving order with its six cells (green frames); links between cells are outlined, and Valjean and Javert form a bus cell whose links reach most of the others.

The bridges are measured directly by the crossings of every character’s links in the co-ordered order (refine.[element_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.element_crossings.html)), drawn in fig. [14.24]. Valjean, Marius and Enjolras have the most crossings: their links span several blocks, and no position can make them short. The right panel plots the crossings against the number of co-appearing characters; the correlation is 0.882, so crossings largely follow degree, and the characters furthest above the trend, Enjolras and Marius, are the ones whose partners are spread over more episodes than their degree suggests. Per-element crossings are thus a bridging score that comes free with the order, a cousin of betweenness centrality [[15](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@newman:2010)].

![Figure 14.24](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_lesmis_bridges.png)

Figure 14.24. Bridges in Les Misérables: the characters whose links cross most in the co-ordered order (left), and crossings against the number of co-appearing characters (right).

Community detection has methods of its own, and table [14.12] compares the cells with two of them, the greedy agglomeration of modularity [[98](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@clauset:2004)] and the Louvain method [[99](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@blondel:2008)], both run with NetworkX on the weighted co-appearance graph [[19](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@hagberg:2008), [64](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@newman:2006)]. The greedy method finds 5 communities with a modularity of 0.547, and they are the cells exactly, except that Valjean and Javert stay inside the community of 33 characters from which the cell-preserving order separates them as a bus (adjusted Rand index 0.944). Separating the two hubs costs modularity, 0.485 against 0.547, and it is the better reading of the novel all the same, because their links reach every episode. The Louvain method reaches the highest modularity, 0.566, with 6 communities, but along the cell-preserving order they are not runs (contiguity 0.5): an unconstrained partition need not fit on a line, and a little modularity is the price of drawing the communities as blocks on the diagonal.

Table 14.12. The cells of Les Misérables against two community detection methods without an order: number of groups, weighted modularity, adjusted Rand index with the cells, and contiguity of the groups along the cell-preserving order.

| partition | groups | modularity | ARI with cells | contiguity |
|---|---|---|---|---|
| cell-preserving cells | 6 | 0.485 | 1.00 | 1.00 |
| greedy modularity | 5 | 0.547 | 0.94 | 1.00 |
| Louvain | 6 | 0.566 | 0.75 | 0.50 |

The order itself can be measured in a second way. The block-diagonality measure of Pigler and co-authors, metrics.[q_measure](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.q_measure.html), combines the concentration of the links near the diagonal with the similarity of neighbouring rows and columns; it is 0 for a random order and 1 for a perfect block diagonal [[1](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@pigler:2016)]. It rises from 0.511 in the order of the novel to 0.62 after co-ordering and 0.631 in the cell-preserving order, in step with the crossing ratio. The result is also stable and significant. Ten seeds of the estimator give crossing ratios between 0.259 and 0.26 and the same six cells in 10 of the ten runs, and the structure test of chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013) gives p=0.01 with 99 shuffles, the smallest value they allow: the observed ratio of 0.26 lies far below the 0.526 that the best shuffled table reaches.

The lessons are short. On a one-mode table, co-ordering is competitive with the best classical seriation methods by crossings, and different methods optimise different things, so the comparison table should be part of a report. The communities are best read from the cell-preserving order with modularity, which keeps them as square blocks and separates the hubs as a bus, and a community detection method without an order is a useful second opinion on them. And the remaining crossings are not noise: they are the bridges, and the per-element counts rank them.

### 14.7 Synergies and trade-offs in a signed interaction table

Nilsson and co-authors proposed a seven-point scale for the interactions between the Sustainable Development Goals, from −3 (cancelling) to +3 (indivisible) [[66](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@nilsson:2016)]. A table of such scores is signed and one-mode, and the task of reading it is to find the groups of goals that reinforce each other and the pairs of groups in conflict. The data of this case are generated, not taken from an assessment: datasets.[make_signed](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_signed.html) with one_mode=True plants three groups of goals with positive interactions inside the groups and negative interactions between the first and the last group, and the chapter script maps the strengths to the integer scale (1 to 3 by tertiles, with the sign). The table has 17 goals, labelled G01 to G17 without reference to any real goal, 29 positive and 11 negative pairs. The algorithm is co-ordering with the mirror rule of chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007): a negative link pulls its two elements to mirrored positions, so conflicting goals end up at opposite ends of the order and synergetic goals together.

Figure [14.25] shows the table in three orders. In the order of the goal numbers (a) nothing can be read. Co-ordering the absolute values (b), which treats a conflict like a synergy, gathers the groups but places conflicting goals next to each other, so the negative cells (vermilion) sit inside and beside the blocks. With the mirror rule (c) the three groups form blue blocks on the diagonal and the conflicts move to the corners, between the first and the last group, which is the picture a policy analyst wants: synergies close, trade-offs far.

![Figure 14.25](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_sdg_heat.png)

Figure 14.25. A signed interaction table of 17 goals in the order of the goal numbers (a), co-ordered with signs ignored (b) and co-ordered with the mirror rule (c); positive interactions blue, negative vermilion, darker for stronger.

The difference can be measured. In the mirror-rule order the mean distance between two goals with a positive interaction is 2.31 positions and between two goals with a negative interaction 12.364; when signs are ignored the two distances are 1.897 and 3.818, so the conflicts are kept almost as close as the synergies. Both orders recover the planted groups as runs (contiguity 1 and 1); only the mirror rule also arranges the groups so that the conflicting ones are apart. The signed crossing count, in which a negative link crossing a positive one counts as a gain, falls from 2580 to 1564. Figure [14.26] draws the mirror-rule order as two layers, the goals against their own copy: positive links run almost horizontally inside the groups, and negative links (dashed) cross the drawing from the top group to the bottom one, the visible form of the mirror rule.

![Figure 14.26](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_sdg_bipartite.png)

Figure 14.26. The signed table drawn as the goals against their own copy in the mirror-rule order: positive links blue, negative links dashed vermilion; dots mark the crossings of positive links.

The cells of a signed table are cut on the positive links only (negative links are ignored when forming cells, chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009)), and table [14.13] compares cuts into two to five cells. Three cells, the planted number, raise the density from 0.368 to 0.589 and the grouping efficacy from 0.309 to 0.463, the largest gain of the series, and give the highest modularity (0.385); more cells add little efficacy and lower the modularity, and the automatic choice settles on 5. The modularity is the criterion to trust here, because efficacy keeps growing as cells shrink.

Table 14.13. Cells of the signed table for two to five cells: positive links inside the cells, exceptional links, density, grouping efficacy (unweighted, and weighted in the column “weighted) and modularity.

| cells | inside | exceptional | density | efficacy | weighted | modularity |
|---|---|---|---|---|---|---|
| 2 | 56 | 24 | 0.37 | 0.31 | 0.32 | 0.22 |
| 3 | 56 | 24 | 0.59 | 0.46 | 0.49 | 0.39 |
| 4 | 54 | 26 | 0.63 | 0.48 | 0.50 | 0.37 |
| 5 | 52 | 28 | 0.67 | 0.49 | 0.50 | 0.36 |

A single generated table can be a lucky one, and fig. [14.27] repeats the comparison on eight tables for each of four noise levels of the generator, with the distances measured as a share of the length of the order. With the mirror rule the goals of a negative pair stand 0.501 to 0.712 of the order apart on average and those of a positive pair at most 0.191; with the signs ignored the negative pairs come as close as 0.195 to 0.265, hardly further apart than the positive ones. The right panel shows a second difference that the instance of fig. [14.25] hid. There both orders kept the planted groups as runs, but on average the order that ignores the signs reaches a contiguity of only 0.433 to 0.544, against 0.786 to 0.938 with the mirror rule. When the signs are ignored, the conflicts between the first and the last group act as attractions and pull the two groups into one another, so the mirror rule decides whether the groups can be seen at all.

![Figure 14.27](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_sdg_sensitivity.png)

Figure 14.27. The mirror rule against ignoring the signs, on eight generated signed tables per noise level: (a) mean distance of the goals of a negative pair (solid lines) and of a positive pair (dotted lines) as a share of the length of the order, (b) contiguity of the planted groups. The bars show one standard error.

The lesson of the case is the mirror rule: a signed table must be co-ordered with its signs, or conflicts will be drawn as closeness. A crossing in the signed table is then a trade-off kept close, which the order avoids where it can. The same reading applies to the roof of a house of quality (section [14.3]) and to DEMATEL influence tables (chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011)).

### 14.8 Following suppliers and parts over time

A purchasing department records every period which supplier delivered which parts and how much. Suppliers specialise in families of parts, parts slowly drift between families as designs change, and now and then a supplier changes its business. The task is to show the supplier–part structure period by period in stable orders, so that changes stand out, and to find the supplier that changed. The generator datasets.[supplier_timeline](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.supplier_timeline.html) produces 6 periods of a table of 24 suppliers and 40 parts in four families arranged on a line (most links outside a family go to the neighbouring family), with delivery counts as link values, slow drift of parts and volumes, and one supplier (supplier_23) that jumps two families at period 4.

The algorithm is the co-ordering of a sequence of schemas of chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008): [fit_sequence](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.fit_sequence.html) co-orders every period with a soft anchor to the orders of the previous one, whose strength is the temporal coupling. Without coupling every period is ordered on its own, and the orders may change, or simply flip direction, from one period to the next; with a strong coupling the orders cannot follow real change. The implementation compares independent fits with a coupling of 0.2 by the drift, the share of pairs of suppliers whose order changed between consecutive periods:

```
schemas, truth = datasets.[supplier_timeline](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.supplier_timeline.html)(random_state=1)
ind = [CoCross(random_state=0, n_init=2).fit(x) for x in schemas]
cpl = fit_sequence(schemas, temporal_coupling=0.2, random_state=0,
                   n_init=2)
for name, ms in (("independent", ind), ("coupled", cpl)):
    d = temporal_drift([m.orders_ for m in ms], set_name="supplier")
    print(f"{name:12s} drift per period {d.round(2)}")
```

```
independent  drift per period [0.04 0.98 0.2  0.13 0.99]
coupled      drift per period [0.   0.   0.05 0.01 0.01]
```

The independent orders flip direction twice (drifts near 1 mean a reversed order), which a reader of small multiples would take for a revolution in the data. Figure [14.28] shows the six periods in their independent orders and fig. [14.29] in the coupled ones. Both show four blocks along the diagonal in every period, with crossing ratios of about 0.176 and 0.184 on average, so the coupling costs little; but only the coupled panels keep the suppliers in place, and the mean drift falls from 0.468 to 0.016. Ignoring the direction, the independent drift is still 0.083, five times the coupled one.

![Figure 14.28](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_sup_independent.png)

Figure 14.28. The supplier–part tables of six periods, each co-ordered on its own; the orders change and flip between periods.

![Figure 14.29](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_sup_coupled.png)

Figure 14.29. The same six periods co-ordered as a sequence with a temporal coupling of 0.2; the suppliers keep their places unless the data move them.

The switching supplier is found in the alluvial view of the coupled orders (fig. [14.30]). It holds place 2, 2, 2, 14, 16, 17 in the six periods (in this order): it stays with its family for three periods and jumps at the break, taking the place of its new family, while no other supplier moves by more than 2 places between two periods. The swaps between consecutive periods, counted below the columns, are 1, 0, 14, 4, 3: the step into period 4, the period of the break, has by far the most. This is the reading the task asked for, and it needed no knowledge of where the break was.

![Figure 14.30](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_sup_alluvial.png)

Figure 14.30. Places of the 24 suppliers over six periods in the coupled orders; the supplier that changes its business at the fourth period is highlighted.

New suppliers appear between refits, and dynamic.[insert_elements](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.insert_elements.html) places them at their barycentres in the current orders without refitting, the incremental insertion of chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008). A newcomer that delivers the parts of two existing suppliers lands between them:

```
last = cpl[-1]
W = last.schema_.relations[0].matrix.toarray()
new = W[[3, 5]].sum(0)          # covers two existing suppliers
order = insert_elements(last, "supplier", {"supplies": new},
                        labels=["newcomer"])
lab = list(last.schema_.sets["supplier"].labels) + ["newcomer"]
k = int(np.flatnonzero(order == len(lab) - 1)[0])
print("partners at", sorted(int(np.flatnonzero(order == i)[0])
                            for i in (3, 5)), "newcomer at", k)
```

```
partners at [3, 9] newcomer at 6
```

The swaps of the alluvial view are counted by dynamic.[temporal_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.temporal_crossings.html), the number of pairs of elements that two orders place differently, and the drift is the same count divided by the number of pairs (dynamic.[temporal_drift](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.temporal_drift.html)).

The sensitivity study varies the coupling (fig. [14.31]). The drift falls steeply from 0.468 without coupling to 0.027 with a coupling of 0.05, which already removes the flips, and then slowly to 0.009 at 0.8. The mean crossing ratio rises from 0.176 to 0.21 over the same range, so a strong coupling buys stability with a worse fit to every period. Between 0.05 and 0.2 both curves are flat: this is the range to use, stable enough to read and loose enough to show the break at once. With a coupling of 0.5 and more, the switching supplier lagged behind its new family for a period in some runs, the effect chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012) showed for small multiples, where a strong coupling froze the orders altogether.

![Figure 14.31](https://complexsystemsintelligence.github.io/cocross/book/figures/ch14_sup_coupling.png)

Figure 14.31. Mean drift between consecutive periods (left axis, with and without regard to the direction) and mean crossing ratio (right axis) of the supplier tables as functions of the temporal coupling.

The reading of the alluvial view was made on one timeline, and table [14.14] turns it into a rule and tests the rule on six timelines of the generator. The supplier with the largest jump between two consecutive coupled orders is named the switching supplier, and the step with the most swaps the break. The rule finds the right supplier on 6 and the right period on 6 of the 6 timelines. The switching supplier jumps by 7 to 12 places and no other supplier by more than 2, so with a weak coupling the break is a sharp signal against a quiet background, which is what the coupling was chosen to achieve.

Table 14.14. The switching supplier and the break found on six timelines of the supplier generator with a coupling of 0.2: the planted switching supplier, the supplier with the largest jump between consecutive periods (top mover) and that jump, the largest jump of any other supplier (next), the planted period of the break, the period reached by the step with the most swaps (found), and that number of swaps.

| timeline | switched | top mover | jump | next | break | found | swaps |
|---|---|---|---|---|---|---|---|
| 1 | S23 | S23 | 12 | 2 | 4 | 4 | 14 |
| 2 | S5 | S5 | 8 | 2 | 4 | 4 | 9 |
| 3 | S15 | S15 | 12 | 2 | 4 | 4 | 12 |
| 4 | S5 | S5 | 8 | 2 | 4 | 4 | 9 |
| 5 | S16 | S16 | 7 | 2 | 4 | 4 | 12 |
| 6 | S14 | S14 | 11 | 1 | 4 | 4 | 11 |

The lessons are two. Orders over time must be coupled, or the direction alone can make small multiples meaningless; a weak coupling of 0.05 to 0.2 suffices. And a crossing between two periods is a change of partner, so the swaps of the alluvial view locate the periods and the elements that changed.

### 14.9 Lessons across the cases

The seven cases used the same estimator and the same views, and still each needed one or two decisions that the defaults do not make. Table [14.15] collects them. Most of them concern the meaning of the data: which relation leads and which follows (the role and coupling of a context relation), whether links repel (the mirror rule), whether the data are sparse blocks or dense values (efficacy or the mean squared residue), whether modules must stay whole (the cell-preserving order), and how strongly time should hold the orders (the temporal coupling). None of them is a tuning parameter in the usual sense; each follows from the question.

Table 14.15. What each case needed beyond the defaults, and why.

| Case | Decision | Reason |
|---|---|---|
| Tools | tool–machine as context, coupling 0.1; capacity cut; cell-preserving order | the products decide the tool order; the magazine is a hard limit; families are set-ups |
| Traceability | median sweeps; joint cells on components; cell-preserving order for the DSM | sparse chain with long links; cells must hold across tables; modules must stay whole |
| Ranking | profile as context, stakeholder weights supplementary; MSR leagues | profiles nudge, weights only follow; the table is dense |
| Knowledge graph | literal weights from RDF; layer order of the drawing | volumes matter; a tree cannot be one path |
| Les Misérables | modularity cells; bus detection | communities as blocks; hubs tie the episodes |
| Signed table | mirror rule; cells on positive links | conflicts must be drawn apart |
| Suppliers | temporal coupling 0.05 to 0.2 | stable orders without freezing them |
|  |

The cases also share a way of evaluating. When the truth is known, the planted structure is the yardstick: contiguity of families, recovery of defects, the period of a break. When it is not, a second criterion from the field is: tool switches for a production sequence, the Kemeny cost for a consensus, modularity for communities, the drift for time. Two checks were useful in every case: the structure test, which says whether a low ratio is evidence or an artefact of the shape of a table, and a repetition with other seeds or other instances, which says whether one result is typical. The crossing ratio alone was a good guide in the sparse cases and a poor one in the dense ranking table, which is the general rule: crossings measure the order of a sparse table well and of a dense table only weakly. Finally, in every case the crossings that remained were the substance of the analysis rather than a defect of the picture: tool changes, cross-effects, trade-offs, cross-family links, bridges, conflicts kept close and changes of partner.

### 14.10 Worked example: tool magazines: groups, Pareto front and switches

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch14a_tools.ipynb)[This example in the gallery, with its notebook and script: `ch14a_tools.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14a_tools.html)

The first case of this chapter assigns 60 products to the tool magazines of a flexible manufacturing cell. This example repeats the analysis step by step: it co-orders the product–tool and tool–machine tables, cuts the products into groups that fit a magazine, lists the Pareto front of groups against magazine size, and studies how the number of groups and the tool switches of the co-ordered production sequence change with the magazine.

The example is the script examples/book/ch14a_tools.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14a_tools.html) shows it with its outputs and offers it as a notebook.

#### 14.10.1 The data

[tool_assignment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.tool_assignment.html) plants product families with their own tool kits, a few common tools, special tools and borrowed tools. The tool–machine table is a context relation with a weak coupling, so the products decide the order of the tools.

```
import matplotlib.pyplot as plt
import numpy as np

from cocross import CoCross, cells, datasets, viz

s, truth = datasets.[tool_assignment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.tool_assignment.html)(random_state=0)
for r in s.relations:
    print(
        f"{r.name:5s} {r.source:8s} x {r.target:8s} role {r.role:8s}"
        f" coupling {r.coupling}"
    )
U = s.relations[0].matrix.toarray()
print(f"{int(U.sum())} links, magazine {truth[’magazine’]} tools")
```

```
uses  product  x tool     role core     coupling 1.0
fits  tool     x machine  role context  coupling 0.1
803 links, magazine 40 tools
```

#### 14.10.2 Co-ordering and the capacity cut

The default estimator orders all three sets. The segmentation of chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009) then cuts the product order into groups whose distinct tools fit the magazine (capacity counts distinct linked tools of the capacity_relation).

```
model = CoCross(random_state=0).fit(s)
print({k: round(v, 3) for k, v in model.crossing_ratios_.items()})
groups = cells.[segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html)(
    model, on="product", capacity=40, capacity_relation="uses"
)
loads = [
    int((U[groups.members(k)].sum(0) > 0).sum())
    for k in range(groups.n_cells)
]
print(f"{groups.n_cells} groups, loads {loads}")
```

```
{’uses’: 0.35, ’fits’: 0.798}
11 groups, loads [27, 27, 24, 10, 38, 22, 34, 33, 10, 11, 23]
```

The groups on the usage table: the common tools are exceptional links of almost every group, which is why they must be loaded into every magazine.

```
fig = viz.[heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html)(
    model, relation="uses", cells=groups, figsize=(4.9, 2.9)
)
```

![Figure 14.32](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch14a_1.png)

Figure 14.32. The usage table co-ordered, with the capacity groups of the products and their exceptional links.

#### 14.10.3 The Pareto front

The efficacy-optimal cut uses more groups than needed. The Pareto front lists, for every number of groups, the smallest magazine that a contiguous cut of the product order needs and the tools loaded more than once.

```
pf = cells.[pareto_front](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.pareto_front.html)(
    model, on="product", capacity_relation="uses", max_cells=12
)
print(
    pf[["n_cells", "min_capacity", "extra_load", "pareto"]].to_string(
        index=False
    )
)
```

```
 n_cells  min_capacity  extra_load  pareto
       1         120.0         0.0    True
       2          69.0        11.0    True
       3          56.0        20.0    True
       4          47.0        32.0    True
       5          41.0        42.0    True
       6          39.0        56.0    True
       7          38.0        66.0    True
       8          36.0        77.0    True
       9          33.0        87.0    True
      10          32.0        97.0    True
      11          31.0       109.0    True
      12          30.0       119.0    True
```

#### 14.10.4 Parameter study: the magazine size

For magazines of 30 to 70 tools the table gives the number of groups of the capacity cut, the smallest feasible number of groups from the Pareto front, and the tool switches (Keep Tool Needed Soonest) of the recorded and the co-ordered product sequence. The lower bound of the switches is the number of tools minus the magazine.

```
coh = cells.[cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html)(model, on="product", random_state=0)
seqs = {
    "recorded": np.arange(U.shape[0]),
    "co-ordered": model.orders_["product"],
    "cell-preserving": coh.orders_["product"],
}
print("magazine groups min-groups bound recorded co-ord cell-pres")
rows = 
for cap in (30, 40, 50, 60, 70):
    g = cells.[segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html)(
        model, on="product", capacity=cap, capacity_relation="uses"
    ).n_cells
    kmin = int(pf.loc[pf["min_capacity"] <= cap, "n_cells"].min())
    sw = [
        cells.[tool_switches](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.tool_switches.html)(U[o], capacity=cap)["switches"]
        for o in seqs.values()
    ]
    rows.append((cap, sw))
    print(
        f"{cap:8d} {g:6d} {kmin:10d} {U.shape[1] - cap:5d}"
        f" {sw[0]:8d} {sw[1]:6d} {sw[2]:9d}"
    )
```

```
magazine groups min-groups bound recorded co-ord cell-pres
      30     15         12    90      343     96        90
      40     11          6    80      259     80        80
      50     11          4    70      195     70        70
      60     11          3    60      148     60        60
      70     11          2    50      108     50        50
```

Reading the study: the capacity cut always uses more groups than the minimum, because it maximises grouping efficacy, which prefers groups that follow the families. Both co-ordered sequences stay at or near the lower bound for every magazine, while the recorded sequence needs two to four times as many switches.

```
fig, ax = plt.subplots(figsize=(4.4, 2.6))
caps = [c for c, _ in rows]
for k, name in enumerate(seqs):
    ax.plot(caps, [sw[k] for _, sw in rows], "o-", ms=3, label=name)
ax.plot(
    caps,
    [U.shape[1] - c for c in caps],
    "k--",
    lw=0.8,
    label="lower bound",
)
ax.set_xlabel("magazine (tools)")
ax.set_ylabel("tool switches")
ax.legend(frameon=False, fontsize=7)
fig.tight_layout()
```

![Figure 14.33](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch14a_2.png)

Figure 14.33. Tool switches of three product sequences against the magazine size; the dashed line is the lower bound.

#### 14.10.5 Families kept whole

The switches cannot tell whether a family is split in two. The contiguity of the planted families along the product order can, and the cell-preserving order of chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) keeps them whole at the same crossing ratio.

```
lab = np.asarray(truth["labels"]["product"])
for name, o in seqs.items():
    cont = datasets.[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html)(np.asarray(o), lab)
    print(f"{name:16s} family contiguity {cont:.2f}")
print(
    f"ratio co-ordered {model.crossing_ratios_[’uses’]:.3f}, "
    f"cell-preserving {coh.crossing_ratios_[’uses’]:.3f}"
)
```

```
recorded         family contiguity 0.12
co-ordered       family contiguity 0.44
cell-preserving  family contiguity 1.00
ratio co-ordered 0.350, cell-preserving 0.348
```

#### 14.10.6 What next

A planner chooses a point of the Pareto front by the price of a larger magazine against the price of duplicated tools, runs the products in the cell-preserving order, and loads the tools of each group. The same analysis applies to any jobs-by-resources table with a resource limit: dies in presses, reagents in analysers, software licences in teams.

### 14.11 Worked example: traceability with a house of quality

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch14b_traceability.ipynb)[This example in the gallery, with its notebook and script: `ch14b_traceability.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html)

The second case of this chapter follows the requirements of an electric bicycle drive through functions and components to tests, with a house of quality and its signed roof on the customer side. This example fits the model, reads the crossing ratios, cuts the components into cells, finds the planted defects, propagates the customer importance through the house of quality, and studies how the coupling of the roof and the sweep method change the result.

The example is the script examples/book/ch14b_traceability.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html) shows it with its outputs and offers it as a notebook.

#### 14.11.1 The model

Five sets and six relations: the chain requirement - function - component - test, the house of quality (requirements by characteristics), the signed roof (a context relation) and the interface matrix of the components.

```
import numpy as np

from cocross import CoCross, Schema, cells, datasets, mcdm, viz

full, truth = datasets.[traceability_qfd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.traceability_qfd.html)(random_state=0)
s = Schema()
for name, es in full.sets.items():
    s.add_set(
        name,
        labels=[x.split()[0] for x in es.labels],
        weights=es.weights,
    )
for r in full.relations:
    s.add_relation(
        r.source,
        r.target,
        r.matrix,
        name=r.name,
        role=r.role,
        coupling=r.coupling,
        signed=r.signed,
    )
for r in s.relations:
    print(f"{r.name:12s} {r.source:14s} x {r.target:14s} {r.role}")
```

```
qfd          requirement    x characteristic core
roof         characteristic x characteristic context
allocation   requirement    x function       core
realisation  function       x component      core
interfaces   component      x component      core
verification component      x test           core
```

#### 14.11.2 Co-ordering

Weighted median sweeps are less sensitive than barycentres to the few long links of a sparse chain. The ratios separate the relations that follow the subsystems from those that cut across them.

```
model = CoCross(method="median", random_state=0).fit(s)
for name, ratio in model.crossing_ratios_.items():
    print(f"{name:12s} {ratio:.3f}")
```

```
qfd          0.174
roof         0.809
allocation   0.244
realisation  0.080
interfaces   0.472
verification 0.144
```

#### 14.11.3 Cells along the chain

One segmentation of the components over all their relations gives cells that hold in the realisation, the interfaces and the verification at once.

```
comp = cells.[joint_segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.joint_segment.html)(model, on="component", n_cells=4)
names = s.sets["component"].labels
order = model.orders_["component"]
lab = np.asarray(comp.labels["component"])
for k in range(comp.n_cells):
    print(k, [names[i] for i in order if lab[i] == k])
```

```
0 [’K15’, ’K14’, ’K06’, ’K13’, ’K07’]
1 [’K05’, ’K01’, ’K02’, ’K10’]
2 [’K03’, ’K16’, ’K04’]
3 [’K09’, ’K08’, ’K12’, ’K11’]
```

The staircase of the chain shows the cells framed in both blocks of the components.

```
fig = viz.[chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.chain.html)(
    model,
    path=["requirement", "function", "component", "test"],
    cells=comp,
    title="",
)
fig.set_size_inches(4.9, 4.8)
```

![Figure 14.34](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch14b_1.png)

Figure 14.34. The traceability chain as a staircase: allocation, realisation and verification, component cells framed.

#### 14.11.4 Defects

A requirement is tested when some path requirement - function - component - test exists, which the product of the three tables says. A test that reaches no component verifies nothing.

```
mat = {r.name: r.matrix.toarray() for r in s.relations}
reach = mat["allocation"] @ mat["realisation"] @ mat["verification"]
req = s.sets["requirement"].labels
tests = s.sets["test"].labels
print("untested:", [req[i] for i in np.flatnonzero(reach.sum(1) == 0)])
print(
    "verify nothing:",
    [tests[j] for j in np.flatnonzero(mat["verification"].sum(0) == 0)],
)
print("planted:", truth["untested_requirements"], truth["orphan_tests"])
```

```
untested: [’R11’]
verify nothing: [’T15’]
planted: [’R11 Theft protection’] [’T15 Kickstand load test’]
```

#### 14.11.5 The house of quality

The customer importance of the requirements (element weights) propagated through the house gives the technical importance of the characteristics.

```
imp = np.asarray(s.sets["requirement"].weights, float)
tech = mcdm.[qfd_propagate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.qfd_propagate.html)(imp, [mat["qfd"]])[-1]
char = s.sets["characteristic"].labels
for i in model.orders_["characteristic"]:
    print(f"{char[i]} {tech[i] / tech.max():.2f}")
```

```
C11 0.33
C09 0.54
C07 0.67
C01 1.00
C04 0.22
C03 0.83
C05 0.61
C08 0.40
C02 0.33
C10 0.25
C06 0.33
```

#### 14.11.6 Parameter study: roof coupling and sweep method

The roof is a context relation: its coupling decides how much the synergies and conflicts of the characteristics may pull their order away from the house of quality. The table gives the ratios of the house and the roof, and the Kendall distance of the characteristic order to the order without roof, for both sweep methods.

```
from cocross.rank import kendall_tau_distance

base = None
print("method      coupling   qfd   roof  distance")
for method in ("median", "barycenter"):
    for coupling in (0.0, 0.25, 0.5, 1.0):
        s2 = s.copy()
        roof = next(r for r in s2.relations if r.name == "roof")
        roof.coupling = coupling
        m2 = CoCross(method=method, random_state=0).fit(s2)
        o = m2.orders_["characteristic"]
        if base is None:
            base = o
        d = kendall_tau_distance(base, o, normalized=True)
        d = min(d, 1 - d)
        rat = m2.crossing_ratios_
        print(
            f"{method:10s} {coupling:8.2f} {rat[’qfd’]:6.3f}"
            f" {rat[’roof’]:6.3f} {d:8.2f}"
        )
```

```
method      coupling   qfd   roof  distance
median         0.00  0.172  0.809     0.00
median         0.25  0.195  0.917     0.07
median         0.50  0.174  0.809     0.05
median         1.00  0.462  0.363     0.29
barycenter     0.00  0.124  0.632     0.07
barycenter     0.25  0.141  0.603     0.09
barycenter     0.50  0.197  0.569     0.16
barycenter     1.00  0.230  0.377     0.15
```

Up to a coupling of 0.5 the house of quality keeps a low ratio and the roof stays close to random. At full coupling the two relations compete for one order of the characteristics: with median sweeps the roof improves to about 0.36 and the house degrades to about 0.46. A weak coupling keeps the house in charge, which is the intended reading. On this small model the barycentre sweeps give lower ratios for both relations at every coupling, so the median sweeps of the case study are a choice of robustness, not of quality, and either method may be used.

#### 14.11.7 The interface matrix

The cell-preserving order with the modularity objective shows the modules of the design as square blocks.

```
coh = cells.[cohesive_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html)(
    model, on="component", objective="modularity", random_state=0
)
fig = viz.[heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html)(
    coh,
    relation="interfaces",
    cells=coh.cells_["component"],
    figsize=(3.6, 3.4),
)
print(
    f"{coh.cells_[’component’].n_cells} cells, ratio "
    f"{model.crossing_ratios_[’interfaces’]:.3f} -> "
    f"{coh.crossing_ratios_[’interfaces’]:.3f}"
)
```

```
6 cells, ratio 0.472 -> 0.516
```

![Figure 14.35](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch14b_2.png)

Figure 14.35. The interface matrix in the cell-preserving order with its cells.

#### 14.11.8 What next

A review takes the crossings of the allocation and the house of quality one by one: each is a requirement served by two subsystems, to be confirmed or removed. The defects go to the test plan, and the component cells to the discussion of module boundaries.

### 14.12 Worked example: a university ranking: conflicts, consensus and leagues

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch14c_ranking.ipynb)[This example in the gallery, with its notebook and script: `ch14c_ranking.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html)

The third case of this chapter reads a synthetic bibliometric ranking of 60 universities on nine indicators. This example computes the conflicts between the indicators, the rankings of four stakeholders and their consensus, the uncertainty of the places, and leagues of comparable universities, with a parameter study of the number of leagues and of the size of the perturbation.

The example is the script examples/book/ch14c_ranking.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14c_ranking.html) shows it with its outputs and offers it as a notebook.

#### 14.12.1 The data and the model

A star around the universities: the performance table as the core, the publication profile by field as context, the stakeholder weights of the indicators as a supplementary table.

```
import numpy as np
import pandas as pd

from cocross import CoCross, cells, datasets, mcdm, rank, viz

s, truth = datasets.[university_ranking](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.university_ranking.html)(random_state=0)
model = CoCross(random_state=0).fit(s)
for r in s.relations:
    print(
        f"{r.name:20s} {r.role:13s} "
        f"ratio {model.crossing_ratios_[r.name]:.3f}"
    )
```

```
performance          core          ratio 0.848
profile              context       ratio 0.629
stakeholder weights  supplementary ratio 0.652
```

#### 14.12.2 Conflicts between indicators

The conflict matrix of chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011) is the share of pairs of universities that two indicators order differently. The three pairs of indicators with the largest conflict are printed.

```
ind = list(s.sets["indicator"].labels)
perf = pd.DataFrame(s.relations[0].matrix.toarray(), columns=ind)
cm = mcdm.[conflict_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_matrix.html)(perf, normalized=True)
print(f"conflict index {mcdm.[conflict_index](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_index.html)(perf):.3f}")
pairs = cm.where(np.triu(np.ones(cm.shape, bool), 1)).stack()
for (a, b), v in pairs.sort_values(ascending=False).head(3).items():
    print(f"{a:13s} {b:13s} {v:.2f}")
```

```
conflict index 0.823
P             PP_top10      0.51
PP_top1       PP_industry   0.50
PP_top10      PP_industry   0.50
```

```
fig = viz.[conflict_map](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.conflict_map.html)(cm, title="")
fig.set_size_inches(4.4, 4.0)
```

![Figure 14.36](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch14c_1.png)

Figure 14.36. The conflict map of the nine indicators, seriated so that compatible indicators are neighbours.

#### 14.12.3 Stakeholders and their consensus

Every stakeholder weights the indicators; the weighted sums give four rankings. [compare_aggregations](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.compare_aggregations.html) computes six consensus rankings and their Kemeny cost (pairwise disagreements with the four rankings).

```
W = np.asarray(truth["stakeholder_weights"], float)
X = perf.to_numpy()
orders = [np.argsort(-(X @ w), kind="stable") for w in W]
comp = rank.[compare_aggregations](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.compare_aggregations.html)(orders)
uni = s.sets["university"].labels
comp["first"] = [uni[int(k)] for k in comp["top"]]
print(comp[["kemeny_cost", "kendall_mean", "first"]].round(1))
```

```
            kemeny_cost  kendall_mean first
method
borda             884.0         221.0   U17
copeland          862.0         215.5   U17
median            918.0         229.5   U17
mc4               868.0         217.0   U17
kemeny            846.0         211.5   U17
serialrank        880.0         220.0   U17
```

#### 14.12.4 Uncertain places

[rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html) perturbs the performance values and re-fits the model; the width of the interval of places says how much a place is supported. The parameter study varies the perturbation scale.

```
print("scale  median width  top-10 median width")
for scale in (0.1, 0.2, 0.3):
    iv = rank.[rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html)(
        s,
        "university",
        n_boot=20,
        scale=scale,
        random_state=0,
        n_init=2,
    )
    top = iv.sort_values("rank").head(10)
    print(
        f"{scale:5.1f} {iv[’width’].median():13.1f}"
        f" {top[’width’].median():20.1f}"
    )
```

```
scale  median width  top-10 median width
  0.1           6.8                  5.3
  0.2          14.2                  8.7
  0.3          18.4                 11.6
```

#### 14.12.5 Leagues

Leagues are cells of the university order. On a dense value table the grouping efficacy of binary blocks fails and the mean squared residue (MSR) is the objective to use. The parameter study varies the number of leagues and prints their sizes and the MSR of the cut.

```
print("objective  leagues  sizes                     msr")
for obj in ("efficacy", "msr"):
    for k in (3, 4, 5, 6):
        c = cells.[segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html)(
            model,
            on="university",
            relation="performance",
            n_cells=k,
            objective=obj,
        )
        sizes = [len(c.members(g)) for g in range(c.n_cells)]
        met = cells.[cell_metrics](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cell_metrics.html)(model, c, relation="performance")
        print(f"{obj:9s} {k:7d}  {str(sizes):25s} {met[’msr’]:.4f}")
```

```
objective  leagues  sizes                     msr
efficacy        3  [1, 1, 58]                0.0560
efficacy        4  [1, 1, 1, 57]             0.0567
efficacy        5  [1, 1, 1, 1, 56]          0.0566
efficacy        6  [1, 1, 1, 1, 1, 55]       0.0562
msr             3  [19, 21, 20]              0.0230
msr             4  [5, 14, 21, 20]           0.0313
msr             5  [5, 11, 3, 21, 20]        0.0395
msr             6  [5, 11, 3, 21, 13, 7]     0.0453
```

Efficacy cuts single universities off the ends of the order, whatever the number of leagues; MSR gives leagues of comparable size and a much lower residue than the efficacy cuts for every number of leagues. Five MSR leagues are a reasonable summary. With the mean indicator value as reference, [leagues](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.leagues.html) numbers them from the strongest.

```
c5 = cells.[segment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html)(
    model,
    on="university",
    relation="performance",
    n_cells=5,
    objective="msr",
)
lg = rank.[leagues](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.leagues.html)(c5, model, reference=X.mean(1))
iv = rank.[rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html)(
    s, "university", n_boot=20, random_state=0, n_init=2
)
league = dict(zip(lg["element"], lg["league"]))
top = iv.sort_values("rank").head(25).reset_index(drop=True)
fig = viz.[rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html)(
    top, leagues=[league[e] for e in top["element"]], title=""
)
fig.set_size_inches(4.9, 3.4)
print(lg.groupby("league").size().to_dict())
```

```
{1: 5, 2: 11, 3: 3, 4: 21, 5: 20}
```

![Figure 14.37](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch14c_2.png)

Figure 14.37. Rank intervals of the universities (scale 0.2), coloured by their MSR league.

#### 14.12.6 What next

A report on the ranking shows the conflict map before any league table, says which indicators it combines, and publishes leagues with their rank intervals instead of single places. A stakeholder who insists on a single ranking gets the Kemeny consensus with the warning that the middle of it is not supported by the data.

In a nutshell: Case studies

- Tool assignment: the co-ordered product list is a production sequence at the lower bound of tool switches; capacity cells and the Pareto front price the grouping; the cell-preserving order keeps the families whole.
- Traceability: one order per set from requirements to tests shows the subsystems as continuing blocks; the planted defects appear at the edges of the blocks; the interface matrix is best read in a cell-preserving order.
- University ranking: co-ordering shows gradients and profiles; the conflict map shows which indicators a single ranking cannot reconcile; MSR leagues and rank intervals show which places the data support.
- Knowledge graph and Les Misérables: RDF and one-mode data need no reshaping; families and communities appear as blocks, and per-element crossings rank the bridges.
- Signed tables need the mirror rule; tables over time need a weak temporal coupling. In every case the remaining crossings carry the meaning of the field.
- Every result was checked beyond its picture: against the planted truth, by the structure test of every relation, over other seeds and instances, and against a method from the field such as community detection or the latent impact of a ranking.
