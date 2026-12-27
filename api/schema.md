> Relational schemas: entity sets, the relations between them and their roles. A Schema holds the data that CoCross orders. An entity set is a list of named elements (machines, parts, criteria, …).

Source: https://complexsystemsintelligence.github.io/cocross/api/schema.html

# Schemas

Relational schemas: entity sets, the relations between them and their roles.

A [`Schema`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema) holds the data that `CoCross` orders. An *entity set* is a list of named elements (machines, parts, criteria, …). A *relation* is a weighted matrix between two sets; when both sides are the same set (a design structure matrix) the relation is *one-mode* and its rows and columns always share one order. The sets are the vertices of the *schema graph* and the relations are its edges, so a schema can be a star, a chain, a tree, a cycle or any graph, with self-loops and parallel edges.

Every relation has a *role*:

`"core"`

pulls the orders with its full weight;

`"context"`

pulls with a reduced strength, `coupling` in `(0,1]`;

`"supplementary"`

does not pull at all; a set reached only through such relations is placed after the fit by a single barycentre pass.

A set can also carry an *anchor*: a target order that is either fixed or pulls the set with a given strength (goal-oriented ordering).

Entity sets, relations and anchors: the input of every method. A relation is two-mode or one-mode, weighted or signed, and plays the role of a core, a context or a supplementary table. A schema can be laid out as one structured block matrix or drawn as a multipartite graph.

## Classes

| [`EntitySet`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.EntitySet.html#cocross.schema.EntitySet)(name, labels[, weights]) | A named set of elements. |
|---|---|
| [`Relation`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Relation.html#cocross.schema.Relation)(name, source, target, matrix[, ...]) | A weighted relation between two entity sets. |
| [`Anchor`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Anchor.html#cocross.schema.Anchor)(positions[, strength, fixed]) | A target order for one set. |
| [`Schema`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html#cocross.schema.Schema)() | A set of entity sets and the weighted relations between them. |

## Constants

`ROLES`

One of `'core'`, `'context'`, `'supplementary'`.
