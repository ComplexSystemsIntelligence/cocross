# D Parameter reference

> This appendix documents every public class and function of the package: its call with the default values, what it does, where the book explains and uses it, and the meaning of each parameter.

Source: https://complexsystemsintelligence.github.io/cocross/book/d-parameter-reference.html

## Appendix D
Parameter reference

This appendix documents every public class and function of the package: its call with the default values, what it does, where the book explains and uses it, and the meaning of each parameter. It is generated from the documentation strings of the source, so it describes the version on the title page. The entries are ordered by module, in the order of chapter [B](https://complexsystemsintelligence.github.io/cocross/book/b-every-function-at-a-glance.html#x19-506000B), whose names link here. Every entry ends with a link to its page in the online reference, which adds the full text, the source and the examples of the gallery that use the name.

### D.1 cocross.schema

Relational schemas: entity sets, the relations between them and their roles.

#### EntitySet



```
EntitySet(name, labels, weights=None)
```

A named set of elements. Explained in chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.EntitySet.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| name | Name of the set. (str) |
| labels | Names of the elements, in input order. (list of str) |
| weights | Element weights (volume, importance). None means unit weights. (ndarray of shape (n,)) |
|  |
|  |
|  |
|  |

Attributes: n, weights.

#### Relation



```
Relation(name, source, target, matrix, role=’core’, coupling=1.0, weight=1.0, signed=False,
    mask=None, meta=<factory>)
```

A weighted relation between two entity sets. Explained in chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007); also used in chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002), chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004), chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012), chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013). Worked example: section [4.11](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-990004.11), section [7.8](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2310007.8). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| name | Name of the relation. (str) |
| source, target | Names of the row set and the column set. (str) |
| matrix | Weights, shape (n_source, n_target). Zero means no link. (scipy.sparse.csr_matrix) |
| role | How strongly the relation shapes the orders. ("core", "context", "supplementary") |
| coupling | Strength of a context relation, in (0, 1]; 1 for core. (float) |
| weight | Importance of the relation (lambda in the book). (float) |
| signed | Whether negative entries are repulsive links. (bool) |
| mask | Observed entries; None means every entry is observed. Entries outside the mask are missing, not zero. (scipy.sparse.csr_matrix of bool) |
|  |
|  |
|  |
|  |

Attributes: mask, one_mode, strength.

#### Anchor



```
Anchor(positions, strength=1.0, fixed=False)
```

A target order for one set. Explained in chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Anchor.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| positions | Target position of every element, scaled to [0, 1]. (ndarray of shape (n,)) |
| strength | Pull towards the target (mu in the book); ignored when fixed. (float) |
| fixed | If True the set keeps the target order and is never updated. (bool) |
|  |
|  |
|  |
|  |

#### Schema



```
Schema()
```

A set of entity sets and the weighted relations between them. Explained in chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002); also used in chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001), chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003), chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007), chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008). Worked example: section [2.9](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-510002.9), section [3.8](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-700003.8), section [7.8](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2310007.8). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html).

Methods: add_relation, add_set, anchor, [block_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.block_matrix.html), copy, incident, kind, neighbours, relation, to_multipartite.

### D.2 cocross.estimator

The CoCross estimator: co-ordering of many linked matrices.

#### CoCross



```
CoCross(method=’barycenter’, init=’spectral’, n_init=8, max_iter=30, patience=3,
    damping=’auto’, relation_weighting=’equal_mass’, objective=’normalized’, refine=None,
    multilevel=False, element_weights=True, random_state=None)
```

Order every entity set of a schema so that all relations show blocks. Explained in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006); also used in chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001), chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002), chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003), chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004). Worked example: section [1.10](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-160001.10), section [2.8](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-400002.8), section [2.9](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-510002.9). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| method | Update rule of one set. ("barycenter", "median"; default "barycenter") |
| init | Start of the first run; later runs start at random. A dict gives start orders by set name. ("spectral", "random", "identity" or dict; default "spectral") |
| n_init | Number of runs; the best is kept. (int; default 8) |
| max_iter | Maximum number of sweeps per run. (int; default 30) |
| patience | Stop a run after this many sweeps without improvement. (int; default 3) |
| damping | Weight of the current position in each update; "auto" uses 0.3 on cyclic or general schemas and 0 otherwise. (float or "auto"; default "auto") |
| relation_weighting | How relations of different size are balanced. ("equal_mass", "inverse_size", "none"; default "equal_mass") |
| objective | Sum of crossing ratios or of raw weighted crossings. ("normalized", "weighted"; default "normalized") |
| refine | Local search after the sweeps (see cocross.refine): "adjacent" and "sifting" lower the total objective; "max" first sifts, then lowers the largest per-element crossing count without raising the total by more than 2 %. (None, "adjacent", "sifting", "max"; default None) |
| multilevel | For big sets: cut every set with more than multilevel elements (2000 when True) into runs of its spectral order, order the coarse schema, expand and finish with sweeps on the full schema (see cocross.order.coarsen). (bool or int; default False) |
| element_weights | Use the element weights of the sets (:attr:EntitySet.weights, e.g. volumes or importance) when any are given: every link (i, j) counts w_ij * v_i * u_j with v and u the element weights of its two sets normalised to mean 1 (unweighted sets count 1), see cocross.weights.apply_element_weights. (bool; default True) |
| random_state | Seed of the random restarts. (int or None; default None) |
|  |
|  |
|  |
|  |

Attributes: orders_, positions_, crossings_, crossing_ratios_, objective_, history_, n_iter_, schema_.

Methods: fit, labels, reordered, summary.

### D.3 cocross.order

Ordering building blocks: barycentre and median updates, spectral start, coarsening.

#### relation_scale



```
relation_scale(relation, schema, how=’equal_mass’)
```

Multiplier that balances relations of different size. Explained in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006); also used in chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007). Worked example: section [6.8](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1870006.8). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.relation_scale.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| relation | The relation to scale. (Relation) |
| schema | The schema. (Schema) |
| how | The balancing rule. ("equal_mass", "inverse_size", "none"; default "equal_mass") |
|  |
|  |
|  |
|  |

Returns float: Factor applied to the link weights of the relation.

#### set_pull



```
set_pull(schema, name, x, relation_weighting=’equal_mass’, use_median=False)
```

Weighted pull on every element of a set from its neighbours. Explained in chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007); also used in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004), chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005), chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006), chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008). Worked example: section [6.8](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1870006.8). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.set_pull.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | The schema. (Schema) |
| name | The set whose elements are pulled. (str) |
| x | Scaled position (in [0, 1]) of every element of every set. (dict of str to ndarray) |
| relation_weighting | How relations of different size are balanced (see relation_scale). ("equal_mass", "inverse_size", "none"; default "equal_mass") |
| use_median | Accepted for compatibility; not used. (bool; default False) |
|  |
|  |
|  |
|  |

Returns num: Sum of weight times neighbour position (barycentre numerator); den: Sum of absolute weights (barycentre denominator).

#### barycenter_update



```
barycenter_update(schema, name, orders, relation_weighting=’equal_mass’, damping=0.0)
```

New order of one set from the weighted barycentres of its neighbours. Explained in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006). Worked example: section [6.8](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1870006.8). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.barycenter_update.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | The schema. (Schema) |
| name | The set to reorder. (str) |
| orders | Order of every set (element indices first to last). (dict of str to ndarray) |
| relation_weighting | How relations of different size are balanced (see relation_scale). ("equal_mass", "inverse_size", "none"; default "equal_mass") |
| damping | Weight of the current position in the update. (float; default 0.0) |
|  |
|  |
|  |
|  |

Returns ndarray of int: The new order (element indices first to last).

#### median_update



```
median_update(schema, name, orders, relation_weighting=’equal_mass’)
```

New order of one set from the weighted medians of neighbour positions. Explained in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006). Worked example: section [6.8](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1870006.8). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.median_update.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | The schema. (Schema) |
| name | The set to reorder. (str) |
| orders | Order of every set (element indices first to last). (dict of str to ndarray) |
| relation_weighting | How relations of different size are balanced (see relation_scale). ("equal_mass", "inverse_size", "none"; default "equal_mass") |
|  |
|  |
|  |
|  |

Returns ndarray of int: The new order (element indices first to last).

#### spectral_orders



```
spectral_orders(schema, relation_weighting=’equal_mass’, seed=0)
```

Joint spectral start: the Fiedler vector of the whole schema graph. Explained in chapter [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015); also used in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004), chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006). Worked example: section [6.9](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1960006.9). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.spectral_orders.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | The schema. (Schema) |
| relation_weighting | How relations of different size are balanced (see relation_scale). ("equal_mass", "inverse_size", "none"; default "equal_mass") |
| seed | Seed of the eigensolver start vector. (int; default 0) |
|  |
|  |
|  |
|  |

Returns dict of str to ndarray: Start order of every set.

#### spectral_coordinates



```
spectral_coordinates(schema, relation_weighting=’equal_mass’, seed=0)
```

Spectral coordinate of every element: the joint Fiedler vector, set by set. Explained in chapter [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.spectral_coordinates.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | The schema. (Schema) |
| relation_weighting | How relations of different size are balanced (see relation_scale). ("equal_mass", "inverse_size", "none"; default "equal_mass") |
| seed | Seed of the eigensolver start vector. (int; default 0) |
|  |
|  |
|  |
|  |

Returns dict of str to ndarray: The coordinate of every element of every set (element order).

#### random_orders



```
random_orders(schema, rng)
```

A random permutation of every set. Explained in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004); also used in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006). Worked example: section [4.11](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-990004.11), section [6.9](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1960006.9). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.random_orders.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | The schema. (Schema) |
| rng | Source of randomness. (numpy.random.Generator) |
|  |
|  |
|  |
|  |

Returns dict of str to ndarray.

#### sweep_schedule



```
sweep_schedule(schema)
```

Order in which sets are updated within one sweep. Explained in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006). Worked example: section [6.9](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1960006.9). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.sweep_schedule.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | The schema. (Schema) |
|  |
|  |
|  |
|  |

Returns list of str: Set names in update order (a set may appear twice).

#### coarsen



```
coarsen(schema, orders, max_size=1000)
```

Merge consecutive elements of big sets into groups (one multilevel step). Explained in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006). Worked example: section [6.9](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1960006.9). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.coarsen.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | Schema |
| orders | Orders along which runs are formed (e.g. the spectral start). (dict of str to ndarray) |
| max_size | Largest size of a coarse set. (int; default 1000) |
|  |
|  |
|  |
|  |

Returns coarse: The coarse schema (same set and relation names); groups: Group index of every fine element.

#### expand_orders



```
expand_orders(coarse_orders, groups, fine_orders)
```

Fine orders from coarse ones: groups in coarse order, members in fine order. Explained in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006). Worked example: section [6.9](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1960006.9). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.expand_orders.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| coarse_orders | Order of the groups of every set. (dict of str to ndarray) |
| groups | Group index of every element. (dict of str to ndarray) |
| fine_orders | Order of the elements, used within each group. (dict of str to ndarray) |
|  |
|  |
|  |
|  |

Returns dict of str to ndarray: Order of the elements of every set.

### D.4 cocross.metrics

Crossing counts and the quality measures of an ordering.

#### crossings



```
crossings(matrix, row_order=None, col_order=None, signed=False, weighted=True,
    row_weights=None, col_weights=None, pair=’product’)
```

Number (or weight) of crossings of a two-layer drawing. Explained in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004); also used in chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001), chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002), chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003), chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005). Worked example: section [1.10](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-160001.10), section [2.8](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-400002.8), section [3.8](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-700003.8). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | Link weights; zero means no link. (array-like or sparse matrix of shape (n_rows, n_cols)) |
| row_order, col_order | Orders of the two layers (element indices first to last); identity when omitted. For a one-mode relation pass the same order twice. (array of int) |
| signed | Draw negative links to the mirror position of their column. (bool; default False) |
| weighted | Two crossing links cost the product of their weights; with False every link counts 1. (bool; default True) |
| row_weights, col_weights | Element weights of the rows and columns (element-weighted crossings): link (i, j) then weighs w_ij * row_weights[i] * col_weights[j], so a crossing between links (a, b) and (c, d) costs w_ab w_cd r_a c_b r_c c_d. With weights on one side only this is link weight times the weight of its endpoint on that side. (array of float) |
| pair | Cost of one crossing of links with weights a and b: a * b, min(a, b), max(a, b) or 1 ("unit" is the same as weighted=False). "min" charges a crossing by its weaker link, so one heavy link crossing many light ones costs little; "max" by its stronger link. The product rule is the fastest; ("product", "min", "max", "unit"; default "product") |
|  |
|  |
|  |
|  |

Returns float: The (weighted) crossing number.

#### crossings_bruteforce



```
crossings_bruteforce(matrix, row_order=None, col_order=None, signed=False, weighted=True,
    pair=’product’)
```

Crossings by checking every pair of links (O(E^2), for tests). Explained in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004). Worked example: section [4.10](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-890004.10). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings_bruteforce.html).

#### weighted_inversions



```
weighted_inversions(values, weights=None)
```

Weighted number of inversions of a sequence. Explained in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.weighted_inversions.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| values | The sequence (non-negative integers, e.g. positions). (array of int) |
| weights | Element weights; unit weights when omitted. (array of float) |
|  |
|  |
|  |
|  |

Returns float: The weighted inversion count.

#### expected_crossings



```
expected_crossings(matrix, weighted=True, pair=’product’)
```

Expected crossing weight when both layers are ordered at random. Explained in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004); also used in chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001), chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005), chapter [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015). Worked example: section [1.10](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-160001.10), section [4.10](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-890004.10), section [4.11](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-990004.11). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.expected_crossings.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | Link weights; zero means no link. (array-like or sparse matrix of shape (n_rows, n_cols)) |
| weighted | Weight a pair of links by the product of their weights; with False every link counts 1. (bool; default True) |
| pair | Cost of one crossing (see crossings). ("product", "min", "max", "unit"; default "product") |
|  |
|  |
|  |
|  |

Returns float: The expected (weighted) crossing number under random orders.

#### crossing_ratio



```
crossing_ratio(matrix, row_order=None, col_order=None, signed=False, weighted=True,
    row_weights=None, col_weights=None, pair=’product’)
```

Crossings divided by their random-order expectation. Explained in chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003); also used in chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001), chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004), chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005), chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007). Worked example: section [1.10](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-160001.10), section [5.7](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1400005.7), section [5.8](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1520005.8). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | Link weights; zero means no link. (array-like or sparse matrix of shape (n_rows, n_cols)) |
| row_order, col_order | Orders of the two layers; identity when omitted. (array of int) |
| signed | Draw negative links to the mirror position of their column. (bool; default False) |
| weighted | Two crossing links cost the product of their weights. (bool; default True) |
| row_weights, col_weights | Element weights of the rows and columns. (array of float) |
| pair | Cost of one crossing (see crossings). ("product", "min", "max", "unit"; default "product") |
|  |
|  |
|  |
|  |

Returns float: Crossings over their random-order expectation; 0 when no crossing is possible.

#### per_element_crossings



```
per_element_crossings(matrix, row_order=None, col_order=None, *, signed=False,
    weighted=True, pair=’product’)
```

Crossings that the links of every row and every column take part in. Explained in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004); also used in chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001). Worked example: section [1.10](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-160001.10), section [4.10](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-890004.10). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.per_element_crossings.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | Link weights; zero means no link. (array-like or sparse matrix of shape (n_rows, n_cols)) |
| row_order, col_order | Orders of the two layers; identity when omitted. For a one-mode relation pass the same order twice; the crossings of element i are then row_counts[i] + col_counts[i] (a crossing between a link leaving i and a link entering i is counted twice). (array of int) |
| signed | Draw negative links to the mirror position of their column. (bool; default False) |
| weighted | Use the link weights; with False every link counts 1. (bool; default True) |
| pair | Cost of one crossing (see crossings). ("product", "min", "max", "unit"; default "product") |
|  |
|  |
|  |
|  |

Returns row_counts; col_counts: Indexed by element (not by position).

#### bond_energy



```
bond_energy(matrix, row_order=None, col_order=None)
```

Measure of effectiveness (bond energy) of an ordered matrix. Explained in chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005); also used in chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001), chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009), chapter [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015). Worked example: section [1.10](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-160001.10), section [5.7](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1400005.7), section [5.8](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1520005.8). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.bond_energy.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | The matrix to score. (array-like or sparse matrix of shape (n_rows, n_cols)) |
| row_order, col_order | Orders of the rows and columns; identity when omitted. (array of int) |
|  |
|  |
|  |
|  |

Returns float: The bond energy of the reordered matrix.

#### relation_crossings



```
relation_crossings(relation, orders, normalized=False)
```

Crossings of one relation under a dict of orders. Explained in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004); also used in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006). Worked example: section [4.11](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-990004.11). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.relation_crossings.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| relation | The relation. (Relation) |
| orders | Order of every set (element indices first to last). (dict of str to ndarray) |
| normalized | Return the crossing ratio instead of the weighted crossings. (bool; default False) |
|  |
|  |
|  |
|  |

Returns float.

#### total_objective



```
total_objective(schema, orders, normalized=True, include=’active’, element_weights=False)
```

Weighted sum of relation crossings, the quantity CoCross minimises. Explained in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004); also used in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006), chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007), chapter [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015). Worked example: section [4.11](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-990004.11), section [6.8](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1870006.8), section [6.10](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-2060006.10). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.total_objective.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | Schema |
| orders | dict of str to ndarray |
| normalized | Use crossing ratios so relations of different size compare. (bool; default True) |
| include | "active" skips supplementary relations. ("active", "all") |
| element_weights | Element-weighted crossings: every link (i, j) weighs w_ij v_i u_j with the set weights normalised to mean 1 (as CoCross(element_weights=True) minimises). (bool; default False) |
|  |
|  |
|  |
|  |

Returns float: Sum over the included relations of their strength times their crossings (or crossing ratio).

#### anchor_cost



```
anchor_cost(schema, orders, normalized=True)
```

Penalty of the soft anchors: how far each anchored set is from its target. Explained in chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008). Worked example: section [8.9](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2690008.9). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.anchor_cost.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | The schema. (Schema) |
| orders | Order of every set (element indices first to last). (dict of str to ndarray) |
| normalized | Keep the cost on the crossing-ratio scale. (bool; default True) |
|  |
|  |
|  |
|  |

Returns float: Total cost of the soft anchors.

#### probabilistic_crossings



```
probabilistic_crossings(probabilities, row_order=None, col_order=None, weights=None,
    signed=False)
```

Expected crossings when every link exists only with a probability. Explained in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004). Worked example: section [4.11](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-990004.11). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.probabilistic_crossings.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| probabilities | Link probabilities in [0, 1]. (array-like or sparse) |
| row_order, col_order | array of int |
| weights | Link weights (ones when omitted); signs are used when signed. (array-like or sparse) |
| signed | bool; default False |
|  |
|  |
|  |
|  |

Returns float: The expected (weighted) crossing number.

#### hyperedge_crossings



```
hyperedge_crossings(records, orders, axes=None, weight=None, per_gap=False)
```

Crossings of n-ary records drawn as polylines across ordered axes. Explained in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004). Worked example: section [4.11](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-990004.11). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.hyperedge_crossings.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| records | One row per record; the axis columns hold element indices 0 .. n - 1 of the axis set (integers). (pandas.DataFrame) |
| orders | Order of every axis (keyed by column name). (dict of str to ndarray) |
| axes | Axis sequence; the keys of orders present in records by default. (list of str) |
| weight | Column of record weights. (str) |
| per_gap | Return the crossings of every gap instead of the total. (bool; default False) |
|  |
|  |
|  |
|  |

Returns float or dict of (str, str) to float.

#### path_crossings



```
path_crossings(schema, orders, path, max_paths=2000000)
```

Crossings of the paths that run through a chain of sets (storyline view). Explained in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004). Worked example: section [4.11](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-990004.11). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.path_crossings.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | Schema |
| orders | dict of str to ndarray |
| path | Consecutive sets; each neighbouring pair must be linked by a relation. (list of str) |
| max_paths | Refuse when the number of walks is larger. (int; default 2000000) |
|  |
|  |
|  |
|  |

Returns float: The weighted crossings of the walks.

#### q_measure



```
q_measure(matrix, row_order=None, col_order=None, alpha=0.5)
```

Block-diagonality of an ordered matrix (after Pigler et al. 2016, doi:10.12700/aph.13.2.2016.2.12). Explained in chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.q_measure.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | array-like or sparse matrix |
| row_order, col_order | Orders (identity when omitted). (array of int) |
| alpha | Weight of the diagonal component. (float; default 0.5) |
|  |
|  |
|  |
|  |

Returns float: At most 1; about 0 for a random order; negative when worse than random.

#### grouping_efficacy



```
grouping_efficacy(matrix, row_labels, col_labels, weighted=False)
```

Grouping efficacy of a cell assignment (Kumar and Chandrasekharan 1990). Explained in chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009); also used in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006), chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012). Worked example: section [6.10](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-2060006.10), section [9.11](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-3090009.11), section [12.13](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-41500012.13). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.grouping_efficacy.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | Incidence (any non-zero is a one) or weights. (array-like or sparse matrix) |
| row_labels, col_labels | Cell of every row and every column (negative means "no cell"). (array of int) |
| weighted | Count link weights instead of ones; a void then costs the mean link weight. (bool; default False) |
|  |
|  |
|  |
|  |

Returns float: In [0, 1]; 1 for perfect blocks without voids or exceptions.

#### morans_i



```
morans_i(matrix, row_order=None, col_order=None)
```

Moran’s I of the ordered matrix on its grid (rook neighbours). Explained in chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005). Worked example: section [5.7](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1400005.7). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.morans_i.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | The matrix to score. (array-like or sparse matrix of shape (n_rows, n_cols)) |
| row_order, col_order | Orders of the rows and columns; identity when omitted. (array of int) |
|  |
|  |
|  |
|  |

Returns float: Moran’s I of the reordered matrix.

#### bandwidth



```
bandwidth(matrix, order=None, kind=’max’)
```

Bandwidth (or mean band) of a one-mode matrix in an order. Explained in chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003); also used in chapter [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.bandwidth.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | array-like or sparse, square |
| order | array of int |
| kind | The largest \|pos(i) - pos(j)\| over off-diagonal links, or its weighted mean (a profile-like score). ("max", "mean"; default "max") |
|  |
|  |
|  |
|  |

Returns float: The bandwidth (kind="max") or mean band (kind="mean").

#### anti_robinson_events



```
anti_robinson_events(matrix, order=None, similarity=True)
```

Number of anti-Robinson events of a symmetric matrix in an order. Explained in chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.anti_robinson_events.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | Symmetric similarity or dissimilarity matrix. (array-like or sparse, square) |
| order | Order of the elements; identity when omitted. (array of int) |
| similarity | Whether matrix holds similarities (False: dissimilarities). (bool; default True) |
|  |
|  |
|  |
|  |

Returns int.

#### msr



```
msr(matrix, rows=None, cols=None)
```

Mean squared residue of a (sub)matrix (Cheng and Church 2000, ISMB, PMID 10977070). Explained in chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009); also used in chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010), chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [9.11](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-3090009.11), section [10.13](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-35200010.13), section [14.12](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-46800014.12). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.msr.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | array-like or sparse |
| rows, cols | The cell; the whole matrix when omitted. (sequence of int) |
|  |
|  |
|  |
|  |

Returns float: The mean squared residue H.

#### kendall_distance



```
kendall_distance(order1, order2, undirected=False)
```

Normalised Kendall distance of two orders of the same elements. Explained in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004); also used in chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007), chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011). Worked example: section [4.11](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-990004.11), section [7.8](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2310007.8), section [11.18](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-39100011.18). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.kendall_distance.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| order1, order2 | Orders (element indices first to last). (array of int) |
| undirected | Treat an order and its reverse as equal (seriation has no direction): returns min(d, 1 - d). (bool; default False) |
|  |
|  |
|  |
|  |

Returns float: The distance, in [0, 1] ([0, 0.5] when undirected).

#### stability



```
stability(orders_list, undirected=False)
```

Agreement of several orders: one minus their mean pairwise Kendall distance. Explained in chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007); also used in chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008), chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010), chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [7.9](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2400007.9), section [10.13](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-35200010.13). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.stability.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| orders_list | Orders from restarts, resamples or periods. With dicts the result is given per set. (list of arrays, or list of dicts of str to arrays) |
| undirected | Ignore the direction of the orders. (bool; default False) |
|  |
|  |
|  |
|  |

Returns float or dict of str to float: 1 when all orders agree.

### D.5 cocross.refine

Local search that polishes the orders found by the sweeps.

#### refine_orders



```
refine_orders(schema, orders, method=’adjacent’, normalized=True, max_rounds=10, sets=None,
    include_anchored=False, max_size=3000, budget=20000, *, objective=’sum’, tolerance=0.02,
    groups=None)
```

Polish orders by local search on the crossings. Explained in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006); also used in chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008), chapter [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015). Worked example: section [6.10](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-2060006.10). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.refine_orders.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | Schema |
| orders | Start orders (not modified). (dict of str to ndarray) |
| method | Adjacent exchange of neighbours, or sifting (move every element to its best slot). Ignored with objective="max", which always uses single-element moves. ("adjacent", "sifting"; default "adjacent") |
| normalized | Minimise the sum of crossing ratios (as CoCross(objective= "normalized")) or of raw weighted crossings. (bool; default True) |
| max_rounds | Rounds over all sets (and passes within a set). (int; default 10) |
| sets | Sets to refine; all free sets by default. Fixed anchors are never moved. (list of str) |
| include_anchored | Also refine sets with a soft anchor (the crossing objective ignores the anchor, so this may move them away from their target). (bool; default False) |
| max_size | Sets with more elements are left alone (use the multilevel option for big data). (int; default 3000) |
| budget | Maximum number of exact move evaluations per set and round for relations that are not pairwise (one-mode, mirrored), and in total for objective="max". (int; default 20000) |
| objective | "sum" lowers the total crossing objective. "max" is the local min-max refinement: it lowers the largest per-element crossing count (element_crossings) of the refined sets. ("sum", "max"; default "sum") |
| tolerance | Largest relative increase of the total objective allowed by objective="max" (0.02 = 2 %). (float; default 0.02) |
| groups | Group (cell) label of every element per set; an element then moves only inside the run of its group, so cells that are runs stay runs. (dict of str to ndarray) |
|  |
|  |
|  |
|  |

Returns dict of str to ndarray: Refined orders. With "sum" the objective is never higher than at the start; with "max" the largest per-element count is never higher and the total grows by at most tolerance.

#### pairwise_cost



```
pairwise_cost(matrix, other_order, signed=False)
```

Pairwise crossing matrix of the rows of matrix against fixed columns. Explained in chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005). Worked example: section [5.7](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1400005.7). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.pairwise_cost.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | Free layer on the rows. (array-like or sparse, shape (n, k)) |
| other_order | Order of the fixed columns. (array of int) |
| signed | bool; default False |
|  |
|  |
|  |
|  |

Returns ndarray of shape (n, n).

#### sift_order



```
sift_order(order, cost, max_rounds=10, groups=None)
```

Sifting on a pairwise cost matrix: move each element to its best slot. Explained in chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005). Worked example: section [5.7](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1400005.7). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.sift_order.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| order | Start order. (array of int) |
| cost | cost[u, v]: cost of putting u before v. (ndarray of shape (n, n)) |
| max_rounds | Maximum number of passes over all elements. (int; default 10) |
| groups | Group label of every element; an element then moves only inside the run of its own group around it, so groups that are runs stay runs. (array of int) |
|  |
|  |
|  |
|  |

Returns order: Improved order; gain: Decrease of sum_u before v cost[u, v] (non-negative).

#### adjacent_exchange



```
adjacent_exchange(order, cost, max_rounds=50)
```

Odd-even adjacent exchange on a pairwise cost matrix. Explained in chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005). Worked example: section [5.7](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1400005.7). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.adjacent_exchange.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| order | Start order. (array of int) |
| cost | cost[u, v]: cost of putting u before v. (ndarray of shape (n, n)) |
| max_rounds | Maximum number of odd-even rounds. (int; default 50) |
|  |
|  |
|  |
|  |

Returns order: Improved order; gain: Decrease of sum_u before v cost[u, v] (non-negative).

#### element_crossings



```
element_crossings(schema, orders, normalized=False, sets=None)
```

Crossings carried by every element: the weighted crossings of its links. Explained in chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014); also used in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006). Worked example: section [6.9](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1960006.9), section [6.10](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-2060006.10). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.refine.element_crossings.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | Schema |
| orders | Order of every set. (dict of str to ndarray) |
| normalized | Divide every relation by its expected crossings (the scale of the normalised objective). (bool; default False) |
| sets | Sets to report; all by default. (list of str) |
|  |
|  |
|  |
|  |

Returns dict of str to ndarray: Count per element (indexed by element) of every reported set.

### D.6 cocross.exact

Exact one-sided crossing minimisation as a linear ordering problem.

#### crossing_matrix



```
crossing_matrix(matrix, fixed_order, side=’row’, signed=False)
```

Pairwise crossing matrix of the free layer. Explained in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004). Worked example: section [4.10](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-890004.10). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.crossing_matrix.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | Link weights. (array-like or sparse, shape (n_rows, n_cols)) |
| fixed_order | Order of the fixed layer (the columns when side="row"). (array of int) |
| side | Which layer is free. ("row", "col"; default "row") |
| signed | Draw negative links to the mirrored column (only with side="row", where the cost stays pairwise). (bool; default False) |
|  |
|  |
|  |
|  |

Returns ndarray of shape (n_free, n_free): C[i, j] = weighted crossings between the links of i and j when i precedes j.

#### solve_lop



```
solve_lop(cost, time_limit=60.0)
```

Solve a linear ordering problem exactly with scipy.optimize.milp. Explained in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004); also used in chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005), chapter [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.solve_lop.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| cost | cost[i, j] is paid when i precedes j. (ndarray of shape (n, n)) |
| time_limit | Seconds for the solver; the best order found so far is returned when it stops early. (float or None; default 60) |
|  |
|  |
|  |
|  |

Returns order; value: sum_i before j cost[i, j] of the returned order; optimal: Whether the solver proved optimality.

#### one_sided_exact



```
one_sided_exact(matrix, fixed_order, side=’row’, signed=False, time_limit=60.0,
    return_status=False)
```

Optimal order of the free layer for a fixed order of the other layer. Explained in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004); also used in chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005). Worked example: section [4.10](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-890004.10). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.one_sided_exact.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | array-like or sparse |
| fixed_order | Order of the fixed layer. (array of int) |
| side | The free layer. ("row", "col"; default "row") |
| signed | Mirror negative links (side="row" only). (bool; default False) |
| time_limit | Solver time limit in seconds; practical up to about 25-40 free elements. (float or None; default 60) |
| return_status | Also return whether optimality was proved. (bool; default False) |
|  |
|  |
|  |
|  |

Returns order: Order of the free layer; value: Its weighted crossing number; optimal: Only with return_status=True.

#### one_sided_bruteforce



```
one_sided_bruteforce(matrix, fixed_order, side=’row’, signed=False)
```

Optimal free-layer order by trying every permutation (n <= 9; for tests). Explained in chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005). Worked example: section [5.7](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1400005.7). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.one_sided_bruteforce.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | Link weights. (array-like or sparse) |
| fixed_order | Order of the fixed layer. (array of int) |
| side | The free layer. ("row", "col"; default "row") |
| signed | Mirror negative links. (bool; default False) |
|  |
|  |
|  |
|  |

Returns order: Optimal order of the free layer; cost: Its crossings.

#### order_cost



```
order_cost(order, cost)
```

sum_u before v cost[u, v] for an order. Explained in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004); also used in chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005). Worked example: section [5.7](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1400005.7). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.order_cost.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| order | Element indices, first to last. (array of int) |
| cost | cost[u, v]: cost of putting u before v. (ndarray of shape (n, n)) |
|  |
|  |
|  |
|  |

Returns float.

### D.7 cocross.weights

Weight transforms, signed helpers and resampling of uncertain weights.

#### transform_matrix



```
transform_matrix(matrix, how=’log1p’, threshold=None)
```

Rescale the weights of one matrix, keeping signs. Explained in chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005); also used in chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007), chapter [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015). Worked example: section [5.8](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1520005.8). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.transform_matrix.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | Link weights. The output has the same kind (dense or sparse). (array-like or sparse matrix) |
| how | "none"; "log1p" (sign * log(1 + \|w\|)); "sqrt"; "rank" (rank of \|w\| among the links, scaled to (0, 1]); "binary" (sign(w)); "row" / "col" (divide by the absolute row / column sums); "chi2" (w / sqrt(r_i c_j) rescaled to the original total, the correspondence-analysis scaling); (str; default "log1p") |
| threshold | Entries with \|w\| <= threshold are dropped first. (float) |
|  |
|  |
|  |
|  |

Returns ndarray or scipy.sparse.csr_matrix.

#### apply_transform



```
apply_transform(schema, how=’log1p’, relations=None, threshold=None)
```

A copy of a schema with transformed relation weights. Explained in chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.apply_transform.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | Schema |
| how | See transform_matrix. (str; default "log1p") |
| relations | Relations to transform (all by default). (list of str) |
| threshold | float |
|  |
|  |
|  |
|  |

Returns [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html): New schema; sets and anchors are shared, matrices are new.

#### apply_element_weights



```
apply_element_weights(schema, sets=None, power=1.0, normalize=False)
```

A copy of a schema whose link weights carry the element weights. Explained in chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.apply_element_weights.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | Schema |
| sets | Sets whose weights are used (all weighted sets by default). (list of str) |
| power | Exponent of the element weights (0.5 splits the effect between the two ends of a link). (float; default 1.0) |
| normalize | Divide the (powered) weights of every set by their mean, so the total link mass stays comparable; this is what CoCross(element_weights=True) uses. (bool; default False) |
|  |
|  |
|  |
|  |

Returns [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html).

#### split_signed



```
split_signed(matrix)
```

Split a signed matrix into its attractive and repulsive parts. Explained in chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007). Worked example: section [7.9](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2400007.9). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.split_signed.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | Signed link weights. (array-like or sparse) |
|  |
|  |
|  |
|  |

Returns positive, negative: Both non-negative; matrix = positive - negative.

#### to_signed



```
to_signed(matrix, center=’row’, scale=False)
```

Turn a non-negative matrix into a signed one by centring. Explained in chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.to_signed.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | array-like or sparse |
| center | Subtract row means, column means, both (double centring) or the grand mean. ("row", "col", "both", "global"; default "row") |
| scale | Divide by the standard deviation of the centred values. (bool; default False) |
|  |
|  |
|  |
|  |

Returns ndarray.

#### negative_share



```
negative_share(matrix)
```

Share of the absolute weight carried by negative links. Explained in chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007). Worked example: section [7.9](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2400007.9). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.negative_share.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | Signed link weights. (array-like or sparse) |
|  |
|  |
|  |
|  |

Returns float: In [0, 1].

#### alpha_cut



```
alpha_cut(low, mode, high, alpha)
```

Alpha-cut of triangular fuzzy numbers (low, mode, high). Explained in chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.alpha_cut.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| low, mode, high | The three points of every triangular number. (array-like) |
| alpha | Membership level in [0, 1]. (float) |
|  |
|  |
|  |
|  |

Returns lower, upper: low + alpha (mode - low) and high - alpha (high - mode).

#### sample_weights



```
sample_weights(schema, n=20, scale=0.3, how=’lognormal’, rng=None, relations=None,
    bounds=None)
```

Perturbed copies of a schema for uncertainty analysis. Explained in chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007). Worked example: section [7.9](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2400007.9). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.sample_weights.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | Schema |
| n | Number of copies. (int; default 20) |
| scale | Noise level: the log-standard deviation for "lognormal" (mean preserving), the relative half-width for "interval" and "fuzzy" when no bounds are given; unused by the bootstrap. (float; default 0.3) |
| how | "bootstrap" resamples the links of every relation with replacement (a link drawn k times gets k times its weight; links not drawn vanish). "interval" draws every weight uniformly from its interval. ("lognormal", "bootstrap", "interval", "fuzzy"; default "lognormal") |
| rng | Seed or generator. (int, numpy Generator or None) |
| relations | Relations to perturb (all by default). (list of str) |
| bounds | Interval or fuzzy support per relation name (matrices of the relation’s shape). (dict of str to (low, high)) |
|  |
|  |
|  |
|  |

Returns list of Schema.

### D.8 cocross.context

Context: local orders, relation tension and derived relations.

#### ContextualOrders



```
ContextualOrders(consensus, local, bending, crossing_ratios, coupling, meta=<factory>)
```

Result of contextual_orders. Explained in chapter [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.ContextualOrders.html).

Attributes: [consensus](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.consensus.html), local, bending, crossing_ratios, coupling.

#### contextual_orders



```
contextual_orders(schema, coupling=0.5, n_iter=2, consensus=None, **cocross_kw)
```

Per-relation local orders tied to a consensus order. Explained in chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008); also used in chapter [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015). Worked example: section [8.9](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2690008.9). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.contextual_orders.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | Schema |
| coupling | 0: every relation ordered alone; 1: one shared order. The local fit of a relation anchors each of its sets to the consensus with strength coupling / (1 - coupling) (a fixed anchor at 1). (float in [0, 1]; default 0.5) |
| n_iter | Alternations: local orders, then the consensus as the strength weighted mean position (Borda) of the local orders. (int; default 2) |
| [consensus](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.consensus.html) | Start consensus; by default a cocross.CoCross fit. (dict) |
| **cocross_kw | Passed to every cocross.CoCross (e.g. random_state). |
|  |
|  |
|  |
|  |

Returns [ContextualOrders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.ContextualOrders.html).

#### tension



```
tension(schema, orders, normalized=True)
```

Each relation’s share of the crossings relative to its share of weight. Explained in chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007); also used in chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008), chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012), chapter [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015). Worked example: section [7.8](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2310007.8), section [8.9](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2690008.9), section [12.13](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-41500012.13). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.tension.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | The schema whose relations are compared. (Schema) |
| orders | Order of every set. (dict of str to ndarray) |
| normalized | Compare crossing ratios; with False, raw weighted crossings. (bool; default True) |
|  |
|  |
|  |
|  |

Returns dict of str to float.

#### derived_relation



```
derived_relation(schema, a, b, c, first=None, second=None, normalize=’none’)
```

Compose a chain A-B-C into an A-C matrix: W_AC = W_AB @ W_BC. Explained in chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.derived_relation.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | Schema |
| a, b, c | Set names; relations a-b and b-c may be stored either way round. (str) |
| first, second | Names of the relations to use when several link the same sets. (str) |
| normalize | "row" divides W_AB by its absolute row sums first (an average over the middle set), "mean" divides by the size of b. ("none", "row", "mean"; default "none") |
|  |
|  |
|  |
|  |

Returns scipy.sparse.csr_matrix of shape (n_a, n_c).

#### add_derived



```
add_derived(schema, a, b, c, name=None, role=’supplementary’, first=None, second=None,
    normalize=’none’, **kwargs)
```

Add the derived A-C relation of a chain A-B-C to the schema. Explained in chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.add_derived.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | The schema to extend (changed in place). (Schema) |
| a, b, c | Set names of the chain a-b-c. (str) |
| name | Name of the new relation; defaults to "a-c via b". (str) |
| role | Role of the new relation. ("core", "context", "supplementary"; default "supplementary") |
| first, second | Names of the relations to use when several link the same sets. (str) |
| normalize | See derived_relation. ("none", "row", "mean"; default "none") |
| **kwargs | Passed to Schema.add_relation. |
|  |
|  |
|  |
|  |

Returns [Relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html).

#### balance_weights



```
balance_weights(schema, n_iter=3, eta=1.0, **cocross_kw)
```

Tune relation weights until every relation carries a similar tension. Explained in chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007). Worked example: section [7.8](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2310007.8). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.balance_weights.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | The schema. (Schema) |
| n_iter | Number of fit-and-reweight steps. (int; default 3) |
| eta | Exponent of the tension in the update. (float; default 1.0) |
| **cocross_kw | Passed to cocross.CoCross. |
|  |
|  |
|  |
|  |

Returns [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html): A copy with new relation weights.

#### records_schema



```
records_schema(records, axes, weight=None, cyclic=False)
```

A chain schema from n-ary records (categorical parallel coordinates). Explained in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004). Worked example: section [4.11](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-990004.11). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.records_schema.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| records | One row per record (event, case, transaction). (pandas.DataFrame) |
| axes | Axis columns in drawing order. (list of str) |
| weight | Column of record weights. (str) |
| cyclic | Also link the last axis to the first. (bool; default False) |
|  |
|  |
|  |
|  |

Returns schema; codes: The axis columns as element indices (and the weight column).

### D.9 cocross.dynamic

Orders over time: stable fits of a sequence and incremental placement.

#### fit_sequence



```
fit_sequence(schemas, temporal_coupling=0.5, coupling=None, sets=None, **cocross_kw)
```

Fit a sequence of schemas with orders that stay stable over time. Explained in chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008); also used in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012), chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [8.9](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2690008.9), section [8.10](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2790008.10). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.fit_sequence.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schemas | One schema per period; sets are matched by name and elements by label. (list of Schema) |
| temporal_coupling | Strength of the soft anchor to the previous period’s order (relative to the average pull of the set; 0 fits every period alone). New elements get a neutral middle target. (float; default 0.5) |
| coupling | Alias of temporal_coupling. (float) |
| sets | Sets to stabilise (all shared sets by default). Sets with a user anchor keep it. (list of str) |
| **cocross_kw | Passed to cocross.CoCross. |
|  |
|  |
|  |
|  |

Returns list of CoCross: One fitted model per period.

#### temporal_drift



```
temporal_drift(orders_list, set_name=None, undirected=False)
```

Normalised Kendall distance between consecutive orders. Explained in chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008); also used in chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [8.10](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2790008.10). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.temporal_drift.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| orders_list | Orders per period. With fitted models the elements are matched by label and only elements present in both periods count; with plain dicts the sets must keep their size. (list of dict or list of fitted CoCross) |
| set_name | One set; all sets present everywhere by default. (str) |
| undirected | Ignore a reversal. (bool; default False) |
|  |
|  |
|  |
|  |

Returns ndarray of shape (T - 1,), or dict of str to such arrays.

#### temporal_crossings



```
temporal_crossings(order1, order2)
```

Number of element pairs that swap between two orders (unnormalised Kendall). Explained in chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008); also used in chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [8.10](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2790008.10). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.temporal_crossings.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| order1, order2 | Two orders of the same elements. (array of int) |
|  |
|  |
|  |
|  |

Returns int.

#### insert_elements



```
insert_elements(model, set_name, rows, labels=None, inplace=False)
```

Place new elements of a set at their barycentres without refitting. Explained in chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008); also used in chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [8.10](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2790008.10). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.insert_elements.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| model | A fitted model. (CoCross) |
| set_name | The set that grows. (str) |
| rows | For each relation (by name) touching the set, the links of the new elements as rows: shape (k, n_other) (for a one-mode relation n_other is the old size of the set). (dict of str to array-like) |
| labels | Labels of the new elements. (list of str) |
| inplace | Also extend model.schema_ (a new schema object with the new rows and zero columns where needed), model.orders_, positions_ and the crossing attributes. (bool; default False) |
|  |
|  |
|  |
|  |

Returns ndarray of int: The new order of the set; the new elements have indices n_old .. n_old + k - 1. Elements without links go last.

### D.10 cocross.cells

Cells cut from an order: optimal one-dimensional segmentation.

#### Cells



```
Cells(on, objective, n_cells, boundaries, order, labels, set_labels, orders, relations,
    exceptional, voids, profiles, score, efficacy, relation_efficacy, curve=None,
    loads=None, capacity=None, table=<factory>)
```

Cells cut along the order of one set. Explained in chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009); also used in chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001), chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006), chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012), chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [6.10](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-2060006.10), section [9.12](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-3200009.12), section [14.11](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-45900014.11). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html).

Attributes: on, objective, n_cells, boundaries, order, labels, set_labels, orders, relations, exceptional, voids, profiles, score, efficacy, relation_efficacy, curve, loads, capacity, table.

Methods: members, to_frame.

#### segment



```
segment(model_or_orders, schema=None, on=None, objective=’efficacy’, n_cells=’auto’,
    capacity=None, capacity_relation=None, min_size=1, relation=None, max_cells=20,
    max_positions=1500, refine_rounds=5)
```

Cut the order of one set into cells by dynamic programming. Explained in chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009); also used in chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001), chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004), chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006), chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008). Worked example: section [1.10](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-160001.10), section [4.11](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-990004.11), section [6.8](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1870006.8). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.segment.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| model_or_orders | A fitted model, a dict of orders (with schema), or a matrix already in its order (rows are segmented). (CoCross, dict of str to ndarray, or 2-D array-like) |
| schema | Needed with a dict of orders; defaults to the model’s schema. (Schema) |
| on | The set to segment; default the source of the relation used. (str) |
| objective | See the module notes. ("efficacy", "density", "modularity", "msr"; default "efficacy") |
| n_cells | Number of cells, or chosen by the objective ("msr": elbow). (int or "auto"; default "auto") |
| capacity | Largest number of distinct elements of the capacity relation that one cell may link to (tool magazine size). (int) |
| capacity_relation | The capacity relation; default the relation used. (str) |
| min_size | Smallest number of elements of on in a cell. (int; default 1) |
| relation | The relation to segment by; default the first active relation of on (two-mode preferred). Use joint_segment for all. (str) |
| max_cells | Largest K tried with n_cells="auto". (int; default 20) |
| max_positions | Cuts are allowed every ceil(n / max_positions) positions, which bounds the work for very long orders (a coarse grid). (int; default 1500) |
| refine_rounds | Alternating rounds of exact re-cutting for the assigned linked elements (0 keeps the first dynamic programme’s cuts). (int; default 5) |
|  |
|  |
|  |
|  |

Returns [Cells](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html).

#### joint_segment



```
joint_segment(model_or_orders, schema=None, on=None, relations=None, weights=None,
    objective=’efficacy’, n_cells=’auto’, capacity=None, capacity_relation=None, min_size=1,
    include=’active’, max_cells=20, max_positions=1500, refine_rounds=5)
```

Cut the order of one set into cells valid for all its relations. Explained in chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009); also used in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012), chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [12.13](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-41500012.13), section [14.11](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-45900014.11). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.joint_segment.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| model_or_orders | CoCross or dict of str to ndarray |
| schema | Schema |
| on | The set to segment; default the set with most relations. (str) |
| relations | Relations to use; default every relation touching on. (sequence of str) |
| weights | Relation weights; default the relation strengths (1 for supplementary ones when include="all"). (sequence of float) |
| objective, n_cells, capacity, capacity_relation, min_size, max_cells, max_positions, refine_rounds | As in segment. |
| include | Whether supplementary relations take part. ("active", "all"; default "active") |
|  |
|  |
|  |
|  |

Returns [Cells](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.Cells.html).

#### pareto_front



```
pareto_front(model_or_orders, schema=None, on=None, capacity_relation=None, capacity=None,
    max_cells=None, min_size=1, max_positions=1500)
```

Trade-off between the number of cells, magazine size and extra load. Explained in chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009); also used in chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [9.12](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-3200009.12), section [14.10](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-45200014.10). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.pareto_front.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| model_or_orders | CoCross, dict of str to ndarray, or 2-D array-like |
| schema | Schema |
| on | The set to segment (products); default the source of the relation. (str) |
| capacity_relation | The relation whose distinct columns load a cell (product x tool); default the first relation of on. (str) |
| capacity | Magazine size; None leaves the load unconstrained. (int) |
| max_cells | Largest K; default min(n, 30). (int) |
| min_size | int; default 1 |
| max_positions | int; default 1500 |
|  |
|  |
|  |
|  |

Returns pandas.DataFrame: Columns n_cells, min_capacity, total_load, extra_load, max_load, feasible and pareto.

#### tool_switches



```
tool_switches(model_or_orders, schema=None, on=None, relation=None, capacity=None)
```

Tool switches of a job sequence with a limited magazine (KTNS policy). Explained in chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009); also used in chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [9.12](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-3200009.12), section [14.10](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-45200014.10). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.tool_switches.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| model_or_orders | A fitted model, a dict of orders (with schema), or a job x tool matrix already in sequence. (CoCross, dict of str to ndarray, or 2-D array-like) |
| schema | Schema |
| on | The job set; default the source of the relation. (str) |
| relation | The job x tool relation; default the first relation of on. (str) |
| capacity | Magazine size; default the number of distinct tools (no switches). (int) |
|  |
|  |
|  |
|  |

Returns dict: switches (tool insertions after the initial load), initial (tools in the first load), breaks (sum over tools of the number of runs of consecutive jobs using it, minus one: the switches of a magazine that ...

#### cell_metrics



```
cell_metrics(matrix_or_relation, row_cells=None, col_cells=None, *, weighted=None, q=0.5,
    relation=None, row_order=None, col_order=None)
```

Catalogue of cell (block) measures, unweighted and weighted. Explained in chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009); also used in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006), chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012), chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [6.10](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-2060006.10), section [9.11](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-3090009.11), section [12.13](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-41500012.13). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cell_metrics.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix_or_relation | The matrix; with a Cells result in row_cells a schema or model gives the relation (relation, default the first relation of the cells). (array-like, sparse matrix, DataFrame, Relation, Schema or fitted model) |
| row_cells, col_cells | Cell label of every row and column (or the members of every cell). col_cells defaults to row_cells for a square (one-mode) matrix. A Cells result in row_cells gives both. (array of int, list of lists of int, or Cells) |
| weighted | Use the weighted versions; default: weighted when the links do not all have the same absolute value. (bool) |
| q | Weight of eta_1 in the grouping efficiency. (float; default 0.5) |
| relation | Relation name when the cells come from a Cells result. (str) |
| row_order, col_order | Orders for the bond energy; default the orders of a Cells result, otherwise the cells as runs in label order (input order inside, unassigned last). (array of int) |
|  |
|  |
|  |
|  |

Returns dict: weighted, n_cells, links, links_inside, exceptional, weight, weight_inside, exceptional_weight, voids, density, grouping_efficiency, grouping_efficacy (always the ...

#### cohesive_order



```
cohesive_order(model, *, on=None, n_cells=None, rounds=5, objective=’modularity’,
    buses=True, max_cells=20, min_size=1, relation_weighting=’equal_mass’, sweeps=5,
    tolerance=0.05, random_state=None)
```

Cell-preserving co-ordering: orders in which every cell stays whole. Explained in chapter [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015); also used in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006), chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009), chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012), chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [6.8](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1870006.8), section [6.10](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-2060006.10), section [14.10](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-45200014.10). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.cohesive_order.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| model | A fitted model (its orders are the start) or a schema, which is first fitted by CoCross(random_state=random_state). (CoCross or Schema) |
| on | The sets to segment; default every set with an active relation (fixed anchors excluded). (str or sequence of str) |
| n_cells | Number of cells per segmented set; default "auto" (chosen by the objective, see segment). With a number, cells are not merged. (int, "auto", or dict of str to int or "auto") |
| rounds | Number of rounds. (int; default 5) |
| objective | The cell objective of the segmentation and of the element moves. ("efficacy", "density", "modularity"; default "modularity") |
| buses | Take out bus elements (see step 1). (bool; default True) |
| max_cells | Largest number of cells tried with "auto". (int; default 20) |
| min_size | Smallest cell. (int; default 1) |
| relation_weighting | Balancing of the relations in the barycentres. ("equal_mass", "inverse_size", "none"; default "equal_mass") |
| sweeps | Barycentre sweeps per step. (int; default 5) |
| tolerance | Largest relative increase of the crossing objective over the start that a returned round may have (0.05 = 5 %); None for no limit. (float or None; default 0.05) |
| random_state | Seed of the CoCross fit when model is a schema. (int) |
|  |
|  |
|  |
|  |

Returns [CohesiveOrder](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.CohesiveOrder.html).

#### CohesiveOrder



```
CohesiveOrder(orders_, positions_, cells_, buses_, history_, schema_, objective, objective_,
    score_, crossings_, crossing_ratios_, n_iter_)
```

Result of cohesive_order: orders in which every cell is a run. Explained in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.CohesiveOrder.html).

Attributes: orders_, positions_, cells_, buses_, history_, schema_, objective, objective_, score_, crossings_, crossing_ratios_, n_iter_.

Methods: labels, reordered.

### D.11 cocross.rank

Orders read as rankings: direction, Kemeny consensus, intervals and leagues.

#### oriented



```
oriented(order, reference=None, reference_order=None, descending=True)
```

Give a direction-free order the direction of a reference. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012); also used in chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008), chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010), chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [10.13](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-35200010.13). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.oriented.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| order | An order (element indices, first to last). (sequence of int) |
| reference | A score per element (an ideal alternative, a target variable, an anchor). With descending=True the order is turned so that high scores come first. (sequence of float) |
| reference_order | A reference order instead of scores; the result runs in its direction. (sequence of int) |
| descending | Put high reference scores first (a ranking); False puts them last. (bool; default True) |
|  |
|  |
|  |
|  |

Returns ndarray of int: order or its reverse, whichever agrees better (Spearman correlation) with the reference.

#### linear_ordering_cost



```
linear_ordering_cost(order, cost)
```

Sum of cost[i, j] over the pairs with i before j. Explained in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011); also used in chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010). Worked example: section [10.12](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-34200010.12). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.linear_ordering_cost.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| order | sequence of int |
| cost | array-like of shape (n, n) |
|  |
|  |
|  |
|  |

Returns float.

#### kemeny_refine



```
kemeny_refine(order, cost, max_rounds=50)
```

Insertion local search for the linear ordering problem. Explained in chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010). Worked example: section [10.12](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-34200010.12). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kemeny_refine.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| order | Start order. (sequence of int) |
| cost | cost[i, j] is the cost of placing i before j. (array-like of shape (n, n)) |
| max_rounds | Maximum number of passes over all elements. (int; default 50) |
|  |
|  |
|  |
|  |

Returns ndarray of int: A locally optimal order (no single insertion improves it).

#### kemeny_exact



```
kemeny_exact(cost, max_n=14)
```

Exact linear ordering by dynamic programming over subsets. Explained in chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010); also used in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011). Worked example: section [10.12](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-34200010.12). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kemeny_exact.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| cost | cost[i, j] is the cost of placing i before j. (array-like of shape (n, n)) |
| max_n | Refuse larger problems (the work grows as 2**n * n). (int; default 14) |
|  |
|  |
|  |
|  |

Returns ndarray of int: An optimal order.

#### consensus



```
consensus(orders, weights=None, method=’kemeny’, exact_max_n=9)
```

Consensus of several orders of the same elements. Explained in chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008); also used in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004), chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005), chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010), chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011). Worked example: section [8.9](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2690008.9), section [10.12](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-34200010.12), section [10.13](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-35200010.13). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.consensus.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| orders | Orders (element indices, first to last), e.g. one per voter, period or bootstrap run. (sequence of sequences of int) |
| weights | Weight of every order; equal when omitted. (sequence of float) |
| method | "borda" sorts by weighted mean position; "kemeny" starts from Borda and minimises the weighted number of disagreeing pairs (insertion local search, exact by dynamic programming when n <= exact_max_n). ("kemeny", "borda"; default "kemeny") |
| exact_max_n | Largest n solved exactly by kemeny_exact. (int; default 9) |
|  |
|  |
|  |
|  |

Returns ndarray of int: The consensus order.

#### rank_intervals



```
rank_intervals(schema, set_name, n_boot=50, noise=’multiplicative’, scale=0.2,
    percentiles=(5.0, 95.0), reference=None, random_state=None, **cocross_kw)
```

Rank intervals of the elements of one set under resampled weights. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012); also used in chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007), chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010), chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [7.9](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2400007.9), section [10.13](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-35200010.13), section [14.12](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-46800014.12). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | Schema |
| set_name | The set to rank. (str) |
| n_boot | Number of resamples. (int; default 50) |
| noise | Log-normal multiplicative noise of log-standard deviation scale on every link, a bootstrap of the links, or (through cocross.weights.sample_weights) interval or fuzzy weights. ("multiplicative", "bootstrap", "interval", "fuzzy"; default "multiplicative") |
| scale | Spread of the multiplicative noise. (float; default 0.2) |
| percentiles | Lower and upper rank percentiles. (tuple of float; default (5, 95)) |
| reference | Scores giving the direction (high first); default the baseline order. (sequence of float) |
| random_state | int or None |
| **cocross_kw | Passed to cocross.CoCross (default n_init=2). |
|  |
|  |
|  |
|  |

Returns pandas.DataFrame: One row per element (in baseline rank order) with columns label, rank (baseline, 1 = first), median, lower, upper, mean and width.

#### leagues



```
leagues(cells, model=None, reference=None)
```

Read the cells of an order as leagues and the order within as rank. Explained in chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010); also used in chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007), chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012), chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [7.9](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2400007.9), section [10.13](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-35200010.13), section [14.12](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-46800014.12). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.leagues.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| cells | Result of cocross.cells.segment on the ranked set. (Cells) |
| model | Source of the order; default the order stored in cells. (CoCross or dict of orders) |
| reference | Scores giving the direction (high first); the league order and the ranks follow it. (sequence of float) |
|  |
|  |
|  |
|  |

Returns pandas.DataFrame: One row per element in ranking order with element, label, league (1 = top), rank_in_league and rank.

#### serialrank



```
serialrank(pairwise, return_scores=False)
```

Ranking from pairwise comparisons by spectral seriation (SerialRank). Explained in chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.serialrank.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| pairwise | Either a comparison matrix with entries in -1, 0, 1, an AHP reciprocal matrix (a_ij > 1 means i preferred) or any non-negative win matrix; sign(P - P^T) is used. NaN means missing. (array-like of shape (n, n)) |
| return_scores | Also return the Fiedler vector (oriented so that high is better). (bool; default False) |
|  |
|  |
|  |
|  |

Returns order: Items from best to worst; scores: The oriented Fiedler vector.

#### srd



```
srd(scores_or_orders, reference=’mean’, from_orders=None, names=None, n_random=0,
    random_state=None)
```

Sum of ranking differences (Héberger 2010, doi:10.1016/j.trac.2009.09.009). Explained in chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010); also used in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012). Worked example: section [10.13](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-35200010.13). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.srd.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| scores_or_orders | Scores per object and method, or a list of orders (element indices, first to last; position 1 is the best). (array-like of shape (n_objects, n_methods), DataFrame or list of orders) |
| reference | The reference ranking: a row statistic of the scores (the usual consensus choice) or given scores. For orders the row statistic is taken over positions. ("mean", "median", "max", "min" or array-like of shape (n_objects,); default "mean") |
| from_orders | Treat the input as a list of orders; guessed when omitted (a list of permutations). (bool) |
| names | Method names; defaults to the DataFrame columns or m0, m1, .... (sequence of str) |
| n_random | With a positive value, also compare every SRD with the SRDs of n_random random rankings (the CRRN validation of Héberger and Kollar-Hunek): column p_random is the share of random rankings at least as close to the reference. (int; default 0) |
| random_state | int or None |
|  |
|  |
|  |
|  |

Returns pandas.DataFrame: Indexed by method, with srd and srd_normalized (0-100) (and p_random), sorted by srd.

#### srd_random



```
srd_random(n, n_random=10000, random_state=None, reference=None)
```

Normalised SRD values (0-100) of random rankings of n objects. Explained in chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010). Worked example: section [10.13](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-35200010.13). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.srd_random.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| n | Number of objects. (int) |
| n_random | Number of random rankings. (int; default 10000) |
| random_state | int or None |
| reference | Reference ranks (ties allowed); default 1..n. (sequence of float) |
|  |
|  |
|  |
|  |

Returns ndarray of shape (n_random,): The distribution against which an observed SRD is judged.

#### kendall_tau_distance



```
kendall_tau_distance(order_a, order_b, normalized=False)
```

Number of element pairs that two orders put in opposite sequence. Explained in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011); also used in chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010), chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [10.12](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-34200010.12), section [11.17](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-37900011.17), section [11.18](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-39100011.18). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kendall_tau_distance.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| order_a, order_b | Two orders of the same elements (element indices, first to last). (sequence of int) |
| normalized | Divide by the number of pairs, n (n - 1) / 2. (bool; default False) |
|  |
|  |
|  |
|  |

Returns float: The Kendall tau distance (0 for equal orders).

#### aggregate



```
aggregate(rankings, method=’borda’, weights=None, *, from_orders=None, damping=0.05,
    exact_max_n=12)
```

Aggregate the rankings of several judges into one ranking. Explained in chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010); also used in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012). Worked example: section [10.12](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-34200010.12), section [10.13](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-35200010.13). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.aggregate.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| rankings | Orders (item indices, best first) or a judges x items score matrix. (list of orders, array-like or DataFrame of shape (n_judges, n_items)) |
| method | "borda", "copeland", "median", "mc4", "kemeny", "serialrank"; default "borda" |
| weights | Weight of every judge; equal when omitted. (array-like of shape (n_judges,)) |
| from_orders | Read rankings as orders; guessed when omitted (a list of permutations is read as orders, an array or DataFrame as scores). (bool) |
| damping | Probability of the uniform jump of MC4. (float; default 0.05) |
| exact_max_n | Largest number of items solved exactly by "kemeny". (int; default 12) |
|  |
|  |
|  |
|  |

Returns [Aggregation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.Aggregation.html): order (best first) and scores (per item, higher is better).

#### compare_aggregations



```
compare_aggregations(rankings, methods=None, weights=None, *, from_orders=None,
    damping=0.05, exact_max_n=12)
```

Compare rank aggregation methods on the same judges. Explained in chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010); also used in chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [10.12](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-34200010.12), section [14.12](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-46800014.12). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.compare_aggregations.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| rankings | As in aggregate. (list of orders, array-like or DataFrame of shape (n_judges, n_items)) |
| methods | Methods to compare; all of AGGREGATION_METHODS by default. (sequence of str) |
| weights | array-like of shape (n_judges,) |
| from_orders | bool |
| damping | float; default 0.05 |
| exact_max_n | As in aggregate. (int; default 12) |
|  |
|  |
|  |
|  |

Returns pandas.DataFrame: One row per method: kemeny_cost, kendall_mean (weighted mean distance to the judges), kendall_max (the worst judge), top (the first item), to_kemeny (distance to the Kemeny order, when it is among ...

#### Aggregation



```
Aggregation(order, scores)
```

Result of aggregate. Explained in chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.Aggregation.html).

Attributes: order, scores.

### D.12 cocross.mcdm

Decision problems as linked tables, and crossings as decision conflicts.

#### decision_chain



```
decision_chain(stakeholder_weights, performance, stakeholders=None, criteria=None,
    alternatives=None, maximise=None, normalise=True, names=(’stakeholder’, ’criterion’,
    ’alternative’))
```

A stakeholder - criterion - alternative chain. Explained in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011). Worked example: section [11.17](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-37900011.17), section [11.18](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-39100011.18). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.decision_chain.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| stakeholder_weights | Weight every stakeholder (decision maker, group) gives every criterion. (array-like of shape (n_stakeholders, n_criteria)) |
| performance | The decision matrix. (array-like of shape (n_alternatives, n_criteria)) |
| stakeholders, criteria, alternatives | Element names (DataFrame labels are used when given). (sequence of str) |
| maximise | Benefit (True) or cost (False) criteria; costs are reversed. (bool or sequence of bool) |
| normalise | Rescale every criterion to [0, 1] (min-max), so that a link weight is the alternative’s relative performance. (bool; default True) |
| names | Set names. (tuple of str) |
|  |
|  |
|  |
|  |

Returns [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html): Relations "weights" (stakeholder x criterion) and "performance" (criterion x alternative).

#### ahp_priorities



```
ahp_priorities(pairwise, method=’eigen’)
```

Priorities and consistency ratio of an AHP pairwise comparison matrix. Explained in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011). Worked example: section [11.17](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-37900011.17). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_priorities.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| pairwise | Reciprocal matrix, a_ij = how many times i is preferred to j. (array-like of shape (n, n)) |
| method | "eigen", "geometric"; default "eigen" |
|  |
|  |
|  |
|  |

Returns priorities: Summing to one; [consistency_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.consistency_ratio.html): Saaty’s CR (0 for n <= 2).

#### consistency_ratio



```
consistency_ratio(pairwise)
```

Saaty’s consistency ratio of a pairwise comparison matrix. Explained in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011). Worked example: section [11.17](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-37900011.17). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.consistency_ratio.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| pairwise | Reciprocal matrix, a_ij = how many times i is preferred to j. (array-like of shape (n, n)) |
|  |
|  |
|  |
|  |

Returns float: The consistency ratio (0 for n <= 2, which is always consistent).

#### ahp_tree



```
ahp_tree(levels, names=None, labels=None)
```

An AHP hierarchy as a chain of local priority matrices. Explained in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011). Worked example: section [11.17](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-37900011.17). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_tree.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| levels | Local priorities level by level: levels[0] is goal x criteria (shape (1, n_1)), levels[1] criteria x sub-criteria, ..., the last one ... x alternatives. Row i of a level holds the priorities of the next level’s elements under element i. (sequence of array-like) |
| names | Set names, one more than the levels; default goal, criterion, subcriterion, ..., alternative. (sequence of str) |
| labels | Element names per set. (dict of str to sequence of str) |
|  |
|  |
|  |
|  |

Returns [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html): A chain (a tree when drawn per parent).

#### ahp_global_priorities



```
ahp_global_priorities(levels)
```

Global priorities of the last level: the product of the local levels. Explained in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011). Worked example: section [11.17](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-37900011.17). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_global_priorities.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| levels | As in ahp_tree. (sequence of array-like) |
|  |
|  |
|  |
|  |

Returns ndarray: Priorities of the last level (rows of the first level summed).

#### anp_supermatrix



```
anp_supermatrix(clusters, blocks, context=())
```

An ANP network: one set per cluster, one relation per supermatrix block. Explained in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011). Worked example: section [11.17](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-37900011.17). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.anp_supermatrix.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| clusters | Element names (or the number of elements) of every cluster. (dict of str to sequence of str or int) |
| blocks | blocks[(a, b)] has shape (n_a, n_b): the influence between the elements of cluster a and of cluster b (in the ANP supermatrix this is the block of rows a and columns b). (a, a) gives an inner-dependence (one-mode) relation. Feedback makes the schema a cycle or a general graph. (dict of (str, str) to array-like) |
| context | Blocks to add with the "context" role (weaker pull). (sequence of (str, str)) |
|  |
|  |
|  |
|  |

Returns [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html).

#### anp_limit_priorities



```
anp_limit_priorities(clusters, blocks, cluster_weights=None, max_power=1000, tol=1e-12)
```

Limit priorities of an ANP supermatrix (Cesaro mean of its powers). Explained in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011). Worked example: section [11.17](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-37900011.17). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.anp_limit_priorities.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| clusters, blocks | As in anp_supermatrix; blocks[(a, b)] is the supermatrix block of rows a and columns b. |
| cluster_weights | Weights of the blocks; by default every column is simply normalised. (dict of (str, str) to float) |
| max_power | int; default 1000 |
| tol | float; default 1e-12 |
|  |
|  |
|  |
|  |

Returns dict of str to ndarray: Priorities of every cluster’s elements (normalised within the cluster).

#### qfd_houses



```
qfd_houses(matrices, roof=None, names=None, roof_set=None, roof_coupling=0.5)
```

The houses of quality of QFD as a chain with a signed roof. Explained in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011). Worked example: section [11.17](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-37900011.17). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.qfd_houses.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrices | Relationship matrices of the houses: needs x characteristics, characteristics x parts, parts x processes, processes x operations (any number of houses; DataFrames give labels). (sequence of array-like) |
| roof | The signed correlation roof (positive: synergy, negative: conflict). (array-like of shape (n, n)) |
| names | Set names; default need, characteristic, part, process, operation. (sequence of str) |
| roof_set | The set the roof belongs to; default the second set (characteristics). (str) |
| roof_coupling | Strength of the roof as a context relation. (float; default 0.5) |
|  |
|  |
|  |
|  |

Returns [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html): A chain house1, house2, ... and the one-mode signed roof.

#### qfd_propagate



```
qfd_propagate(importance, matrices)
```

Carry the importance of the needs through the houses. Explained in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011); also used in chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [11.17](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-37900011.17), section [14.11](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-45900014.11). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.qfd_propagate.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| importance | Importance of the needs. (sequence of float) |
| matrices | As in qfd_houses. (sequence of array-like) |
|  |
|  |
|  |
|  |

Returns list of ndarray: Normalised importance of every level (first = the needs); usable as anchors (schema.anchor(name, target=-importance)).

#### dematel



```
dematel(direct, labels=None, name=’factor’, threshold=None)
```

DEMATEL total relations as a one-mode schema. Explained in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011). Worked example: section [11.17](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-37900011.17). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.dematel.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| direct | Direct influence of factor i on factor j. (array-like of shape (n, n)) |
| labels | sequence of str |
| name | Set name. (str; default "factor") |
| threshold | Drop the total relations below it ("mean": the mean of T). (float or "mean") |
|  |
|  |
|  |
|  |

Returns schema: One set, one one-mode relation "total"; table: D, R, D+R, D-R and group (cause / effect) per factor.

#### preference_matrix



```
preference_matrix(performance, weights=None, preference=’usual’, q=None, p=None,
    maximise=None, s=None)
```

Aggregated PROMETHEE preference pi[i, j] of alternative i over j. Explained in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011). Worked example: section [11.17](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-37900011.17). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.preference_matrix.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| performance | array-like of shape (n_alternatives, n_criteria) |
| weights | Normalised to sum one; equal when omitted. (array-like of shape (n_criteria,)) |
| preference | One of the six types, or one type per criterion. (str or sequence of str; default "usual") |
| q, p, s | Indifference threshold (default 0), preference threshold (default 1) and Gaussian spread (default (q + p) / 2), in the units of each criterion. "v-shape" needs p > 0, "level" and "linear" need p > q, "gaussian" needs s > 0. (float or array-like of shape (n_criteria,)) |
| maximise | bool or sequence of bool |
|  |
|  |
|  |
|  |

Returns ndarray of shape (n, n).

#### promethee_flows



```
promethee_flows(performance, weights=None, preference=’usual’, q=None, p=None,
    maximise=None, s=None)
```

PROMETHEE II leaving, entering and net flows (Brans and Vincke 1985, doi:10.1287/mnsc.31.6.647). Explained in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011). Worked example: section [11.17](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-37900011.17). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.promethee_flows.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| performance | array-like of shape (n_alternatives, n_criteria) |
| weights, preference, q, p, maximise, s | As in preference_matrix (six preference function types). |
|  |
|  |
|  |
|  |

Returns pandas.DataFrame: phi_plus, phi_minus, phi (net flow) and rank (1 = best) per alternative.

#### topsis



```
topsis(performance, weights=None, maximise=None)
```

TOPSIS: closeness of every alternative to the ideal (Hwang and Yoon 1981). Explained in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011). Worked example: section [11.17](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-37900011.17). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.topsis.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| performance | The decision matrix (raw values; costs are not to be negated). (array-like or DataFrame of shape (n_alternatives, n_criteria)) |
| weights | Normalised to sum one; equal when omitted. (array-like of shape (n_criteria,)) |
| maximise | Benefit (True, default) or cost (False) criteria. (bool or sequence of bool) |
|  |
|  |
|  |
|  |

Returns pandas.DataFrame: d_plus, d_minus, closeness and rank (1 = best) per alternative.

#### PrometheeComparison



```
PrometheeComparison(net_flow_order, crossing_order, kendall_distance, net_flow_cost,
    crossing_cost, cost, net_preference, exact, labels)
```

PROMETHEE II net-flow ranking against the crossing-optimal ranking. Explained in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.PrometheeComparison.html).

Attributes: net_flow_order, crossing_order, [kendall_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.kendall_distance.html), net_flow_cost, crossing_cost, cost, net_preference, exact, labels.

Methods: table.

#### promethee_vs_crossing



```
promethee_vs_crossing(performance, weights=None, maximise=None, exact_max_n=10)
```

Compare the PROMETHEE II ranking with the crossing-optimal ranking. Explained in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011). Worked example: section [11.18](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-39100011.18). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.promethee_vs_crossing.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| performance | array-like of shape (n_alternatives, n_criteria) |
| weights | array-like of shape (n_criteria,) |
| maximise | bool or sequence of bool |
| exact_max_n | Solve exactly (dynamic programming over subsets) up to this size; otherwise insertion local search from the net-flow order. (int; default 10) |
|  |
|  |
|  |
|  |

Returns [PrometheeComparison](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.PrometheeComparison.html).

#### conflict_matrix



```
conflict_matrix(performance, maximise=None, normalized=False)
```

Crossings between every pair of criterion axes. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012); also used in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011), chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [11.18](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-39100011.18), section [14.12](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-46800014.12). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_matrix.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| performance | array-like of shape (n_alternatives, n_criteria) |
| maximise | Cost criteria are reversed first. (bool or sequence of bool) |
| normalized | Divide by the number of alternative pairs. (bool; default False) |
|  |
|  |
|  |
|  |

Returns pandas.DataFrame of shape (n_criteria, n_criteria).

#### conflict_index



```
conflict_index(performance, weights=None, maximise=None)
```

Normalised conflict of a decision problem. Explained in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011); also used in chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [11.18](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-39100011.18), section [14.12](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-46800014.12). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_index.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| performance | array-like of shape (n_alternatives, n_criteria) |
| weights | array-like of shape (n_criteria,) |
| maximise | bool or sequence of bool |
|  |
|  |
|  |
|  |

Returns float.

#### axis_order



```
axis_order(conflict, exact_max_n=12)
```

Order of the criterion axes with the fewest crossings between neighbours. Explained in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011); also used in chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010). Worked example: section [11.18](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-39100011.18). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.axis_order.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| conflict | Symmetric conflict (crossing) matrix with a zero diagonal, e.g. from conflict_matrix; anything else is read as a decision matrix of shape (n_alternatives, m) and its conflict matrix is used. (array-like or DataFrame of shape (m, m)) |
| exact_max_n | Held-Karp dynamic programme up to this size; nearest-neighbour starts with 2-opt improvement above it. (int; default 12) |
|  |
|  |
|  |
|  |

Returns order: Axis (criterion) order; [crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html): Sum of the conflicts of adjacent axes.

#### trade_off_pairs



```
trade_off_pairs(performance, weights=None, maximise=None, top=10)
```

Alternative pairs in the strongest trade-off. Explained in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011). Worked example: section [11.18](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-39100011.18). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.trade_off_pairs.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| performance | array-like of shape (n_alternatives, n_criteria) |
| weights | array-like of shape (n_criteria,) |
| maximise | bool or sequence of bool |
| top | Number of pairs returned (all non-dominated pairs with None). (int or None; default 10) |
|  |
|  |
|  |
|  |

Returns pandas.DataFrame: a, b (names), a_better, b_better (criterion weight favouring each), strength, crossings (criterion pairs on which the two cross) and criteria_a / criteria_b.

### D.13 cocross.anomaly

Crossing-based anomaly scores and a test for the presence of structure.

#### link_crossings



```
link_crossings(matrix, row_order=None, col_order=None, signed=False, weighted=True)
```

Crossing weight of every link of a two-layer drawing. Explained in chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013). Worked example: section [13.7](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-43300013.7). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_crossings.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | array-like or sparse matrix of shape (n_rows, n_cols) |
| row_order, col_order | Orders of the two layers; identity when omitted. (array of int) |
| signed | Draw negative links to the mirror position of their column, as in cocross.metrics.crossings. (bool; default False) |
| weighted | Weight crossings by the product of the link weights. (bool; default True) |
|  |
|  |
|  |
|  |

Returns rows, cols: Element indices of the links; weights: Link weights (as stored, signed); contribution: Crossing weight of every link; their sum is twice the total.

#### link_scores



```
link_scores(schema, orders, relation=None, weighted=True, sort=True)
```

Crossing contribution of every link of the relations of a schema. Explained in chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013). Worked example: section [13.7](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-43300013.7). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.link_scores.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | Schema |
| orders | A fitted model or the orders of the sets. (CoCross or dict of str to ndarray) |
| relation | Only this relation; default all. (str) |
| weighted | bool; default True |
| sort | Sort by ratio (descending). (bool; default True) |
|  |
|  |
|  |
|  |

Returns pandas.DataFrame: One row per link: relation, source, target (element indices), source_label, target_label, weight, crossings (the drop of the total crossing weight without the link), expected (its mean ...

#### element_scores



```
element_scores(schema, orders, set_name, relation=None, weighted=True)
```

Crossing load of every element of one set (how tangled it is). Explained in chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013). Worked example: section [13.7](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-43300013.7). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.element_scores.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | Schema |
| orders | CoCross or dict of str to ndarray |
| set_name | str |
| relation | Only this relation; default every relation touching the set. (str) |
| weighted | bool; default True |
|  |
|  |
|  |
|  |

Returns pandas.DataFrame: One row per element: element, label, crossings, expected, ratio, sorted by ratio (descending).

#### StructureTest



```
StructureTest(statistic, null, p_value, z, effect)
```

Result of structure_test. Explained in chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.StructureTest.html).

Attributes: statistic, null, p_value, z, effect.

#### structure_test



```
structure_test(matrix_or_relation, n_perm=199, random_state=None, **cocross_kw)
```

Permutation test of block structure through the crossing ratio. Explained in chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013); also used in chapter [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015). Worked example: section [13.7](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-43300013.7), section [15.14](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-49100015.14). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.structure_test.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix_or_relation | The relation to test; a one-mode relation keeps rows and columns in one order (its rows are shuffled off the diagonal). (array-like, sparse matrix, DataFrame or Relation) |
| n_perm | Number of shuffles. (int; default 199) |
| random_state | int or None |
| **cocross_kw | Passed to cocross.CoCross (default n_init=2, max_iter=15). |
|  |
|  |
|  |
|  |

Returns [StructureTest](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.StructureTest.html).

### D.14 cocross.viz

Views of co-ordered matrices: static figures and interactive HTML.

#### bipartite



```
bipartite(obj, row_order=None, col_order=None, *, relation=None, orientation=’vertical’,
    highlight=’crossings’, annotate=None, weights=’width’, element_weights=None,
    labels=’auto’, cells=None, ax=None, signed=None, one_mode=None, row_labels=None,
    col_labels=None, max_links=4000, title=None, figsize=None, theme=None)
```

Two-layer drawing of one relation with every crossing marked. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012); also used in chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001), chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002), chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003), chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005). Worked example: section [12.13](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-41500012.13). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.bipartite.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| obj | A fitted model or schema (with relation), one relation, or a plain table (a DataFrame gives the labels). (CoCross, (Schema, dict), Schema, Relation, array-like or DataFrame) |
| row_order, col_order | Orders of the two layers (element indices first to last); default the model orders or the input order. (sequence of int) |
| relation | Relation of a model or schema; default the core relation with the most links. (str) |
| orientation | Direction of the two layers: vertical layers side by side (rows left, columns right) or horizontal layers (rows on top, columns below). ("vertical", "horizontal"; default "vertical") |
| highlight | Mark every crossing with a dot; None draws no dots; a list of element labels emphasises the links of those elements and dots only the crossings they take part in. ("crossings", None or sequence of str; default "crossings") |
| annotate | Write next to every node its position (1 = first), its barycentre (the weighted mean position of its partners on the other layer) or the number of crossings its links take part in. (None, "positions", "barycentres", "crossings") |
| weights | How link weights are drawn (binary links are drawn plainly). ("width", "shade", "both" or None; default "width") |
| element_weights | Node size: default the element weights of the schema sets (equal size when there are none); "degree" uses the weighted degree. (None, "degree", dict, (array, array) or array) |
| labels | Element labels; "auto" when they fit at 5 points or more. (bool or "auto"; default "auto") |
| cells | Colour the nodes by cell. (Cells, dict or (array, array)) |
| ax | Draw into this axes. (matplotlib Axes) |
| signed | Treat negative entries as repulsive links; default from the relation. (bool) |
| one_mode | For a plain square table: draw one set on both layers with one order. (bool) |
| row_labels, col_labels | Labels of a plain table. (sequence) |
| max_links | Draw at most this many links (the heaviest). (int; default 4000) |
| title | Axes title; default the crossing count. (str) |
| figsize | Figure size in inches (new figure only). ((float, float)) |
| theme | Colour theme. ("default", "pe" or Theme) |
|  |
|  |
|  |
|  |

Returns matplotlib.figure.Figure.

#### bipartite_compare



```
bipartite_compare(matrix, orders, ncols=3, *, annotate=None, labels=’auto’, figsize=None,
    weights=’width’, element_weights=None, highlight=’crossings’, row_labels=None,
    col_labels=None, relation=None, title=None, theme=None)
```

Small multiples: one table drawn in several orders, crossings counted per panel. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.bipartite_compare.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | The table (with relation for a schema or model). (array-like, DataFrame, Relation, Schema or CoCross) |
| orders | Panel name and the two orders; panels appear in the dict order. (dict of str to (row_order, col_order)) |
| ncols | Panels per row. (int; default 3) |
| annotate | Numbers next to the nodes (see bipartite). (None, "positions", "barycentres", "crossings") |
| labels | Element labels. (bool or "auto"; default "auto") |
| figsize | Size of the whole figure in inches; by default it follows the table size. ((float, float)) |
| weights | How link weights are drawn. ("width", "shade", "both" or None; default "width") |
| element_weights | Node sizes (see bipartite). |
| highlight | Dots on the crossings. ("crossings" or None; default "crossings") |
| row_labels, col_labels | Labels of a plain table. (sequence) |
| relation | Relation of a schema or model. (str) |
| title | Figure title. (str) |
| theme | Colour theme. ("default", "pe" or Theme) |
|  |
|  |
|  |
|  |

Returns matplotlib.figure.Figure.

#### sweep_steps



```
sweep_steps(matrix, *, n_steps=4, start=None, method=’barycenter’, first=’rows’,
    relation=None, row_labels=None, col_labels=None, labels=’auto’, ncols=None, title=None,
    theme=None)
```

The barycentre heuristic step by step: a row of two-layer drawings. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.sweep_steps.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | The table (with relation for a schema or model). (array-like, DataFrame, Relation, Schema or CoCross) |
| n_steps | Number of half-steps. (int; default 4) |
| start | Start orders; default the input order. ((row_order, col_order)) |
| method | Sorting key of a half-step. ("barycenter", "barycentre", "median"; default "barycenter") |
| first | The layer moved in the first half-step. ("rows", "columns"; default "rows") |
| relation | Relation of a schema or model. (str) |
| row_labels, col_labels | Labels of a plain table. (sequence) |
| labels | Element labels. (bool or "auto"; default "auto") |
| ncols | Panels per row; default one row up to four panels, otherwise two rows. (int) |
| title | Figure title. (str) |
| theme | Colour theme. ("default", "pe" or Theme) |
|  |
|  |
|  |
|  |

Returns matplotlib.figure.Figure.

#### heatmap



```
heatmap(obj, row_order=None, col_order=None, *, relation=None, cells=None, signed=None,
    labels=’auto’, highlight_exceptions=True, colorbar=True, ax=None, one_mode=None,
    annotate=’auto’, row_labels=None, col_labels=None, max_elements=1200, title=None,
    figsize=None, theme=None, group_cells=False)
```

One relation as a heat map in its co-ordered orders. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012); also used in chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001), chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005), chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006), chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007). Worked example: section [1.10](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-160001.10), section [5.7](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1400005.7), section [5.8](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1520005.8). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| obj | A fitted model or schema (with relation), one relation, or a plain table (a DataFrame gives the labels). (CoCross, (Schema, dict), Schema, Relation, array-like, sparse matrix or DataFrame) |
| row_order, col_order | Orders (element indices first to last); default the model orders or the input order. A one-mode relation uses row_order on both axes. (sequence of int) |
| relation | Relation of a model or schema; default the core relation with the most links. (str) |
| cells | Cells to frame: a Cells result, set: cell per element, or for a plain table the cell of every row and of every column. (Cells, dict, array or (array, array)) |
| signed | Draw with the diverging pair; default from the relation (negative entries present). (bool) |
| labels | Element labels; "auto" writes them when they fit at 5 points or more, True always (at least 5 points), False never. (bool or "auto"; default "auto") |
| highlight_exceptions | Outline links outside the cells; "all" also marks the voids (empty squares inside a cell) with a small circle. (bool or "all"; default True) |
| colorbar | Colour bar of the weights (not drawn for binary links; signed binary links get a two-entry key instead). (bool; default True) |
| ax | Draw into this axes instead of a new figure. (matplotlib Axes) |
| one_mode | Treat a plain square table as one-mode (one order); default when it is symmetric. (bool) |
| annotate | Write the weight in every non-empty square; "auto" for weighted tables of at most 15 x 15. (bool or "auto"; default "auto") |
| row_labels, col_labels | Labels of a plain table. (sequence) |
| max_elements | Above this many rows plus columns the links are summed into bins. (int; default 1200) |
| title | Axes title; default the relation name with its crossings. (str) |
| figsize | Figure size in inches (new figure only). ((float, float)) |
| theme | Colour theme. ("default", "pe" or Theme) |
| group_cells | With cells, draw the rows and columns grouped by cell (cells in the order of their first member, members in their order), so that a segmentation whose cells are not runs of the order (e.g. a joint segmentation) reads as a block diagonal. Only the display changes. (bool; default False) |
|  |
|  |
|  |
|  |

Returns matplotlib.figure.Figure.

#### block_matrix



```
block_matrix(model_or_schema, *, orders=None, cells=None, sets=None, mode=’links’,
    symmetric=True, labels=’auto’, max_elements=1200, title=None, figsize=None, theme=None)
```

The structured block matrix (supra-adjacency) of a multipartite graph. Explained in chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003); also used in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012). Worked example: section [3.8](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-700003.8). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.block_matrix.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| model_or_schema | Fitted model or schema (input orders when no orders are known). (CoCross or (Schema, dict) or Schema) |
| orders | Orders that override those of the model. (dict of str to sequence of int) |
| cells | Cells outlined in every block. (Cells or dict) |
| sets | Sets and their order along the axes; default the schema order. (sequence of str) |
| mode | Draw every link, or only the pattern of filled blocks with the relation names (for small multiples of schema shapes). ("links", "blocks"; default "links") |
| symmetric | Fill the mirrored block of every two-mode relation too. (bool; default True) |
| labels | Element labels; "auto" when they fit at 5 points or more. (bool or "auto"; default "auto") |
| max_elements | Above this many elements the links are summed into bins. (int; default 1200) |
| title | Figure title. (str) |
| figsize | Figure size in inches. ((float, float)) |
| theme | Colour theme. ("default", "pe" or Theme) |
|  |
|  |
|  |
|  |

Returns matplotlib.figure.Figure.

#### multipartite



```
multipartite(model, *, layers=None, one_mode=’arcs’, show_crossings=True, cells=None,
    labels=’auto’, weights=’width’, element_weights=None, max_links=3000,
    orientation=’vertical’, title=None, figsize=None, theme=None)
```

k-layer drawing of a multipartite graph: one layer per set, in co-ordered orders. Explained in chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003); also used in chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001), chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002), chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004), chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005). Worked example: section [2.8](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-400002.8), section [3.8](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-700003.8), section [12.13](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-41500012.13). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.multipartite.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| model | Fitted model or schema with orders. (CoCross or (Schema, dict) or Schema) |
| layers | Sets from left to right (a set may appear twice); default the order that puts as many relations as possible between neighbouring layers. (sequence of str) |
| one_mode | Draw one-mode relations as arcs beside their layer, or not at all. ("arcs", "none"; default "arcs") |
| show_crossings | Dots on the crossings and counts in the margin. (bool; default True) |
| cells | Colour the nodes by cell. (Cells or dict) |
| labels | Element labels; "auto" when they fit at 5 points or more. (bool or "auto"; default "auto") |
| weights | How link weights are drawn. ("width", "shade", "both" or None; default "width") |
| element_weights | Node sizes per set (default the element weights of the schema). (None or dict) |
| max_links | Draw at most this many links per relation (the heaviest). (int; default 3000) |
| orientation | Direction of the layers. ("vertical", "horizontal"; default "vertical") |
| title | Axes title. (str) |
| figsize | Figure size in inches. ((float, float)) |
| theme | Colour theme. ("default", "pe" or Theme) |
|  |
|  |
|  |
|  |

Returns matplotlib.figure.Figure.

#### alluvial



```
alluvial(orders_by_time, labels=None, highlight=None, *, names=None, groups=None,
    weights=None, title=None, ax=None, figsize=None, theme=None)
```

Rank flows across periods: every element is a band from its rank in one period to the next. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012); also used in chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008), chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.alluvial.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| orders_by_time | One order per period: element indices (with labels) or element labels (elements may differ between periods); a dict gives the period names. (list or dict of sequences) |
| labels | Element names when the orders hold indices. (sequence of str) |
| highlight | Elements drawn in colour (labels or indices), or the number of elements with the largest rank changes; default all coloured by groups or by their first rank. (int or sequence) |
| names | Period names (override the dict keys). (sequence of str) |
| groups | Group of every element (indices mode) for the band colours. (sequence) |
| weights | Element weights: box height and band width. (sequence of float) |
| title | Axes title. (str) |
| ax | Draw into this axes instead of a new figure. (matplotlib Axes) |
| figsize | Figure size in inches (new figure only); the label font follows the box height (at least 5 points; below that only highlighted elements are named). ((float, float)) |
| theme | Colour theme. ("default", "pe" or Theme) |
|  |
|  |
|  |
|  |

Returns matplotlib.figure.Figure.

#### mosaic



```
mosaic(model, cells=None, sets=None, *, mirror=True, labels=’auto’, max_elements=1200,
    layout=’compact’, title=None, figsize=None, theme=None)
```

Matrix of matrices: every relation in its block, every set in its order. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012); also used in chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003), chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006), chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007), chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009). Worked example: section [6.8](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1870006.8), section [7.8](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2310007.8), section [12.13](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-41500012.13). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| model | A fitted model, or a schema with orders (input orders when missing). (CoCross or (Schema, dict) or Schema) |
| cells | Cells to outline (see cocross.cells); a set: cell id per element dict works too. (Cells or dict) |
| sets | Sets to show and their order on the axes; default all sets. (sequence of str) |
| mirror | Full layout only: draw the transpose of every two-mode relation, lighter, in the mirrored block. (bool; default True) |
| labels | Write element labels; "auto" when they fit at 5 points or more. (bool or "auto"; default "auto") |
| max_elements | Above this many elements the links are summed into bins. (int; default 1200) |
| layout | Only the blocks that hold a relation, or every set on both axes (see also block_matrix). ("compact", "full"; default "compact") |
| title | Figure title. (str) |
| figsize | Figure size in inches. ((float, float)) |
| theme | Colour theme. ("default", "pe" or Theme) |
|  |
|  |
|  |
|  |

Returns matplotlib.figure.Figure.

#### chain



```
chain(model, path, cells=None, *, title=None, figsize=None, theme=None)
```

Staircase of the relations along a path of sets, shared axes aligned. Explained in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011); also used in chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002), chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003), chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004), chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005). Worked example: section [3.8](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-700003.8), section [4.11](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-990004.11), section [6.9](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1960006.9). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.chain.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| model | Fitted model or schema with orders. (CoCross or (Schema, dict)) |
| path | At least two sets; consecutive sets must share a relation. (sequence of str) |
| cells | Cells drawn as boundaries and outlines in every block. (Cells or dict) |
| title | Figure title. (str) |
| figsize | Figure size in inches; the blocks fill it and the labels follow the space per element (at least 5 points, else not written). ((float, float)) |
| theme | Colour theme. ("default", "pe" or Theme) |
|  |
|  |
|  |
|  |

Returns matplotlib.figure.Figure.

#### star



```
star(model, centre, cells=None, *, sets=None, title=None, figsize=None, theme=None)
```

The centre set as shared rows, every attribute matrix beside it. Explained in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006); also used in chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001), chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002), chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003), chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004). Worked example: section [3.8](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-700003.8), section [6.8](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1870006.8), section [6.10](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-2060006.10). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.star.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| model | Fitted model or schema with orders. (CoCross or (Schema, dict)) |
| centre | The set whose order is shared by all blocks (rows). (str) |
| cells | Cells of the centre (and of the other sets) drawn in every block. (Cells or dict) |
| sets | Neighbouring sets to show and their order; default all neighbours (a one-mode relation of the centre comes first). (sequence of str) |
| title | Figure title. (str) |
| figsize | Figure size in inches; the blocks fill it and the labels follow the space per element (at least 5 points, else not written). ((float, float)) |
| theme | Colour theme. ("default", "pe" or Theme) |
|  |
|  |
|  |
|  |

Returns matplotlib.figure.Figure.

#### parallel_lists



```
parallel_lists(model, sets, bundles=None, sankey=False, max_edges=3000, *, labels=’auto’,
    title=None, ax=None, figsize=None, theme=None)
```

Sets as vertical lists in their orders, links drawn between neighbours. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.parallel_lists.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| model | Fitted model or schema with orders. (CoCross or (Schema, dict)) |
| sets | The columns, left to right; links are drawn between neighbouring columns that share a relation. (sequence of str) |
| bundles | Cells: links are coloured by the cell of their left end and every column gets a bar of cell segments. (Cells or dict) |
| sankey | Curved bands whose width follows the link weight; otherwise straight lines whose opacity follows the weight. (bool; default False) |
| max_edges | Keep at most this many links (the heaviest) in total. (int; default 3000) |
| labels | Write element labels; "auto" up to 40 elements per column and when they fit at 5 points or more (the font follows the spacing). (bool or "auto"; default "auto") |
| title | Figure title. (str) |
| ax | Draw into this axes instead of a new figure. (matplotlib Axes) |
| figsize | Figure size in inches (new figure only). ((float, float)) |
| theme | Colour theme. ("default", "pe" or Theme) |
|  |
|  |
|  |
|  |

Returns matplotlib.figure.Figure.

#### radial



```
radial(model, sets=None, cells=None, *, labels=’auto’, max_edges=3000, title=None, ax=None,
    figsize=None, theme=None)
```

Radial (hive) layout: one axis per set around the centre, for cyclic schemas. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.radial.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| model | Fitted model or schema with orders. (CoCross or (Schema, dict)) |
| sets | Sets clockwise from the top; default follows the cycle of the schema. (sequence of str) |
| cells | Links coloured by the cell of their source element. (Cells or dict) |
| labels | Element labels along the axes; "auto" up to 18 per set. The font follows the spacing of the elements (at least 5 points); when they are too close, every second (third) label is written, and labels near the centre are shortened or left out where the neighbouring axis leaves no room. (bool or "auto"; default "auto") |
| max_edges | Keep at most this many links (the heaviest). (int; default 3000) |
| title | Figure title. (str) |
| ax | Draw into this axes instead of a new figure. (matplotlib Axes) |
| figsize | Figure size in inches (new figure only). ((float, float)) |
| theme | Colour theme. ("default", "pe" or Theme) |
|  |
|  |
|  |
|  |

Returns matplotlib.figure.Figure.

#### schema_graph



```
schema_graph(schema_or_model, values=None, metric=’ratio’, *, pos=None, legend=None,
    title=None, ax=None, figsize=None, theme=None)
```

The schema as a graph: sets are nodes, relations are edges. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012); also used in chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002). Worked example: section [12.13](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-41500012.13). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.schema_graph.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema_or_model | A schema (edges in plain ink) or a fitted model (edges coloured). (Schema or CoCross or (Schema, dict)) |
| values | A value per relation name for the edge colour; overrides metric. (dict of str to float) |
| metric | Crossing ratio (0 clean blocks, 1 random), or tension: the share of the objective carried by a relation over its share of the weight (above 1 means the relation is served worse than average). ("ratio", "tension"; default "ratio") |
| pos | Positions of (some of) the sets in any units; the drawing is scaled to fill the axes, and sets without a position are placed by a spring layout around the given ones. (dict of str to (float, float)) |
| legend | Key of the line styles of the relation roles; default only when a context or supplementary relation is present. (bool) |
| title | Axes title. (str) |
| ax | Draw into this axes instead of a new figure. (matplotlib Axes) |
| figsize | Figure size in inches (new figure only); the drawing fills it. ((float, float)) |
| theme | Colour theme. ("default", "pe" or Theme) |
|  |
|  |
|  |
|  |

Returns matplotlib.figure.Figure.

#### convergence



```
convergence(model_or_models, names=None, *, title=None, ax=None, figsize=None, theme=None)
```

Objective after every sweep, for one model or several. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012); also used in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006). Worked example: section [6.8](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1870006.8), section [6.9](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1960006.9). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.convergence.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| model_or_models | Fitted models (their history_; the other restarts are drawn thin when a model also has histories_) or plain objective sequences. (CoCross, list of CoCross, dict of str to CoCross, or list of lists) |
| names | Legend entries; default the method and start of each model. (sequence of str) |
| title | Figure title. (str) |
| ax | Draw into this axes instead of a new figure. (matplotlib Axes) |
| figsize | Figure size in inches (new figure only). ((float, float)) |
| theme | Colour theme. ("default", "pe" or Theme) |
|  |
|  |
|  |
|  |

Returns matplotlib.figure.Figure.

#### before_after



```
before_after(schema, model, relation=None, *, title=None, figsize=None, theme=None)
```

One relation in its input order and in the co-ordered order, side by side. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.before_after.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema | The schema in input order. (Schema) |
| model | Fitted model, or the orders themselves. (CoCross or dict of str to ndarray) |
| relation | Relation name; default the core relation with the most links. (str) |
| title | Figure title. (str) |
| figsize | Figure size in inches; the two panels fill it (squares need not stay square) and the labels follow the space per element. ((float, float)) |
| theme | Colour theme. ("default", "pe" or Theme) |
|  |
|  |
|  |
|  |

Returns matplotlib.figure.Figure.

#### rank_bump



```
rank_bump(orders_list, labels=None, *, names=None, highlight=6, title=None, ax=None,
    figsize=None, theme=None)
```

Bump chart: the rank of every element across several orders. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.rank_bump.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| orders_list | Orders (element indices, first to last), one per table, method or period; a dict gives the column names. (list or dict of array-like) |
| labels | Element names. (sequence of str) |
| names | Column names (override the dict keys). (sequence of str) |
| highlight | Elements drawn in colour: a list of element indices, or the number of elements with the largest rank changes; the others are grey. (int or sequence of int; default 6) |
| title | Figure title. (str) |
| ax | Draw into this axes instead of a new figure. (matplotlib Axes) |
| figsize | Figure size in inches (new figure only); fonts follow the space. ((float, float)) |
| theme | Colour theme. ("default", "pe" or Theme) |
|  |
|  |
|  |
|  |

Returns matplotlib.figure.Figure.

#### conflict_map



```
conflict_map(conflict_matrix, labels=None, order=None, *, annotate=’auto’, title=None,
    ax=None, figsize=None, theme=None)
```

Heat map of criterion-pair conflicts (crossings), seriated. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012); also used in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011), chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [11.18](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-39100011.18), section [14.12](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-46800014.12). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.conflict_map.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| [conflict_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_matrix.html) | Conflict of every criterion pair, e.g. the number of alternative pairs ranked oppositely by the two criteria. (array-like or DataFrame of shape (k, k)) |
| labels | Criterion names (default the DataFrame index). (sequence of str) |
| order | Order of the criteria; default a seriation that puts criteria with little conflict next to each other. (sequence of int) |
| annotate | Write the values; "auto" up to 14 criteria (and when they fit at 5 points or more). (bool or "auto"; default "auto") |
| title | Figure title. (str) |
| ax | Draw into this axes instead of a new figure. (matplotlib Axes) |
| figsize | Figure size in inches (new figure only); fonts follow the space. ((float, float)) |
| theme | Colour theme. ("default", "pe" or Theme) |
|  |
|  |
|  |
|  |

Returns matplotlib.figure.Figure.

#### component_maps



```
component_maps(X, labels=None, goal=None, row_order=None, cells=None, ncols=None,
    extra=None, *, on=None, second=None, object_labels=None, balance=True, max_panels=40,
    title=None, figsize=None, theme=None)
```

Goal-oriented component maps: one panel per variable, ordered panels. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.component_maps.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| X | The data. A fitted model with on gives the matrices of every relation of set on side by side (one variable per element of the other sets). (DataFrame, array of shape (n_objects, n_variables), (array, labels) pair, or CoCross) |
| labels | Variable names for an array. (sequence of str) |
| goal | Goal variable: centre panel, and the default object order. (str or int) |
| row_order | Common object order; default the model order of on, else the goal ranking (highest first), else the first principal component. (sequence of int) |
| cells | Cells of the objects: an assignment per object or cut positions. (Cells or dict or array) |
| ncols | Panels per row; default all in one row up to 9 panels. (int) |
| extra | Context variables (same objects), drawn after the ordered panels. (DataFrame or array) |
| on | Set of the objects when X is a model. (str) |
| second | A second axis per variable (time, another set): the panel becomes a heat strip with m columns. (dict of str to array of shape (n_objects, m)) |
| object_labels | Object names (default the DataFrame index). (sequence of str) |
| balance | Even split of panels around the goal. (bool; default True) |
| max_panels | Keep at most this many variables: those nearest the goal (by SRD), or the most variable ones without a goal. (int; default 40) |
| title | Figure title. (str) |
| figsize | Figure size in inches; the panels fill it, and titles and labels shrink to the panel size (at least 5 points, else not written). ((float, float)) |
| theme | Colour theme. ("default", "pe" or Theme) |
|  |
|  |
|  |
|  |

Returns matplotlib.figure.Figure.

#### component_order



```
component_order(X, goal=None, labels=None, *, balance=True)
```

Panel order of the goal-oriented component maps. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.component_order.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| X | The data. (DataFrame or array of shape (n_objects, n_variables)) |
| goal | Goal variable (name or column index). (str or int) |
| labels | Variable names for an array. (sequence of str) |
| balance | Split the variables evenly between the two sides (the goal stays in the centre); otherwise the sign of the projection decides. (bool; default True) |
|  |
|  |
|  |
|  |

Returns dict: order (column indices, left to right), names, goal (index or None), srd (normalised SRD to the goal per column), discordance (k x k), xy (angle-based coordinates, goal at the origin) and ...

#### small_multiples



```
small_multiples(models, relation=None, names=None, *, common=’own’, ncols=None, title=None,
    figsize=None, theme=None)
```

One relation over time: a panel per period with stable orders. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012); also used in chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008). Worked example: section [8.10](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2790008.10). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.small_multiples.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| models | One fitted model per period (for example from cocross.dynamic.fit_sequence). (list of CoCross or list of (Schema, dict)) |
| relation | Relation name, present in every period; default the first relation. (str) |
| names | Period names. (sequence of str) |
| common | Use every period’s own orders, or one period’s orders for all. ("own", "first", "last"; default "own") |
| ncols | Panels per row (default up to 6). (int) |
| title | Figure title. (str) |
| figsize | Figure size in inches; the panels fill it. ((float, float)) |
| theme | Colour theme. ("default", "pe" or Theme) |
|  |
|  |
|  |
|  |

Returns matplotlib.figure.Figure.

#### aggregated



```
aggregated(model, cells=None, relations=None, n_bins=30, *, ncols=None, title=None,
    figsize=None, theme=None)
```

Cell-summed blocks for large data: the density of every cell pair. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012); also used in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011), chapter [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015). Worked example: section [11.17](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-37900011.17), section [12.13](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-41500012.13). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.aggregated.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| model | Fitted model or schema with orders. (CoCross or (Schema, dict)) |
| cells | Cells per set. (Cells or dict) |
| relations | Relations to draw (default all). (sequence of str) |
| n_bins | Runs per set without cells. (int; default 30) |
| ncols | Panels per row (default up to 3). (int) |
| title | Figure title. (str) |
| figsize | Figure size in inches; the panels fill it, and titles and values shrink to the space (values are left out below 5 points). ((float, float)) |
| theme | Colour theme. ("default", "pe" or Theme) |
|  |
|  |
|  |
|  |

Returns matplotlib.figure.Figure.

#### to_html



```
to_html(model, path, cells=None, title=None, *, sets=None, max_elements=600,
    max_links=60000, theme=None)
```

Write a self-contained interactive HTML page of a co-ordered schema. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012). Worked example: section [12.13](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-41500012.13). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.to_html.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| model | Fitted model or schema with orders. (CoCross or (Schema, dict) or Schema) |
| path | File to write (.html). (str or Path) |
| cells | Cells outlined in every block (shown for the model orders). (Cells or dict) |
| title | Page title. (str) |
| sets | Sets to include and their order; default all. (sequence of str) |
| max_elements | Above this many elements in total, elements are merged into bins (labels then name the first and last element of a bin). (int; default 600) |
| max_links | Keep at most about this many links (the heaviest per relation). (int; default 60000) |
| theme | Colour theme. ("default", "pe" or Theme) |
|  |
|  |
|  |
|  |

Returns str: The path of the written file.

#### caption



```
caption(fig)
```

The explanatory note a view attached to its figure. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012); also used in chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001), chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002), chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003), chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004). Worked example: section [12.13](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-41500012.13). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.caption.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| fig | A figure returned by a view. (matplotlib.figure.Figure) |
|  |
|  |
|  |
|  |

Returns str: The note, or an empty string.

#### show_captions



```
show_captions(show=True)
```

Switch drawing the explanatory notes under the figures on or off. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.show_captions.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| show | Draw the note of every later view under its figure. (bool; default True) |
|  |
|  |
|  |
|  |

Returns bool: The previous setting (to restore it).

#### Theme



```
Theme(name, categorical, ink, muted, grid, paper, surface, brand, accent, seq, pos, neg,
    mid, font=(’DejaVu Sans’, ’Arial’, ’Helvetica’))
```

A set of colours used by every view. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.Theme.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| name | Name of the theme. (str) |
| categorical | Series colours, assigned in this fixed order. (tuple of str) |
| ink, muted, grid, paper, surface | Text, secondary text, hairlines, empty blocks and the background. (str) |
| brand | Frames, set names and the goal panel. (str) |
| accent | Highlights (pinned elements, cell outlines). (str) |
| seq | Sequential ramp from "nothing" to "much" (one hue). (tuple of str) |
| pos, neg, mid | Poles and neutral midpoint of the diverging (signed) ramp. (str) |
| font | Preferred sans-serif families. (tuple of str) |
|  |
|  |
|  |
|  |

Methods: colour.

#### get_theme



```
get_theme(theme=None)
```

Resolve a theme name (None, "default", "pe") or pass a Theme through. Explained in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.get_theme.html).

### D.15 cocross.datasets

Generators with planted structure and flagship instances.

#### make_star



```
make_star(n_centre=60, leaf_sizes=(30, 20, 25), n_blocks=4, density=0.6, noise=0.05,
    weights=’binary’, shuffle=True, random_state=None, names=None)
```

A star schema: one central set linked to several attribute sets. Explained in chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003); also used in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006), chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007), chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013). Worked example: section [6.8](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1870006.8), section [6.10](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-2060006.10). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_star.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| n_centre | Size of the central set. (int; default 60) |
| leaf_sizes | Sizes of the attribute sets (one relation each). (sequence of int; default (30, 20, 25)) |
| n_blocks | Number of planted blocks. (int; default 4) |
| density | Probability of a link inside a block. (float; default 0.6) |
| noise | Probability of a link outside the blocks. (float; default 0.05) |
| weights | Link weights. ("binary", "counts", "lognormal"; default "binary") |
| shuffle | Present the elements in a random order. (bool; default True) |
| random_state | Seed. (int) |
| names | Set names, the centre first; default "object", "attr1", ... (sequence of str) |
|  |
|  |
|  |
|  |

Returns schema; truth: labels, orders, cells, n_blocks, params.

#### make_chain



```
make_chain(sizes=(40, 50, 30, 40), n_blocks=4, density=0.6, noise=0.05, weights=’binary’,
    shuffle=True, random_state=None, names=None)
```

A chain schema A - B - C - ... with aligned blocks. Explained in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006); also used in chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003), chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004), chapter [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015). Worked example: section [4.11](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-990004.11), section [6.9](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1960006.9), section [15.14](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-49100015.14). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_chain.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| sizes | Set sizes along the chain. (sequence of int; default (40, 50, 30, 40)) |
| n_blocks | int; default 4 |
| density, noise | Link probabilities inside and outside the blocks. (float) |
| weights | "binary", "counts", "lognormal"; default "binary" |
| shuffle | bool; default True |
| random_state | int |
| names | Set names; default "A", "B", ... (sequence of str) |
|  |
|  |
|  |
|  |

Returns schema; truth.

#### make_cycle



```
make_cycle(sizes=(30, 40, 30, 40), n_blocks=4, density=0.6, noise=0.05, weights=’binary’,
    twist=False, shuffle=True, random_state=None, names=None)
```

A cyclic schema whose last relation links back to the first set. Explained in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006); also used in chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003). Worked example: section [6.9](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1960006.9). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cycle.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| sizes | At least three sets. (sequence of int; default (30, 40, 30, 40)) |
| n_blocks | int; default 4 |
| density, noise | float |
| weights | "binary", "counts", "lognormal"; default "binary" |
| twist | Reverse the block mapping of the closing relation. (bool; default False) |
| shuffle | bool; default True |
| random_state | int |
| names | sequence of str |
|  |
|  |
|  |
|  |

Returns schema; truth: Also "frustrated" (the value of twist).

#### make_dsm



```
make_dsm(n=40, n_blocks=4, density=0.5, noise=0.03, buses=2, symmetric=True,
    weights=’binary’, shuffle=True, random_state=None, name=’component’)
```

A design structure matrix (one-mode relation) with modules and buses. Explained in chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003); also used in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006). Worked example: section [6.10](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-2060006.10). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_dsm.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| n | Number of components, buses included. (int; default 40) |
| n_blocks | Number of modules. (int; default 4) |
| density, noise | Interface probabilities inside and outside the modules. (float) |
| buses | Number of bus components. (int; default 2) |
| symmetric | Undirected interfaces; otherwise directed (information flow). (bool; default True) |
| weights | "binary", "counts", "lognormal"; default "binary" |
| shuffle | bool; default True |
| random_state | int |
| name | Name of the set; the relation is name + "-" + name. (str; default "component") |
|  |
|  |
|  |
|  |

Returns schema; truth: Also "buses" (indices of the bus components).

#### make_signed



```
make_signed(n_rows=40, n_cols=30, n_blocks=3, density=0.5, noise=0.03, negative=0.6,
    one_mode=False, weights=’binary’, shuffle=True, random_state=None, names=(’row’, ’col’))
```

A signed relation: attraction inside the blocks, repulsion between opposite blocks. Explained in chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003); also used in chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_signed.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| n_rows, n_cols | Set sizes (n_cols is ignored when one_mode). (int) |
| n_blocks | int; default 3 |
| density, noise | Probabilities of positive links inside and of noise links outside the blocks; noise links get a random sign. (float) |
| negative | Probability of a negative link between opposite blocks, relative to density. (float; default 0.6) |
| one_mode | A symmetric one-mode relation (a QFD roof, SDG interactions). (bool; default False) |
| weights | Magnitudes of the links. ("binary", "counts", "lognormal"; default "binary") |
| shuffle | bool; default True |
| random_state | int |
| names | Set names; only the first is used when one_mode. ((str, str); default ("row", "col")) |
|  |
|  |
|  |
|  |

Returns schema; truth: Also "n_negative" (number of negative entries).

#### make_temporal



```
make_temporal(n_periods=5, n_rows=50, n_cols=30, n_blocks=4, drift=0.1, density=0.6,
    noise=0.05, weights=’binary’, shuffle=True, random_state=None, names=(’unit’,
    ’feature’))
```

A sequence of schemas whose row blocks drift over time. Explained in chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008). Worked example: section [8.10](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2790008.10). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_temporal.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| n_periods | int; default 5 |
| n_rows, n_cols | Set sizes. (int) |
| n_blocks | int; default 4 |
| drift | Share of rows that change block between consecutive periods. (float; default 0.1) |
| density, noise | float |
| weights | "binary", "counts", "lognormal"; default "binary" |
| shuffle | One random presentation order, the same in every period. (bool; default True) |
| random_state | int |
| names | (str, str); default ("unit", "feature") |
|  |
|  |
|  |
|  |

Returns schemas: One pair schema per period; truth: labels and orders are lists with one dict per period; moved lists the rows that changed block at every step.

#### make_overlapping



```
make_overlapping(n_rows=60, n_cols=40, n_blocks=4, overlap=0.25, density=0.7, noise=0.03,
    weights=’binary’, shuffle=True, random_state=None, names=(’row’, ’col’))
```

Overlapping blocks: neighbouring blocks share some rows and columns. Explained in chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003); also used in chapter [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_overlapping.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| n_rows, n_cols | int |
| n_blocks | int; default 4 |
| overlap | Overlap of consecutive blocks, as a share of the block size. (float; default 0.25) |
| density, noise | float |
| weights | "binary", "counts", "lognormal"; default "binary" |
| shuffle | bool; default True |
| random_state | int |
| names | (str, str); default ("row", "col") |
|  |
|  |
|  |
|  |

Returns schema; truth: blocks is a list of set: indices dicts (the format of cocross.io.from_blockclust); membership holds a boolean matrix (elements x blocks) per set; labels holds the first block of every element.

#### make_cell_formation



```
make_cell_formation(n_machines=20, n_parts=40, n_cells=4, voids=0.2, exceptional=0.04,
    n_operators=0, shuffle=True, random_state=None)
```

A machine-part incidence matrix for cell formation. Explained in chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013); also used in chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009), chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012). Worked example: section [9.11](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-3090009.11), section [12.13](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-41500012.13). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cell_formation.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| n_machines, n_parts | int |
| n_cells | int; default 4 |
| voids | Probability of a zero inside a cell. (float; default 0.2) |
| exceptional | Probability of a one outside the cells. (float; default 0.04) |
| n_operators | int; default 0 |
| shuffle | bool; default True |
| random_state | int |
|  |
|  |
|  |
|  |

Returns schema: Sets "machine", "part" (and "operator"); truth: Also "exceptional" (list of (machine, part) pairs), "n_voids" and "grouping_efficacy" of the planted cells, (e - e_out) / (e + e_void).

#### tool_assignment



```
tool_assignment(n_products=60, n_tools=120, n_machines=6, magazine=40, n_families=None,
    random_state=0)
```

Products, cutting tools and machines of a flexible manufacturing cell. Explained in chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007); also used in chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009), chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [9.12](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-3200009.12), section [14.10](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-45200014.10). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.tool_assignment.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| n_products | int; default 60 |
| n_tools | int; default 120 |
| n_machines | int; default 6 |
| magazine | Tool magazine capacity (pockets per machine). (int; default 40) |
| n_families | Number of product families; default round(n_products / 8). (int) |
| random_state | int; default 0 |
|  |
|  |
|  |
|  |

Returns schema: Chain product - tool - machine: relation "uses" (binary, product x tool, meta["capacity"] = magazine) and "fits" (binary, tool x machine, a context relation with coupling 0.1: the holders say where a ; truth: labels (family of products and tools, spindle type of machines; common tools get -1), orders, cells (products per family), tool_kind ("common", "kit", "special"), volumes, magazine, .

#### traceability_qfd



```
traceability_qfd(random_state=0, shuffle=True)
```

Systems-engineering traceability with a QFD house of quality. Explained in chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014); also used in chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007). Worked example: section [7.9](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2400007.9), section [14.11](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-45900014.11). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.traceability_qfd.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| random_state | Seed of the presentation order. (int; default 0) |
| shuffle | Present the elements of every set in a random order. (bool; default True) |
|  |
|  |
|  |
|  |

Returns schema: Sets requirement (weights = customer importance 1-5), characteristic, function, component, test;; truth: labels (subsystem of every element, -1 for the orphan test), orders (by subsystem), untested_requirements, untested_components, orphan_tests, importance, subsystems, params.

#### university_ranking



```
university_ranking(n_universities=60, n_periods=5, random_state=0, size_weights=False)
```

A synthetic bibliometric university ranking. Explained in chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008); also used in chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010), chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [10.13](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-35200010.13), section [14.12](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-46800014.12). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.university_ranking.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| n_universities | int; default 60 |
| n_periods | int; default 5 |
| random_state | int; default 0 |
| size_weights | Give the universities their publication counts as element weights. Off by default: size is already an indicator of the performance table, and as an element weight it would let a few large universities decide the order of the indicators. (bool; default False) |
|  |
|  |
|  |
|  |

Returns schema: The latest period: performance (university x indicator, indicator values rescaled to [0, 1] by their rank), profile (university x field, publication shares, context) and stakeholder weights (stakeholder ; truth: labels (profile of the universities, group of the indicators: 0 size, 1 impact, 2 collaboration, 3 openness), orders (universities by profile, then by impact;.

#### flavour_network_synthetic



```
flavour_network_synthetic(n_recipes=48, random_state=0)
```

Recipes, ingredients and flavour compounds: a teaching example. Explained in chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.flavour_network_synthetic.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| n_recipes | int; default 48 |
| random_state | int; default 0 |
|  |
|  |
|  |
|  |

Returns schema: Relations recipe-ingredient (binary) and ingredient-compound (binary); truth: labels (cuisine of recipes and ingredients), orders, cells, cuisines, params.

#### make_ocel_log



```
make_ocel_log(n_customers=12, n_orders=40, random_state=0)
```

A small synthetic object-centric event log in OCEL 2.0 JSON form. Explained in chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002); also used in chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_ocel_log.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| n_customers | int; default 12 |
| n_orders | int; default 40 |
| random_state | int; default 0 |
|  |
|  |
|  |
|  |

Returns log: objectTypes, eventTypes, objects and events in the OCEL 2.0 JSON layout (times as ISO strings); truth: segment of every customer, category of every item, variant of every order (dicts keyed by object id), params.

#### order_agreement



```
order_agreement(found, planted)
```

Agreement of two orders, direction-free: the absolute Kendall rank correlation of the positions. Explained in chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003); also used in chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005). Worked example: section [3.8](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-700003.8), section [5.7](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1400005.7), section [5.8](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1520005.8). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.order_agreement.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| found, planted | Orders (element indices, first to last). (ndarray of int) |
|  |
|  |
|  |
|  |

Returns float: In [0, 1]; 1 when one order is the other or its reversal.

#### block_contiguity



```
block_contiguity(order, labels)
```

How contiguous the planted blocks are along an order. Explained in chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003); also used in chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002), chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005), chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006), chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008). Worked example: section [2.8](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-400002.8), section [3.8](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-700003.8), section [5.7](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1400005.7). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| order | Element indices, first to last. (ndarray of int) |
| labels | Planted block label of every element. (ndarray of int) |
|  |
|  |
|  |
|  |

Returns float: In (0, 1].

#### davis_southern_women



```
davis_southern_women(shuffle=False, random_state=0)
```

Davis’ Southern Women: 18 women and the 14 social events they attended. Explained in chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001); also used in chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005). Worked example: section [1.10](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-160001.10), section [5.7](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1400005.7). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.davis_southern_women.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| shuffle | Present the women and the events in a random order. (bool; default False) |
| random_state | Seed of the shuffle. (int; default 0) |
|  |
|  |
|  |
|  |

Returns [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html): Sets "woman" (18) and "event" (14, "E1" to "E14"), relation "attends" (binary).

#### les_miserables



```
les_miserables(shuffle=False, random_state=0)
```

Co-appearance of the 77 characters of Victor Hugo’s *Les Misérables*. Explained in chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014); also used in chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.les_miserables.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| shuffle | Present the characters in a random order. (bool; default False) |
| random_state | Seed of the shuffle. (int; default 0) |
|  |
|  |
|  |
|  |

Returns [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html): Set "character" (77) and the symmetric one-mode relation "co-appearance" (254 pairs, zero diagonal). meta holds source and recorded_order.

#### product_knowledge_graph



```
product_knowledge_graph(as_triples=False)
```

A small product knowledge graph shipped as an RDF (Turtle) file. Explained in chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002); also used in chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008), chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [2.8](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-400002.8), section [8.9](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2690008.9). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.product_knowledge_graph.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| as_triples | Return the triples instead of the schema. (bool; default False) |
|  |
|  |
|  |
|  |

Returns Schema or list of (str, str, str): The schema has six sets and six relations; the volumes and unit costs are the element weights of Product and Component, the labels are the rdfs:label literals or the local names.

#### bipartite_pattern



```
bipartite_pattern(kind, n_rows=30, n_cols=40, *, k=4, noise=0.0, weights=’binary’,
    random_state=0, shuffle=True, density=None)
```

One table drawn from a classical kind of bipartite graph. Explained in chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003); also used in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004), chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005), chapter [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015). Worked example: section [3.8](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-700003.8), section [4.11](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-990004.11), section [5.8](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1520005.8). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.bipartite_pattern.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| kind | One of PATTERN_KINDS. (str) |
| n_rows, n_cols | Table size (robinson is n_rows x n_rows). (int; default 30, 40) |
| k | Number of groups (blocks, bicliques, checkerboard), or the band and neighbourhood scale (banded, staircase, robinson); also the number of label groups of the other kinds. (int; default 4) |
| noise | Every entry is flipped (link removed or added) with this probability (symmetric pairs together for robinson). (float; default 0.0) |
| weights | Link weights; links of the pattern are heavier than noise links, and for banded and robinson the weights also fall away from the diagonal. ("binary", "counts", "lognormal"; default "binary") |
| random_state | Seed. (int; default 0) |
| shuffle | Present rows and columns in a random order (the same one for robinson). (bool; default True) |
| density | Link probability where the kind has one (see above). (float) |
|  |
|  |
|  |
|  |

Returns matrix; truth: row_order and col_order (the planted orders, so matrix[np.ix_(row_order, col_order)] is the pattern), row_labels and col_labels (planted group of every row and column, as presented), the same as .

#### make_multipartite



```
make_multipartite(schema_spec, *, k=3, density=0.5, noise=0.05, random_state=0,
    shuffle=True, sizes=20, weights=’binary’)
```

Aligned blocks planted on any schema graph (a multipartite graph). Explained in chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003); also used in chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012). Worked example: section [3.8](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-700003.8). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_multipartite.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema_spec | The relations. Nodes of a networkx graph may carry a size and edges a name; a MultiGraph gives parallel relations. (list of (source, target) or (source, target, name), or networkx.Graph) |
| k | Number of planted blocks in every set. (int; default 3) |
| density, noise | Link probabilities inside and outside the blocks. (float; default 0.5, 0.05) |
| random_state | int; default 0 |
| shuffle | Present the elements in a random order. (bool; default True) |
| sizes | Size of every set (a dict may leave sets out: 20). (int or dict of str to int; default 20) |
| weights | "binary", "counts", "lognormal"; default "binary" |
|  |
|  |
|  |
|  |

Returns schema; truth: labels, orders, cells, n_blocks, edges and params as for the other generators.

#### supplier_timeline



```
supplier_timeline(n_periods=6, n_suppliers=24, n_parts=40, n_families=4, *, drift=0.05,
    break_period=None, n_switch=1, density=0.6, noise=0.04, weights=’counts’, shuffle=True,
    random_state=0, names=(’supplier’, ’part’))
```

Supplier x part tables over time: slow drift and one structural break. Explained in chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008); also used in chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013), chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [13.7](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-43300013.7). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.supplier_timeline.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| n_periods | int; default 6 |
| n_suppliers, n_parts | int; default 24, 40 |
| n_families | At least three, so that the switch skips a family. (int; default 4) |
| drift | Share of parts that change family between consecutive periods. (float; default 0.05) |
| break_period | Period of the switch (0-based, at least 1); default the middle, n_periods // 2. (int) |
| n_switch | Number of suppliers that switch. (int; default 1) |
| density, noise | Link probability inside a family, and the base probability outside: 2 * noise to a neighbouring family, noise / 4 further away. (float; default 0.6, 0.04) |
| weights | Delivery volumes; counts are deliveries per period. ("binary", "counts", "lognormal"; default "counts") |
| shuffle | One random presentation order, the same in every period. (bool; default True) |
| random_state | int; default 0 |
| names | (str, str); default ("supplier", "part") |
|  |
|  |
|  |
|  |

Returns schemas: One pair schema per period with the relation "supplies"; meta["period"] is its index; truth: labels and orders (lists with one dict per period), moved (parts that changed family at every step), break_period, switched (indices of the switching suppliers), from_family, to_family, .

### D.16 cocross.io

Reading and writing schemas: Excel, networkx, GraphML, OCEL 2.0, RDF triples, hatvis and blockclust.

#### from_excel_mdm



```
from_excel_mdm(path)
```

Read a schema from an Excel workbook. Explained in chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002); also used in chapter [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015). Worked example: section [2.9](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-510002.9). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_excel_mdm.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| path | An .xlsx file. (str or path-like) |
|  |
|  |
|  |
|  |

Returns [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html).

#### to_excel_mdm



```
to_excel_mdm(model_or_schema, path)
```

Write a schema (or a fitted model) to an Excel workbook. Explained in chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002); also used in chapter [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015). Worked example: section [2.9](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-510002.9). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_excel_mdm.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| model_or_schema | Schema or CoCross |
| path | Target .xlsx file. (str or path-like) |
|  |
|  |
|  |
|  |

Returns str: The path written.

#### from_networkx



```
from_networkx(G, type_attr=’type’, weight=’weight’, relation_attr=None, label_attr=’label’)
```

Build a schema from a typed graph. Explained in chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_networkx.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| G | networkx.Graph, DiGraph, MultiGraph or MultiDiGraph |
| type_attr | Node attribute naming the entity set. (str; default "type") |
| weight | Edge attribute with the link weight (1 when missing). Parallel edges of a multigraph are summed. (str; default "weight") |
| relation_attr | Edge attribute naming the relation. (str) |
| label_attr | Node attribute with the element label; the node itself when missing. (str; default "label") |
|  |
|  |
|  |
|  |

Returns [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html).

#### to_networkx



```
to_networkx(schema_or_model, include=’all’)
```

Convert a schema into a typed networkx graph. Explained in chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_networkx.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema_or_model | Schema or CoCross |
| include | "active" leaves out supplementary relations. ("all", "active"; default "all") |
|  |
|  |
|  |
|  |

Returns networkx.Graph or networkx.MultiGraph.

#### to_graphml



```
to_graphml(schema_or_model, path, include=’all’)
```

Write a schema (or a fitted model) as GraphML. Explained in chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_graphml.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema_or_model | Schema or CoCross |
| path | str or path-like |
| include | "all", "active"; default "all" |
|  |
|  |
|  |
|  |

Returns str: The path written.

#### from_ocel



```
from_ocel(obj, include_o2o=True, activity_set=’activity’, min_count=1)
```

Build a schema from an object-centric event log (OCEL 2.0 JSON). Explained in chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_ocel.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| obj | The parsed JSON, a JSON string, or a path to a .json file. (dict, str or path-like) |
| include_o2o | Add the object-to-object relationships. (bool; default True) |
| activity_set | Name of the set of event types. (str; default "activity") |
| min_count | Drop object pairs that share fewer events. (int; default 1) |
|  |
|  |
|  |
|  |

Returns [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html).

#### to_hatvis



```
to_hatvis(schema_or_model, edges=None, threshold=0.0)
```

The schema as a hypergraph incidence dictionary. Explained in chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_hatvis.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema_or_model | Schema or CoCross |
| edges | The set whose elements are the hyperedges; default the set with the most relations (the centre of a star). (str) |
| threshold | Minimum absolute link weight. (float; default 0.0) |
|  |
|  |
|  |
|  |

Returns dict of str to list of str.

#### from_blockclust



```
from_blockclust(blocks, set_sizes, weights=None, signed_negations=None, labels=None,
    hub=’block’, co_membership=True, negation_weight=0.5, schema=None)
```

Blocks of a multi-dimensional block clustering as a hub set. Explained in chapter [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015); also used in chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002), chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_blockclust.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| blocks | One entry per block: a dict mode: element indices or a sequence of index lists, one per mode (in the order of set_sizes). A block may leave out a mode. (sequence) |
| set_sizes | Size of every mode; a sequence names the modes "mode0", ... (dict of str to int, or sequence of int) |
| weights | Membership weight per block: a float (purity, -log p) or a dict mode: array with one weight per member (contribution). Default 1. (sequence) |
| signed_negations | Per block, a dict mode: indices of near-miss non-members; they get the weight -negation_weight times the block weight. (sequence) |
| labels | Element labels per mode. (dict of str to list of str) |
| hub | Name of the hub set. (str; default "block") |
| co_membership | Add the co-membership relations as context. (bool; default True) |
| negation_weight | Strength of the repulsion of near misses. (float; default 0.5) |
| schema | Add to this schema (which may already hold the data relations). (Schema) |
|  |
|  |
|  |
|  |

Returns [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html): Relations "block-<mode>" (signed when there are negations) and, optionally, "<mode> co-membership".

#### from_triples



```
from_triples(triples, *, type_predicate=’rdf:type’, literal_weights=None, min_links=1,
    label=None, prefixes=None, symmetric=())
```

Build a schema from (subject, predicate, object) triples. Explained in chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002); also used in chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [2.8](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-400002.8). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_triples.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| triples | (subject, predicate, object) triples, or four-tuples whose last item is a link weight (repeated links are then added up; without a weight a repeated triple counts once, as in RDF). A DataFrame gives the triples in its first three columns and optional weights in the fourth. (iterable of tuple, or pandas.DataFrame) |
| type_predicate | Predicate naming the class of a subject (Turtle’s a is the same). An element with several classes goes to the first one met. (str; default "rdf:type") |
| literal_weights | predicate: set name: numeric literals of the predicate become the weights of that set; a set name of None, or a plain list of predicates, gives the weights to the class of the subjects. Several values of one element are averaged; elements without a value get the mean of the set. (dict of str to str, or sequence of str) |
| min_links | Combinations with fewer links are dropped (listed in meta["rdf"]["dropped"]). (int; default 1) |
| label | Predicate whose literals label the elements (e.g. "rdfs:label"); by default, and for elements without such a literal, the label is the local name of the IRI (ex:CityBike gives "CityBike"). (str) |
| prefixes | Namespace of every prefix, e.g. "ex": "http://example.org/". (dict of str to str) |
| symmetric | Predicates whose one-mode relations are made symmetric (a link in either direction gives both entries). Predicates declared as owl:SymmetricProperty in the triples are symmetric too. (iterable of str) |
|  |
|  |
|  |
|  |

Returns [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html): Sets in the order their classes are first met ("Thing" last), elements in the order of their first type triple (untyped elements after them, in the order they are first met).

#### to_triples



```
to_triples(schema_or_model, prefix=’ex:’, *, labels=’auto’, element_weights=True,
    link_weights=False, positions=True)
```

Write a schema (or a fitted model) as (subject, predicate, object) triples. Explained in chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002); also used in chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014). Worked example: section [2.8](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-400002.8). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_triples.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| schema_or_model | Schema or CoCross |
| prefix | A prefix (ending with a colon) or a full namespace IRI for the new names. (str; default "ex:") |
| labels | Add rdfs:label literals with the element labels: always, never, or only where the label differs from the local name of the IRI. (bool or "auto"; default "auto") |
| element_weights | Add the element weights as literals. (bool; default True) |
| link_weights | Give every link triple a fourth item, its weight (signed values kept); from_triples reads four-tuples back. Without it only the presence of a link is written. (bool; default False) |
| positions | For a fitted model, add the position of every element. (bool; default True) |
|  |
|  |
|  |
|  |

Returns list of tuple of str: Type triples first (all elements, in input order), then literals, then links relation by relation. Terms are prefixed names or Turtle literals, ready for write_turtle.

#### from_rdf



```
from_rdf(path_or_graph, format=None, **kw)
```

Build a schema from an RDF file or an rdflib graph. Explained in chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002). Worked example: section [2.8](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-400002.8). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_rdf.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| path_or_graph | A file (or URL) to parse, or a graph. (str, path-like or rdflib.Graph) |
| format | rdflib format name ("turtle", "xml", "nt", ...); guessed from the file name when omitted. (str) |
| **kw | Passed to from_triples (type_predicate, literal_weights, min_links, label, prefixes, symmetric). |
|  |
|  |
|  |
|  |

Returns [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html).

#### read_turtle



```
read_turtle(source)
```

Read the triples of a plain Turtle document, without rdflib. Explained in chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002). Worked example: section [2.8](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-400002.8). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.read_turtle.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| source | A file name or the Turtle text itself. (str or path-like) |
|  |
|  |
|  |
|  |

Returns triples: Terms as written (prefixed names or <iri>, a as rdf:type), literals in N-Triples form ("12"^^xsd:integer for the number 12). Pass them to from_triples; prefixes: The declared prefixes (the empty prefix as "").

#### write_turtle



```
write_turtle(triples, path=None, prefixes=None)
```

Write triples as a Turtle document. Explained in chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002). Worked example: section [2.8](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-400002.8). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.write_turtle.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| triples | Terms as returned by to_triples or read_turtle; plain numbers are written as literals. (iterable of (subject, predicate, object)) |
| path | File to write. (str or path-like) |
| prefixes | Namespace of every prefix. (dict of str to str) |
|  |
|  |
|  |
|  |

Returns str: The Turtle text.

### D.17 cocross.seriate

Ordering a single table: classical seriation and one-table crossing minimisation.

#### SeriationResult



```
SeriationResult(row_order, col_order, crossings, crossing_ratio, method, time,
    history=<factory>, one_mode=False, info=<factory>, row_labels=None, col_labels=None)
```

Orders of one table found by seriate. Explained in chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.SeriationResult.html).

Attributes: row_order, col_order, [crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html), [crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html), method, time, history, one_mode, info, row_labels, col_labels.

Methods: apply.

#### seriate



```
seriate(matrix, method=’barycenter’, *, one_mode=None, weighting=None, signed=None,
    n_init=8, max_iter=50, random_state=None, **method_kw)
```

Order the rows and columns of one table. Explained in chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005); also used in chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001), chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004), chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006), chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007). Worked example: section [1.10](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-160001.10), section [4.10](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-890004.10), section [4.11](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-990004.11). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | Link weights; zero means no link. A DataFrame gives labels. (array-like, sparse matrix or pandas.DataFrame of shape (n_rows, n_cols)) |
| method | One of METHODS: "identity", "random" The input order and a random permutation (baselines). "degree" Rows and columns by decreasing weighted degree. (str; default "barycenter") |
| one_mode | Rows and columns are the same set and share one order. By default true exactly when the table is square and symmetric. (bool) |
| weighting | A transform of cocross.weights.transform_matrix ("log1p", "sqrt", "rank", "binary", "row", "col", "chi2", "residual") applied before ordering. The reported crossings are always those of the input table. (str) |
| signed | Use the mirror rule for negative links; by default true when the table has negative entries. (bool) |
| n_init | Starts of the multi-start methods (barycenter, median, greedy_insertion, bea and the starts of adjacent, sifting, exact, anneal). (int; default 8) |
| max_iter | Maximum number of sweeps or iterations. (int; default 50) |
| random_state | Seed of the random starts and moves. (int or None) |
| **method_kw | Method options: init (start: "spectral" for the joint normalised-Laplacian start of cocross.order.spectral_orders, "atkins" for the result of the spectral method, "identity", "random", "degree", another method name such as "ra", or a pair of orders), patience; |
|  |
|  |
|  |
|  |

Returns [SeriationResult](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.SeriationResult.html).

#### one_sided



```
one_sided(matrix, fixed_order, method=’barycenter’, *, side=’row’, weighting=None,
    signed=False, random_state=None, **method_kw)
```

Order one side of a table while the other side keeps a fixed order. Explained in chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005); also used in chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004), chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008). Worked example: section [4.10](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-890004.10), section [5.7](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1400005.7), section [5.8](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1520005.8). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.one_sided.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | Link weights. (array-like or sparse matrix of shape (n_rows, n_cols)) |
| fixed_order | Order of the fixed side (the columns when side="row"). (array of int) |
| method | "identity", "random", "degree", "barycenter" (weighted mean position of the neighbours), "median" (weighted median; (str; default "barycenter") |
| side | The free side. ("row", "col"; default "row") |
| weighting | Transform of cocross.weights.transform_matrix applied first. (str) |
| signed | Mirror rule for negative links. (bool; default False) |
| random_state | Seed (random and anneal). (int or None) |
| **method_kw | time_limit for exact; n_steps, window, t_ratio for anneal. |
|  |
|  |
|  |
|  |

Returns ndarray of int: Order of the free side.

#### compare



```
compare(matrix, methods=None, *, one_mode=None, n_repeats=3, random_state=0, weighting=None,
    signed=None)
```

Run several seriation methods on one table and tabulate their quality. Explained in chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005); also used in chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001), chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004), chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006), chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007). Worked example: section [1.10](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-160001.10), section [4.11](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-990004.11), section [5.7](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1400005.7). [Online reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.compare.html).



|  |
|---|
| Parameter | Meaning |
|  |
|  |
|  |  |
| matrix | The table. (array-like, sparse matrix or pandas.DataFrame) |
| methods | Method names (all of METHODS by default), or a dict from a row label to keyword arguments of seriate (including method), e.g. "barycenter (log1p)": "method": "barycenter", "weighting": "log1p". (list of str or dict) |
| one_mode | See seriate. (bool) |
| n_repeats | Runs per method with seeds random_state + r; deterministic methods (identity, degree, spectral, ra, roc, olo) run once. (int; default 3) |
| random_state | Base seed. (int or None; default 0) |
| weighting | Default weighting of every method (see seriate). (str) |
| signed | See seriate. (bool) |
|  |
|  |
|  |
|  |

Returns pandas.DataFrame: One row per method: crossings and ratio (mean over the runs; always counted on the input table), bond_energy (of the absolute input), morans_i, time_s (mean seconds), runs and note (why a ...
