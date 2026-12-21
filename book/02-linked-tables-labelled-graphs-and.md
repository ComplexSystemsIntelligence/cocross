# 2 Linked tables, labelled graphs and schemas

> Chapter 1 looked at tables as drawings. This chapter gives the vocabulary that the rest of the book uses for collections of such tables.

Source: https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html

## Chapter 2
Linked tables, labelled graphs and schemas

Chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001) looked at tables as drawings. This chapter gives the vocabulary that the rest of the book uses for collections of such tables. After reading it you will be able to move freely between a table and the graph it encodes, for two-mode and one-mode tables with weighted, signed and missing entries; to describe data as entity sets and relations and build a [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html) in code; to read typed graphs and RDF knowledge graphs as linked tables, including the rule that turns triples into tables; to recognise the shape of a schema graph and the role of each relation; and to bring data in from arrays, long tables, spreadsheets, graphs, event logs and Turtle files and to send the results out again.

A data set that deserves co-ordering rarely arrives as one table. A machine shop keeps a routing sheet, a list of operator qualifications and a tool catalogue; a manufacturer keeps bills of materials, supplier contracts and certificates; a bibliographic database keeps authors, papers, venues and keywords. Each of these sources is a table between two kinds of things, and the tables share their kinds: the machines of the routing sheet are the machines of the qualification list. Before any order can be computed, the analyst must say which kinds of things there are, which tables connect them, and what the entries of the tables mean. The description grows from one table to graphs with typed nodes and labelled edges, to knowledge graphs written in RDF, and finally to the schema graph that summarises a whole collection of tables.

### 2.1 From a table to a graph and back

A table with rows from one set and columns from another set is called two-mode, because it relates two kinds of things [[14](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@wasserman:1994)]. The running example of chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001) is such a table: six machines in the rows, seven parts in the columns, and a one wherever a part visits a machine. Its 42 squares hold 18 ones, a density of 0.43. Every one is a link between a machine and a part, and the whole table is therefore a bipartite graph: one node for every machine, one node for every part, and one edge for every link, with no edge between two machines or between two parts [[15](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@newman:2010)]. The matrix of link values W∈ℝnA×nB is the biadjacency matrix of this graph, and the graph is nothing but a list of the non-zero entries of W.

![Figure 2.1](https://complexsystemsintelligence.github.io/cocross/book/main_web10x.svg)

Figure 2.1. The running example of chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001)in three forms. The table (a) and the bipartite graph (b) hold the same 18 links; the graph is drawn with linked elements close together, as a force-directed layout would place them. The two-layer drawing (c) is the graph drawn with the rows on one line and the columns on another, in the recorded orders of the table.

The two views carry the same information but invite different questions, as fig. [2.1] shows. In the table (a) the eye looks for rows that resemble each other, and it finds them only when similar rows happen to be neighbours. The graph in panel (b) is drawn as a force-directed layout would draw it, with linked nodes pulled together and the others pushed apart; it shows the two machine groups as two clumps, the left one around machines M2, M4 and M6 and the right one around M1, M3 and M5, with part P6 between them. Yet the graph has no rows and no columns to read: a reader cannot say which part comes after P2, and a second run of the layout would place the nodes elsewhere. The two-layer drawing (c) is the compromise that this book uses throughout. It keeps the graph, edge for edge, but lines its nodes up in two orders, so that a good order of the table and a good drawing of the graph become the same thing: when the order of the table is right, the edges of the drawing run nearly parallel and cross rarely.

A table whose rows and columns are the same set is called one-mode. A design structure matrix, which records which component of a product exchanges energy, material or information with which other component [[16](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@steward:1981), [17](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@browning:2016)], is the classic example; a co-occurrence table of characters in a novel and an input–output table of industries are others. A one-mode table is the adjacency matrix of an ordinary graph. When the table is symmetric, as for components that share an interface, the graph is undirected; when it is not, as for one component that sends information to another, the graph is directed, and the entry in row i and column j says that i sends to j. In both cases the rows and the columns must be listed in the same order, because they are the same elements: a one-mode table is ordered by one order, not by two.

![Figure 2.2](https://complexsystemsintelligence.github.io/cocross/book/main_web11x.svg)

Figure 2.2. One-mode tables of five components. A symmetric table (a), such as shared interfaces, is an undirected graph; an asymmetric table (b), such as information sent from the row component to the column component, is a directed graph. The grey diagonal squares would hold self-links, which these tables do not have. Components C1, C2 and C3 of panel (b) form a directed cycle, a group that must be designed together.

Figure [2.2] pairs the two kinds of one-mode table with their graphs. In the symmetric table (a), the triangle of components C1, C2 and C3 is a block of ones in the upper left corner, and the chain from C3 to C5 is a band along the diagonal. In the asymmetric table (b) every arrow of the graph is one entry; the cycle C1 → C2 → C3 → C1 shows up as three entries that no order of the rows can bring all below the diagonal, which is how design structure matrices reveal coupled tasks [[16](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@steward:1981)]. The diagonal squares are drawn grey because an element normally has no link to itself; when it does, the entry is a weight on the element rather than a link.

#### 2.1.1 Link values: counts, signs and missing entries

The entries of a table need not be ones. Chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001) distinguished binary links, counts, intensities and signed links; here we see what each becomes in the graph. A count or an intensity is an edge weight, drawn as the width of the edge and as the shade of the square. A negative entry is a signed edge: it says that two elements repel rather than attract, as a conflict between a customer requirement and a design parameter, or a negative correlation between two indicators. A zero means that there is no link. A missing entry is different from a zero: it says that nobody knows whether there is a link, because the pair was not observed, the questionnaire item was skipped, or the measurement failed. In a table a missing entry is written NaN; in a graph it is a pair whose edge is unknown, and in the package it is recorded in the mask of the relation, which keeps the observed entries apart from the unobserved ones.

![Figure 2.3](https://complexsystemsintelligence.github.io/cocross/book/main_web12x.svg)

Figure 2.3. Link values in the two views. Counts and intensities become shades of the squares and widths of the edges; the negative entry becomes a dashed vermilion edge; the two missing entries, marked with a question mark, become dotted grey pairs whose link is unknown; zeros are simply absent from the graph.

Figure [2.3] puts the four kinds of entry side by side. The strongest link, from r3 to c4 with value four, is the darkest square of the table (a) and the widest edge of the graph (b); the negative entry between r2 and c3 is the only vermilion element; the missing entries between r1 and c4 and between r3 and c1 are grey in both views. The figure makes one point that is easy to forget in practice: replacing the question marks by zeros would claim that r1 and c4 are known not to be linked. For the crossing count the two are alike, since neither draws a link, but for the reading of the result they are not: an empty square inside a group is evidence of a missing link only if it is a true zero, and a gap made of unobserved pairs says nothing. Sections [7.4](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2240007.4) and [7.5](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2280007.5) treat signed and missing entries in detail.

#### 2.1.2 Parallel relations between the same two sets

Two tables may join the same two sets. A machine shop records which parts visit which machines and, separately, the set-up time that each part needs on each machine; a bibliographic database records which author wrote which paper and which author reviewed which paper. Such tables are parallel relations, and together they form a multiplex or multi-relational graph: one node set per side, but several kinds of edge between them. They are not merged into one table, because they measure different things in different units. They share, however, both orders, so a co-ordering method must find one machine order and one part order that serve both tables at once.

![Figure 2.4](https://complexsystemsintelligence.github.io/cocross/book/main_web13x.svg)

Figure 2.4. Parallel relations. The binary table of which machine processes which part and the table of set-up minutes join the same machines and parts (a). As a graph (b) every pair can carry two edges, a straight blue one for the first table and a curved orange one, as wide as the set-up time, for the second. Both tables are ordered by the same machine order and the same part order.

Figure [2.4] shows such a pair of tables. The set-up table has its non-zero entries exactly where the first table has ones, which is common, but its values differ: machine M2 needs thirty minutes to set up for part P3 and only ten for part P2. In the multiplex graph the two relations are distinguished by colour, and the reader sees at once which links are expensive. In a schema, parallel relations are simply two relations with the same source and target sets and different names; section [2.5] draws them as a double edge of the schema graph.

### 2.2 Entity sets and relations in code

The package describes linked tables with three notions. An entity set is a finite list of elements that receives one order: the machines, the parts, the components. A relation is a table between two entity sets, or within one set, together with what the analyst knows about it: its name, its role, its weight, whether it is signed, and which entries are observed. The schema is the collection of sets and relations. The running example becomes a schema in a few lines; the element weights are the machine capacities of chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001).

```
import numpy as np
from cocross import Schema

uses = np.array([[1, 0, 0, 0, 0, 1, 0],
                 [0, 1, 0, 1, 0, 0, 1],
                 [1, 0, 1, 0, 0, 1, 0],
                 [0, 1, 0, 0, 1, 1, 1],
                 [0, 0, 1, 0, 0, 1, 0],
                 [0, 1, 0, 1, 1, 0, 1]])
s = Schema()
s.add_set("machines", labels=[f"M{k}" for k in range(1, 7)],
          weights=[2, 1, 3, 1, 2, 1])          # shifts per day
s.add_set("parts", labels=[f"P{k}" for k in range(1, 8)])
r = s.add_relation("machines", "parts", uses, name="uses")
print(s)
print(r.source, r.target, r.matrix.shape, r.role, r.weight,
      r.signed, r.one_mode)
print(s.sets["machines"].n, s.sets["machines"].weights)
```

```
Schema(sets=[machines(6), parts(7)], relations=[uses[core]], kind=’pair’)
machines parts (6, 7) core 1.0 False False
6 [2. 1. 3. 1. 2. 1.]
```

The printed schema lists every set with its size and every relation with its role, and it names the shape of the schema graph, here a single pair of sets. The relation remembers its source set (the rows) and its target set (the columns), keeps the matrix as a sparse array, and is a core relation with weight one; it is not signed, because no entry is negative, and it is not one-mode, because its two sets differ. Declaring a set with add_set is optional: add_relation creates missing sets with the size of the matrix and default labels, and a pandas data frame gives the labels of the sets it creates.

Schema.add_relation(source, target, matrix, name=None, role="core", coupling=None, weight=1.0, signed=None, mask=None)

source, target: the row set and the column set; equal for a one-mode relation, whose matrix must be square. matrix: link values as a NumPy array, a SciPy sparse matrix or a data frame; NaN marks a missing entry. name: defaults to "source-target" and is made unique, so parallel relations need distinct names. role: "core", "context" or "supplementary" (section [2.6]). coupling: strength of a context relation in [0,1]. weight: importance of the relation in the objective. signed: defaults to true when the matrix has negative entries. mask: the observed entries, by default the non-missing ones. Returns the [Relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html). The companion add_set(name, labels=None, n=None, weights=None) declares a set with element labels and element weights and returns the [EntitySet](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.EntitySet.html).

Several relations around one set make a larger schema. The star schema of chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001) adds to the machine–part table a machine–operator table and a machine–tool table, so that the machines are shared by three relations; the methods neighbours and incident answer which sets and which relations touch a given set.

```
rng = np.random.default_rng(1)
s = Schema()
s.add_relation("machines", "parts", rng.random((6, 7)) < 0.4,
               name="uses")
s.add_relation("machines", "operators", rng.random((6, 4)) < 0.5,
               name="runs")
s.add_relation("machines", "tools", rng.random((6, 5)) < 0.5,
               name="needs")
print(s)
print(s.neighbours("machines"), s.kind())
print([r.name for r, other in s.incident("parts")])
```

```
Schema(sets=[machines(6), parts(7), operators(4), tools(5)], relations=[uses[core], runs[core], needs[core]], kind=’star’)
[’parts’, ’operators’, ’tools’] star
[’uses’]
```

![Figure 2.5](https://complexsystemsintelligence.github.io/cocross/book/figures/ch02_star_schema.png)

Figure 2.5. The schema graph of the star schema of the machine shop, drawn by the package. Every box is an entity set with its number of elements, every line a relation with its name. The machines are the centre of the star because all three tables share them.

The schema of this example is itself a graph, the one drawn by hand in fig. [1.12](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-12001r12), and the package draws it with viz.[schema_graph](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.schema_graph.html). In fig. [2.5] the four boxes are the entity sets, 22 elements in all, and the three lines are the relations, which hold 43 links between them in the running example. The picture says nothing about the content of the tables; it says which orders depend on which tables. Any change in the machine order affects all three tables, whereas a change in the tool order affects only the machine–tool table. Section [2.5] studies such schema graphs systematically.

### 2.3 Labelled and typed graphs

Many data sources do not store tables at all, but one large graph. A bibliographic database is a graph of authors, papers, venues and concepts; a product database is a graph of products, components, suppliers and standards. In such a graph every node carries a label, its name, and a type, the kind of thing it is; every edge carries a relation name that says what the link means. Graphs of this kind are called labelled, typed or heterogeneous graphs, and the data-mining literature calls them heterogeneous information networks [[18](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@sun:2009b)]. They are linked tables in disguise. Group the nodes by type and every type becomes an entity set; group the edges by relation name and the pair of types they join, and every group becomes a relation. When every edge joins nodes of two fixed types, the graph is a multipartite graph, whose parts are the types, and the small graph of types and relation names is what Sun and co-authors [[18](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@sun:2009b)] call its network schema.

![Figure 2.6](https://complexsystemsintelligence.github.io/cocross/book/main_web14x.svg)

Figure 2.6. A small bibliographic graph. In the free drawing (a) nodes have four types (circles for authors, squares for papers, diamonds for venues, hexagons for concepts) and edges four relation names, written on one edge of each kind. The typed view (b) lines the nodes up by type, which turns the graph into four tables, and the network schema (c) keeps only the types and the relation names; the citation relation joins papers to papers and is a loop.

Figure [2.6] follows one small graph through the three views. The free drawing (a) is how a graph database or a graph visualisation tool would show it: ten nodes, fourteen edges, colours for the relation names. The typed view (b) groups the nodes into four columns. Read between two neighbouring columns it is a table: the blue edges between authors and papers are the authorship table, the green and orange edges are the paper–venue and paper–concept tables, and the purple arcs beside the paper column are the one-mode citation table. The network schema (c) is the schema graph of these tables. It has a loop, because citations join papers to papers, and it is a star around the papers, because every relation touches them.

The package turns a schema into such a typed graph and back. Schema.to_multipartite returns a networkx graph [[19](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@hagberg:2008)] with one node per element, named "set:label", and node attributes set, label, index and subset; the last one is what networkx.multipartite_layout needs to draw the graph in layers. Every edge carries the name of its relation and its weight. In the other direction, io.[from_networkx](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_networkx.html) builds a schema from any graph whose nodes carry a type attribute, and io.[to_networkx](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_networkx.html) returns a graph with one node per element and one edge per link.

```
import running_example as rx
s = rx.chain_schema()     # operators - machines - parts - materials
G = s.to_multipartite()
print(G.number_of_nodes(), G.number_of_edges(), G.graph)
print(list(G.nodes(data=True))[0])
print(list(G.edges(data=True))[0])
```

```
20 37 {’sets’: [’machines’, ’parts’, ’operators’, ’materials’], ’kind’: ’chain’}


```

![Figure 2.7](https://complexsystemsintelligence.github.io/cocross/book/figures/ch02_typed_graph.png)

Figure 2.7. The chain schema of the running example (operators, machines, parts and materials) converted to a typed graph and drawn in layers with the multipartite layout of networkx. Node shapes give the set, edge colours the relation. The elements are in their recorded orders, so the drawing is still untidy: ordering the layers is the task of co-ordering.

Figure [2.7] draws this graph of 20 nodes and 37 edges in four layers. Each layer is an entity set in its recorded order, and the edges between neighbouring layers are the three tables of the chain: the green runs edges between operators and machines, the blue uses edges between machines and parts, and the orange madeof edges between parts and materials. The layered drawing is exactly the multi-layer drawing of chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001), and its many crossings are the reason for the rest of the book: they are what co-ordering removes.

### 2.4 RDF: knowledge graphs as linked tables

The Resource Description Framework (RDF) is the standard way of publishing labelled, typed graphs on the web and in enterprise knowledge graphs [[20](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@cyganiak:2014)]. An RDF graph is a set of triples (subject, predicate, object). The subject is a resource, identified by an IRI such as http://example.org/shop#CityBike; the predicate is a resource that names the relation, such as ex:hasComponent; the object is either another resource or a literal, a number or a string such as 12000 or "City bike". Prefixes abbreviate the IRIs: with ex: declared as http://example.org/shop#, the name ex:CityBike stands for the full IRI. The predicate rdf:type, written a in the Turtle syntax, states that a resource belongs to a class: ex:CityBike a ex:Product. Classes are what makes an RDF graph typed, and they are what turns it into linked tables.

A small example shows all the ingredients. The Turtle text below describes three products, three components and two suppliers of an invented manufacturer. Each product has an annual volume, a literal, and a list of components; each component is bought from one supplier. A semicolon repeats the subject and a comma repeats the subject and the predicate, so that the twelve lines hold 19 triples: 8 type triples, 3 literal triples and 8 links between resources.

```
@prefix ex: <http://example.org/shop#> .
ex:CityBike  a ex:Product ; ex:annualVolume 12000 ;
             ex:hasComponent ex:Frame, ex:Brake .
ex:CargoBike a ex:Product ; ex:annualVolume 2500 ;
             ex:hasComponent ex:Frame, ex:Motor .
ex:Scooter   a ex:Product ; ex:annualVolume 15000 ;
             ex:hasComponent ex:Motor .
ex:Frame a ex:Component ; ex:suppliedBy ex:AlpineFrames .
ex:Brake a ex:Component ; ex:suppliedBy ex:AlpineFrames .
ex:Motor a ex:Component ; ex:suppliedBy ex:VoltDrive .
ex:AlpineFrames a ex:Supplier .
ex:VoltDrive    a ex:Supplier .
```

![Figure 2.8](https://complexsystemsintelligence.github.io/cocross/book/main_web15x.svg)

Figure 2.8. The 19 triples of the Turtle example drawn as an RDF graph. Rounded boxes are resources, shaded boxes are classes, white boxes are literals, and every arrow is one triple from its subject to its object. The type triples (a) attach each resource to its class; the remaining triples (b) are drawn with the predicate written once above each group of arrows.

Figure [2.8] draws the 19 triples as a graph, split into two panels so that the arrows stay readable. The upper panel holds the type triples: every resource points with an a arrow to its class, and the three classes partition the resources into three groups. The lower panel holds the rest. The grey arrows end in literals, which are values and not nodes of the network; the blue ex:hasComponent arrows join products to components, and the green ex:suppliedBy arrows join components to suppliers. Every arrow between two resources in panel (b) starts in one class and ends in another, which is the property that makes the graph a collection of tables.

The conversion follows one rule, which io.[from_triples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_triples.html) implements. Every class becomes an entity set whose elements are the resources typed with it; resources without a type go to a set named Thing. Every combination of subject class, predicate and object class that occurs becomes a relation named after the predicate, with a one wherever a triple links two resources; when a predicate joins several pairs of classes, the relations are named "Class.predicate.Class". A predicate that links a class to itself gives a one-mode relation. Numeric literals of the predicates listed in literal_weights become element weights, and the literals of the label predicate, if one is named, become element labels. Triples that describe the vocabulary itself, such as rdfs:subClassOf, rdfs:domain or the declaration of properties, are skipped.

![Figure 2.9](https://complexsystemsintelligence.github.io/cocross/book/main_web16x.svg)

Figure 2.9. What the triples of fig. [2.8]become. The links give one table per pair of classes and predicate, and the volume literals become element weights of the products (a). The schema (b) has three entity sets and two relations.

Figure [2.9] shows the result of the rule on the example. The five hasComponent triples fill a three-by-three table of products and components, and the three suppliedBy triples fill a three-by-two table of components and suppliers; the volumes stand next to the product rows as element weights, so that the scooter, with fifteen thousand units a year, will pull harder on the orders than the cargo bike. The type triples have disappeared into the sets: they decided which rows and columns exist, but they are not links. The same conversion in code reads the Turtle text with the built-in reader io.[read_turtle](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.read_turtle.html), which returns the triples and the declared prefixes, and passes the triples to io.[from_triples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_triples.html).

```
from cocross import io
triples, prefixes = io.[read_turtle](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.read_turtle.html)(ttl)       # the Turtle text above
print(len(triples), triples[:3])
s = io.[from_triples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_triples.html)(triples, literal_weights=["ex:annualVolume"])
print(s)
print(s.relation("hasComponent").matrix.toarray())
print(s.sets["Product"].labels, s.sets["Product"].weights)
```

```
19 [(’ex:CityBike’, ’rdf:type’, ’ex:Product’), (’ex:CityBike’, ’ex:annualVolume’, ’"12000"^^xsd:integer’), (’ex:CityBike’, ’ex:hasComponent’, ’ex:Frame’)]
Schema(sets=[Product(3), Component(3), Supplier(2)], relations=[hasComponent[core], suppliedBy[core]], kind=’star’)
[[1. 1. 0.]
 [1. 0. 1.]
 [0. 0. 1.]]
[’CityBike’, ’CargoBike’, ’Scooter’] [12000.  2500. 15000.]
```

The schema has 3 sets and 2 relations, and the package calls its shape a star: a chain of three sets is a star whose centre is the middle set. The literal 12000 arrives typed as an integer, and the element labels are the local names of the IRIs, which the schema keeps in meta["rdf"] together with the full IRIs, so that nothing of the source is lost.

io.[from_triples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_triples.html)(triples, *, type_predicate="rdf:type", literal_weights=None, min_links=1, label=None, prefixes=None, symmetric=())

triples: tuples (subject, predicate, object) or (subject, predicate, object, weight), or a data frame with three or four columns; prefixed names, full IRIs, blank nodes and Turtle literals are understood. type_predicate: the predicate that assigns classes (a is accepted too). literal_weights: predicates whose numeric literals become element weights. min_links: drop class–predicate–class combinations with fewer links. label: a predicate whose literals become element labels, such as "rdfs:label". prefixes: extra prefix declarations. symmetric: predicates whose one-mode relation is made symmetric (also inferred from owl:SymmetricProperty). Returns a [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html); schema.meta["rdf"] keeps prefixes, IRIs, class and predicate IRIs and the dropped combinations. Related: io.[read_turtle](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.read_turtle.html)(source) returns (triples, prefixes) for a plain Turtle file or string; io.[from_rdf](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_rdf.html)(path_or_graph, format=None, **kw) reads any format that rdflib understands and passes the keywords on.

#### 2.4.1 A product knowledge graph

The package ships a larger knowledge graph of the same invented manufacturer, datasets.[product_knowledge_graph](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.product_knowledge_graph.html), with 250 triples in a Turtle file. The manufacturer makes four product families, bicycles, electric scooters, kitchen appliances and garden tools; products are built from components, components are made of materials and bought from suppliers, products comply with standards and are sold in markets, and some components can substitute for others. Most links stay inside a family, but a few cross it: the cargo bike uses the hub motor and the battery of the scooters, the commuter scooter uses the disc brake of the bicycles, and the leaf blower the power cord of the kitchen appliances. The function reads the file with the built-in reader, so it needs no extra package, and it turns the annual volumes and unit costs into element weights.

```
from cocross import CoCross, datasets
kg = datasets.[product_knowledge_graph](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.product_knowledge_graph.html)()
print(kg)
for r in kg.relations:
    print(f"{r.name:13s} {r.source:9s} -> {r.target:9s}",
          r.matrix.shape, r.matrix.nnz)
```

```
Schema(sets=[Product(14), Component(20), Material(8), Supplier(10), Standard(5), Market(6)], relations=[hasComponent[core], compliesWith[core], soldIn[core], madeOf[core], suppliedBy[core], substitutes[core]], kind=’tree’)
hasComponent  Product   -> Component (14, 20) 59
compliesWith  Product   -> Standard  (14, 5) 20
soldIn        Product   -> Market    (14, 6) 19
madeOf        Component -> Material  (20, 8) 20
suppliedBy    Component -> Supplier  (20, 10) 21
substitutes   Component -> Component (20, 20) 8
```

![Figure 2.10](https://complexsystemsintelligence.github.io/cocross/book/main_web17x.svg)

Figure 2.10. The schema graph of the product knowledge graph: six classes become six entity sets and six predicates six relations, with the number of links in brackets. Without the substitution loop the schema is a tree with two hubs, the products and the components.

The knowledge graph becomes a schema of 6 entity sets, 63 elements and 6 relations with 147 links. Figure [2.10] draws its schema graph. The products and the components are hubs, each with two further relations, and they are joined by the largest table, hasComponent; the substitution relation is a loop on the components. The package calls the shape a tree: one-mode relations are loops, which do not change the shape of the graph of sets.

![Figure 2.11](https://complexsystemsintelligence.github.io/cocross/book/figures/ch02_kg_heatmaps.png)

Figure 2.11. The product–component table of the knowledge graph in alphabetical order, as the rdflibroute returns it, and after co-ordering the whole schema. Labels are coloured by the product family recorded in the data set; grey components are shared by two families. Co-ordering lines the families up into blocks along the diagonal.

Ordering the knowledge graph makes its families visible. Read through rdflib with io.[from_rdf](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_rdf.html), the resources come sorted by IRI, which is alphabetical order, and in that order the product–component table of fig. [2.11] has 695 crossings and no visible structure: the blender sits next to the cargo bike, and the hub motor between the heating element and the mixing blade. After co-ordering all six relations at once, the same table has 185 crossings and a crossing ratio of 0.24, and the families appear as four blocks along the diagonal. The label colours, taken from the family membership recorded in the data set and not used by the method, confirm it: every family is contiguous in both orders, and the 2 shared components stand in the garden block, which the method placed between the families that share them: the battery pack is used by the scooters and the garden tools, the power cord by the garden tools and the kitchen appliances. The remaining crossings come from these bridges and from components such as the disc brake that serve two families.

![Figure 2.12](https://complexsystemsintelligence.github.io/cocross/book/figures/ch02_kg_multipartite.png)

Figure 2.12. The co-ordered knowledge graph as a three-layer drawing of products, components and suppliers. Every set is in the order found by co-ordering, node size follows the annual volume of a product; dots mark crossings, the numbers above the gaps count them, and the green arcs beside the component layer are substitution links.

The multipartite drawing of fig. [2.12] shows three of the six sets as layers: products, components and suppliers. Read from left to right it tells the supply story of each family. Each family uses its own block of components, and each block of components is bought from its own suppliers, with VoltDrive serving the motors, controllers and batteries of the scooters, the cargo bike and the garden tools, and CellPower as a second source of the shared battery pack. The product–component gap carries almost all the crossings, 185, because it is the densest table and holds the cross-family links; the supply gap carries only 3. The three relations that are not between neighbouring layers, standards, markets and materials, are drawn by the next view, and the worked example of section [2.8] draws markets and standards as layers of their own.

![Figure 2.13](https://complexsystemsintelligence.github.io/cocross/book/figures/ch02_kg_block.png)

Figure 2.13. The co-ordered knowledge graph as a block matrix. Every set appears on both axes in its found order; each relation fills its block and the transposed block, the substitution relation sits on the diagonal block of the components, and grey blocks hold no relation.

The block matrix of fig. [2.13] shows all six relations at once. Each set occupies a band of rows and the same band of columns, so every table appears twice, once as it is and once transposed; the empty grey blocks are pairs of sets without a relation. Because every set has one order, the families form a staircase in every block: the product–component block and the component–material and component–supplier blocks all descend from the upper left to the lower right. Chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003) explains how the pattern of filled blocks reflects the shape of the schema; here it is enough to see that one picture holds the whole knowledge graph and that its structure is readable only because all six relations share one order per set.

Results go back to RDF as easily as data came in. io.[to_triples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_triples.html) writes the type triples, the labels that differ from the local names, the element weights and every link, and, for a fitted model, one ex:position literal per element with its place in the found order; io.[write_turtle](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.write_turtle.html) groups the triples by subject and declares the prefixes. Because the schema remembers the IRIs it was read from, the round trip is exact, and the positions can be loaded into the original knowledge graph and queried like any other property.

```
model = CoCross(random_state=0).fit(kg)
triples = io.[to_triples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_triples.html)(model)
print(len(triples), triples[0], triples[2])
io.[write_turtle](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.write_turtle.html)(triples, "kg_ordered.ttl",
                prefixes=kg.meta["rdf"]["prefixes"])
```

```
313 (’ex:CityBike’, ’rdf:type’, ’ex:Product’) (’ex:CityBike’, ’ex:annualVolume’, ’"12000.0"^^xsd:double’)
```

### 2.5 The schema graph and its shapes

The examples so far suggest a general notion. The schema graphGS of a collection of linked tables has one node for every entity set and one edge for every relation; a one-mode relation is a loop, and parallel relations are parallel edges. The schema graph is small, a handful of nodes even when the tables hold thousands of elements, and it decides how the orders of the sets depend on each other. Its shape matters for the algorithm of chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006): on a pair or a star a sweep can visit every set in turn and reach a stable state quickly, on a chain the sweep runs back and forth, and on a cycle the orders can chase each other around the loop, which the algorithm damps.

![Figure 2.14](https://complexsystemsintelligence.github.io/cocross/book/main_web18x.svg)

Figure 2.14. Eight shapes of a schema graph. Circles are entity sets, lines are relations. A loop is a one-mode relation such as a design structure matrix, and a double edge marks two relations between the same sets. A general schema contains several cycles.

Figure [2.14] collects the shapes that occur in practice. A pair is a single table, the subject of classical seriation. A star has one central set and attribute tables around it; it is the shape of the machine shop seen from the machines, of a decision matrix seen from the alternatives, and of the 2016 algorithm [[1](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@pigler:2016)]. A chain links sets one after the other: requirements to functions to components to tests, or the houses of quality function deployment. A tree is a chain that branches, such as a bill of materials or an analytic hierarchy. A cycle closes a chain, and a general schema contains several cycles, as in the supermatrix of the analytic network process, where every cluster is linked to every other. A loop is a one-mode relation: a design structure matrix of components, an input–output table of industries, the roof of a house of quality. Parallel relations, finally, are two tables between the same sets, as in fig. [2.4].

The method Schema.kind names the shape of the active part of a schema, the relations that take part in the ordering. It looks only at the graph of distinct pairs of sets: loops and parallel edges do not change the shape, because they do not change which orders depend on which. Table [2.1] applies it to one schema of each shape in fig. [2.14], built with random tables.

Table 2.1. The shape reported by Schema.kindfor one schema of each shape of fig. [2.14]. Loops (one-mode relations) and parallel relations leave the shape of the remaining graph unchanged.

| drawn shape | sets | relations | one-mode | kind() |
|---|---|---|---|---|
| pair | 2 | 1 | 0 | pair |
| star | 4 | 3 | 0 | [star ](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.star.html) |
| chain | 4 | 3 | 0 | [chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.chain.html) |
| tree | 5 | 4 | 0 | tree |
| cycle | 3 | 3 | 0 | cycle |
| self-loop | 2 | 2 | 1 | pair |
| parallel | 2 | 2 | 0 | pair |
| general | 4 | 5 | 0 | general |

The table holds two lessons. A schema with a one-mode loop beside a pair is still a pair, and two parallel relations between the same sets are still a pair; the loop and the second relation change the objective, not the schedule. And the names are nested: a chain of three sets is reported as a star, because its middle set touches both others, and a star is a special tree. The algorithm of chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) uses the most specific name to choose its sweep schedule, and chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003) shows that each shape gives the structured block matrix of its tables a characteristic pattern.

### 2.6 Roles of relations

Not every table should influence the orders equally. The analyst who orders machines and parts to find manufacturing cells wants the routing table to decide, the operator table to refine the result, and the cost table merely to be shown next to the result. The package expresses this by a role for every relation. A core relation shapes the orders with its full weight. A context relation shapes them with a smaller weight, its coupling κ between zero and one, so that it refines the picture without dominating it. A supplementary relation does not shape the orders at all; it is drawn in the orders the other relations produced, as supplementary points are added to a correspondence analysis after the fact. An anchor, finally, is not a relation but a wish about one set: it pulls the set towards a given order, softly with a strength μ, or fixes it completely.

![Figure 2.15](https://complexsystemsintelligence.github.io/cocross/book/main_web19x.svg)

Figure 2.15. The roles of relations on one schema. The routing table is core and decides the orders; the operator table is a context relation whose pull is scaled by its coupling; the cost table is supplementary and is only drawn in the found orders; an anchor pulls the parts towards a wished order.

Figure [2.15] shows the four devices on one schema, with the line styles that the views of the package use: solid for core, dashed for context, dotted for supplementary. In code the role is an argument of add_relation, and the anchor a method of the schema:

```
rng = np.random.default_rng(2)
s = Schema()
s.add_relation("machines", "parts", rng.random((6, 7)) < 0.4,
               name="uses")
s.add_relation("machines", "operators", rng.random((6, 4)) < 0.5,
               name="runs", role="context", coupling=0.3)
s.add_relation("machines", "costs", rng.random((6, 3)),
               name="cost", role="supplementary")
s.anchor("parts", order=[6, 5, 4, 3, 2, 1, 0], strength=1.0)
print(s)
print([(r.name, r.role, r.strength) for r in s.relations])
```

```
Schema(sets=[machines(6), parts(7), operators(4), costs(3)], relations=[uses[core], runs[context], cost[supplementary]], kind=’star’)
[(’uses’, ’core’, 1.0), (’runs’, ’context’, 0.3), (’cost’, ’supplementary’, 0.0)]
```

The strength of a relation is the product of its weight and its coupling, and it is what the algorithm uses: the context relation pulls with strength 0.3 and the supplementary one with strength zero, so it does not count in the shape of the active schema either. A context relation with coupling 0.3 therefore acts like a core relation with weight 0.3; the difference lies in what the analyst states and in how the views draw it. Chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007) discusses relation weights and chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008) uses context relations, supplementary tables and anchors in full.

### 2.7 Getting data in and out

Data rarely arrive as matrices. A routing sheet, a bill of materials or a traceability database is a list of records, one link per line, and Schema.from_long turns such a long table into a relation. The two columns named in the call become the sets, with their labels sorted, and the value of a link is the number of its records or, with value=, the sum of a value column; repeated records of the same pair add up. Passing schema= adds the relation to an existing schema, so that several long tables build one schema.

```
import pandas as pd
routes = pd.DataFrame({
    "part":    ["P1", "P1", "P2", "P2", "P2", "P3", "P3", "P1"],
    "machine": ["M1", "M3", "M2", "M4", "M6", "M3", "M5", "M1"],
    "minutes": [12, 30, 8, 15, 20, 25, 10, 6]})
s = Schema.from_long(routes, source="part", target="machine",
                     value="minutes")
print(s)
print(s.relations[0].matrix.toarray())
```

```
Schema(sets=[part(3), machine(6)], relations=[part-machine[core]], kind=’pair’)
[[18.  0. 30.  0.  0.  0.]
 [ 0.  8.  0. 15.  0. 20.]
 [ 0.  0. 25.  0. 10.  0.]]
```

The two records of part P1 on machine M1, six and twelve minutes, became one link of eighteen minutes. When the data are already matrices, Schema.from_matrices takes a dictionary from pairs of set names to matrices and builds the whole schema in one call.

![Figure 2.16](https://complexsystemsintelligence.github.io/cocross/book/main_web20x.svg)

Figure 2.16. Ways in and out of the package. Every source on the left becomes a schema; a fitted model goes out again in the formats on the right, with every set in its found order.

Figure [2.16] summarises the routes, and table [2.2] names the functions. Engineers who work with multiple-domain matrices [[21](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@lindemann:2009), [22](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@danilovic:2007)] keep them in a spreadsheet with one sheet per matrix; io.[from_excel_mdm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_excel_mdm.html) reads such a workbook, with the set names in the sheet names, and io.[to_excel_mdm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_excel_mdm.html) writes a fitted model back with every matrix in its found orders, ready to be formatted and shared. Graphs with typed nodes enter through io.[from_networkx](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_networkx.html), and leave through io.[to_networkx](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_networkx.html) and io.[to_graphml](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_graphml.html), which graph tools such as Gephi or yEd open directly. Object-centric event logs, in which every event touches several objects of several types [[23](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@aalst:2019)], enter through io.[from_ocel](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_ocel.html); the overlapping blocks of the multi-block clustering of Kosztyán, Telcs and Abonyi [[2](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@kosztyan:2022)] enter through io.[from_blockclust](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_blockclust.html), which chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009) uses, and io.[to_hatvis](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_hatvis.html) exports a schema as a hypergraph.

Table 2.2. Formats that a schema is read from and written to.

| format | in | out |
|---|---|---|
| arrays, sparse matrices, data frames | Schema.add_relation, Schema.from_matrices | model.reordered() |
| long table of records | Schema.from_long | — |
| multiple-domain matrix workbook | io.[from_excel_mdm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_excel_mdm.html) | io.[to_excel_mdm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_excel_mdm.html) |
| networkx graph with node types | io.[from_networkx](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_networkx.html) | io.[to_networkx](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_networkx.html), Schema.to_multipartite |
| GraphML file | via networkx | io.[to_graphml](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_graphml.html) |
| object-centric event log (OCEL) | io.[from_ocel](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_ocel.html) | — |
| RDF triples, Turtle, other RDF syntaxes | io.[from_triples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_triples.html), io.[read_turtle](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.read_turtle.html), io.[from_rdf](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_rdf.html) | io.[to_triples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_triples.html), io.[write_turtle](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.write_turtle.html) |
| multi-block clustering result | io.[from_blockclust](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_blockclust.html) | — |
| hypergraph for hatvis | — | io.[to_hatvis](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_hatvis.html) |

![Figure 2.17](https://complexsystemsintelligence.github.io/cocross/book/figures/ch02_ocel_schema.png)

Figure 2.17. The schema graph of a generated object-centric event log of an online shop. Customers, orders, items and packages are object types, the activities form a further set, and every pair of types that occur in one event gives a relation; the loop links items to items.

An event log shows how quickly a schema becomes general. The generator datasets.[make_ocel_log](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_ocel_log.html) simulates the log of an online shop with 314 events on 191 objects of four types; io.[from_ocel](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_ocel.html) counts how often two objects, or an object and an activity, occur in the same event, and produces the schema of fig. [2.17] with 5 sets and 9 relations. Unlike the tidy star of the machine shop, this schema contains several cycles: orders are linked to customers and to items, items to packages, and the activities to every object type. The package handles such general schemas, and chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003) shows the event log again as a block matrix.

### 2.8 Worked example: from a Turtle file to a co-ordered knowledge graph

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch02a_knowledge_graph.ipynb)[This example in the gallery, with its notebook and script: `ch02a_knowledge_graph.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02a_knowledge_graph.html)

This example takes the product knowledge graph shipped with the package from its Turtle file to a co-ordered schema, and reads the result: which products form families, which components and suppliers belong to them, and which elements bridge two families. It uses the built-in Turtle reader, so no RDF library is needed; with rdflib installed, io.[from_rdf](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_rdf.html) gives the same schema from any RDF syntax.

The example is the script examples/book/ch02a_knowledge_graph.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02a_knowledge_graph.html) shows it with its outputs and offers it as a notebook.

#### 2.8.1 Reading the triples

The data set keeps the path of its Turtle file in meta; reading the file with io.[read_turtle](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.read_turtle.html) is what one would do with a file of one’s own. The reader returns the triples, each a tuple of three strings (subject, predicate, object), and the declared prefixes.

```
from collections import Counter

import numpy as np

from cocross import CoCross, datasets, io, viz
from cocross.datasets import block_contiguity

reference = datasets.[product_knowledge_graph](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.product_knowledge_graph.html)()
triples, prefixes = io.[read_turtle](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.read_turtle.html)(reference.meta["path"])
print(len(triples), "triples; prefixes:", sorted(prefixes))
predicates = Counter(p for _, p, _ in triples)
for p, n in predicates.most_common():
    print(f"  {p:18s} {n:3d}")
```

```
250 triples; prefixes: [’ex’, ’rdf’, ’rdfs’]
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

#### 2.8.2 Classes and literals

The type triples decide the entity sets. Counting the objects of rdf:type gives the classes and their sizes before any conversion; the numeric literals of ex:annualVolume and ex:unitCost will become element weights.

```
classes = Counter(o for _, p, o in triples if p == "rdf:type")
for c, n in classes.items():
    print(f"  {c:14s} {n:3d}")
volumes = [o for _, p, o in triples if p == "ex:annualVolume"]
print(len(volumes), "volume literals, e.g.", volumes[0])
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

#### 2.8.3 From triples to a schema

io.[from_triples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_triples.html) applies the rule of this chapter: classes become sets, every (class, predicate, class) combination a relation named after the predicate, and the listed literals element weights. rdfs:label literals become element labels where they exist.

```
kg = io.[from_triples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_triples.html)(
    triples,
    literal_weights=["ex:annualVolume", "ex:unitCost"],
    label="rdfs:label",
    prefixes=prefixes,
)
print(kg.kind(), {k: v.n for k, v in kg.sets.items()})
for r in kg.relations:
    print(f"  {r.name:13s} {r.source:9s} x {r.target:9s}", r.matrix.nnz)
same = all(
    kg.sets[k].labels == reference.sets[k].labels for k in kg.sets
)
print("same elements as the data set:", same)
```

```
tree {’Product’: 14, ’Component’: 20, ’Material’: 8, ’Supplier’: 10, ’Standard’: ...
  hasComponent  Product   x Component 59
  compliesWith  Product   x Standard  20
  soldIn        Product   x Market    19
  madeOf        Component x Material  20
  suppliedBy    Component x Supplier  21
  substitutes   Component x Component 8
same elements as the data set: True
```

#### 2.8.4 Co-ordering the whole graph

One call orders all six sets so that the six tables are drawn with few crossings together. The summary lists the crossings and the crossing ratio of every relation: zero means clean blocks, one means no better than a random order.

```
model = CoCross(random_state=0).fit(kg)
print(model.summary())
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

#### 2.8.5 A parameter study: different random starts

The estimator keeps the best of several starts, and the starts depend on random_state. A result worth reading should not hinge on it. The table fits the graph with six seeds and prints the objective, the total crossings and the contiguity of three families (1 means that every family of the set is one run in the order).

```
fam = reference.meta["families"]
names = reference.meta["family_names"]
print(
    f"{’seed’:>4s} {’objective’:>9s} {’crossings’:>9s}  contiguity P/C/S"
)
for seed in range(6):
    m = CoCross(random_state=seed).fit(kg)
    contig = [
        block_contiguity(m.orders_[k], fam[k])
        for k in ("Product", "Component", "Supplier")
    ]
    total = sum(m.crossings_.values())
    print(
        f"{seed:4d} {m.objective_:9.4f} {total:9.0f}  "
        + " ".join(f"{c:.2f}" for c in contig)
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

Five of the six seeds give the same orders, with every family in one block. The fourth reaches a slightly lower objective by splitting a component family: fewer crossings do not always mean cleaner families, a point that chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) and chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009) take up. The model fitted with seed 0 is read below.

#### 2.8.6 Reading the product order

The data set records the family of every element in its meta; the method never sees it. Printing the products in their found order with their families shows whether the families came out as blocks, and [block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html) measures it (1 means every family is one run).

```
order = model.orders_["Product"]
for i in order:
    print(
        f"  {kg.sets[’Product’].labels[i]:16s} {names[fam[’Product’][i]]}"
    )
print("contiguity:", block_contiguity(order, fam["Product"]))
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

#### 2.8.7 Components and suppliers

The same reading for the components shows the shared elements: they are marked with family -1 and should stand next to the families that use them. The supplier order follows the component order.

```
for set_name in ("Component", "Supplier"):
    o = model.orders_[set_name]
    print(set_name)
    for i in o:
        f = fam[set_name][i]
        tag = names[f] if f >= 0 else "SHARED"
        print(f"  {kg.sets[set_name].labels[i]:16s} {tag}")
    contig = block_contiguity(o, fam[set_name])
    print("  contiguity:", round(contig, 2))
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

#### 2.8.8 Which elements bridge families

A product that uses a component of another family is a bridge. The links of hasComponent whose two ends belong to different families list them; together with the shared components they cause most of the crossings that remain.

```
w = kg.relation("hasComponent").matrix.toarray()
for i, j in zip(*np.nonzero(w)):
    fp, fc = fam["Product"][i], fam["Component"][j]
    if fc >= 0 and fp != fc:
        print(
            f"  {kg.sets[’Product’].labels[i]} uses "
            f"{kg.sets[’Component’].labels[j]} ({names[fc]})"
        )
```

```
  CargoBike uses HubMotor (e-scooter)
  CommuterScooter uses DiscBrake (bicycle)
  SeatedScooter uses ComfortSaddle (bicycle)
```

#### 2.8.9 Markets and standards

The chapter drew products, components and suppliers as layers. The other side of the products is shown by a second multipartite drawing: markets, products and standards, each in its found order. Node size follows the annual volume of a product.

```
fig = viz.[multipartite](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.multipartite.html)(
    model,
    layers=["Market", "Product", "Standard"],
    title=" ",
    figsize=(4.9, 4.2),
)
for text in fig.axes[0].texts:  # keep only "N crossings" above the gaps
    if text.get_text().endswith("crossings"):
        text.set_text(text.get_text().split(": ")[-1])
```

![Figure 2.18](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch02a_1.png)

Figure 2.18. Markets, products and standards of the co-ordered knowledge graph as a three-layer drawing; the numbers above the gaps count the crossings of the sales and compliance tables.

#### 2.8.10 Writing the orders back to RDF

io.[to_triples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_triples.html) returns the graph with one ex:position literal per element; written with the original prefixes, the file can be loaded into the source knowledge graph and queried, for example to list the products in their found order.

```
out = io.[to_triples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_triples.html)(model)
pos = [t for t in out if t[1] == "ex:position"]
print(len(out), "triples, of which", len(pos), "positions")
text = io.[write_turtle](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.write_turtle.html)(out, prefixes=prefixes)
print("\n".join(text.splitlines()[5:9]))
```

```
313 triples, of which 63 positions
ex:CityBike a ex:Product ;
    ex:annualVolume "12000.0"^^xsd:double ;
    ex:position "0"^^xsd:integer ;
    ex:hasComponent ex:BikeFrame, ex:ChainSet, ex:DiscBrake, ex:ComfortSaddle ;
```

### 2.9 Worked example: long tables and a spreadsheet round trip

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch02b_long_tables.ipynb)[This example in the gallery, with its notebook and script: `ch02b_long_tables.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02b_long_tables.html)

Operational data usually arrive as long tables, one record per line: which part was routed to which machine and for how many minutes, which operator is qualified on which machine. This example builds a schema from such records with Schema.from_long, co-orders it, writes it to an Excel workbook with one sheet per matrix in the found orders, reads the workbook back, and checks that nothing was lost.

The example is the script examples/book/ch02b_long_tables.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02b_long_tables.html) shows it with its outputs and offers it as a notebook.

#### 2.9.1 Records of a small machine shop

A routing table with one line per operation and a qualification table with one line per operator and machine. The routings are generated from two planted groups of machines and parts so that the result can be checked; in practice they would come from pd.read_csv.

```
import pathlib
import tempfile

import numpy as np
import pandas as pd

from cocross import CoCross, Schema, io

rng = np.random.default_rng(7)
machines = [f"M{k:02d}" for k in range(1, 11)]
parts = [f"P{k:02d}" for k in range(1, 16)]
group_m = np.array([0] * 5 + [1] * 5)
group_p = np.array([0] * 8 + [1] * 7)
rows = 
for j, p in enumerate(parts):
    for i, m in enumerate(machines):
        same = group_m[i] == group_p[j]
        if rng.random() < (0.55 if same else 0.05):
            for _ in range(rng.integers(1, 3)):
                rows.append((p, m, int(rng.integers(5, 40))))
routes = pd.DataFrame(rows, columns=["part", "machine", "minutes"])
routes = routes.sample(frac=1.0, random_state=1)  # recorded order
print(routes.head())
print(len(routes), "operations")
```

```
   part machine  minutes
65  P15     M04       15
26  P07     M03       35
67  P15     M06       20
54  P12     M07       15
27  P07     M09       35
71 operations
```

#### 2.9.2 A long table becomes a relation

from_long uses the two named columns as sets, with the labels sorted, and sums the value column over repeated pairs. Without value it would count the records instead.

```
s = Schema.from_long(
    routes, source="part", target="machine", value="minutes"
)
r = s.relations[0]
print(s.kind(), {k: v.n for k, v in s.sets.items()})
print("links:", r.matrix.nnz, " total minutes:", r.matrix.sum())
print("first parts:", s.sets["part"].labels[:5])
```

```
pair {’part’: 15, ’machine’: 10}
links: 45  total minutes: 1590.0
first parts: [’P01’, ’P02’, ’P03’, ’P04’, ’P05’]
```

#### 2.9.3 Adding a second long table

schema= adds the qualification table to the same schema; the machines are shared because the column holds the same labels.

```
quals = 
for i, m in enumerate(machines):
    for o in range(4):
        if rng.random() < (
            0.8 if (o < 2) == (group_m[i] == 0) else 0.1
        ):
            quals.append((f"O{o + 1}", m))
qual = pd.DataFrame(quals, columns=["operator", "machine"])
s = Schema.from_long(
    qual, source="operator", target="machine", schema=s
)
print(s.kind(), [r.name for r in s.relations])
```

```
star [’part-machine’, ’operator-machine’]
```

#### 2.9.4 Counting records or summing values

The choice of the link value matters. The study fits the routing table alone with three link values: the number of records, the summed minutes, and a binary table, and prints the crossing ratio of each and whether the two machine groups come out as two runs.

```
variants = {
    "records": Schema.from_long(
        routes, source="part", target="machine"
    ),
    "minutes": Schema.from_long(
        routes, source="part", target="machine", value="minutes"
    ),
}
b = variants["records"].relations[0].matrix.copy()
b.data[:] = 1.0
binary = Schema()
binary.add_set("part", labels=variants["records"].sets["part"].labels)
binary.add_set(
    "machine", labels=variants["records"].sets["machine"].labels
)
binary.add_relation("part", "machine", b)
variants["binary"] = binary
print(f"{’link value’:>10s} {’ratio’:>6s} {’machine runs’:>13s}")
for name, sch in variants.items():
    m = CoCross(random_state=0).fit(sch)
    labels = sch.sets["machine"].labels
    g = [
        group_m[machines.index(labels[i])] for i in m.orders_["machine"]
    ]
    runs = 1 + int(np.sum(np.diff(g) != 0))
    ratio = list(m.crossing_ratios_.values())[0]
    print(f"{name:>10s} {ratio:6.3f} {runs:13d}")
```

```
link value  ratio  machine runs
   records  0.225             2
   minutes  0.217             2
    binary  0.243             2
```

#### 2.9.5 Co-ordering the two tables

All three link values of the study find the two machine groups as two runs. The summed minutes give the lowest crossing ratio, because long operations pull their machines and parts together most strongly, and the binary table, which treats a short visit like a long one, the highest. Both tables are now fitted together, so that one machine order serves the routings and the qualifications at once. The summary reports a lower ratio for the qualification table than for the routings: the operators follow the machine groups more closely than the parts do, because every operator is qualified mostly within one group.

```
model = CoCross(random_state=0).fit(s)
print(model.summary())
print("machines:", model.labels("machine"))
```

```
CoCross: schema star, objective 0.3776, sweeps 4
  part-machine                 core          crossings     113379.0  ratio 0.217
  operator-machine             core          crossings          7.0  ratio 0.161
machines: [’M02’, ’M05’, ’M03’, ’M01’, ’M04’, ’M08’, ’M09’, ’M06’, ’M10’, ’M07’]
```

#### 2.9.6 Writing the workbook

[to_excel_mdm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_excel_mdm.html) writes one sheet per relation, rows and columns in the found orders, so that the blocks are visible when the file is opened, and a few sheets whose names start with an underscore that describe the sets, the relations and the orders.

```
tmp = pathlib.Path(tempfile.mkdtemp())
path = io.[to_excel_mdm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_excel_mdm.html)(model, tmp / "shop.xlsx")
book = pd.read_excel(path, sheet_name=None, index_col=0)
print(list(book))
routing = book["part-machine"]
print(routing.shape)
print(routing.iloc[:6, :6])
```

```
[’_sets’, ’_relations’, ’part-machine’, ’operator-machine’, ’_orders’]

     M02  M05  M03  M01  M04  M08
P04   71   23    0    0    0    0
P08   48   30   28   20    0    0
P05    0    0   25   28    0    0
P06    0    0   28   41   35    0
P03    0    0   36   54   13   26
P07    0    0   53   42    0    0
```

#### 2.9.7 Reading it back

The workbook holds the routing matrix with machines and parts in their found orders, so the two blocks of minutes are visible as soon as the file is opened. [from_excel_mdm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_excel_mdm.html) rebuilds a schema from the workbook. The sets and links are the same; the elements now come in the found orders, which is what a colleague who receives the file sees.

```
back = io.[from_excel_mdm](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_excel_mdm.html)(path)
print(back.kind(), {k: v.n for k, v in back.sets.items()})
print("parts as read back:", back.sets["part"].labels[:6])
for r0 in s.relations:
    r1 = [
        x
        for x in back.relations
        if {x.source, x.target} == {r0.source, r0.target}
    ][0]
    print(r0.name, r0.matrix.sum(), r1.matrix.sum())
```

```
star {’part’: 15, ’machine’: 10, ’operator’: 4}
parts as read back: [’P04’, ’P08’, ’P05’, ’P06’, ’P03’, ’P07’]
part-machine 1590.0 1590.0
operator-machine 16.0 16.0
```

#### 2.9.8 What to do next

The reordered matrix of a relation is also available directly, for a report or a further analysis; chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009) turns the orders into cells.

```
w = model.reordered("part-machine")
print(w.shape)
print((w[:6, :5] > 0).astype(int))
```

```

[[1 1 0 0 0]
 [1 1 1 1 0]
 [0 0 1 1 0]
 [0 0 1 1 1]
 [0 0 1 1 1]
 [0 0 1 1 0]]
```

In a nutshell: Linked tables, labelled graphs and schemas

- A two-mode table is a bipartite graph and a one-mode table an ordinary graph, directed when the table is not symmetric; counts become edge widths, negative entries repelling edges, and missing entries are kept in a mask, apart from the zeros.
- An entity set receives one order; a relation is a table between two sets or within one set; parallel relations join the same two sets; the schema collects them, and Schema.add_set and add_relation build it.
- A labelled, typed graph becomes linked tables by grouping nodes by type and edges by relation name; its network schema is the schema graph.
- An RDF graph becomes a schema by one rule: classes become sets, every (class, predicate, class) combination a relation, numeric literals element weights (io.[from_triples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_triples.html), io.[read_turtle](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.read_turtle.html), io.[from_rdf](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_rdf.html)); io.[to_triples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_triples.html) writes orders back as positions.
- The schema graph is a pair, star, chain, tree, cycle or general graph, with loops and parallel edges; Schema.kind names it, and relations are core, context or supplementary, with anchors on sets.
- Data enter from arrays, long tables, MDM workbooks, networkx graphs, event logs, RDF and blockclust, and leave as workbooks, graphs, triples, hypergraphs and views.
