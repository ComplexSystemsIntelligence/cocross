> Davis’ Southern Women: 18 women and the 14 social events they attended. The classical two-mode network of social network analysis, recorded by Davis, Gardner and Gardner (1941) in a town of the American South and taken here from…

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.davis_southern_women.html

# cocross.datasets.davis_southern_women

cocross.datasets.davis_southern_women(*shuffle=False*, *random_state=0*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/datasets.html#davis_southern_women)

Davis’ Southern Women: 18 women and the 14 social events they attended.

The classical two-mode network of social network analysis, recorded by Davis, Gardner and Gardner (1941) in a town of the American South and taken here from `networkx.davis_southern_women_graph()`. The recorded order of the table already shows two groups of women with partly shared events; `shuffle=True` hides it, which is what an ordering method has to undo.

Parameters:

**shuffle**bool, default False

Present the women and the events in a random order.

**random_state**int, optional, default 0

Seed of the shuffle.

Returns:

Schema

Sets `"woman"` (18) and `"event"` (14, `"E1"` to `"E14"`), relation `"attends"` (binary). `meta` holds `source`, `recorded_order` (per set, the order of the original table, for a shuffled schema) and `groups`: per set, the group of every element, 0 or 1 for the women of the first and the second half of the recorded order (women 1-9 and 10-18), and for an event the group that sends at least two thirds of its guests (E1-E6 and E9-E14), -1 for the two events shared by both groups (E7, E8).

References

Davis, A., Gardner, B. B. and Gardner, M. R. (1941). *Deep South: A Social Anthropological Study of Caste and Class*. University of Chicago Press, Chicago.

Hagberg, A. A., Schult, D. A. and Swart, P. J. (2008). Exploring network structure, dynamics, and function using NetworkX. *Proceedings of the 7th Python in Science Conference*, 11-15. doi:10.25080/tcwv9851

Examples

```
>>> s = davis_southern_women()
>>> s.sets["woman"].n, s.sets["event"].n, int(s.relations[0].matrix.sum())
(18, 14, 89)

```

In the book

Explained in [Chapter 1, Seeing structure by ordering](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html); also used in [Chapter 5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html). Worked examples with parameter studies: [A first look at the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch01a_first_look.html#sphx-glr-auto-examples-book-ch01a-first-look-py), [Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html#sphx-glr-auto-examples-book-ch05a-methods-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use davis_southern_women

!

[A first look at the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch01a_first_look.html)

A first look at the Southern Women

!

[Comparing ordering methods on the Southern Women](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch05a_methods.html)

Comparing ordering methods on the Southern Women
