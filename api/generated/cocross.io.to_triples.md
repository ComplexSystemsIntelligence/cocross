> Write a schema (or a fitted model) as (subject, predicate, object) triples. Every element becomes a resource <prefix><label> (made unique, and with the set name in front when two sets share a label) typed with its set as class;

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_triples.html

# cocross.io.to_triples

cocross.io.to_triples(*schema_or_model*, *prefix='ex:'*, ***, *labels='auto'*, *element_weights=True*, *link_weights=False*, *positions=True*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/io.html#to_triples)

Write a schema (or a fitted model) as (subject, predicate, object) triples.

Every element becomes a resource `<prefix><label>` (made unique, and with the set name in front when two sets share a label) typed with its set as class; every non-zero entry of a relation becomes a triple whose predicate is the relation name. Element weights become numeric literals `<prefix>weight`, and for a fitted model the place of every element in the found order becomes `<prefix>position`. A schema read by [`from_triples()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_triples.html#cocross.io.from_triples) keeps its IRIs, classes and predicates, so `from_triples(to_triples(schema))` gives the same tables back.

Parameters:

**schema_or_model**Schema or CoCross

**prefix**str, default “ex:”

A prefix (ending with a colon) or a full namespace IRI for the new names.

**labels**bool or “auto”, default “auto”

Add `rdfs:label` literals with the element labels: always, never, or only where the label differs from the local name of the IRI.

**element_weights**bool, default True

Add the element weights as literals.

**link_weights**bool, default False

Give every link triple a fourth item, its weight (signed values kept); [`from_triples()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_triples.html#cocross.io.from_triples) reads four-tuples back. Without it only the presence of a link is written.

**positions**bool, default True

For a fitted model, add the position of every element.

Returns:

list of tuple of str

Type triples first (all elements, in input order), then literals, then links relation by relation. Terms are prefixed names or Turtle literals, ready for [`write_turtle()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.write_turtle.html#cocross.io.write_turtle).

Examples

```
>>> import numpy as np
>>> from cocross import Schema
>>> s = Schema()
>>> _ = s.add_relation("machine", "part", np.array([[1, 0], [1, 1]]), name="processes")
>>> to_triples(s)[:2]
[('ex:machine_0', 'rdf:type', 'ex:machine'), ('ex:machine_1', 'rdf:type', 'ex:machine')]

```

In the book

Explained in [Chapter 2, Linked tables, labelled graphs and schemas](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html); also used in [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [From a Turtle file to a co-ordered knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02a_knowledge_graph.html#sphx-glr-auto-examples-book-ch02a-knowledge-graph-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use to_triples

!

[From a Turtle file to a co-ordered knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02a_knowledge_graph.html)

From a Turtle file to a co-ordered knowledge graph
