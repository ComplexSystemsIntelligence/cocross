> Blocks of a multi-dimensional block clustering as a hub set. Every block found by blockclust (or any biclustering) becomes an element of a new set hub;

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_blockclust.html

# cocross.io.from_blockclust

cocross.io.from_blockclust(*blocks*, *set_sizes*, *weights=None*, *signed_negations=None*, *labels=None*, *hub='block'*, *co_membership=True*, *negation_weight=0.5*, *schema=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/io.html#from_blockclust)

Blocks of a multi-dimensional block clustering as a hub set.

Every block found by blockclust (or any biclustering) becomes an element of a new set `hub`; the relation between the hub and a mode (dimension) is the membership of the elements of that mode in the blocks. The membership weight can be the purity of the block, its significance (`-logp`) or the contribution of each element. With `signed_negations` elements that were tested but left out of a block (near misses, the dimension negations of MDMBC) get a negative weight, so they are pushed away from the block. With `co_membership` every mode gets a one-mode context relation counting in how many blocks two elements appear together.

Ordering the resulting star with `CoCross` places overlapping blocks next to each other and puts the elements shared by several blocks between them.

Parameters:

**blocks**sequence

One entry per block: a dict `{mode:elementindices}` or a sequence of index lists, one per mode (in the order of `set_sizes`). A block may leave out a mode.

**set_sizes**dict of str to int, or sequence of int

Size of every mode; a sequence names the modes `"mode0"`, …

**weights**sequence, optional

Membership weight per block: a float (purity, `-logp`) or a dict `{mode:array}` with one weight per member (contribution). Default 1.

**signed_negations**sequence, optional

Per block, a dict `{mode:indices}` of near-miss non-members; they get the weight `-negation_weight` times the block weight.

**labels**dict of str to list of str, optional

Element labels per mode.

**hub**str, default “block”

Name of the hub set.

**co_membership**bool, default True

Add the co-membership relations as context.

**negation_weight**float, default 0.5

Strength of the repulsion of near misses.

**schema**Schema, optional

Add to this schema (which may already hold the data relations).

Returns:

Schema

Relations `"block-<mode>"` (signed when there are negations) and, optionally, `"<mode>co-membership"`.

Examples

```
>>> s = from_blockclust([{"row": [0, 1], "col": [0]}, {"row": [1, 2], "col": [1, 2]}],
...                     {"row": 3, "col": 3}, weights=[0.9, 0.7])
>>> s.relation("block-row").matrix.toarray()
array([[0.9, 0.9, 0. ],
       [0. , 0.7, 0.7]])

```

In the book

Explained in [Chapter 15, Evaluation, limits and software design](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html); also used in [Chapter 2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html), [Chapter 9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
