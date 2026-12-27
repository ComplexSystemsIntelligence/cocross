> Write triples as a Turtle document. Triples with the same subject are grouped (; between predicates,, between objects).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.write_turtle.html

# cocross.io.write_turtle

cocross.io.write_turtle(*triples*, *path=None*, *prefixes=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/io.html#write_turtle)

Write triples as a Turtle document.

Triples with the same subject are grouped (`;` between predicates, `,` between objects). Every prefix used by a term is declared: the given `prefixes` first, then `rdf`, `rdfs`, `owl`, `xsd` and `ex` (`http://example.org/`).

Parameters:

**triples**iterable of (subject, predicate, object)

Terms as returned by [`to_triples()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_triples.html#cocross.io.to_triples) or [`read_turtle()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.read_turtle.html#cocross.io.read_turtle); plain numbers are written as literals.

**path**str or path-like, optional

File to write.

**prefixes**dict of str to str, optional

Namespace of every prefix.

Returns:

str

The Turtle text.

Examples

```
>>> print(write_turtle([("ex:bike", "rdf:type", "ex:Product")]))
@prefix ex: <http://example.org/> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .

ex:bike a ex:Product .

```

In the book

Explained in [Chapter 2, Linked tables, labelled graphs and schemas](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html). Worked examples with parameter studies: [From a Turtle file to a co-ordered knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02a_knowledge_graph.html#sphx-glr-auto-examples-book-ch02a-knowledge-graph-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use write_turtle

!

[From a Turtle file to a co-ordered knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02a_knowledge_graph.html)

From a Turtle file to a co-ordered knowledge graph
