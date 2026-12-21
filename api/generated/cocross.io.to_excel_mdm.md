> Write a schema (or a fitted model) to an Excel workbook. Every relation becomes a sheet with the row labels in the first column and the column labels in the first row.

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_excel_mdm.html

# cocross.io.to_excel_mdm

cocross.io.to_excel_mdm(*model_or_schema*, *path*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/io.html#to_excel_mdm)

Write a schema (or a fitted model) to an Excel workbook.

Every relation becomes a sheet with the row labels in the first column and the column labels in the first row. Two index sheets describe the schema: `_sets` (set, label, weight) and `_relations` (sheet, name, source, target, role, coupling, weight, signed). For a fitted `CoCross` the matrices are written in the found orders and an `_orders` sheet lists the order of every set.

Parameters:

**model_or_schema**Schema or CoCross

**path**str or path-like

Target `.xlsx` file.

Returns:

str

The path written.

Examples

```
>>> from cocross.datasets import make_chain
>>> s, _ = make_chain((6, 5, 4), n_blocks=2, random_state=0)
>>> to_excel_mdm(s, "/tmp/chain.xlsx")
'/tmp/chain.xlsx'

```

In the book

Explained in [Chapter 2, Linked tables, labelled graphs and schemas](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html); also used in [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). Worked examples with parameter studies: [Long tables and a spreadsheet round trip](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02b_long_tables.html#sphx-glr-auto-examples-book-ch02b-long-tables-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use to_excel_mdm

!

[Design structure matrices and multi-domain matrices](https://complexsystemsintelligence.github.io/cocross/auto_examples/06_dsm_mdm.html)

Design structure matrices and multi-domain matrices

!

[Long tables and a spreadsheet round trip](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02b_long_tables.html)

Long tables and a spreadsheet round trip
