> Add the derived A-C relation of a chain A-B-C to the schema. By default it is supplementary: it is shown and measured, not fitted. Give role="core" or "context" when the indirect structure should also be clean.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.add_derived.html

# cocross.context.add_derived

cocross.context.add_derived(*schema*, *a*, *b*, *c*, *name=None*, *role='supplementary'*, *first=None*, *second=None*, *normalize='none'*, ***kwargs*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/context.html#add_derived)

Add the derived `A-C` relation of a chain `A-B-C` to the schema.

By default it is supplementary: it is shown and measured, not fitted. Give `role="core"` or `"context"` when the indirect structure should also be clean. Extra keywords go to `Schema.add_relation()`.

Parameters:

**schema**Schema

The schema to extend (changed in place).

**a, b, c**str

Set names of the chain `a-b-c`.

**name**str, optional

Name of the new relation; defaults to `"a-cviab"`.

**role**{“core”, “context”, “supplementary”}, default “supplementary”

Role of the new relation.

**first, second**str, optional

Names of the relations to use when several link the same sets.

**normalize**{“none”, “row”, “mean”}, default “none”

See [`derived_relation()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.derived_relation.html#cocross.context.derived_relation).

****kwargs**

Passed to `Schema.add_relation()`.

Returns:

Relation

In the book

Explained in [Chapter 8, Context, anchors and time](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
