> Reading and writing schemas: Excel, networkx, GraphML, OCEL 2.0, RDF triples, hatvis and blockclust. The functions convert between a Schema and the formats in which linked tables usually arrive or are passed on:

Source: https://complexsystemsintelligence.github.io/cocross/api/io.html

# Input and output

Reading and writing schemas: Excel, networkx, GraphML, OCEL 2.0, RDF triples, hatvis and blockclust.

The functions convert between a `Schema` and the formats in which linked tables usually arrive or are passed on:

- [`from_excel_mdm()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_excel_mdm.html#cocross.io.from_excel_mdm) / [`to_excel_mdm()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_excel_mdm.html#cocross.io.to_excel_mdm) - a workbook with one sheet per relation (a multi-domain matrix, MDM), the way engineers keep DSMs and QFD houses; `openpyxl` is needed;

- [`from_networkx()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_networkx.html#cocross.io.from_networkx) / [`to_networkx()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_networkx.html#cocross.io.to_networkx) / [`to_graphml()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_graphml.html#cocross.io.to_graphml) - typed graphs, where the node type names the entity set;

- [`from_ocel()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_ocel.html#cocross.io.from_ocel) - object-centric event logs (a subset of OCEL 2.0 JSON);

- [`from_triples()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_triples.html#cocross.io.from_triples) / [`to_triples()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_triples.html#cocross.io.to_triples) / [`from_rdf()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_rdf.html#cocross.io.from_rdf) - labelled graphs given as (subject, predicate, object) triples: classes become entity sets and every (class, predicate, class) combination a relation; [`read_turtle()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.read_turtle.html#cocross.io.read_turtle) and [`write_turtle()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.write_turtle.html#cocross.io.write_turtle) read and write a plain subset of Turtle without `rdflib` ([`from_rdf()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_rdf.html#cocross.io.from_rdf) needs it);

- [`to_hatvis()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_hatvis.html#cocross.io.to_hatvis) - the incidence dictionary of a hypergraph;

- [`from_blockclust()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_blockclust.html#cocross.io.from_blockclust) - the blocks of a multi-dimensional block clustering as a hub set of a star schema.

RDF triples and Turtle files, Excel, NetworkX, GraphML, OCEL and incidence formats.

## Functions

| [`from_excel_mdm`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_excel_mdm.html#cocross.io.from_excel_mdm)(path) | Read a schema from an Excel workbook. |
|---|---|
| [`to_excel_mdm`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_excel_mdm.html#cocross.io.to_excel_mdm)(model_or_schema, path) | Write a schema (or a fitted model) to an Excel workbook. |
| [`from_networkx`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_networkx.html#cocross.io.from_networkx)(G[, type_attr, weight, ...]) | Build a schema from a typed graph. |
| [`to_networkx`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_networkx.html#cocross.io.to_networkx)(schema_or_model[, include]) | Convert a schema into a typed networkx graph. |
| [`to_graphml`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_graphml.html#cocross.io.to_graphml)(schema_or_model, path[, include]) | Write a schema (or a fitted model) as GraphML. |
| [`from_ocel`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_ocel.html#cocross.io.from_ocel)(obj[, include_o2o, activity_set, ...]) | Build a schema from an object-centric event log (OCEL 2.0 JSON). |
| [`to_hatvis`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_hatvis.html#cocross.io.to_hatvis)(schema_or_model[, edges, threshold]) | The schema as a hypergraph incidence dictionary. |
| [`from_blockclust`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_blockclust.html#cocross.io.from_blockclust)(blocks, set_sizes[, ...]) | Blocks of a multi-dimensional block clustering as a hub set. |
| [`from_triples`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_triples.html#cocross.io.from_triples)(triples, *[, type_predicate, ...]) | Build a schema from (subject, predicate, object) triples. |
| [`to_triples`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_triples.html#cocross.io.to_triples)(schema_or_model[, prefix, ...]) | Write a schema (or a fitted model) as (subject, predicate, object) triples. |
| [`from_rdf`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_rdf.html#cocross.io.from_rdf)(path_or_graph[, format]) | Build a schema from an RDF file or an `rdflib` graph. |
| [`read_turtle`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.read_turtle.html#cocross.io.read_turtle)(source) | Read the triples of a plain Turtle document, without `rdflib`. |
| [`write_turtle`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.write_turtle.html#cocross.io.write_turtle)(triples[, path, prefixes]) | Write triples as a Turtle document. |
