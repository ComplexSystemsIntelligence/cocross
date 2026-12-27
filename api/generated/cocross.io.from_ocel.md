> Build a schema from an object-centric event log (OCEL 2.0 JSON). Only a subset of the standard is read: objects (id, type, optional relationships) and events (id, type, relationships with objectId).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_ocel.html

# cocross.io.from_ocel

cocross.io.from_ocel(*obj*, *include_o2o=True*, *activity_set='activity'*, *min_count=1*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/io.html#from_ocel)

Build a schema from an object-centric event log (OCEL 2.0 JSON).

Only a subset of the standard is read: `objects` (`id`, `type`, optional `relationships`) and `events` (`id`, `type`, `relationships` with `objectId`). Every object type becomes an entity set of its objects. Two kinds of relations are made:

- object type x object type: the number of events two objects share (plus one for every object-to-object relationship when `include_o2o`); a type paired with itself gives a one-mode relation;

- activity x object type: how many events of an activity touch an object, so the activities form one more set.

Parameters:

**obj**dict, str or path-like

The parsed JSON, a JSON string, or a path to a `.json` file.

**include_o2o**bool, default True

Add the object-to-object relationships.

**activity_set**str, default “activity”

Name of the set of event types.

**min_count**int, default 1

Drop object pairs that share fewer events.

Returns:

Schema

Examples

```
>>> log = {
...     "objects": [{"id": "o1", "type": "order"}, {"id": "i1", "type": "item"}],
...     "events": [{"id": "e1", "type": "place order",
...                 "relationships": [{"objectId": "o1"}, {"objectId": "i1"}]}],
... }
>>> s = from_ocel(log)
>>> sorted(s.sets)
['activity', 'item', 'order']

```

In the book

Explained in [Chapter 2, Linked tables, labelled graphs and schemas](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
