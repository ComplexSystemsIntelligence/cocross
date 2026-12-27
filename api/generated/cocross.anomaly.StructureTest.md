> Result of structure_test(). Crossing ratio of the co-ordered observed matrix. Crossing ratios of the co-ordered row-shuffled matrices. (1 + #{null <= statistic}) / (1 + n_perm); small means more structure than chance.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.StructureTest.html

# cocross.anomaly.StructureTest

classcocross.anomaly.StructureTest(*statistic*, *null*, *p_value*, *z*, *effect*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/anomaly.html#StructureTest)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Result of [`structure_test()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.anomaly.structure_test.html#cocross.anomaly.structure_test).

Attributes:

**statistic**float

Crossing ratio of the co-ordered observed matrix.

**null**ndarray

Crossing ratios of the co-ordered row-shuffled matrices.

**p_value**float

`(1+#{null<=statistic})/(1+n_perm)`; small means more structure than chance.

**z**float

`(mean(null)-statistic)/std(null)`.

**effect**float

`statistic/mean(null)`: below 1 means fewer crossings than the best order of structureless data reaches.

In the book

Explained in [Chapter 13, Anomalies and statistical tests](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use StructureTest

!

[Anomalies and tests: which links do not fit, is there structure at all](https://complexsystemsintelligence.github.io/cocross/auto_examples/11_anomalies.html)

Anomalies and tests: which links do not fit, is there structure at all

!

[Auditing a supplier-part table](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch13a_anomalies.html)

Auditing a supplier-part table

!

[A benchmark of your own](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch15a_benchmark.html)

A benchmark of your own
