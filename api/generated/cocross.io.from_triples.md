> Build a schema from (subject, predicate, object) triples. A labelled graph, such as an RDF knowledge graph, is read as a set of linked tables.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_triples.html

# cocross.io.from_triples

cocross.io.from_triples(*triples*, ***, *type_predicate='rdf:type'*, *literal_weights=None*, *min_links=1*, *label=None*, *prefixes=None*, *symmetric=()*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/io.html#from_triples)

Build a schema from (subject, predicate, object) triples.

A labelled graph, such as an RDF knowledge graph, is read as a set of linked tables. The classes given by `type_predicate` triples become the entity sets (an element without a class goes to the set `"Thing"`), and every combination `(classofsubject,predicate,classofobject)` with at least `min_links` links becomes a relation: a two-mode table between two classes, or a one-mode table when both ends are of the same class. A relation is named after its predicate, or `"<class>.<predicate>.<class>"` when the predicate links more than one pair of classes. Literal objects are not links: numeric literals of the predicates in `literal_weights` become element weights (product volumes, unit costs), the literals of `label` become element labels, and the others are ignored. Vocabulary triples (classes and properties declared with `rdfs:Class`, `owl:ObjectProperty`, …, `rdfs:subClassOf`, `rdfs:domain`, …) are skipped.

Terms are prefixed names (`ex:Bike`), full IRIs (`<http://...>` or bare `http://...`), blank nodes (`_:b1`) or literals in Turtle form (`"text"`, `"12.5"^^xsd:decimal`, `"Bike"@en`); plain numbers count as literals too. Prefixed names and full IRIs of the same resource are matched through `prefixes` (`rdf`, `rdfs`, `owl` and `xsd` are known).

Parameters:

**triples**iterable of tuple, or pandas.DataFrame

`(subject,predicate,object)` triples, or four-tuples whose last item is a link weight (repeated links are then added up; without a weight a repeated triple counts once, as in RDF). A DataFrame gives the triples in its first three columns and optional weights in the fourth.

**type_predicate**str, default “rdf:type”

Predicate naming the class of a subject (Turtle’s `a` is the same). An element with several classes goes to the first one met.

**literal_weights**dict of str to str, or sequence of str, optional

`{predicate:setname}`: numeric literals of the predicate become the weights of that set; a set name of `None`, or a plain list of predicates, gives the weights to the class of the subjects. Several values of one element are averaged; elements without a value get the mean of the set.

**min_links**int, default 1

Combinations with fewer links are dropped (listed in `meta["rdf"]["dropped"]`).

**label**str, optional

Predicate whose literals label the elements (e.g. `"rdfs:label"`); by default, and for elements without such a literal, the label is the local name of the IRI (`ex:CityBike` gives `"CityBike"`).

**prefixes**dict of str to str, optional

Namespace of every prefix, e.g. `{"ex":"http://example.org/"}`.

**symmetric**iterable of str, optional

Predicates whose one-mode relations are made symmetric (a link in either direction gives both entries). Predicates declared as `owl:SymmetricProperty` in the triples are symmetric too.

Returns:

Schema

Sets in the order their classes are first met (`"Thing"` last), elements in the order of their first type triple (untyped elements after them, in the order they are first met). `schema.meta["rdf"]` keeps `prefixes` (those used), `iris` (the IRI of every element, per set), `classes` (class IRI per set), `predicates` (predicate IRI per relation), `weights` (weight predicate per set), `dropped` and `n_triples`; every relation also has `meta["predicate"]`.

References

Cyganiak, R., Wood, D. and Lanthaler, M. (eds.) (2014). *RDF 1.1 Concepts and Abstract Syntax*. W3C Recommendation, 25 February 2014. [https://www.w3.org/TR/rdf11-concepts/](https://www.w3.org/TR/rdf11-concepts/)

Examples

```
>>> triples = [
...     ("ex:bike", "rdf:type", "ex:Product"), ("ex:frame", "a", "ex:Component"),
...     ("ex:bike", "ex:hasComponent", "ex:frame"), ("ex:bike", "ex:annualVolume", "1200"),
... ]
>>> s = from_triples(triples, literal_weights={"ex:annualVolume": "Product"})
>>> list(s.sets), s.relations[0].name, s.sets["Product"].weights
(['Product', 'Component'], 'hasComponent', array([1200.]))

```

In the book

Explained in [Chapter 2, Linked tables, labelled graphs and schemas](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html); also used in [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [From a Turtle file to a co-ordered knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02a_knowledge_graph.html#sphx-glr-auto-examples-book-ch02a-knowledge-graph-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use from_triples

!

[From a Turtle file to a co-ordered knowledge graph](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02a_knowledge_graph.html)

From a Turtle file to a co-ordered knowledge graph
