> Co-appearance of the 77 characters of Victor Hugo’s Les Misérables. A one-mode weighted table: the weight of two characters is the number of chapters in which both appear.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.les_miserables.html

# cocross.datasets.les_miserables

cocross.datasets.les_miserables(*shuffle=False*, *random_state=0*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/datasets.html#les_miserables)

Co-appearance of the 77 characters of Victor Hugo’s *Les Misérables*.

A one-mode weighted table: the weight of two characters is the number of chapters in which both appear. The data are Knuth’s (1993, the Stanford GraphBase), taken here from `networkx.les_miserables_graph()`. The recorded order is roughly the order in which the characters enter the novel.

Parameters:

**shuffle**bool, default False

Present the characters in a random order.

**random_state**int, optional, default 0

Seed of the shuffle.

Returns:

Schema

Set `"character"` (77) and the symmetric one-mode relation `"co-appearance"` (254 pairs, zero diagonal). `meta` holds `source` and `recorded_order`.

References

Knuth, D. E. (1993). *The Stanford GraphBase: A Platform for Combinatorial Computing*. ACM Press and Addison-Wesley, New York.

Hagberg, A. A., Schult, D. A. and Swart, P. J. (2008). Exploring network structure, dynamics, and function using NetworkX. *Proceedings of the 7th Python in Science Conference*, 11-15. doi:10.25080/tcwv9851

Examples

```
>>> s = les_miserables()
>>> s.sets["character"].n, s.relations[0].one_mode, s.relations[0].matrix.nnz // 2
(77, True, 254)

```

In the book

Explained in [Chapter 14, Case studies](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html); also used in [Chapter 3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
