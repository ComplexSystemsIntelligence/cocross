> Objective after every sweep, for one model or several. Fitted models (their history_; the other restarts are drawn thin when a model also has histories_) or plain objective sequences.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.convergence.html

# cocross.viz.convergence

cocross.viz.convergence(*model_or_models*, *names=None*, ***, *title=None*, *ax=None*, *figsize=None*, *theme=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/static.html#convergence)

Objective after every sweep, for one model or several.

Parameters:

**model_or_models**CoCross, list of CoCross, dict of str to CoCross, or list of lists

Fitted models (their `history_`; the other restarts are drawn thin when a model also has `histories_`) or plain objective sequences.

**names**sequence of str, optional

Legend entries; default the method and start of each model.

**title**str, optional

Figure title.

**ax**matplotlib Axes, optional

Draw into this axes instead of a new figure.

**figsize**(float, float), optional

Figure size in inches (new figure only).

**theme**{“default”, “pe”} or Theme, optional

Colour theme.

Returns:

matplotlib.figure.Figure

In the book

Explained in [Chapter 12, A catalogue of views](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html); also used in [Chapter 6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html). Worked examples with parameter studies: [Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html#sphx-glr-auto-examples-book-ch06a-star-py), [Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html#sphx-glr-auto-examples-book-ch06b-chain-cycle-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use convergence

!

[Co-ordering a star, from the 2016 rule to the defaults](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06a_star.html)

Co-ordering a star, from the 2016 rule to the defaults

!

[Co-ordering chains and cycles](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch06b_chain_cycle.html)

Co-ordering chains and cycles
