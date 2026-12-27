> Read a schema from an Excel workbook. The workbook either has the index sheets written by to_excel_mdm(), or only relation sheets. A plain relation sheet is named "source-target" ("source x target" is accepted too;

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.from_excel_mdm.html

# cocross.io.from_excel_mdm

cocross.io.from_excel_mdm(*path*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/io.html#from_excel_mdm)

Read a schema from an Excel workbook.

The workbook either has the index sheets written by [`to_excel_mdm()`](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.io.to_excel_mdm.html#cocross.io.to_excel_mdm), or only relation sheets. A plain relation sheet is named `"source-target"` (`"sourcextarget"` is accepted too; `"part"` alone, or `"part-part"`, is a one-mode relation), holds the row labels in its first column and the column labels in its first row. Empty cells are zero; a sheet listed in `_relations` keeps empty cells as missing values only when the relation had a mask.

Parameters:

**path**str or path-like

An `.xlsx` file.

Returns:

Schema

Examples

```
>>> s = from_excel_mdm("/tmp/chain.xlsx")

```

In the book

Explained in [Chapter 2, Linked tables, labelled graphs and schemas](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html); also used in [Chapter 15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html). Worked examples with parameter studies: [Long tables and a spreadsheet round trip](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02b_long_tables.html#sphx-glr-auto-examples-book-ch02b-long-tables-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use from_excel_mdm

!

[Design structure matrices and multi-domain matrices](https://complexsystemsintelligence.github.io/cocross/auto_examples/06_dsm_mdm.html)

Design structure matrices and multi-domain matrices

!

[Long tables and a spreadsheet round trip](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch02b_long_tables.html)

Long tables and a spreadsheet round trip
