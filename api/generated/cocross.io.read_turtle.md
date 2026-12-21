> Read the triples of a plain Turtle document, without rdflib. The subset covers what hand-written data files use: @prefix / PREFIX and @base / BASE declarations, comments, prefixed names, IRIs, blank node labels (_:b1), a…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.read_turtle.html

# cocross.io.read_turtle

cocross.io.read_turtle(*source*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/io.html#read_turtle)

Read the triples of a plain Turtle document, without `rdflib`.

The subset covers what hand-written data files use: `@prefix` / `PREFIX` and `@base` / `BASE` declarations, comments, prefixed names, IRIs, blank node labels (`_:b1`), `a`, predicate lists with `;`, object lists with `,`, string literals (with `@lang` or `^^datatype`, long strings included), numbers and booleans. Anonymous blank nodes (`[...]`) and collections (`(...)`) are not supported; use [`from_rdf()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_rdf.html#cocross.io.from_rdf) (which needs `rdflib`) for them.

Parameters:

**source**str or path-like

A file name or the Turtle text itself.

Returns:

**triples**list of (str, str, str)

Terms as written (prefixed names or `<iri>`, `a` as `rdf:type`), literals in N-Triples form (`"12"^^xsd:integer` for the number 12). Pass them to [`from_triples()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_triples.html#cocross.io.from_triples).

**prefixes**dict of str to str

The declared prefixes (the empty prefix as `""`).

Examples

```
>>> ttl = '@prefix ex: <http://example.org/> .\nex:bike a ex:Product ; ex:annualVolume 1200 .'
>>> read_turtle(ttl)[0]
[('ex:bike', 'rdf:type', 'ex:Product'), ('ex:bike', 'ex:annualVolume', '"1200"^^xsd:integer')]

```

In the book

Explained in [Chapter 2, Linked tables, labelled graphs and schemas](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html). Worked examples with parameter studies: [From a Turtle file to a co-ordered knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02a_knowledge_graph.html#sphx-glr-auto-examples-book-ch02a-knowledge-graph-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use read_turtle

!

[From a Turtle file to a co-ordered knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02a_knowledge_graph.html)

From a Turtle file to a co-ordered knowledge graph
