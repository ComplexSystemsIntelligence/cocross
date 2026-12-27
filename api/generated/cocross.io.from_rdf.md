> Build a schema from an RDF file or an rdflib graph. The graph is parsed with rdflib (any format it reads: Turtle, RDF/XML, N-Triples, JSON-LD, …) and passed to from_triples() with its namespace prefixes.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_rdf.html

# cocross.io.from_rdf

cocross.io.from_rdf(*path_or_graph*, *format=None*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/io.html#from_rdf)

Build a schema from an RDF file or an `rdflib` graph.

The graph is parsed with `rdflib` (any format it reads: Turtle, RDF/XML, N-Triples, JSON-LD, …) and passed to [`from_triples()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_triples.html#cocross.io.from_triples) with its namespace prefixes. Because an RDF graph is a set, the triples are sorted first, so the result does not depend on the parser.

Parameters:

**path_or_graph**str, path-like or rdflib.Graph

A file (or URL) to parse, or a graph.

**format**str, optional

`rdflib` format name (`"turtle"`, `"xml"`, `"nt"`, …); guessed from the file name when omitted.

****kw**

Passed to [`from_triples()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_triples.html#cocross.io.from_triples) (`type_predicate`, `literal_weights`, `min_links`, `label`, `prefixes`, `symmetric`).

Returns:

Schema

Raises:

ImportError

When `rdflib` is not installed (`pipinstallrdflib`); a plain Turtle file can be read without it by [`read_turtle()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.read_turtle.html#cocross.io.read_turtle) and [`from_triples()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_triples.html#cocross.io.from_triples).

Examples

```
>>> s = from_rdf("products.ttl", literal_weights={"ex:annualVolume": "Product"})

```

In the book

Explained in [Chapter 2, Linked tables, labelled graphs and schemas](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html). Worked examples with parameter studies: [From a Turtle file to a co-ordered knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02a_knowledge_graph.html#sphx-glr-auto-examples-book-ch02a-knowledge-graph-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
