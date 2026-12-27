# B Every function at a glance

> The table lists every public class and function of the package by module, with the first sentence of its documentation and the chapter or appendix that explains it.

Source: https://complexsystemsintelligence.github.io/cocross/book/b-every-function-at-a-glance.html

## Appendix B
Every function at a glance

The table lists every public class and function of the package by module, with the first sentence of its documentation and the chapter or appendix that explains it. It is generated from the source by book/build_numbers.py, so it is complete for the version on the title page. Each name links to its entry in chapter [D], which gives the call, the parameters and the worked examples that use it. 

|  |
|---|
| Name | What it does | Ch. |
|  |
|  |
|  |  |  |

cocross.schema

|  |
|  |  |  |
| [EntitySet] | A named set of elements. | [2] |
| [Relation] | A weighted relation between two entity sets. | [7] |
| [Anchor] | A target order for one set. | [8] |
| [Schema] | A set of entity sets and the weighted relations between them. | [2] |

cocross.estimator

|  |
|  |  |  |
| [CoCross] | Order every entity set of a schema so that all relations show blocks. | [6] |

cocross.order

|  |
|  |  |  |
| [relation_scale] | Multiplier that balances relations of different size. | [6] |
| [set_pull] | Weighted pull on every element of a set from its neighbours. | [7] |
| [barycenter_update] | New order of one set from the weighted barycentres of its neighbours. | [6] |
| [median_update] | New order of one set from the weighted medians of neighbour positions. | [6] |
| [spectral_orders] | Joint spectral start: the Fiedler vector of the whole schema graph. | [15] |
| [spectral_coordinates] | Spectral coordinate of every element: the joint Fiedler vector, set by set. | [15] |
| [random_orders] | A random permutation of every set. | [4] |
| [sweep_schedule] | Order in which sets are updated within one sweep. | [6] |
| [coarsen] | Merge consecutive elements of big sets into groups (one multilevel step). | [6] |
| [expand_orders] | Fine orders from coarse ones: groups in coarse order, members in fine order. | [6] |

cocross.metrics

|  |
|  |  |  |
| [crossings] | Number (or weight) of crossings of a two-layer drawing. | [4] |
| [crossings_bruteforce] | Crossings by checking every pair of links (O(E^2), for tests). | [4] |
| [weighted_inversions] | Weighted number of inversions of a sequence. | [4] |
| [expected_crossings] | Expected crossing weight when both layers are ordered at random. | [4] |
| [crossing_ratio] | Crossings divided by their random-order expectation. | [3] |
| [per_element_crossings] | Crossings that the links of every row and every column take part in. | [4] |
| [bond_energy] | Measure of effectiveness (bond energy) of an ordered matrix. | [5] |
| [relation_crossings] | Crossings of one relation under a dict of orders. | [4] |
| [total_objective] | Weighted sum of relation crossings, the quantity CoCross minimises. | [4] |
| [anchor_cost] | Penalty of the soft anchors: how far each anchored set is from its target. | [8] |
| [probabilistic_crossings] | Expected crossings when every link exists only with a probability. | [4] |
| [hyperedge_crossings] | Crossings of n-ary records drawn as polylines across ordered axes. | [4] |
| [path_crossings] | Crossings of the paths that run through a chain of sets (storyline view). | [4] |
| [q_measure] | Block-diagonality of an ordered matrix (after Pigler et al. 2016, doi:10.12700/aph.13.2.2016.2.12). | [14] |
| [grouping_efficacy] | Grouping efficacy of a cell assignment (Kumar and Chandrasekharan 1990). | [9] |
| [morans_i] | Moran’s I of the ordered matrix on its grid (rook neighbours). | [5] |
| [bandwidth] | Bandwidth (or mean band) of a one-mode matrix in an order. | [3] |
| [anti_robinson_events] | Number of anti-Robinson events of a symmetric matrix in an order. | [5] |
| [msr] | Mean squared residue of a (sub)matrix (Cheng and Church 2000, ISMB, PMID 10977070). | [9] |
| [kendall_distance] | Normalised Kendall distance of two orders of the same elements. | [4] |
| [stability] | Agreement of several orders: one minus their mean pairwise Kendall distance. | [7] |

cocross.refine

|  |
|  |  |  |
| [refine_orders] | Polish orders by local search on the crossings. | [6] |
| [pairwise_cost] | Pairwise crossing matrix of the rows of matrix against fixed columns. | [5] |
| [sift_order] | Sifting on a pairwise cost matrix: move each element to its best slot. | [5] |
| [adjacent_exchange] | Odd-even adjacent exchange on a pairwise cost matrix. | [5] |
| [element_crossings] | Crossings carried by every element: the weighted crossings of its links. | [14] |

cocross.exact

|  |
|  |  |  |
| [crossing_matrix] | Pairwise crossing matrix of the free layer. | [4] |
| [solve_lop] | Solve a linear ordering problem exactly with scipy.optimize.milp. | [4] |
| [one_sided_exact] | Optimal order of the free layer for a fixed order of the other layer. | [4] |
| [one_sided_bruteforce] | Optimal free-layer order by trying every permutation (n <= 9; for tests). | [5] |
| [order_cost] | sum_u before v cost[u, v] for an order. | [4] |

cocross.weights

|  |
|  |  |  |
| [transform_matrix] | Rescale the weights of one matrix, keeping signs. | [5] |
| [apply_transform] | A copy of a schema with transformed relation weights. | [7] |
| [apply_element_weights] | A copy of a schema whose link weights carry the element weights. | [7] |
| [split_signed] | Split a signed matrix into its attractive and repulsive parts. | [7] |
| [to_signed] | Turn a non-negative matrix into a signed one by centring. | [7] |
| [negative_share] | Share of the absolute weight carried by negative links. | [7] |
| [alpha_cut] | Alpha-cut of triangular fuzzy numbers (low, mode, high). | [7] |
| [sample_weights] | Perturbed copies of a schema for uncertainty analysis. | [7] |

cocross.context

|  |
|  |  |  |
| [ContextualOrders] | Result of contextual_orders. | [15] |
| [contextual_orders] | Per-relation local orders tied to a consensus order. | [8] |
| [tension] | Each relation’s share of the crossings relative to its share of weight. | [7] |
| [derived_relation] | Compose a chain A-B-C into an A-C matrix: W_AC = W_AB @ W_BC. | [8] |
| [add_derived] | Add the derived A-C relation of a chain A-B-C to the schema. | [8] |
| [balance_weights] | Tune relation weights until every relation carries a similar tension. | [7] |
| [records_schema] | A chain schema from n-ary records (categorical parallel coordinates). | [4] |

cocross.dynamic

|  |
|  |  |  |
| [fit_sequence] | Fit a sequence of schemas with orders that stay stable over time. | [8] |
| [temporal_drift] | Normalised Kendall distance between consecutive orders. | [8] |
| [temporal_crossings] | Number of element pairs that swap between two orders (unnormalised Kendall). | [8] |
| [insert_elements] | Place new elements of a set at their barycentres without refitting. | [8] |

cocross.cells

|  |
|  |  |  |
| [Cells] | Cells cut along the order of one set. | [9] |
| [segment] | Cut the order of one set into cells by dynamic programming. | [9] |
| [joint_segment] | Cut the order of one set into cells valid for all its relations. | [9] |
| [pareto_front] | Trade-off between the number of cells, magazine size and extra load. | [9] |
| [tool_switches] | Tool switches of a job sequence with a limited magazine (KTNS policy). | [9] |
| [cell_metrics] | Catalogue of cell (block) measures, unweighted and weighted. | [9] |
| [cohesive_order] | Cell-preserving co-ordering: orders in which every cell stays whole. | [15] |
| [CohesiveOrder] | Result of cohesive_order: orders in which every cell is a run. | [6] |

cocross.rank

|  |
|  |  |  |
| [oriented] | Give a direction-free order the direction of a reference. | [12] |
| [linear_ordering_cost] | Sum of cost[i, j] over the pairs with i before j. | [11] |
| [kemeny_refine] | Insertion local search for the linear ordering problem. | [10] |
| [kemeny_exact] | Exact linear ordering by dynamic programming over subsets. | [10] |
| [consensus] | Consensus of several orders of the same elements. | [8] |
| [rank_intervals] | Rank intervals of the elements of one set under resampled weights. | [12] |
| [leagues] | Read the cells of an order as leagues and the order within as rank. | [10] |
| [serialrank] | Ranking from pairwise comparisons by spectral seriation (SerialRank). | [10] |
| [srd] | Sum of ranking differences (Héberger 2010, doi:10.1016/j.trac.2009.09.009). | [10] |
| [srd_random] | Normalised SRD values (0-100) of random rankings of n objects. | [10] |
| [kendall_tau_distance] | Number of element pairs that two orders put in opposite sequence. | [11] |
| [aggregate] | Aggregate the rankings of several judges into one ranking. | [10] |
| [compare_aggregations] | Compare rank aggregation methods on the same judges. | [10] |
| [Aggregation] | Result of aggregate. | [10] |

cocross.mcdm

|  |
|  |  |  |
| [decision_chain] | A stakeholder - criterion - alternative chain. | [11] |
| [ahp_priorities] | Priorities and consistency ratio of an AHP pairwise comparison matrix. | [11] |
| [consistency_ratio] | Saaty’s consistency ratio of a pairwise comparison matrix. | [11] |
| [ahp_tree] | An AHP hierarchy as a chain of local priority matrices. | [11] |
| [ahp_global_priorities] | Global priorities of the last level: the product of the local levels. | [11] |
| [anp_supermatrix] | An ANP network: one set per cluster, one relation per supermatrix block. | [11] |
| [anp_limit_priorities] | Limit priorities of an ANP supermatrix (Cesaro mean of its powers). | [11] |
| [qfd_houses] | The houses of quality of QFD as a chain with a signed roof. | [11] |
| [qfd_propagate] | Carry the importance of the needs through the houses. | [11] |
| [dematel] | DEMATEL total relations as a one-mode schema. | [11] |
| [preference_matrix] | Aggregated PROMETHEE preference pi[i, j] of alternative i over j. | [11] |
| [promethee_flows] | PROMETHEE II leaving, entering and net flows (Brans and Vincke 1985, doi:10.1287/mnsc.31.6.647). | [11] |
| [topsis] | TOPSIS: closeness of every alternative to the ideal (Hwang and Yoon 1981). | [11] |
| [PrometheeComparison] | PROMETHEE II net-flow ranking against the crossing-optimal ranking. | [11] |
| [promethee_vs_crossing] | Compare the PROMETHEE II ranking with the crossing-optimal ranking. | [11] |
| [conflict_matrix] | Crossings between every pair of criterion axes. | [12] |
| [conflict_index] | Normalised conflict of a decision problem. | [11] |
| [axis_order] | Order of the criterion axes with the fewest crossings between neighbours. | [11] |
| [trade_off_pairs] | Alternative pairs in the strongest trade-off. | [11] |

cocross.anomaly

|  |
|  |  |  |
| [link_crossings] | Crossing weight of every link of a two-layer drawing. | [13] |
| [link_scores] | Crossing contribution of every link of the relations of a schema. | [13] |
| [element_scores] | Crossing load of every element of one set (how tangled it is). | [13] |
| [StructureTest] | Result of structure_test. | [13] |
| [structure_test] | Permutation test of block structure through the crossing ratio. | [13] |

cocross.viz

|  |
|  |  |  |
| [bipartite] | Two-layer drawing of one relation with every crossing marked. | [12] |
| [bipartite_compare] | Small multiples: one table drawn in several orders, crossings counted per panel. | [12] |
| [sweep_steps] | The barycentre heuristic step by step: a row of two-layer drawings. | [12] |
| [heatmap] | One relation as a heat map in its co-ordered orders. | [12] |
| [block_matrix] | The structured block matrix (supra-adjacency) of a multipartite graph. | [3] |
| [multipartite] | k-layer drawing of a multipartite graph: one layer per set, in co-ordered orders. | [3] |
| [alluvial] | Rank flows across periods: every element is a band from its rank in one period to the next. | [12] |
| [mosaic] | Matrix of matrices: every relation in its block, every set in its order. | [12] |
| [chain] | Staircase of the relations along a path of sets, shared axes aligned. | [11] |
| [star] | The centre set as shared rows, every attribute matrix beside it. | [6] |
| [parallel_lists] | Sets as vertical lists in their orders, links drawn between neighbours. | [12] |
| [radial] | Radial (hive) layout: one axis per set around the centre, for cyclic schemas. | [12] |
| [schema_graph] | The schema as a graph: sets are nodes, relations are edges. | [12] |
| [convergence] | Objective after every sweep, for one model or several. | [12] |
| [before_after] | One relation in its input order and in the co-ordered order, side by side. | [12] |
| [rank_bump] | Bump chart: the rank of every element across several orders. | [12] |
| [conflict_map] | Heat map of criterion-pair conflicts (crossings), seriated. | [12] |
| [component_maps] | Goal-oriented component maps: one panel per variable, ordered panels. | [12] |
| [component_order] | Panel order of the goal-oriented component maps. | [12] |
| [small_multiples] | One relation over time: a panel per period with stable orders. | [12] |
| [aggregated] | Cell-summed blocks for large data: the density of every cell pair. | [12] |
| [to_html] | Write a self-contained interactive HTML page of a co-ordered schema. | [12] |
| [caption] | The explanatory note a view attached to its figure. | [12] |
| [show_captions] | Switch drawing the explanatory notes under the figures on or off. | [12] |
| [Theme] | A set of colours used by every view. | [12] |
| [get_theme] | Resolve a theme name (None, "default", "pe") or pass a Theme through. | [12] |

cocross.datasets

|  |
|  |  |  |
| [make_star] | A star schema: one central set linked to several attribute sets. | [3] |
| [make_chain] | A chain schema A - B - C - ... with aligned blocks. | [6] |
| [make_cycle] | A cyclic schema whose last relation links back to the first set. | [6] |
| [make_dsm] | A design structure matrix (one-mode relation) with modules and buses. | [3] |
| [make_signed] | A signed relation: attraction inside the blocks, repulsion between opposite blocks. | [3] |
| [make_temporal] | A sequence of schemas whose row blocks drift over time. | [8] |
| [make_overlapping] | Overlapping blocks: neighbouring blocks share some rows and columns. | [3] |
| [make_cell_formation] | A machine-part incidence matrix for cell formation. | [13] |
| [tool_assignment] | Products, cutting tools and machines of a flexible manufacturing cell. | [7] |
| [traceability_qfd] | Systems-engineering traceability with a QFD house of quality. | [14] |
| [university_ranking] | A synthetic bibliometric university ranking. | [8] |
| [flavour_network_synthetic] | Recipes, ingredients and flavour compounds: a teaching example. | [8] |
| [make_ocel_log] | A small synthetic object-centric event log in OCEL 2.0 JSON form. | [2] |
| [order_agreement] | Agreement of two orders, direction-free: the absolute Kendall rank correlation of the positions. | [3] |
| [block_contiguity] | How contiguous the planted blocks are along an order. | [3] |
| [davis_southern_women] | Davis’ Southern Women: 18 women and the 14 social events they attended. | [1] |
| [les_miserables] | Co-appearance of the 77 characters of Victor Hugo’s *Les Misérables*. | [14] |
| [product_knowledge_graph] | A small product knowledge graph shipped as an RDF (Turtle) file. | [2] |
| [bipartite_pattern] | One table drawn from a classical kind of bipartite graph. | [3] |
| [make_multipartite] | Aligned blocks planted on any schema graph (a multipartite graph). | [3] |
| [supplier_timeline] | Supplier x part tables over time: slow drift and one structural break. | [8] |

cocross.io

|  |
|  |  |  |
| [from_excel_mdm] | Read a schema from an Excel workbook. | [2] |
| [to_excel_mdm] | Write a schema (or a fitted model) to an Excel workbook. | [2] |
| [from_networkx] | Build a schema from a typed graph. | [2] |
| [to_networkx] | Convert a schema into a typed networkx graph. | [2] |
| [to_graphml] | Write a schema (or a fitted model) as GraphML. | [2] |
| [from_ocel] | Build a schema from an object-centric event log (OCEL 2.0 JSON). | [2] |
| [to_hatvis] | The schema as a hypergraph incidence dictionary. | [2] |
| [from_blockclust] | Blocks of a multi-dimensional block clustering as a hub set. | [15] |
| [from_triples] | Build a schema from (subject, predicate, object) triples. | [2] |
| [to_triples] | Write a schema (or a fitted model) as (subject, predicate, object) triples. | [2] |
| [from_rdf] | Build a schema from an RDF file or an rdflib graph. | [2] |
| [read_turtle] | Read the triples of a plain Turtle document, without rdflib. | [2] |
| [write_turtle] | Write triples as a Turtle document. | [2] |

cocross.seriate

|  |
|  |  |  |
| [SeriationResult] | Orders of one table found by seriate. | [5] |
| [seriate] | Order the rows and columns of one table. | [5] |
| [one_sided] | Order one side of a table while the other side keeps a fixed order. | [5] |
| [compare] | Run several seriation methods on one table and tabulate their quality. | [5] |
|  |
|  |
|  |
|  |
