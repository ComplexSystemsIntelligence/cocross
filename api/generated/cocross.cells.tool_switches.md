> Tool switches of a job sequence with a limited magazine (KTNS policy). The order of on is read as a production sequence of jobs and the linked elements of relation as the tools each job needs.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.cells.tool_switches.html

# cocross.cells.tool_switches

cocross.cells.tool_switches(*model_or_orders*, *schema=None*, *on=None*, *relation=None*, *capacity=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/cells.html#tool_switches)

Tool switches of a job sequence with a limited magazine (KTNS policy).

The order of `on` is read as a production sequence of jobs and the linked elements of `relation` as the tools each job needs. The magazine starts with the `capacity` tools needed soonest; before every job the missing tools are loaded, removing the tools whose next use is farthest away (Keep Tool Needed Soonest, optimal for a fixed sequence by Tang and Denardo 1988, doi:10.1287/opre.36.5.767).

Parameters:

**model_or_orders**CoCross, dict of str to ndarray, or 2-D array-like

A fitted model, a dict of orders (with `schema`), or a job x tool matrix already in sequence.

**schema**Schema, optional

**on**str, optional

The job set; default the source of the relation.

**relation**str, optional

The job x tool relation; default the first relation of `on`.

**capacity**int, optional

Magazine size; default the number of distinct tools (no switches).

Returns:

dict

`switches` (tool insertions after the initial load), `initial` (tools in the first load), `breaks` (sum over tools of the number of runs of consecutive jobs using it, minus one: the switches of a magazine that only keeps the tools of the current job) and `capacity`.

Examples

```
>>> tool_switches([[1, 1, 0, 0], [0, 0, 1, 1], [1, 1, 0, 0]], capacity=3)["switches"]
2

```

In the book

Explained in [Chapter 9, From orders to cells](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html); also used in [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [Tool magazines: capacity, Pareto front and tool switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09b_capacity.html#sphx-glr-auto-examples-book-ch09b-capacity-py), [Tool magazines: groups, Pareto front and switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14a_tools.html#sphx-glr-auto-examples-book-ch14a-tools-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use tool_switches

!

[Tool magazines: capacity, Pareto front and tool switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09b_capacity.html)

Tool magazines: capacity, Pareto front and tool switches

!

[Tool magazines: groups, Pareto front and switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14a_tools.html)

Tool magazines: groups, Pareto front and switches
