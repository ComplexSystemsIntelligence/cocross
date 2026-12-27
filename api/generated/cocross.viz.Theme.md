> A set of colours used by every view. Series colours, assigned in this fixed order. Text, secondary text, hairlines, empty blocks and the background. Frames, set names and the goal panel.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.Theme.html

# cocross.viz.Theme

classcocross.viz.Theme(*name*, *categorical*, *ink*, *muted*, *grid*, *paper*, *surface*, *brand*, *accent*, *seq*, *pos*, *neg*, *mid*, *font=('DejaVuSans','Arial','Helvetica')*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/_style.html#Theme)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A set of colours used by every view.

Parameters:

**name**str

Name of the theme.

**categorical**tuple of str

Series colours, assigned in this fixed order.

**ink, muted, grid, paper, surface**str

Text, secondary text, hairlines, empty blocks and the background.

**brand**str

Frames, set names and the goal panel.

**accent**str

Highlights (pinned elements, cell outlines).

**seq**tuple of str

Sequential ramp from “nothing” to “much” (one hue).

**pos, neg, mid**str

Poles and neutral midpoint of the diverging (signed) ramp.

**font**tuple of str

Preferred sans-serif families.

colour(*i*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/_style.html#Theme.colour)

Categorical colour `i`; beyond the palette the muted grey.

In the book

Explained in [Chapter 12, A catalogue of views](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
