> Products, cutting tools and machines of a flexible manufacturing cell. A synthetic instance in the style of the tool assignment problem of Darányi et al.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.tool_assignment.html

# cocross.datasets.tool_assignment

cocross.datasets.tool_assignment(*n_products=60*, *n_tools=120*, *n_machines=6*, *magazine=40*, *n_families=None*, *random_state=0*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/datasets.html#tool_assignment)

Products, cutting tools and machines of a flexible manufacturing cell.

A synthetic instance in the style of the tool assignment problem of Darányi et al. (2023, doi:10.1016/j.cirpj.2023.02.002): products come in families that share a tool kit, a few common tools (standard drills, face mills) are used by most products, some special tools by one or two products only, and a product now and then borrows a tool from the kit of a neighbouring family. Tools fit the machines through their holder (two spindle interfaces); common tools fit every machine. Every machine has a tool magazine of `magazine` pockets, so a group of products can share a machine only if the distinct tools it needs fit in the magazine. Annual volumes are the element weights of the products.

Parameters:

**n_products**int, default 60

**n_tools**int, default 120

**n_machines**int, default 6

**magazine**int, default 40

Tool magazine capacity (pockets per machine).

**n_families**int, optional

Number of product families; default `round(n_products/8)`.

**random_state**int, optional, default 0

Returns:

**schema**Schema

Chain `product-tool-machine`: relation `"uses"` (binary, product x tool, `meta["capacity"]=magazine`) and `"fits"` (binary, tool x machine, a context relation with coupling 0.1: the holders say where a tool can go, not which products belong together). Product weights are annual volumes.

**truth**dict

`labels` (family of products and tools, spindle type of machines; common tools get -1), `orders`, `cells` (products per family), `tool_kind` (`"common"`, `"kit"`, `"special"`), `volumes`, `magazine`, `family_tools` (distinct tools needed by every family), `machine_type`, `params`.

Examples

```
>>> s, truth = tool_assignment(random_state=0)
>>> s.relation("uses").matrix.shape
(60, 120)

```

In the book

Explained in [Chapter 7, Weights, signs and uncertainty in multipartite networks](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html); also used in [Chapter 9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html), [Chapter 14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html). Worked examples with parameter studies: [Tool magazines: capacity, Pareto front and tool switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09b_capacity.html#sphx-glr-auto-examples-book-ch09b-capacity-py), [Tool magazines: groups, Pareto front and switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14a_tools.html#sphx-glr-auto-examples-book-ch14a-tools-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use tool_assignment

!

[Cells under a capacity limit: assigning tools to machines](https://complexsystemsintelligence.github.io/cocross/auto_examples/07_cells_and_capacity.html)

Cells under a capacity limit: assigning tools to machines

!

[Tool magazines: capacity, Pareto front and tool switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09b_capacity.html)

Tool magazines: capacity, Pareto front and tool switches

!

[Tool magazines: groups, Pareto front and switches](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14a_tools.html)

Tool magazines: groups, Pareto front and switches
