> Panel order of the goal-oriented component maps. Without a goal the variables are seriated so that neighbours have few crossings between their rank orders (Kendall discordance), by optimal leaf ordering.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.component_order.html

# cocross.viz.component_order

cocross.viz.component_order(*X*, *goal=None*, *labels=None*, ***, *balance=True*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/viz/static.html#component_order)

Panel order of the goal-oriented component maps.

Without a goal the variables are seriated so that neighbours have few crossings between their rank orders (Kendall discordance), by optimal leaf ordering. With a goal, the goal is the centre panel; every other variable is placed by the angle-based method after Ipkovich, Héberger and Abonyi (2021, doi:10.3390/math9243203): its distance from the goal is its SRD to the goal, the angle between two variables follows from their mutual SRD (law of cosines), and the side (left or right) is the sign of the projection on the main direction of the placed points. Within each side the nearer variables sit closer to the goal.

Parameters:

**X**DataFrame or array of shape (n_objects, n_variables)

The data.

**goal**str or int, optional

Goal variable (name or column index).

**labels**sequence of str, optional

Variable names for an array.

**balance**bool, default True

Split the variables evenly between the two sides (the goal stays in the centre); otherwise the sign of the projection decides.

Returns:

dict

`order` (column indices, left to right), `names`, `goal` (index or None), `srd` (normalised SRD to the goal per column), `discordance` (k x k), `xy` (angle-based coordinates, goal at the origin) and `neighbour_discordance` (mean over adjacent panels).

In the book

Explained in [Chapter 12, A catalogue of views](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use component_order

!

[Goal-oriented component maps](https://complexsystemsintelligence.github.io/cocross/auto_examples/10_component_maps.html)

Goal-oriented component maps
