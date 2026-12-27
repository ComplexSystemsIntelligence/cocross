> A target order for one set. Target position of every element, scaled to [0, 1]. Pull towards the target (mu in the book); ignored when fixed. If True the set keeps the target order and is never updated.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Anchor.html

# cocross.schema.Anchor

classcocross.schema.Anchor(*positions*, *strength=1.0*, *fixed=False*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/schema.html#Anchor)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A target order for one set.

Parameters:

**positions**ndarray of shape (n,)

Target position of every element, scaled to `[0,1]`.

**strength**float

Pull towards the target (mu in the book); ignored when `fixed`.

**fixed**bool

If True the set keeps the target order and is never updated.

In the book

Explained in [Chapter 8, Context, anchors and time](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
