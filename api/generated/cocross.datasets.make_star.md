> A star schema: one central set linked to several attribute sets. This is the case of Pigler et al. (2016, doi:10.12700/aph.13.2.2016.2.12): objects described by several categorical attributes.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_star.html

# cocross.datasets.make_star

cocross.datasets.make_star(*n_centre=60*, *leaf_sizes=(30,20,25)*, *n_blocks=4*, *density=0.6*, *noise=0.05*, *weights='binary'*, *shuffle=True*, *random_state=None*, *names=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/datasets.html#make_star)

A star schema: one central set linked to several attribute sets.

This is the case of Pigler et al. (2016, doi:10.12700/aph.13.2.2016.2.12): objects described by several categorical attributes. Every set is cut into `n_blocks` aligned blocks.

Parameters:

**n_centre**int, default 60

Size of the central set.

**leaf_sizes**sequence of int, default (30, 20, 25)

Sizes of the attribute sets (one relation each).

**n_blocks**int, default 4

Number of planted blocks.

**density**float, default 0.6

Probability of a link inside a block.

**noise**float, default 0.05

Probability of a link outside the blocks.

**weights**{“binary”, “counts”, “lognormal”}, default “binary”

Link weights.

**shuffle**bool, default True

Present the elements in a random order.

**random_state**int, optional

Seed.

**names**sequence of str, optional

Set names, the centre first; default `"object"`, `"attr1"`, …

Returns:

**schema**Schema

**truth**dict

`labels`, `orders`, `cells`, `n_blocks`, `params`.

Examples

```
>>> s, truth = make_star(40, (20, 10), random_state=0)
>>> s.kind(), truth["n_blocks"]
('star', 4)

```

In the book

Explained in [Chapter 3, Bipartite and multipartite graphs](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html); also used in [Chapter 6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html), [Chapter 7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html), [Chapter 13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html). Worked examples with parameter studies: [Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html#sphx-glr-auto-examples-book-ch06a-star-py), [Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html#sphx-glr-auto-examples-book-ch06c-dsm-modules-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use make_star

!

[Quickstart: one order per set, blocks in every table](https://complexsystemsintelligence.github.io/cocross/auto_examples/01_quickstart.html)

Quickstart: one order per set, blocks in every table

!

[Weighted links: transforms, heavy tails and relation weights](https://complexsystemsintelligence.github.io/cocross/auto_examples/02_weighted_links.html)

Weighted links: transforms, heavy tails and relation weights

!

[Anomalies and tests: which links do not fit, is there structure at all](https://complexsystemsintelligence.github.io/cocross/auto_examples/11_anomalies.html)

Anomalies and tests: which links do not fit, is there structure at all

!

[Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html)

Co-ordering a star, from the 2016 rule to the defaults

!

[Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html)

Keeping the modules of a DSM whole
