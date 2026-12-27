> Write a self-contained interactive HTML page of a co-ordered schema. The page has two linked views. The tables view is the mosaic: every set on both axes in its order, every relation in its block.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.to_html.html

# cocross.viz.to_html

cocross.viz.to_html(*model*, *path*, *cells=None*, *title=None*, ***, *sets=None*, *max_elements=600*, *max_links=60000*, *theme=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/html.html#to_html)

Write a self-contained interactive HTML page of a co-ordered schema.

The page has two linked views. The tables view is the mosaic: every set on both axes in its order, every relation in its block. The layers view draws every set as a vertical list (the multipartite drawing) with the links between neighbouring layers and one-mode relations as arcs. Hovering over an element highlights its links and partners in both views; tooltips give labels, positions, link counts and weights. Clicking an element pins it to the front of its set and re-runs a barycentre sweep in the browser for all other elements (pinned elements keep the front positions in the order they were clicked), so the reader can impose a goal and see how the rest of the schema follows; the table of crossings shows the model value and the current value after every pin, and “reset orders” returns to the model. Re-ordering is offered for unbinned schemas of at most 2000 elements; otherwise a click keeps the highlighting. Nothing is loaded from the network.

Parameters:

**model**CoCross or (Schema, dict) or Schema

Fitted model or schema with orders.

**path**str or Path

File to write (`.html`).

**cells**Cells or dict, optional

Cells outlined in every block (shown for the model orders).

**title**str, optional

Page title.

**sets**sequence of str, optional

Sets to include and their order; default all.

**max_elements**int, default 600

Above this many elements in total, elements are merged into bins (labels then name the first and last element of a bin).

**max_links**int, default 60000

Keep at most about this many links (the heaviest per relation).

**theme**{“default”, “pe”} or Theme, optional

Colour theme.

Returns:

str

The path of the written file.

Examples

```
>>> to_html(model, "mosaic.html")
'mosaic.html'

```

In the book

Explained in [Chapter 12, A catalogue of views](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html). Worked examples with parameter studies: [One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html#sphx-glr-auto-examples-book-ch12a-views-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use to_html

!

[One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html)

One model, every family of view
