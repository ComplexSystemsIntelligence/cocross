> Orders over time: stable fits of a sequence and incremental placement. fit_sequence() fits one schema per period.

Source: https://complexsystemsintelligence.github.io/cocross/api/dynamic.html

# Orders over time

Orders over time: stable fits of a sequence and incremental placement.

[`fit_sequence()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.fit_sequence.html#cocross.dynamic.fit_sequence) fits one schema per period. From the second period on, every set that also existed before is softly anchored to its previous order (matched by element labels), so the orders change only where the data ask for it: the temporal crossings (pairs of elements that swap between periods) are traded against the crossings within the period. [`temporal_drift()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.temporal_drift.html#cocross.dynamic.temporal_drift) measures the change as the normalised Kendall distance between consecutive orders, and [`insert_elements()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.insert_elements.html#cocross.dynamic.insert_elements) places new elements at their barycentres in a fitted order without refitting (live dashboards).

Stable orders over a sequence of schemas, temporal drift and incremental placement of new elements.

## Functions

| [`fit_sequence`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.fit_sequence.html#cocross.dynamic.fit_sequence)(schemas[, temporal_coupling, ...]) | Fit a sequence of schemas with orders that stay stable over time. |
|---|---|
| [`temporal_drift`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.temporal_drift.html#cocross.dynamic.temporal_drift)(orders_list[, set_name, ...]) | Normalised Kendall distance between consecutive orders. |
| [`temporal_crossings`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.temporal_crossings.html#cocross.dynamic.temporal_crossings)(order1, order2) | Number of element pairs that swap between two orders (unnormalised Kendall). |
| [`insert_elements`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.insert_elements.html#cocross.dynamic.insert_elements)(model, set_name, rows[, ...]) | Place new elements of a set at their barycentres without refitting. |
