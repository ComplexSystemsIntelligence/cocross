> This example takes the product knowledge graph shipped with the package from its Turtle file to a co-ordered schema, and reads the result: which products form families, which components and suppliers belong to them, and which…

Source: https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02a_knowledge_graph.html

# From a Turtle file to a co-ordered knowledge graph

This example takes the product knowledge graph shipped with the package from its Turtle file to a co-ordered schema, and reads the result: which products form families, which components and suppliers belong to them, and which elements bridge two families. It uses the built-in Turtle reader, so no RDF library is needed; with `rdflib` installed, `io.from_rdf` gives the same schema from any RDF syntax.

In the book

This page is a worked example of [Chapter 2 of the book](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html), *Linked tables, labelled graphs and schemas*, which gives the theory, the algorithms and the parameters behind it. The same code and output are printed in the chapter, in the [web edition](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#worked-ch02a) and in the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf). The chapter’s other worked example: [Long tables and a spreadsheet round trip](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02b_long_tables.html#sphx-glr-auto-examples-book-ch02b-long-tables-py). Every function used below links to its page in the API reference.

## Reading the triples

The data set keeps the path of its Turtle file in `meta`; reading the file with `io.read_turtle` is what one would do with a file of one’s own. The reader returns the triples, each a tuple of three strings (subject, predicate, object), and the declared prefixes.

```Python
from collections import [Counter](https://docs.python.org/3/library/collections.html#collections.Counter)

import numpy as np

from cocross import [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross), datasets, io, viz
from cocross.datasets import [block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)

[reference](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [datasets.product_knowledge_graph](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.product_knowledge_graph.html#cocross.datasets.product_knowledge_graph)()
[triples](https://docs.python.org/3/builtins/stdtypes.html#list), [prefixes](https://docs.python.org/3/builtins/stdtypes.html#dict) = [io.read_turtle](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.read_turtle.html#cocross.io.read_turtle)([reference.meta](https://docs.python.org/3/builtins/stdtypes.html#dict)["path"])
print(len([triples](https://docs.python.org/3/builtins/stdtypes.html#list)), "triples; prefixes:", sorted([prefixes](https://docs.python.org/3/builtins/stdtypes.html#dict)))
[predicates](https://docs.python.org/3/library/collections.html#collections.Counter) = [Counter](https://docs.python.org/3/library/collections.html#collections.Counter)([p](https://docs.python.org/3/builtins/stdtypes.html#str) for _, [p](https://docs.python.org/3/builtins/stdtypes.html#str), _ in [triples](https://docs.python.org/3/builtins/stdtypes.html#list))
for [p](https://docs.python.org/3/builtins/stdtypes.html#str), [n](https://docs.python.org/3/builtins/functions.html#int) in [predicates.most_common](https://docs.python.org/3/library/collections.html#collections.Counter.most_common)():
    print(f"  {[p](https://docs.python.org/3/builtins/stdtypes.html#str):18s} {[n](https://docs.python.org/3/builtins/functions.html#int):3d}")

```

```
250 triples; prefixes: ['ex', 'rdf', 'rdfs']
  rdf:type            63
  ex:hasComponent     59
  ex:suppliedBy       21
  ex:compliesWith     20
  ex:unitCost         20
  ex:madeOf           20
  ex:soldIn           19
  ex:annualVolume     14
  ex:substitutes       8
  rdfs:label           6

```

## Classes and literals

The type triples decide the entity sets. Counting the objects of `rdf:type` gives the classes and their sizes before any conversion; the numeric literals of `ex:annualVolume` and `ex:unitCost` will become element weights.

```Python
[classes](https://docs.python.org/3/library/collections.html#collections.Counter) = [Counter](https://docs.python.org/3/library/collections.html#collections.Counter)([o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) for _, [p](https://docs.python.org/3/builtins/stdtypes.html#str), [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) in [triples](https://docs.python.org/3/builtins/stdtypes.html#list) if [p](https://docs.python.org/3/builtins/stdtypes.html#str) == "rdf:type")
for [c](https://docs.python.org/3/builtins/stdtypes.html#str), [n](https://docs.python.org/3/builtins/functions.html#int) in [classes](https://docs.python.org/3/library/collections.html#collections.Counter).items():
    print(f"  {[c](https://docs.python.org/3/builtins/stdtypes.html#str):14s} {[n](https://docs.python.org/3/builtins/functions.html#int):3d}")
[volumes](https://docs.python.org/3/builtins/stdtypes.html#list) = [[o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) for _, [p](https://docs.python.org/3/builtins/stdtypes.html#str), [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) in [triples](https://docs.python.org/3/builtins/stdtypes.html#list) if [p](https://docs.python.org/3/builtins/stdtypes.html#str) == "ex:annualVolume"]
print(len([volumes](https://docs.python.org/3/builtins/stdtypes.html#list)), "volume literals, e.g.", [volumes](https://docs.python.org/3/builtins/stdtypes.html#list)[0])

```

```
  ex:Product      14
  ex:Component    20
  ex:Material      8
  ex:Supplier     10
  ex:Standard      5
  ex:Market        6
14 volume literals, e.g. "12000"^^xsd:integer

```

## From triples to a schema

`io.from_triples` applies the rule of [Chapter 2 of the book](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html): classes become sets, every (class, predicate, class) combination a relation named after the predicate, and the listed literals element weights. `rdfs:label` literals become element labels where they exist.

```Python
[kg](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) = [io.from_triples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_triples.html#cocross.io.from_triples)(
    [triples](https://docs.python.org/3/builtins/stdtypes.html#list),
    literal_weights=["ex:annualVolume", "ex:unitCost"],
    label="rdfs:label",
    [prefixes](https://docs.python.org/3/builtins/stdtypes.html#dict)=[prefixes](https://docs.python.org/3/builtins/stdtypes.html#dict),
)
print([kg.kind](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.kind)(), {k: v.n for k, v in [kg.sets](https://docs.python.org/3/builtins/stdtypes.html#dict).items()})
for [r](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation) in [kg.relations](https://docs.python.org/3/builtins/stdtypes.html#list):
    print(f"  {[r.name](https://docs.python.org/3/builtins/stdtypes.html#str):13s} {[r.source](https://docs.python.org/3/builtins/stdtypes.html#str):9s} x {[r.target](https://docs.python.org/3/builtins/stdtypes.html#str):9s}", [r.matrix.nnz](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.nnz.html#scipy.sparse.csr_matrix.nnz))
[same](https://docs.python.org/3/builtins/functions.html#bool) = all(
    [kg.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)[k].labels == [reference.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)[k].labels for k in [kg.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)
)
print("same elements as the data set:", [same](https://docs.python.org/3/builtins/functions.html#bool))

```

```
tree {'Product': 14, 'Component': 20, 'Material': 8, 'Supplier': 10, 'Standard': 5, 'Market': 6}
  hasComponent  Product   x Component 59
  compliesWith  Product   x Standard  20
  soldIn        Product   x Market    19
  madeOf        Component x Material  20
  suppliedBy    Component x Supplier  21
  substitutes   Component x Component 8
same elements as the data set: True

```

## Co-ordering the whole graph

One call orders all six sets so that the six tables are drawn with few crossings together. The summary lists the crossings and the crossing ratio of every relation: zero means clean blocks, one means no better than a random order.

```Python
[model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=0).fit([kg](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
print([model.summary](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross.summary)())

```

```
CoCross: schema tree, objective 1.5874, sweeps 4
  hasComponent                 core          crossings        185.0  ratio 0.241
  compliesWith                 core          crossings          7.0  ratio 0.093
  soldIn                       core          crossings          2.0  ratio 0.029
  madeOf                       core          crossings          2.0  ratio 0.024
  suppliedBy                   core          crossings          3.0  ratio 0.031
  substitutes                  core          crossings          4.0  ratio 0.286

```

## A parameter study: different random starts

The estimator keeps the best of several starts, and the starts depend on `random_state`. A result worth reading should not hinge on it. The table fits the graph with six seeds and prints the objective, the total crossings and the contiguity of three families (1 means that every family of the set is one run in the order).

```Python
[fam](https://docs.python.org/3/builtins/stdtypes.html#dict) = [reference.meta](https://docs.python.org/3/builtins/stdtypes.html#dict)["families"]
[names](https://docs.python.org/3/builtins/stdtypes.html#list) = [reference.meta](https://docs.python.org/3/builtins/stdtypes.html#dict)["family_names"]
print(
    f"{'seed':>4s} {'objective':>9s} {'crossings':>9s}  contiguity P/C/S"
)
for [seed](https://docs.python.org/3/builtins/functions.html#int) in range(6):
    [m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross) = [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross)(random_state=[seed](https://docs.python.org/3/builtins/functions.html#int)).fit([kg](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema))
    [contig](https://docs.python.org/3/builtins/functions.html#float) = [
        [block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)([m.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)[k], [fam](https://docs.python.org/3/builtins/stdtypes.html#dict)[k])
        for k in ("Product", "Component", "Supplier")
    ]
    [total](https://docs.python.org/3/builtins/functions.html#float) = sum([m](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross).crossings_.values())
    print(
        f"{[seed](https://docs.python.org/3/builtins/functions.html#int):4d} {[m.objective_](https://docs.python.org/3/builtins/functions.html#float):9.4f} {[total](https://docs.python.org/3/builtins/functions.html#float):9.0f}  "
        + " ".join(f"{[c](https://docs.python.org/3/builtins/stdtypes.html#str):.2f}" for [c](https://docs.python.org/3/builtins/stdtypes.html#str) in [contig](https://docs.python.org/3/builtins/functions.html#float))
    )

```

```
seed objective crossings  contiguity P/C/S
   0    1.5874       203  1.00 1.00 1.00
   1    1.5874       203  1.00 1.00 1.00
   2    1.5874       203  1.00 1.00 1.00
   3    1.5705       203  1.00 0.60 0.75
   4    1.5874       203  1.00 1.00 1.00
   5    1.5874       203  1.00 1.00 1.00

```

Five of the six seeds give the same orders, with every family in one block. The fourth reaches a slightly lower objective by splitting a component family: fewer crossings do not always mean cleaner families, a point that [Chapter 6 of the book](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html) and [Chapter 9 of the book](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html) take up. The model fitted with seed 0 is read below.

## Reading the product order

The data set records the family of every element in its `meta`; the method never sees it. Printing the products in their found order with their families shows whether the families came out as blocks, and `block_contiguity` measures it (1 means every family is one run).

```Python
[order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)["Product"]
for [i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64) in [order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray):
    print(
        f"  {[kg.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)['Product'].labels[[i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)]:16s} {[names](https://docs.python.org/3/builtins/stdtypes.html#list)[[fam](https://docs.python.org/3/builtins/stdtypes.html#dict)['Product'][[i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)]]}"
    )
print("contiguity:", [block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)([order](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [fam](https://docs.python.org/3/builtins/stdtypes.html#dict)["Product"]))

```

```
  CityBike         bicycle
  TrekkingBike     bicycle
  FoldingBike      bicycle
  CargoBike        bicycle
  CommuterScooter  e-scooter
  SeatedScooter    e-scooter
  KickScooter      e-scooter
  Lawnmower        garden
  HedgeTrimmer     garden
  LeafBlower       garden
  CoffeeMaker      kitchen
  Kettle           kitchen
  Toaster          kitchen
  Blender          kitchen
contiguity: 1.0

```

## Components and suppliers

The same reading for the components shows the shared elements: they are marked with family -1 and should stand next to the families that use them. The supplier order follows the component order.

```Python
for [set_name](https://docs.python.org/3/builtins/stdtypes.html#str) in ("Component", "Supplier"):
    [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [model.orders_](https://docs.python.org/3/builtins/stdtypes.html#dict)[[set_name](https://docs.python.org/3/builtins/stdtypes.html#str)]
    print([set_name](https://docs.python.org/3/builtins/stdtypes.html#str))
    for [i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64) in [o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray):
        [f](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64) = [fam](https://docs.python.org/3/builtins/stdtypes.html#dict)[[set_name](https://docs.python.org/3/builtins/stdtypes.html#str)][[i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)]
        [tag](https://docs.python.org/3/builtins/stdtypes.html#str) = [names](https://docs.python.org/3/builtins/stdtypes.html#list)[[f](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)] if [f](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64) >= 0 else "SHARED"
        print(f"  {[kg.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)[[set_name](https://docs.python.org/3/builtins/stdtypes.html#str)].labels[[i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)]:16s} {[tag](https://docs.python.org/3/builtins/stdtypes.html#str)}")
    [contig](https://docs.python.org/3/builtins/functions.html#float) = [block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html#cocross.datasets.block_contiguity)([o](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), [fam](https://docs.python.org/3/builtins/stdtypes.html#dict)[[set_name](https://docs.python.org/3/builtins/stdtypes.html#str)])
    print("  contiguity:", round([contig](https://docs.python.org/3/builtins/functions.html#float), 2))

```

```
Component
  SportSaddle      bicycle
  ComfortSaddle    bicycle
  SuspensionFork   bicycle
  ChainSet         bicycle
  BikeFrame        bicycle
  DiscBrake        bicycle
  FoldingStem      e-scooter
  ScooterDeck      e-scooter
  MotorController  e-scooter
  HubMotor         e-scooter
  BrushlessMotor   garden
  BatteryPack      SHARED
  PowerCord        SHARED
  PolymerHousing   garden
  CuttingBlade     garden
  SteelHousing     kitchen
  HeatingElement   kitchen
  Thermostat       kitchen
  MixingBlade      kitchen
  GlassJug         kitchen
  contiguity: 1.0
Supplier
  SaddleCo         bicycle
  AlpineFrames     bicycle
  ChainWorks       bicycle
  UrbanDeck        e-scooter
  VoltDrive        e-scooter
  CellPower        SHARED
  PolyMould        garden
  SteelForm        kitchen
  HeatTech         kitchen
  ClearGlass       kitchen
  contiguity: 1.0

```

## Which elements bridge families

A product that uses a component of another family is a bridge. The links of `hasComponent` whose two ends belong to different families list them; together with the shared components they cause most of the crossings that remain.

```Python
[w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray) = [kg.relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema.relation)("hasComponent").matrix.toarray()
for [i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64), [j](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64) in zip(*[np.nonzero](https://numpy.org/doc/stable/reference/generated/numpy.nonzero.html#numpy.nonzero)([w](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray))):
    [fp](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64), [fc](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64) = [fam](https://docs.python.org/3/builtins/stdtypes.html#dict)["Product"][[i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)], [fam](https://docs.python.org/3/builtins/stdtypes.html#dict)["Component"][[j](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)]
    if [fc](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64) >= 0 and [fp](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64) != [fc](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64):
        print(
            f"  {[kg.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)['Product'].labels[[i](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)]} uses "
            f"{[kg.sets](https://docs.python.org/3/builtins/stdtypes.html#dict)['Component'].labels[[j](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)]} ({[names](https://docs.python.org/3/builtins/stdtypes.html#list)[[fc](https://numpy.org/doc/stable/reference/arrays.scalars.html#numpy.int64)]})"
        )

```

```
CargoBike uses HubMotor (e-scooter)
CommuterScooter uses DiscBrake (bicycle)
SeatedScooter uses ComfortSaddle (bicycle)

```

## Markets and standards

The chapter drew products, components and suppliers as layers. The other side of the products is shown by a second multipartite drawing: markets, products and standards, each in its found order. Node size follows the annual volume of a product.

Markets, products and standards of the co-ordered knowledge graph as a three-layer drawing; the numbers above the gaps count the crossings of the sales and compliance tables.

```Python
[fig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.html#matplotlib.figure.Figure) = [viz.multipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.multipartite.html#cocross.viz.multipartite)(
    [model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross),
    layers=["Market", "Product", "Standard"],
    title=" ",
    figsize=(4.9, 4.2),
)
for [text](https://docs.python.org/3/builtins/stdtypes.html#str) in [fig.axes](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.axes.html#matplotlib.figure.Figure.axes)[0].texts:  # keep only "N crossings" above the gaps
    if [text.get_text](https://docs.python.org/3/builtins/stdtypes.html#str)().endswith("crossings"):
        [text.set_text](https://docs.python.org/3/builtins/stdtypes.html#str)([text.get_text](https://docs.python.org/3/builtins/stdtypes.html#str)().split(": ")[-1])

```

![ch02a knowledge graph](https://complexsystemsintelligence.github.io/cocross/_images/sphx_glr_ch02a_knowledge_graph_001.png)

## Writing the orders back to RDF

`io.to_triples` returns the graph with one `ex:position` literal per element; written with the original prefixes, the file can be loaded into the source knowledge graph and queried, for example to list the products in their found order.

```Python
[out](https://docs.python.org/3/builtins/stdtypes.html#list) = [io.to_triples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_triples.html#cocross.io.to_triples)([model](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html#cocross.estimator.CoCross))
[pos](https://docs.python.org/3/builtins/stdtypes.html#list) = [t for t in [out](https://docs.python.org/3/builtins/stdtypes.html#list) if t[1] == "ex:position"]
print(len([out](https://docs.python.org/3/builtins/stdtypes.html#list)), "triples, of which", len([pos](https://docs.python.org/3/builtins/stdtypes.html#list)), "positions")
[text](https://docs.python.org/3/builtins/stdtypes.html#str) = [io.write_turtle](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.write_turtle.html#cocross.io.write_turtle)([out](https://docs.python.org/3/builtins/stdtypes.html#list), [prefixes](https://docs.python.org/3/builtins/stdtypes.html#dict)=[prefixes](https://docs.python.org/3/builtins/stdtypes.html#dict))
print("\n".join([text](https://docs.python.org/3/builtins/stdtypes.html#str).splitlines()[5:9]))

```

```
313 triples, of which 63 positions
ex:CityBike a ex:Product ;
    ex:annualVolume "12000.0"^^xsd:double ;
    ex:position "0"^^xsd:integer ;
    ex:hasComponent ex:BikeFrame, ex:ChainSet, ex:DiscBrake, ex:ComfortSaddle ;

```

**Total running time of the script:** (0 minutes 3.092 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
