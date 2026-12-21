> Context: local orders, relation tension and derived relations. A set shared by several relations gets one order in CoCross.

Source: https://complexsystemsintelligence.github.io/cocross/api/context.html

# Context and derived relations

Context: local orders, relation tension and derived relations.

A set shared by several relations gets one order in `CoCross`. [`contextual_orders()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.contextual_orders.html#cocross.context.contextual_orders) relaxes that: every relation receives its own *local* order of each of its sets, tied to a *consensus* order by a coupling strength in `[0,1]`. With coupling 0 every relation is ordered alone, with coupling 1 all relations share the consensus; in between each local order is a compromise (a generalisation of the coupled orders of van Beusekom et al. 2024, doi:10.1109/pacificvis60374.2024.00028, from one shared dimension to any schema). The distance of a local order from the consensus shows which relation “bends” the common picture most.

[`tension()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.tension.html#cocross.context.tension) gives each relation’s share of the total normalised crossings relative to its share of the weight: above 1 the relation is strained by the others. [`derived_relation()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.derived_relation.html#cocross.context.derived_relation) composes a chain `A-B-C` into an `A-C` relation (the fourth-corner idea of ecology), added as a supplementary view by [`add_derived()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.add_derived.html#cocross.context.add_derived) unless asked otherwise.

Contextual orders tied to a consensus order, the tension of each relation, and relations derived through a chain of sets.

## Classes

| [`ContextualOrders`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.ContextualOrders.html#cocross.context.ContextualOrders)(consensus, local, bending, ...) | Result of [`contextual_orders()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.contextual_orders.html#cocross.context.contextual_orders). |
|---|---|

## Functions

| [`contextual_orders`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.contextual_orders.html#cocross.context.contextual_orders)(schema[, coupling, ...]) | Per-relation local orders tied to a consensus order. |
|---|---|
| [`tension`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.tension.html#cocross.context.tension)(schema, orders[, normalized]) | Each relation's share of the crossings relative to its share of weight. |
| [`derived_relation`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.derived_relation.html#cocross.context.derived_relation)(schema, a, b, c[, first, ...]) | Compose a chain `A-B-C` into an `A-C` matrix: `W_AC=W_AB@W_BC`. |
| [`add_derived`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.add_derived.html#cocross.context.add_derived)(schema, a, b, c[, name, role, ...]) | Add the derived `A-C` relation of a chain `A-B-C` to the schema. |
| [`balance_weights`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.balance_weights.html#cocross.context.balance_weights)(schema[, n_iter, eta]) | Tune relation weights until every relation carries a similar tension. |
| [`records_schema`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.records_schema.html#cocross.context.records_schema)(records, axes[, weight, cyclic]) | A chain schema from n-ary records (categorical parallel coordinates). |
