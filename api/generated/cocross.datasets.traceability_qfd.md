> Systems-engineering traceability with a QFD house of quality. A small, hand-built V-model of an electric bicycle drive system, with four subsystems (energy, drive, control and display, structure and safety).

Source: https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.traceability_qfd.html

# cocross.datasets.traceability_qfd

cocross.datasets.traceability_qfd(*random_state=0*, *shuffle=True*)[[source]](https://complexsystemsintelligence.github.io/cocross/_modules/cocross/datasets.html#traceability_qfd)

Systems-engineering traceability with a QFD house of quality.

A small, hand-built V-model of an electric bicycle drive system, with four subsystems (energy, drive, control and display, structure and safety). The chain *requirement - function - component - test* carries the allocation, the realisation and the verification; the house of quality links the requirements to engineering characteristics with the usual 9/3/1 strengths, and its roof is a signed one-mode relation on the characteristics (+3/+1 synergy, -1/-3 conflict, such as battery capacity against total mass). The components have an interface matrix (a design structure matrix) with the wiring harness as a bus. Two defects are planted: the frame lock is not covered by any test, so requirement R11 is untested, and test T15 verifies a component that is no longer in the design.

Parameters:

**random_state**int, optional, default 0

Seed of the presentation order.

**shuffle**bool, default True

Present the elements of every set in a random order.

Returns:

**schema**Schema

Sets `requirement` (weights = customer importance 1-5), `characteristic`, `function`, `component`, `test`; relations `qfd`, `roof` (signed, context), `allocation`, `realisation`, `interfaces` (one-mode) and `verification`.

**truth**dict

`labels` (subsystem of every element, -1 for the orphan test), `orders` (by subsystem), `untested_requirements`, `untested_components`, `orphan_tests`, `importance`, `subsystems`, `params`.

Examples

```
>>> s, truth = traceability_qfd()
>>> truth["untested_requirements"]
['R11 Theft protection']

```

In the book

Explained in [Chapter 14, Case studies](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html); also used in [Chapter 7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html). Worked examples with parameter studies: [A signed roof and uncertain ratings in a QFD chain](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07b_signed_uncertain.html#sphx-glr-auto-examples-book-ch07b-signed-uncertain-py), [Traceability with a house of quality](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html#sphx-glr-auto-examples-book-ch14b-traceability-py). All parameters are tabulated in Appendix D, *Parameter reference*, of the [PDF](https://complexsystemsintelligence.github.io/cocross/cocross-book.pdf).

## Examples that use traceability_qfd

!

[Design structure matrices and multi-domain matrices](https://complexsystemsintelligence.github.io/cocross/auto_examples/06_dsm_mdm.html)

Design structure matrices and multi-domain matrices

!

[A signed roof and uncertain ratings in a QFD chain](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07b_signed_uncertain.html)

A signed roof and uncertain ratings in a QFD chain

!

[Traceability with a house of quality](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch14b_traceability.html)

Traceability with a house of quality
