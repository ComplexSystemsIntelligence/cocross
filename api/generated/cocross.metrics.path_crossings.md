> Crossings of the paths that run through a chain of sets (storyline view). Joining the relations along path (e.g. ["A", "B", "C"]) gives every walk a - b - c with weight w_ab * w_bc;

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.path_crossings.html

# cocross.metrics.path_crossings

cocross.metrics.path_crossings(*schema*, *orders*, *path*, *max_paths=2000000*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/metrics.html#path_crossings)

Crossings of the paths that run through a chain of sets (storyline view).

Joining the relations along `path` (e.g. `["A","B","C"]`) gives every walk `a-b-c` with weight `w_ab*w_bc`; the walks are polylines and their crossings are counted gap by gap as in [`hyperedge_crossings()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.hyperedge_crossings.html#cocross.metrics.hyperedge_crossings). Unlike the sum of the relation crossings, a heavy walk that crosses many others costs more on every gap it passes through.

Parameters:

**schema**Schema

**orders**dict of str to ndarray

**path**list of str

Consecutive sets; each neighbouring pair must be linked by a relation.

**max_paths**int, default 2000000

Refuse when the number of walks is larger.

Returns:

float

The weighted crossings of the walks.

In the book

Explained in [Chapter 4, Crossings and barycentric coordinates](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html). Worked examples with parameter studies: [Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html#sphx-glr-auto-examples-book-ch04b-beyond-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use path_crossings

!

[Crossings of chains, records and uncertain links](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch04b_beyond.html)

Crossings of chains, records and uncertain links
