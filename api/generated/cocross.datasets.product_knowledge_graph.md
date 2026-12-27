> A small product knowledge graph shipped as an RDF (Turtle) file. A synthetic manufacturer makes four product families (bicycles, electric scooters, kitchen appliances, garden tools).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.product_knowledge_graph.html

# cocross.datasets.product_knowledge_graph

cocross.datasets.product_knowledge_graph(*as_triples=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/datasets.html#product_knowledge_graph)

A small product knowledge graph shipped as an RDF (Turtle) file.

A synthetic manufacturer makes four product families (bicycles, electric scooters, kitchen appliances, garden tools). The file `cocross/data/product_kg.ttl` (250 triples, prefixes `ex:`, `rdf:`, `rdfs:`) types every resource with one of the classes Product, Component, Material, Supplier, Standard and Market and links them with `ex:hasComponent` (Product-Component), `ex:madeOf` (Component-Material), `ex:suppliedBy` (Component-Supplier), `ex:compliesWith` (Product-Standard), `ex:soldIn` (Product-Market) and `ex:substitutes` (Component-Component, written in both directions, so a one-mode table). Products carry `ex:annualVolume` and components `ex:unitCost` as numeric literals; some resources have an `rdfs:label`. Most links stay inside a family and a few cross it, so a co-ordering shows the families as blocks with a few bridges. The file is read by the built-in Turtle reader ([`cocross.io.read_turtle()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.read_turtle.html#cocross.io.read_turtle)) and turned into a schema by [`cocross.io.from_triples()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_triples.html#cocross.io.from_triples); `rdflib` is not needed.

Parameters:

**as_triples**bool, default False

Return the triples instead of the schema.

Returns:

Schema or list of (str, str, str)

The schema has six sets and six relations; the volumes and unit costs are the element weights of Product and Component, the labels are the `rdfs:label` literals or the local names. `meta` holds `source`, `path` (of the Turtle file), `rdf` (see [`from_triples()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_triples.html#cocross.io.from_triples)), `families` (per set, the planted family of every element, -1 for elements shared by families) and `family_names`.

Examples

```
>>> s = product_knowledge_graph()
>>> [r.name for r in s.relations]
['hasComponent', 'compliesWith', 'soldIn', 'madeOf', 'suppliedBy', 'substitutes']
>>> len(product_knowledge_graph(as_triples=True))
250

```

In the book

Explained in [Chapter 2, Linked tables, labelled graphs and schemas](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html); also used in [Chapter 8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [From a Turtle file to a co-ordered knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02a_knowledge_graph.html#sphx-glr-auto-examples-book-ch02a-knowledge-graph-py), [Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html#sphx-glr-auto-examples-book-ch08a-context-anchor-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use product_knowledge_graph

!

[From a Turtle file to a co-ordered knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02a_knowledge_graph.html)

From a Turtle file to a co-ordered knowledge graph

!

[Roles, a supplementary test and a goal in a product knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html)

Roles, a supplementary test and a goal in a product knowledge graph
