> Solve a linear ordering problem exactly with scipy.optimize.milp(). cost[i, j] is paid when i precedes j. Seconds for the solver; the best order found so far is returned when it stops early.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.exact.solve_lop.html

# cocross.exact.solve_lop

cocross.exact.solve_lop(*cost*, *time_limit=60.0*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/exact.html#solve_lop)

Solve a linear ordering problem exactly with [`scipy.optimize.milp()`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html#scipy.optimize.milp).

Parameters:

**cost**ndarray of shape (n, n)

`cost[i,j]` is paid when `i` precedes `j`.

**time_limit**float or None, default 60

Seconds for the solver; the best order found so far is returned when it stops early.

Returns:

**order**ndarray of int

**value**float

`sum_{ibeforej}cost[i,j]` of the returned order.

**optimal**bool

Whether the solver proved optimality.

In the book

Explained in [Chapter 4, Crossings and barycentric coordinates](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html); also used in [Chapter 5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html), [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).
