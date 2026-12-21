> A design structure matrix (one-mode relation) with modules and buses. Components are grouped into n_blocks modules with dense internal interfaces.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_dsm.html

# cocross.datasets.make_dsm

cocross.datasets.make_dsm(*n=40*, *n_blocks=4*, *density=0.5*, *noise=0.03*, *buses=2*, *symmetric=True*, *weights='binary'*, *shuffle=True*, *random_state=None*, *name='component'*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/datasets.html#make_dsm)

A design structure matrix (one-mode relation) with modules and buses.

Components are grouped into `n_blocks` modules with dense internal interfaces. A *bus* component (wiring harness, data bus, frame) is linked to most components of every module; buses get the block label `n_blocks` and are planted at the end of the order.

Parameters:

**n**int, default 40

Number of components, buses included.

**n_blocks**int, default 4

Number of modules.

**density, noise**float

Interface probabilities inside and outside the modules.

**buses**int, default 2

Number of bus components.

**symmetric**bool, default True

Undirected interfaces; otherwise directed (information flow).

**weights**{“binary”, “counts”, “lognormal”}, default “binary”

**shuffle**bool, default True

**random_state**int, optional

**name**str, default “component”

Name of the set; the relation is `name+"-"+name`.

Returns:

**schema**Schema

**truth**dict

Also `"buses"` (indices of the bus components).

Examples

```
>>> s, truth = make_dsm(20, 3, buses=1, random_state=0)
>>> s.relations[0].one_mode
True

```

In the book

Explained in [Chapter 3, Bipartite and multipartite graphs](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html); also used in [Chapter 6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html). Worked examples with parameter studies: [Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html#sphx-glr-auto-examples-book-ch06c-dsm-modules-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use make_dsm

!

[Design structure matrices and multi-domain matrices](https://complexsystemsintelligence.github.io/cocross/auto_examples/06_dsm_mdm.html)

Design structure matrices and multi-domain matrices

!

[Keeping the modules of a DSM whole](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06c_dsm_modules.html)

Keeping the modules of a DSM whole
