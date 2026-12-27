> A small synthetic object-centric event log in OCEL 2.0 JSON form. Customers of three segments (office, workshop, garden) place orders for items of the product categories of their segment, with an occasional item from another…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_ocel_log.html

# cocross.datasets.make_ocel_log

cocross.datasets.make_ocel_log(*n_customers=12*, *n_orders=40*, *random_state=0*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/datasets.html#make_ocel_log)

A small synthetic object-centric event log in OCEL 2.0 JSON form.

Customers of three segments (office, workshop, garden) place orders for items of the product categories of their segment, with an occasional item from another category. Every order follows one of three process variants (standard, express without confirmation, problem with a failed delivery and a payment reminder); the items of an order are picked one by one and packed into one package. Events relate to the objects they touch, orders relate to their customer (object-to-object). Read it with [`cocross.io.from_ocel()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_ocel.html#cocross.io.from_ocel).

Parameters:

**n_customers**int, default 12

**n_orders**int, default 40

**random_state**int, optional, default 0

Returns:

**log**dict

`objectTypes`, `eventTypes`, `objects` and `events` in the OCEL 2.0 JSON layout (times as ISO strings).

**truth**dict

`segment` of every customer, `category` of every item, `variant` of every order (dicts keyed by object id), `params`.

Examples

```
>>> log, truth = make_ocel_log(random_state=0)
>>> sorted({o["type"] for o in log["objects"]})
['customer', 'item', 'order', 'package']

```

In the book

Explained in [Chapter 2, Linked tables, labelled graphs and schemas](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html); also used in [Chapter 3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
