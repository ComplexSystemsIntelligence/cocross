> A machine-part incidence matrix for cell formation. The classical benchmark matrices of the cell formation literature (King 1980, doi:10.1080/00207548008919662;

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_cell_formation.html

# cocross.datasets.make_cell_formation

cocross.datasets.make_cell_formation(*n_machines=20*, *n_parts=40*, *n_cells=4*, *voids=0.2*, *exceptional=0.04*, *n_operators=0*, *shuffle=True*, *random_state=None*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/datasets.html#make_cell_formation)

A machine-part incidence matrix for cell formation.

The classical benchmark matrices of the cell formation literature (King 1980, doi:10.1080/00207548008919662; the Goncalves-Resende collection) are not reproduced here: the package ships only data whose every entry can be guaranteed, so this generator plants an instance of the same kind instead. Machines and parts are grouped into `n_cells` cells; inside a cell a part visits a machine unless the entry is a *void* (probability `voids`); outside the cells a part visits a machine with probability `exceptional`. With `n_operators>0` a machine x operator qualification relation is added, making a star around the machines.

Parameters:

**n_machines, n_parts**int

**n_cells**int, default 4

**voids**float, default 0.2

Probability of a zero inside a cell.

**exceptional**float, default 0.04

Probability of a one outside the cells.

**n_operators**int, default 0

**shuffle**bool, default True

**random_state**int, optional

Returns:

**schema**Schema

Sets `"machine"`, `"part"` (and `"operator"`).

**truth**dict

Also `"exceptional"` (list of (machine, part) pairs), `"n_voids"` and `"grouping_efficacy"` of the planted cells, `(e-e_out)/(e+e_void)`.

Examples

```
>>> s, truth = make_cell_formation(8, 12, 2, random_state=0)
>>> 0 < truth["grouping_efficacy"] <= 1
True

```

In the book

Explained in [Chapter 13, Anomalies and statistical tests](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html); also used in [Chapter 9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html), [Chapter 12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html). Worked examples with parameter studies: [Cell measures and objectives, weighted and binarised](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09a_metrics.html#sphx-glr-auto-examples-book-ch09a-metrics-py), [One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html#sphx-glr-auto-examples-book-ch12a-views-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use make_cell_formation

!

[Context tables and anchors: who shapes the order](https://complexsystemsintelligence.github.io/cocross/auto_examples/04_context_and_anchors.html)

Context tables and anchors: who shapes the order

!

[Anomalies and tests: which links do not fit, is there structure at all](https://complexsystemsintelligence.github.io/cocross/auto_examples/11_anomalies.html)

Anomalies and tests: which links do not fit, is there structure at all

!

[Cell measures and objectives, weighted and binarised](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch09a_metrics.html)

Cell measures and objectives, weighted and binarised

!

[One model, every family of view](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch12a_views.html)

One model, every family of view
