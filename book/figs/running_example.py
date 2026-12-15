"""The running example of Part I: six machines and seven parts.

Chapters 1 to 6 meet this table again and again. In the planted order the machines form two
groups, {a1, a2, a3} using parts {q1, ..., q4} and {b1, b2, b3} using parts {q5, q6, q7}; one
exceptional entry (a3, q6) links the groups and one void (a1, q4) breaks the first block. The
recorded (shuffled) labels are M1..M6 and P1..P7, so that the reader sees the structure appear.

    import running_example as rx
    W, machines, parts = rx.table()            # recorded order, binary
    W, machines, parts = rx.table("counts")    # recorded order, link values 1..5
    s = rx.schema()                            # Schema with element weights
    s = rx.star_schema()                       # machines at the centre: parts, operators, tools
    s = rx.chain_schema()                      # operators - machines - parts - materials
"""

from __future__ import annotations

import numpy as np

from cocross import Schema

# planted (ordered) table: rows a1 a2 a3 b1 b2 b3, columns q1..q7
_PLANTED = np.array([
    [1, 1, 1, 0, 0, 0, 0],
    [1, 1, 1, 1, 0, 0, 0],
    [0, 1, 1, 1, 0, 1, 0],
    [0, 0, 0, 0, 1, 1, 1],
    [0, 0, 0, 0, 1, 1, 0],
    [0, 0, 0, 0, 0, 1, 1],
], dtype=float)
_COUNTS = np.array([
    [4, 5, 2, 0, 0, 0, 0],
    [3, 5, 4, 2, 0, 0, 0],
    [0, 2, 3, 4, 0, 1, 0],
    [0, 0, 0, 0, 5, 3, 2],
    [0, 0, 0, 0, 4, 4, 0],
    [0, 0, 0, 0, 0, 2, 5],
], dtype=float)
PLANTED_ROWS = ["a1", "a2", "a3", "b1", "b2", "b3"]
PLANTED_COLS = ["q1", "q2", "q3", "q4", "q5", "q6", "q7"]
# recorded order: machine Mk is planted row ROW_OF[k-1], part Pk is planted column COL_OF[k-1]
ROW_OF = [4, 0, 3, 2, 5, 1]        # M1=b2, M2=a1, M3=b1, M4=a3, M5=b3, M6=a2
COL_OF = [4, 1, 6, 0, 3, 5, 2]     # P1=q5, P2=q2, P3=q7, P4=q1, P5=q4, P6=q6, P7=q3
MACHINES = [f"M{k}" for k in range(1, 7)]
PARTS = [f"P{k}" for k in range(1, 8)]
# element weights in recorded order
MACHINE_CAPACITY = np.array([2.0, 1.0, 3.0, 1.0, 2.0, 1.0])   # shifts per day
PART_VOLUME = np.array([40.0, 120.0, 30.0, 80.0, 20.0, 60.0, 50.0])  # units per week
GROUP = {"machines": np.array([1, 0, 1, 0, 1, 0]), "parts": np.array([1, 0, 1, 0, 0, 1, 0])}
"""Planted group of every machine and part in recorded order (0 = a/q1-4, 1 = b/q5-7).

The exceptional part q6 (= P6) belongs to group 1."""


def table(values: str = "binary") -> tuple[np.ndarray, list[str], list[str]]:
    """The 6 x 7 table in recorded order: ``values`` is ``"binary"`` or ``"counts"``."""
    base = _PLANTED if values == "binary" else _COUNTS
    return base[np.ix_(ROW_OF, COL_OF)].copy(), list(MACHINES), list(PARTS)


def planted_orders() -> tuple[np.ndarray, np.ndarray]:
    """Row and column orders (indices into the recorded labels) that give the planted table."""
    rows = np.array([ROW_OF.index(i) for i in range(6)])
    cols = np.array([COL_OF.index(j) for j in range(7)])
    return rows, cols


def schema(values: str = "binary", element_weights: bool = True) -> Schema:
    """The table as a one-relation schema ``machines -- parts``."""
    w, m, p = table(values)
    s = Schema()
    s.add_set("machines", labels=m, weights=MACHINE_CAPACITY if element_weights else None)
    s.add_set("parts", labels=p, weights=PART_VOLUME if element_weights else None)
    s.add_relation("machines", "parts", w, name="uses")
    return s


def chain_schema(values: str = "binary") -> Schema:
    """The table plus machine--operator and part--material tables (a chain of four sets).

    Operators O1..O4: O1, O3 run group-a machines, O2, O4 group-b machines (O3 also one b
    machine). Materials S1..S3: steel for group-a parts, aluminium for group-b parts, polymer for
    two parts of both groups.
    """
    s = schema(values, element_weights=False)
    ops = np.zeros((6, 4))
    for k in range(6):
        g = GROUP["machines"][k]
        ops[k, 0 if g == 0 else 1] = 1
        ops[k, 2 if g == 0 else 3] = 1 if k % 2 == 0 else 0
    ops[2, 2] = 1  # O3 also runs M3 (a b machine): an exception
    mats = np.zeros((7, 3))
    for j in range(7):
        mats[j, 0 if GROUP["parts"][j] == 0 else 1] = 1
    mats[[1, 5], 2] = 1  # P2 and P6 also use the polymer
    s.add_relation("machines", "operators", ops, name="runs")
    s.sets["operators"].labels = ["O1", "O2", "O3", "O4"]
    s.add_relation("parts", "materials", mats, name="madeof")
    s.sets["materials"].labels = ["steel", "aluminium", "polymer"]
    return s


def star_schema(values: str = "binary") -> Schema:
    """A star around the machines: machine--part, machine--operator and machine--tool tables.

    Operators as in :func:`chain_schema`. Tools T1..T5: group-a machines need T1--T3, group-b
    machines T4 and T5; machine M4 (= a3, the one with the exceptional part) needs T3 and T4.
    """
    s = chain_schema(values)
    s.relations = [r for r in s.relations if r.name != "madeof"]
    del s.sets["materials"]
    tools = np.zeros((6, 5))
    for k in range(6):
        if GROUP["machines"][k] == 0:
            tools[k, [0, 1, 2]] = 1
        else:
            tools[k, [3, 4]] = 1
    tools[1, 0] = 0          # M2 does not need T1
    tools[3, 3] = 1          # M4 needs T3 and T4
    s.add_relation("machines", "tools", tools, name="needs")
    s.sets["tools"].labels = ["T1", "T2", "T3", "T4", "T5"]
    return s
