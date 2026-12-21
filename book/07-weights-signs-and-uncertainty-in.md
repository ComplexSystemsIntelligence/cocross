# 7 Weights, signs and uncertainty in multipartite networks

> Real links are rarely just present or absent, and in a multipartite network the tables that share a set are rarely of the same size or the same kind.

Source: https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html

## Chapter 7
Weights, signs and uncertainty in multipartite networks

Real links are rarely just present or absent, and in a multipartite network the tables that share a set are rarely of the same size or the same kind. After this chapter the reader can decide how much each table of a schema should pull on the shared orders, can choose a transform for heavy-tailed or ordinal values and relate the weighted barycentre to correspondence analysis, can co-order tables with negative links by the mirror rule, both alone and inside a chain such as a QFD house with its roof, can tell missing values from zeros, can let element weights such as product volumes protect the important elements, and can turn uncertain weights into rank intervals and a stability index.

### 7.1 Three places for a weight

A number can sit in three places of a linked-table schema, and each place acts differently on the orders. Chapter [1](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-60001) introduced link values and element weights on the running example, and chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) showed how a link value enters the cost of a crossing. The third place, the relation itself, matters as soon as several tables with very different values meet at a shared set. Figure [7.1] puts the three places side by side on the running example. A link weight wij says how strongly machine i uses part j, for instance the number of operations per week; it is drawn as the shade of a cell or the width of a line. A relation weight λm says how much relation m as a whole should matter compared with the other tables of the schema; it has no counterpart in a single table. An element weight vi or uj says how important an element is regardless of its links, for instance the capacity of a machine or the annual volume of a part; it is drawn as the size of a node.

![Figure 7.1](https://complexsystemsintelligence.github.io/cocross/book/main_web73x.svg)

Figure 7.1. The three places of a weight in a linked-table schema. (a) Link weights are values in a table, here operations per week on the running example, drawn as line widths. (b) Relation weights say how much each table of a star should pull on the shared machine order. (c) Element weights are properties of single elements, here machine capacity in shifts and part volume per week, drawn as node sizes.

What link and element weights do to a table with a clear structure was shown on the running example in section [1.5](https://complexsystemsintelligence.github.io/cocross/book/01-seeing-structure-by-ordering.html#x3-110001.5): they decide between orders that are equally good in the binary view. Co-ordered with the counts of operations and with the machine capacities and part volumes, the running example keeps its two groups and its 11 plain crossings, but puts the parts in the order P4, P2, P7, P5, P3, P6, P1 instead of P4, P2, P7, P5, P6, P1, P3, so that the weighted crossings, 84 in the products of the link values, fall on light links. The rest of the chapter asks what happens when the weights are not a tie-breaker but a source of disagreement, above all between tables.

Table [7.1] lists the kinds of weight the package distinguishes and where each is treated. Link, relation and element weights are the three places; signed, ordinal, missing and uncertain values are properties of link weights that need their own rules. Each row is treated first on a single table and then inside a multipartite network, where the interaction between tables of different size, density and scale is what makes weights hard.

Table 7.1. Kinds of weight, their effect on the order and on the cost of a crossing, and where this chapter treats them.

| Kind | Example | Effect on the order | Cost of a crossing | Section |
|---|---|---|---|---|
| Link | operations, flows, counts | weighted barycentre | product of the two link weights | [7.3] |
| Relation | parts matter more than tools | share of the table in every barycentre | multiplier of the table’s crossings | [7.2] |
| Element | volume, capacity, size | a heavy neighbour pulls harder | crossings at heavy elements cost more | [7.6] |
| Signed | QFD roof, influence,±3scales | a negative link repels | a crossing of a negative link marks an ignored repulsion | [7.4] |
| Ordinal, missing | Likert answers, gaps | rank transform; missing is not zero | missing entries are no links | [7.5] |
| Uncertain | intervals, fuzzy numbers, noise | an ensemble of orders | expected value and spread | [7.7] |
|  |

### 7.2 Relation weights in a multipartite network

A shared set listens to every table it belongs to, and the tables rarely speak with the same voice. In a star around the machines, the machine–part table may hold ninety parts and thousands of operations, while the machine–operator and machine–tool tables hold a handful of zeros and ones. The barycentre of a machine is a weighted mean over all its neighbours in all its tables (chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006)), so a table with many heavy links outvotes a table with few light ones unless the relations are rescaled. Which scaling is right depends on the question, and the package offers four answers: no scaling, the inverse size of Pigler, Fogarassy-Vathy and Abonyi [[1](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@pigler:2016)], equal mass (the default) and balanced tension.

#### 7.2.1 One machine, two tables, three barycentres

A hand example shows the mechanism before any data set. Four machines are linked to ten parts with a weight of five per link and to three operators with a weight of one per link; the parts table holds 90 units of weight and the operator table 4. Machine M1 uses parts P1, P2, P3 and P6, which sit at the scaled positions 0, 1∕9, 2∕9 and 5∕9, and is run by operator O3 at position 1. Figure [7.2] draws the links and the three barycentres of M1.

![Figure 7.2](https://complexsystemsintelligence.github.io/cocross/book/main_web74x.svg)

Figure 7.2. The barycentre of machine M1, linked to four parts with weight five and to one operator with weight one, under three relation weightings. Without scaling the heavy part links decide; the inverse size gives the small operator table more than three times the weight per link of the parts table; equal mass lets both tables pull with the same total force, and M1 moves halfway towards its operator.

Without scaling, every link counts with its own weight, and the barycentre of M1 is

| b=5(0+19+29+59)+1⋅14⋅5+1=0.259, |
|---|

close to the parts. The inverse size multiplies each table by one over the size of its other set, λ=1∕10 for the parts and λ=1∕3 for the operators, and moves M1 to 0.333. Equal mass divides each table by its mean absolute link weight per element, λ=(nA+nB)∕∑ ⁡ij|wij|, which is 0.156 for the parts table (14∕90) and 1.75 for the operators (7∕4); M1 then sits at 0.502, halfway between its parts and its operator. The package computes the factors with order.[relation_scale](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.relation_scale.html) and the pull with order.[set_pull](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.set_pull.html), which is how the numbers on the figure were obtained.

#### 7.2.2 A star with a dominant table

A larger star makes the consequences visible. Thirty machines share three tables: a dense machine–part table with 16128 units of weight (ninety parts, counts from 1 to 29), and two small binary tables, machine–operator with 92 links and machine–tool with 105. The parts table groups the machines into three blocks of consecutive labels; both small tables group them into three other blocks, every third machine together. The tables therefore disagree, and the parts table carries about 175 times the weight of each small one. The listing fits the star under the four weightings; the schema s is built as in the worked example of section [7.8].

```
from cocross import CoCross, context

for how, obj in [("none", "weighted"), ("inverse_size", "weighted"),
                 ("equal_mass", "normalized")]:
    m = CoCross(relation_weighting=how, objective=obj,
                random_state=0).fit(s)
    r = m.crossing_ratios_
    print(f"{how:13s}", {k: round(v, 2) for k, v in r.items()})
bal = context.[balance_weights](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.balance_weights.html)(s, n_iter=3, random_state=0)
m = CoCross(random_state=0).fit(bal)
print("balanced     ",
      {k: round(v, 2) for k, v in m.crossing_ratios_.items()})
print({r.name: round(r.weight, 2) for r in bal.relations})
```

```
none          {’uses’: 0.61, ’runs’: 0.86, ’needs’: 0.86}
inverse_size  {’uses’: 0.61, ’runs’: 0.8, ’needs’: 0.84}
equal_mass    {’uses’: 0.78, ’runs’: 0.35, ’needs’: 0.32}
balanced      {’uses’: 0.66, ’runs’: 0.61, ’needs’: 0.59}
{’uses’: 1.76, ’runs’: 0.66, ’needs’: 0.57}
```

Figure [7.3] shows the three tables under three of the schemes, each table drawn in the machine order of its row of panels and in the order of its own leaf set. Without scaling the parts table wins outright: its crossing ratio, 0.61, is exactly what it reaches when it is ordered alone (0.609), and its three blocks of machines are contiguous (block contiguity 1). The small tables are left close to random, with ratios of 0.858 and 0.861; their stripes are scattered over the whole height of the panels. Under equal mass every table pulls with the same total force, the two small tables agree with each other and outvote the large one, and they become clean staircases with ratios 0.353 and 0.32, while the parts table falls to 0.779. Balanced tension ends between the two extremes, with ratios of 0.664, 0.609 and 0.59.

![Figure 7.3](https://complexsystemsintelligence.github.io/cocross/book/figures/ch07_dominant_heat.png)

Figure 7.3. A star with a dominant table: thirty machines (rows) linked to ninety parts by counts and to nine operators and twelve tools by binary links. Each row of panels is one relation weighting; the number above a panel is the crossing ratio of that table. Without scaling the parts table decides the machine order; with equal mass the two small tables do; balanced tension shares the damage.

Figure [7.4] summarises all four schemes. The left panel gives the crossing ratio of every table under every scheme, with the ratio the table reaches alone as a dotted line in its colour; the distance between a bar and its line is what the table gives up for the others. The right panel measures the same thing on the shared set: the agreement (one minus the undirected Kendall distance) between the machine order of the star and the machine order the table would choose alone. The inverse size behaves like no scaling here, because it corrects for the number of elements but not for density and value scale, and the parts table is not only larger but also denser and heavier. Equal mass hands the machine order to the majority of tables, which is what a modeller wants when every table is one piece of evidence of equal value. Balanced tension gives every table a similar share of the damage.

![Figure 7.4](https://complexsystemsintelligence.github.io/cocross/book/figures/ch07_dominant_ratios.png)

Figure 7.4. The dominant-table star under four relation weightings. Left: crossing ratio of each table; dotted lines mark the ratio each table reaches when ordered alone. Right: agreement between the shared machine order and the order each table gives alone. Without scaling and with the inverse size the parts table decides; equal mass favours the two agreeing small tables; balanced tension shares the cost.

#### 7.2.3 Weights in the update and weights in the objective

The four schemes differ in two places, and the two must be chosen together. The relation weighting acts in the barycentre update, where it sets the pull of each table. The objective, which decides which of several sweeps and restarts is returned, is either the sum of the crossing ratios of the tables (objective="normalized", the default) or the sum of their raw weighted crossings ("weighted"). The ratio treats every table as equally important whatever its weight, which matches equal mass; raw crossings are dominated by the heaviest table, which matches no scaling. Table [7.2] shows what happens with every combination on the dominant star. A mismatch gives a muddled result: with raw weights in the update and ratios in the objective, the estimator returns the orders after sweep 2, before the heavy table has taken over and after the small ones have been disturbed, and no table is served well (ratios 0.686 and 0.782).

Table 7.2. Relation weighting in the update against the objective that selects the result, on the dominant-table star: crossing ratios of the three tables, the sweep whose orders were returned and the number of sweeps of the best run.

| weighting | objective | uses | runs | needs | best sweep | sweeps |
|---|---|---|---|---|---|---|
| none | weighted | 0.61 | 0.86 | 0.86 | 9 | 11 |
| none | normalized | 0.69 | 0.78 | 0.74 | 2 | 4 |
| inverse size | weighted | 0.61 | 0.80 | 0.84 | 8 | 10 |
| inverse size | normalized | 0.70 | 0.66 | 0.63 | 2 | 4 |
| equal mass | weighted | 0.73 | 0.54 | 0.44 | 6 | 8 |
| equal mass | normalized | 0.78 | 0.35 | 0.32 | 2 | 4 |

The formal statement is short. With strength sm (weight times coupling, chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008)) and scale factor cm, the pull of relation m is λm=smcm with

| cm={1none,1∕nBinverse size, | (7.1) |
|---|---|

for a relation stored from set A to set B; the inverse size uses the size of the target set B whichever side is updated, which in a star stored from the centre is the size of the leaf, and a one-mode relation counts its set once. The barycentre of an element i of a shared set is then bi=∑ ⁡mλm ∑jwij(m)xj / ∑mλm ∑j|wij(m)|, the weighted mean over all its tables. The objective is ∑ ⁡msmCm with raw crossings or ∑ ⁡msmCm∕𝔼[Cm] with ratios; the scale factor does not enter it, so the relation weight sm is the only lever that acts on both.

#### 7.2.4 Balancing the tension

Balanced tension adjusts the relation weights until no table carries much more than its share of the crossings. The tension of relation m is its crossing ratio divided by the strength-weighted mean ratio of all active relations,

| tm=ρm∑kskρk∕∑ksk, | (7.2) |
|---|---|

so that tm=1 is an average share and tm>1 means that the table suffers from the compromise. context.[tension](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.tension.html) computes it for any orders; context.[balance_weights](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.balance_weights.html) repeats a fit and a multiplicative update of the weights (algorithm [7.1]).

![Algorithm](https://complexsystemsintelligence.github.io/cocross/book/main_web75x.svg)

Figure [7.5] follows the algorithm on the dominant star, starting from equal mass. At the start the tensions spread by 0.95: the parts table carries 1.61 times the average share, the small tables less than one. Every step moves weight to the strained table; after 4 steps the weights are about 1.76, 0.66 and 0.57 and the spread of the tensions has fallen to 0.07. Most of the change happens in the first step, so the default of three steps is enough in practice.

![Figure 7.5](https://complexsystemsintelligence.github.io/cocross/book/figures/ch07_balance.png)

Figure 7.5. Balancing the dominant-table star from equal mass. Left: relation weights after every step. Right: tensions; the dotted line is an average share. The strained parts table gains weight until all three tables carry a similar share of the crossings.

CoCross(relation_weighting="equal_mass", objective="normalized", ...)

relation_weighting: "equal_mass" (default), "inverse_size" or "none", the factor cm of eq. ([7.1]) in every barycentre update. objective: "normalized" (sum of strength times crossing ratio, default) or "weighted" (sum of strength times raw crossings); pair "none" with "weighted". context.[tension](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.tension.html)(schema, orders, normalized=True) returns tm per relation; context.[balance_weights](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.balance_weights.html)(schema, n_iter=3, eta=1.0, **cocross_kw) returns a copy of the schema with balanced weights (algorithm [7.1]).

The choice among the schemes follows from the question. If the tables are pieces of evidence of equal value, equal mass is right, and it is the default because a modeller who adds a small table usually wants it to be heard. If one table is the subject and the others are background, the background tables should get the role of context with a coupling below one (chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008)) rather than a different scaling. If the values of different tables are on a common scale, such as hours in every table, no scaling with the weighted objective respects that scale. Balanced tension is a fair compromise when no table may be sacrificed, but it hides which table would have liked a different picture; the tensions before balancing are the honest report.

### 7.3 Transforms and correspondence analysis

Heavy-tailed link values need taming before they are averaged. One link of weight a hundred among links of weight one to five pulls its row almost entirely to its column, so that a single entry decides where a whole row goes. The function weights.[transform_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.transform_matrix.html) offers the usual remedies, and weights.[apply_transform](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.apply_transform.html) applies one to selected relations of a schema and returns a new schema. The listing shows the first row of a small count table under four of them.

```
import numpy as np
from cocross import weights

W = np.array([[0, 2, 1, 40],
              [3, 0, 1, 0],
              [1, 5, 0, 2]])
for how in ["log1p", "rank", "binary", "chi2"]:
    T = weights.[transform_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.transform_matrix.html)(W, how)
    print(f"{how:7s}", np.round(np.asarray(T)[0], 2))
```

```
log1p   [0.   1.1  0.69 3.71]
rank    [0.   0.56 0.25 1.  ]
binary  [0. 1. 1. 1.]
chi2    [ 0.    1.97  1.84 16.07]
```

The logarithm shrinks the outlier from forty times the next value to about three times; the rank transform keeps only the order of the values among all links of the table; the binary transform keeps only presence; the chi-square transform divides each entry by the square root of its row and column totals and leaves the outlier large, because its row and column are light. Two further transforms, "row" and "col", divide by row or column sums, and "residual" replaces each entry by its deviation from independence, which turns a count table into a signed one (section [7.4]).

Figure [7.6] applies six transforms to a noisy table of three planted blocks, 24×30 counts with a median of 3 and six entries up to 109, and orders each version with the barycentre method of seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html). All panels show the same values on a logarithmic shade, so that only the order differs, and the title gives the crossing ratio of the original values and the mean block contiguity of rows and columns. Without a transform the six heavy entries are pulled onto the diagonal and the blocks break up (contiguity 0.42), even though the weighted ratio, 0.237, looks good: the heavy entries dominate the weighted count as well. The logarithm (0.75) and the rank transform (1) recover the blocks, while the binary transform throws away too much (0.25) because the noise links count as much as the block links.

![Figure 7.6](https://complexsystemsintelligence.github.io/cocross/book/figures/ch07_transforms.png)

Figure 7.6. One heavy-tailed count table with three planted blocks, ordered after six transforms. Every panel shows the original values on a logarithmic shade; the title gives the crossing ratio of the original values and the block contiguity. The heavy cells decide the order without a transform; the logarithm and the rank transform let the blocks decide.

The comparison is easy to run for any table with seriate.[compare](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.compare.html), which accepts a dictionary of method settings. Table [7.3] reports the crossings and ratio of the original values, the bond energy and Moran’s I of the ordered table for the six transforms and for reciprocal averaging. The weighted crossing count of the original values favours the transforms that let heavy links decide, which is a reminder that a ratio computed on raw heavy-tailed values measures how well the heavy links are served and nothing else; the planted structure is better judged on a transformed or binarised copy, or by the contiguity of known groups when they exist.

Table 7.3. The heavy-tailed table of fig. [7.6]ordered by the barycentre method after six transforms and by reciprocal averaging: crossings and crossing ratio of the original values, bond energy and Moran’s I of the ordered table.

| weighting | crossings | ratio | bond energy | Moran’s I |
|---|---|---|---|---|
| none | 85473 | 0.237 | 5274 | 0.017 |
| log1p | 112209 | 0.312 | 6293 | 0.021 |
| sqrt | 93693 | 0.260 | 5368 | 0.016 |
| rank | 116809 | 0.325 | 7233 | 0.031 |
| binary | 183407 | 0.510 | 5479 | 0.013 |
| chi2 | 73042 | 0.203 | 5353 | 0.018 |
| ra (chi2 scores) | 103491 | 0.288 | 3592 | -0.002 |

#### 7.3.1 The barycentre is a discrete reciprocal averaging

The weighted barycentre has a long history outside graph drawing. In ecology, Hill’s reciprocal averaging [[41](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@hill:1973)] gives every site the weighted average score of the species found there and every species the weighted average score of the sites where it occurs, and repeats until the scores settle. For a table W with row sums ri and column sums sj one round is

| xi←1ri∑jwijyj,yj←1sj∑iwijxi, | (7.3) |
|---|---|

followed by centring and rescaling, and its fixed point is the first non-trivial axis of correspondence analysis (chapter [E](https://complexsystemsintelligence.github.io/cocross/book/e-proofs.html#x22-707000E)). This is the barycentre update of chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005) for one table, except that the barycentre method replaces the scores by their ranks after every step. Co-ordering one table is therefore a rank-normalised reciprocal averaging, and co-ordering a star of tables is a discrete relative of multiple correspondence analysis. The chi-square transform scales by the same row and column totals and is the metric in which correspondence analysis works, which is why it is the natural transform for contingency tables.

Figure [7.7] compares the two methods on two count tables of 40×50, a noisy band and four noisy blocks. Every dot is a row, placed at its position along the first correspondence-analysis axis (seriate.[seriate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.seriate.html)(..., "ra")) and at its position in the barycentre order, and coloured by its planted group. On the band the two orders agree almost perfectly (Spearman 0.99) and have nearly the same crossing ratio. On the blocks they agree on the large scale (0.97), but the first axis mixes neighbouring blocks at their borders, while the crossing count keeps every block contiguous (contiguity 1 against 0.5) at a lower ratio (0.244 against 0.304). A single axis is a compromise between all groups; the rank normalisation and the crossing count make every local neighbourhood count.

![Figure 7.7](https://complexsystemsintelligence.github.io/cocross/book/figures/ch07_ca.png)

Figure 7.7. Rows of two count tables placed by reciprocal averaging (horizontal axis) and by the barycentre method (vertical axis), coloured by planted group. On a band the two orders coincide; on blocks they agree on the large scale but the first correspondence-analysis axis mixes neighbouring blocks at their borders.

### 7.4 Signed tables and the mirror rule

Some links say that two elements should be far apart. In the roof of a house of quality a negative entry marks two engineering characteristics in conflict, such as battery capacity and total mass of an electric bicycle; in an influence matrix a negative entry means that improving one factor worsens another; the interaction scale of the Sustainable Development Goals runs from −3 to +3 [[66](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@nilsson:2016)]. A negative link cannot simply enter the barycentre with a negative weight: the denominator of the weighted mean can then vanish or change sign, positions are pushed outside the range of the set, and the sweeps become unstable.

#### 7.4.1 Repulsion as attraction to the mirror point

The package turns repulsion into attraction. A negative link from u to v pulls u towards the mirror position of v, 1−xv, with the absolute value of the weight. Figure [7.8] shows the rule on one element: u has a positive link of weight two to v1 at position 0.2 and a negative link of weight one to v2 at position 0.1. The negative link pulls u towards the mirror point 0.9, and the barycentre is (2⋅0.2+1⋅0.9)∕3=0.433.

![Figure 7.8](https://complexsystemsintelligence.github.io/cocross/book/main_web76x.svg)

Figure 7.8. The mirror rule. Element uhas a positive link to v1at position 0.2and a negative link to v2at position 0.1. The negative link pulls utowards the mirror point v2′at 1−0.1=0.9, so the barycentre is a convex combination of0.2and 0.9and uis pushed away from v2.

The package computes the same number:

```
import numpy as np
from cocross import Schema, order

s = Schema()
s.add_relation("row", "col", np.array([[2.0, -1.0, 0.0]]))
x = {"row": np.array([0.5]), "col": np.array([0.2, 0.1, 0.9])}
num, den = order.[set_pull](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.set_pull.html)(s, "row", x)
print("barycentre of u:", round(num[0] / den[0], 3))
```

```
barycentre of u: 0.433
```

In general the signed barycentre is

| bu=∑v:wuv>0wuvxv+∑v:wuv<0\|wuv\|(1−xv)∑v\|wuv\|, | (7.4) |
|---|---|

a convex combination of positions in [0,1], so the update is as stable as the unsigned one. In the quadratic energy of chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) the term of a negative link becomes |wuv|(xu−(1−xv))2, a spring to the mirror point, and the signed barycentre is its exact minimiser (chapter [E](https://complexsystemsintelligence.github.io/cocross/book/e-proofs.html#x22-707000E)). The crossing count is mirrored in the same way, as fig. [4.8](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-82015r8) showed, so a crossing involving a negative link signals a repulsion that the order does not respect. The rule has one blind spot: two elements that repel each other and both sit in the middle are each other’s mirror points, so neither the update nor the count pushes them apart, and their other links decide where they go. Spectral methods for signed graphs treat negative edges in the same way, as attraction to the opposite pole [[67](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@kunegis:2010)].

The helpers of cocross.weights prepare signed data. [split_signed](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.split_signed.html) returns the positive and the negative part, [negative_share](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.negative_share.html) the share of the absolute weight that is negative, and [to_signed](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.to_signed.html) centres an unsigned table by rows, columns, both or globally, which turns preferences or scores into signed links:

```
import numpy as np
from cocross import weights
W = np.array([[ 3, -2,  0],
              [-1,  0,  2],
              [ 0,  1, -3]])
pos, neg = weights.[split_signed](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.split_signed.html)(W)
print("positive links", pos.nnz, " negative links", neg.nnz)
print("negative share:", round(weights.[negative_share](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.negative_share.html)(W), 2))
print(weights.[to_signed](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.to_signed.html)(np.array([[1, 3, 5], [2, 2, 5]]), center="row"))
```

```
positive links 3  negative links 3
negative share: 0.5
[[-2.  0.  2.]
 [-1. -1.  2.]]
```

#### 7.4.2 A signed one-mode table, drawn with one order

A signed one-mode table must be drawn with one order on both axes, because rows and columns are the same elements. Figure [7.9] shows 18 goals in three camps with interactions on a scale from −3 to +3, positive within camps and negative between them; 0.37 of the absolute weight is negative. Blue cells are synergies and vermilion cells conflicts, with the shade giving the strength. As recorded, the signed crossing ratio is 0.782, worse than random, and no pattern is visible. Co-ordered with the mirror rule, the ratio falls to 0.231, the three camps form contiguous runs (block contiguity 1) with their synergies in three diagonal blocks, and the conflicts move to the off-diagonal blocks. The strongest repulsion, between the first and the last camp, sits in the two far corners, as the mirror rule intends: the camps that repel each other most are put at opposite ends.

![Figure 7.9](https://complexsystemsintelligence.github.io/cocross/book/figures/ch07_signed_onemode_a.png)

![Figure 7.9](https://complexsystemsintelligence.github.io/cocross/book/figures/ch07_signed_onemode_b.png)

Figure 7.9. A signed one-mode table of goals in three camps (synergies blue, conflicts vermilion, shade = strength from 1 to 3), drawn with one order on both axes. Left: as recorded. Right: co-ordered with the mirror rule; the camps form diagonal blocks of synergies, and the strongest conflicts, between the first and the last camp, sit in the far corners.

Figure [7.10] draws a small signed two-mode table as a bipartite graph, with 14 positive links solid and 6 negative links dashed. The panel titles and the dots count only the crossings between positive links, 30 as recorded and 3 after co-ordering; the signed count of the mirror rule, which also charges the negative links, falls from 62 to 8. In the co-ordered drawing the positive links are short and nearly horizontal, while the negative links run as long diagonals from one end of the layers to the other. In the mirrored count these diagonals are short links, which is why they add few crossings.

![Figure 7.10](https://complexsystemsintelligence.github.io/cocross/book/figures/ch07_signed_bipartite.png)

Figure 7.10. A signed two-mode table of seven factors and eight outcomes, positive links solid and negative links dashed. Left: as recorded. Right: co-ordered with the mirror rule; positive links become short, negative links join the opposite ends of the two layers. The panel titles count the crossings between positive links.

#### 7.4.3 A signed roof inside a QFD chain

Signed tables are most useful as one table among several. The traceability chain of datasets.[traceability_qfd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.traceability_qfd.html) links customer requirements of an electric bicycle to engineering characteristics (the house of quality, importance ratings from 1 to 9), the characteristics to each other (the roof, from −3 to +3), requirements to functions, functions to components, components to each other and components to tests. The roof has 4 synergies and 6 conflicts among 11 characteristics and enters the chain as a context relation with coupling 0.5. Figure [7.11] shows the house and the roof in the characteristic order of the fitted chain. The house becomes a staircase with a crossing ratio of 0.197; in the roof the conflicts of total mass with battery capacity (the strongest, −3), motor torque, ingress protection and lock resistance stand out as the vermilion row and column of C07, which the order places between the groups of characteristics it is in conflict with; the second strong conflict, between motor torque and motor noise, is a vermilion pair further down.

![Figure 7.11](https://complexsystemsintelligence.github.io/cocross/book/figures/ch07_qfd.png)

Figure 7.11. The house of quality (requirements by engineering characteristics, importance 1 to 9) and its signed roof (characteristics by characteristics,−3to +3) in the characteristic order of the co-ordered traceability chain. The roof is a context relation with coupling 0.5.

How much the roof should pull is a modelling decision, and table [7.4] shows its price. The columns give the crossing ratios of the house, the roof and two further tables of the chain, and the mean distance in positions between characteristics joined by a synergy (gap +) and by a conflict (gap −). With the roof supplementary, the house is cleanest (0.124) but the roof is close to random (0.632). As a core relation the roof becomes clean (0.377) and conflicting characteristics are 3 positions apart on average against 1.25 for synergies, while the house pays (0.23). The context role is the compromise the dataset uses: synergies stay close, conflicts are pushed apart, and the house keeps most of its structure. The rest of the chain is hardly affected, because the roof touches only one set.

Table 7.4. The roof of the QFD chain as a supplementary, context and core relation: crossing ratios of four tables of the chain, and the mean distance in positions between characteristics linked by a synergy (gap+) or a conflict (gap −).

| roof as | house | roof | allocation | realisation | gap + | gap − |
|---|---|---|---|---|---|---|
| supplementary | 0.12 | 0.63 | 0.31 | 0.13 | 1.8 | 3.0 |
| context (0.5) | 0.20 | 0.57 | 0.29 | 0.09 | 1.2 | 2.5 |
| core | 0.23 | 0.38 | 0.29 | 0.06 | 1.2 | 3.0 |

### 7.5 Ordinal and missing values

Ordinal values, such as answers on a five-point scale, are a mild form of uncertainty: the order of the values is known, their spacing is not. A barycentre averages the values as if the spacing were known, so the safe transforms are those that depend only on the order of the values: the rank transform, which replaces each value by its rank among all links, and a binary threshold, which keeps only the answers above a level. On a table of 40 respondents and 16 items with a latent gradient (answers 1 to 5 with noise), the agreement between the found and the latent respondent order is 0.96 for the raw answers, 0.97 for the rank transform and 0.94 for the threshold at four. With a clear gradient the three choices agree; the rank transform is the one to prefer when a few answers are extreme.

Missing values are not weights at all, and the difference matters as soon as values are transformed. For crossings and barycentres a missing entry and a zero entry are the same: neither is a link, and a relation stores only links. The package therefore keeps a mask of observed entries (add_relation(..., mask=...), or NaN entries in a dense input, which the schema turns into a mask), exports it with the data and leaves the fit unchanged. The danger lies in transforms that look at all entries. Centring a row of answers to make them signed, as [to_signed](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.to_signed.html) does, subtracts the row mean, and if missing answers are zeros they pull the mean down and become strongly negative links, as if the respondent had rejected every item they skipped.

Figure [7.12] shows a table with missing answers and measures the effect. The heat map on the left draws unobserved entries as hatched cells, which viz.[heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html) does for the entries outside the mask of a relation or for NaN entries of a plain table, so that a missing answer is never mistaken for a low one. Answers of the Likert table are deleted at random, the table is centred by rows in two ways and ordered, and the respondent order is compared with the order found on the complete table, averaged over 5 repetitions. Centring with missing answers as zeros loses agreement fast (0.78 at half the answers missing); centring on the observed answers only and setting the missing ones to the neutral value zero afterwards keeps it higher (0.86). The second treatment is a three-line computation with numpy.nanmean before the table enters the schema, because [to_signed](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.to_signed.html) itself treats every entry as observed; the mask keeps the information which entries were answered:

```
import numpy as np
from cocross import Schema

answers = np.array([[5, 4, np.nan, 1],
                    [np.nan, 2, 2, 5],
                    [4, np.nan, 3, 2]])
observed = ~np.isnan(answers)
centred = answers - np.nanmean(answers, axis=1, keepdims=True)
s = Schema()
r = s.add_relation("respondent", "item",
                   np.where(observed, centred, 0.0), mask=observed)
print(np.round(r.matrix.toarray(), 2))
print("signed:", r.signed, " observed entries:", r.mask.nnz)
```

```
[[ 1.67  0.67  0.   -2.33]
 [ 0.   -1.   -1.    2.  ]
 [ 1.    0.    0.   -1.  ]]
signed: True  observed entries: 9
```

The centred answers become signed links, so that answers above a respondent’s own mean attract and answers below repel by the mirror rule of section [7.4], while the third answer of the third respondent, which equals the respondent’s mean, and the missing answers both carry no link.

![Figure 7.12](https://complexsystemsintelligence.github.io/cocross/book/figures/ch07_missing.png)

Figure 7.12. Missing answers in a Likert table. Left: the table with 30 % of the answers missing (hatched), ordered after centring on the observed answers; darker cells are higher answers. Right: agreement between the respondent order and the order of the complete table for two treatments of the missing answers before row centring. Treating missing as neutral after centring on the observed answers keeps more of the structure than treating missing as zero.

### 7.6 Element weights

Element weights say that some elements matter more than others, regardless of their links. A product made forty thousand times a year should not lose its tools to a product made once; a large university should weigh more than a small one in a ranking. Element weights are given with a set, add_set(name, weights=...), and [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html) uses them by default. The estimator divides the weights of every set by their mean, so that the average element weighs one and a set without weights counts one everywhere, and gives every link (i,j) the weight

| w~ij=wijviuj, | (7.5) |
|---|---|

with vi and uj the normalised weights of the two ends. In the barycentre of element i its own weight vi appears in the numerator and in the denominator and cancels (chapter [E](https://complexsystemsintelligence.github.io/cocross/book/e-proofs.html#x22-707000E)), so a link to a heavy neighbour pulls harder. In the objective a crossing of the links (a,b) and (c,d) costs wabwcdvaubvcud; with weights on one set only, a crossing at a heavy element costs more than one at a light element.

The reported numbers keep the two views apart. crossings_ and crossing_ratios_ of a fitted model are the plain counts of chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004), comparable across fits and methods; objective_ and history_ are element weighted, because they are what the fit minimised. The metric functions take the weights explicitly (metrics.[crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html)(W, rows, cols, row_weights=..., col_weights=...), likewise [crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html) and total_objective(..., element_weights=True)), CoCross(element_weights=False) switches them off, and weights.[apply_element_weights](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.apply_element_weights.html)(schema, sets=None, power=1.0, normalize=False) returns the weighted schema itself, with an optional power that sharpens or softens the weights.

The tool assignment data of datasets.[tool_assignment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.tool_assignment.html) show the trade-off. 60 products with volumes from 320 to 6200 units are linked to the 120 tools they need, and the order of the products and tools decides which products share a tool magazine. The listing fits the star with and without the volumes and measures the product–tool table in both currencies.

```
from cocross import CoCross, datasets, metrics

s, truth = datasets.[tool_assignment](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.tool_assignment.html)(random_state=0)
W = s.relation("uses").matrix
vol = s.sets["product"].weights
for ew in (False, True):
    m = CoCross(element_weights=ew, random_state=0).fit(s)
    p, t = m.orders_["product"], m.orders_["tool"]
    plain = metrics.[crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html)(W, p, t)
    heavy = metrics.[crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html)(W, p, t, row_weights=vol / vol.mean())
    print(f"element_weights={ew!s:5}  plain {plain:.3f}"
          f"  volume-weighted {heavy:.3f}")
```

```
element_weights=False  plain 0.333  volume-weighted 0.351
element_weights=True   plain 0.350  volume-weighted 0.336
```

Each fit wins in its own currency, which is the expected trade-off. Figure [7.13] shows where the difference goes. The left panel plots, for every product, the change of the crossings on its links between the unweighted and the weighted fit against its volume. The light products on the left gain crossings (on average 304 for the lightest fifth), the heavy products on the right lose some (on average −50 for the heaviest fifth): the weighted fit moves the clutter from the important products to the unimportant ones. The right panel varies the power of the volume weights and plots the plain ratio against the volume-weighted ratio. Power zero is the unweighted fit; power one gives the lowest volume-weighted ratio; higher powers make a few very heavy products dominate and the fit worse in both currencies, so the natural weights are the right default. Table [7.5] gives the numbers for four powers, with the crossings on the links of the heaviest fifth of the products as a third currency.

Table 7.5. Power of the volume weights in tool assignment: plain and volume-weighted crossing ratio of the product–tool table, and the crossings on the links of the twenty per cent heaviest products. Power 0 ignores the volumes, power 1 is the default.

| power | plain ratio | volume-weighted ratio | crossings, top 20% |
|---|---|---|---|
| 0 | 0.333 | 0.351 | 20684 |
| 0.5 | 0.337 | 0.345 | 20522 |
| 1 | 0.350 | 0.336 | 20080 |
| 2 | 0.392 | 0.361 | 20635 |

![Figure 7.13](https://complexsystemsintelligence.github.io/cocross/book/figures/ch07_elements.png)

Figure 7.13. Product volumes as element weights in tool assignment. Left: change of the crossings on each product’s links (weighted minus unweighted fit) against the product volume; heavy products lose crossings, light products take them on. Right: plain against volume-weighted crossing ratio as the power of the volume weights grows from 0 to 3 (labels).

### 7.7 Uncertain weights

Weights are often estimates. An expert scores an influence as about two, a count comes from a sample, a fuzzy number gives a range with a most likely value. An order computed from one set of weights hides how much of it is supported by the data. The package answers with an ensemble: draw many perturbed versions of the weights, co-order each, and summarise the positions of every element. weights.[sample_weights](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.sample_weights.html)(schema, n=20, scale=0.3, how="lognormal", rng=None, relations=None, bounds=None) draws mean-preserving log-normal noise (scale is the log standard deviation), bootstrap resamples of the links ("bootstrap"), values uniform in intervals ("interval") or triangular fuzzy numbers through random α-cuts ("fuzzy"); bounds gives explicit intervals or supports per relation. weights.[alpha_cut](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.alpha_cut.html)(low, mode, high, alpha) returns the interval of an α-cut, for example [1.5,3] for the triangular number (1,2,4) at α=0.5. Since an order and its reverse are the same seriation, every sampled order is turned to agree with a reference before positions are compared.

rank.[rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html) runs the procedure for one set and returns one row per element with its median position and an interval between two percentiles. The listing applies it to the centre set of a star of 24 units, thirty indicators and sixteen resources with count weights and three planted blocks.

```
from cocross import datasets, rank

s, _ = datasets.[make_star](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_star.html)(n_centre=24, leaf_sizes=(30, 16), n_blocks=3,
                          density=0.55, noise=0.08, weights="counts",
                          random_state=5,
                          names=("unit", "indicator", "resource"))
df = rank.[rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html)(s, "unit", n_boot=60, scale=0.3,
                         random_state=0, n_init=2)
print(df.head(4).round(2).to_string(index=False))
print(df.tail(3).round(2).to_string(index=False, header=False))
```

```
 element   label  rank  median  lower  upper  mean  width
      13 unit_13     1     1.0    1.0   15.0  3.02   14.0
       5  unit_5     2     2.0    1.0   11.0  3.45   10.0
      20 unit_20     3     3.0    1.0   10.0  3.77    9.0
       8  unit_8     4     5.0    3.0   13.0  5.40   10.0
12 unit_12 22 22.0 21.00 23.05 22.23 2.05
21 unit_21 23 23.0 21.95 24.00 22.50 2.05
 0  unit_0 24 24.0 23.00 24.00 23.72 1.00
```

Figure [7.14] draws all 24 intervals from 60 perturbed co-orderings. The mean width is 7.2 positions and the widest 15. The picture has two parts. The last eight units, one planted block, have narrow intervals: the block sits at the end in every sample and its members keep their places within one or two positions. The first sixteen units, the other two blocks, have intervals that span almost all of the first sixteen positions: the two blocks are similar enough that the noise decides which of them comes first, and the ensemble shows that no order of them is better supported than its reverse. The intervals thus carry information about the data that one order cannot: which boundaries are stable and which elements are interchangeable. Chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010) uses rank intervals to decide which differences in a ranking deserve attention.

![Figure 7.14](https://complexsystemsintelligence.github.io/cocross/book/figures/ch07_intervals.png)

Figure 7.14. Rank intervals of the units of a star from 60 co-orderings with multiplicative noise on every weight: the bar spans the 5th to the 95th percentile of the position, the dot is the median. One block of eight units is pinned to the end; the other two blocks trade places, so their units have wide intervals.

Figure [7.15] summarises an ensemble in one number, the stability of metrics.[stability](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.stability.html): one minus the mean pairwise Kendall distance of the orders, ignoring their direction. It falls as the noise level grows, at a rate that depends on the kind of uncertainty. Log-normal noise with a log standard deviation of 0.8 changes weights by factors of two and more and brings the stability of the unit order down from 0.93 to 0.74; intervals of the same relative half-width keep it at 0.82, and triangular fuzzy numbers, which concentrate near their mode, at 0.87. The bootstrap of the links, which removes and duplicates whole links, is the harshest test, with a stability of 0.73. Which kind to use follows from what is uncertain: the size of known links (log-normal, intervals, fuzzy numbers) or their existence (bootstrap).

![Figure 7.15](https://complexsystemsintelligence.github.io/cocross/book/figures/ch07_stability.png)

Figure 7.15. Stability of the unit order of the star (one minus the mean pairwise Kendall distance over 16 perturbed co-orderings) against the noise level, for log-normal noise, uniform intervals and triangular fuzzy numbers, and for the bootstrap of links (dashed line, no noise level).

### 7.8 Worked example: relation weights in a star with a dominant table

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch07a_relation_weights.ipynb)[This example in the gallery, with its notebook and script: `ch07a_relation_weights.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07a_relation_weights.html)

Thirty machines share three tables: a large, dense machine-part table of operation counts and two small binary tables, machine-operator and machine-tool. The large table groups the machines one way, the two small tables another way. This example asks which table should decide the machine order, compares the four relation weightings of this chapter, studies the parameters of the tension balancing and ends with a recommendation.

The example is the script examples/book/ch07a_relation_weights.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07a_relation_weights.html) shows it with its outputs and offers it as a notebook.

#### 7.8.1 The data

The three tables are generated with a fixed seed. The part table holds counts from 1 to 29 with a density of 0.75 inside its three machine blocks and 0.2 outside; the two small tables are binary with a clear block structure of their own: every third machine together.

```
import numpy as np

from cocross import CoCross, Schema, context, metrics

rng = np.random.default_rng(3)
g_a = np.repeat(np.arange(3), 10)
g_b = np.tile(np.arange(3), 10)


def table(groups, ncol, dens_in, dens_out, counts):
    colg = np.repeat(np.arange(3), int(np.ceil(ncol / 3)))[:ncol]
    p = np.where(groups[:, None] == colg[None, :], dens_in, dens_out)
    m = (rng.random((len(groups), ncol)) < p).astype(float)
    if counts:
        m *= rng.integers(1, 30, size=m.shape)
    return m


w_parts = table(g_a, 90, 0.75, 0.2, True)
w_ops = table(g_b, 9, 0.9, 0.05, False)
w_tools = table(g_b, 12, 0.8, 0.05, False)
perm = rng.permutation(30)
s = Schema()
s.add_set("machine", labels=[f"M{i + 1}" for i in range(30)])
s.add_relation("machine", "part", w_parts[perm], name="uses")
s.add_relation("machine", "operator", w_ops[perm], name="runs")
s.add_relation("machine", "tool", w_tools[perm], name="needs")
for r in s.relations:
    print(
        f"{r.name:6s} {r.matrix.shape}  links {r.matrix.nnz:5d}"
        f"  total weight {r.matrix.sum():8.0f}"
    )
```

```
uses   (30, 90)  links  1071  total weight    16128
runs   (30, 9)  links    92  total weight       92
needs  (30, 12)  links   105  total weight      105
```

#### 7.8.2 Each table alone

The reference for every comparison is the order each table gives when it is ordered alone. Its crossing ratio is the best the table can hope for in the star, and its machine order is what it would like the shared order to be.

```
alone = {}
for r in s.relations:
    s1 = Schema()
    s1.add_set("machine", labels=s.sets["machine"].labels)
    s1.add_relation(
        "machine", r.target, r.matrix.toarray(), name=r.name
    )
    alone[r.name] = CoCross(random_state=0).fit(s1)
    print(
        f"{r.name:6s} alone: ratio "
        f"{alone[r.name].crossing_ratios_[r.name]:.3f}"
    )
```

```
uses   alone: ratio 0.609
runs   alone: ratio 0.273
needs  alone: ratio 0.242
```

#### 7.8.3 Four relation weightings

No scaling and the inverse size are paired with the raw weighted objective, equal mass and balanced tension with the default objective (the sum of crossing ratios). The table gives the ratio of every table and the agreement of the machine order with the order each table gives alone (one minus the undirected Kendall distance).

```
schemes = {
    "none": dict(relation_weighting="none", objective="weighted"),
    "inverse size": dict(
        relation_weighting="inverse_size", objective="weighted"
    ),
    "equal mass": dict(),
}
models = {
    k: CoCross(random_state=0, **kw).fit(s) for k, kw in schemes.items()
}
balanced = context.[balance_weights](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.balance_weights.html)(s, n_iter=3, random_state=0)
models["balanced"] = CoCross(random_state=0).fit(balanced)


def agree(a, b):
    return 1 - metrics.[kendall_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.kendall_distance.html)(a, b, undirected=True)


print("scheme         uses  runs needs | agreement uses runs needs")
for k, m in models.items():
    r = m.crossing_ratios_
    ag = [
        agree(m.orders_["machine"], alone[n].orders_["machine"])
        for n in ("uses", "runs", "needs")
    ]
    print(
        f"{k:13s} {r[’uses’]:.2f}  {r[’runs’]:.2f}  {r[’needs’]:.2f}"
        f" |           {ag[0]:.2f} {ag[1]:.2f}  {ag[2]:.2f}"
    )
```

```
scheme         uses  runs needs | agreement uses runs needs
none          0.61  0.86  0.86 |           0.99 0.54  0.50
inverse size  0.61  0.80  0.84 |           0.96 0.57  0.52
equal mass    0.78  0.35  0.32 |           0.57 0.66  0.83
balanced      0.66  0.61  0.59 |           0.60 0.61  0.68
```

#### 7.8.4 Reading the comparison

Without scaling, and with the inverse size, the part table decides: its ratio equals its ratio alone and the machine order agrees with its own order, while the small tables are close to random. Equal mass hands the order to the two small tables, which agree with each other. Balanced tension ends in between. The tension (context.[tension](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.tension.html)) shows the same in one number per table: above one the table suffers from the compromise.

```
for k in ("none", "equal mass"):
    t = context.[tension](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.tension.html)(s, models[k].orders_)
    print(k, {n: round(v, 2) for n, v in t.items()})
t = context.[tension](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.tension.html)(balanced, models["balanced"].orders_)
print("balanced", {n: round(v, 2) for n, v in t.items()})
```

```
none {’uses’: 0.79, ’runs’: 1.1, ’needs’: 1.11}
equal mass {’uses’: 1.61, ’runs’: 0.73, ’needs’: 0.66}
balanced {’uses’: 1.04, ’runs’: 0.95, ’needs’: 0.93}
```

#### 7.8.5 Parameter study: the balancing exponent

[balance_weights](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.balance_weights.html) multiplies every weight by the tension to the power eta and rescales. The table gives the final weights, the spread of the tensions (largest minus smallest) and the sum of the ratios after three steps. A larger exponent equalises the tensions further, but the sum of the ratios grows: fairness between the tables has a price in total clutter, and the default exponent of one is a middle way.

```
print("eta   w_uses w_runs w_needs  spread  sum of ratios")
for eta in (0.5, 1.0, 2.0):
    b = context.[balance_weights](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.balance_weights.html)(s, n_iter=3, eta=eta, random_state=0)
    mb = CoCross(random_state=0).fit(b)
    tb = context.[tension](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.tension.html)(b, mb.orders_)
    w = {r.name: r.weight for r in b.relations}
    print(
        f"{eta:3.1f}   {w[’uses’]:6.2f} {w[’runs’]:6.2f} {w[’needs’]:7.2f}"
        f"  {max(tb.values()) - min(tb.values()):6.2f}"
        f"  {sum(mb.crossing_ratios_.values()):13.3f}"
    )
```

```
eta   w_uses w_runs w_needs  spread  sum of ratios
0.5     1.62   0.72    0.66    0.40          1.714
1.0     1.76   0.66    0.57    0.12          1.863
2.0     1.94   0.63    0.44    0.03          1.952
```

#### 7.8.6 Parameter study: a relation weight by hand

Instead of balancing, a modeller can set the weight of the part table directly. The sweep shows the trade-off curve between the part table and the small tables under equal mass; every weight is a point on it.

```
print("weight  uses  runs  needs")
for wt in (0.5, 1.0, 2.0, 4.0, 8.0):
    sw = s.copy()
    sw.relation("uses").weight = wt
    m = CoCross(random_state=0).fit(sw)
    r = m.crossing_ratios_
    print(
        f"{wt:6.1f}  {r[’uses’]:.2f}  {r[’runs’]:.2f}  {r[’needs’]:.2f}"
    )
```

```
weight  uses  runs  needs
   0.5  0.81  0.33  0.29
   1.0  0.78  0.35  0.32
   2.0  0.74  0.46  0.43
   4.0  0.64  0.70  0.67
   8.0  0.62  0.81  0.77
```

#### 7.8.7 The picture

The mosaic of the balanced fit shows the three tables in one row of blocks that share the machine order. The part table keeps a visible diagonal and the small tables keep most of their staircases.

```
from cocross import viz

fig = viz.[mosaic](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.mosaic.html)(
    models["balanced"], labels=False, figsize=(4.98, 2.6), title=""
)
```

![Figure 7.16](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch07a_1.png)

Figure 7.16. The dominant-table star after balancing the relation weights: the machine-part, machine-operator and machine-tool tables share the machine order (rows).

#### 7.8.8 What to do next

The choice is a modelling decision, not a tuning problem. If every table is one piece of evidence, keep the default equal mass. If the part table is the subject and the others are background, give the small tables the role of context (chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008)) instead of changing the scaling. Report the tensions in either case: they show which table would have liked a different picture.

### 7.9 Worked example: a signed roof and uncertain ratings in a QFD chain

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch07b_signed_uncertain.ipynb)[This example in the gallery, with its notebook and script: `ch07b_signed_uncertain.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07b_signed_uncertain.html)

The traceability chain of an electric bicycle links customer requirements to engineering characteristics (the house of quality, with importance ratings from 1 to 9), the characteristics to each other (the roof, with synergies and conflicts from -3 to +3), and further to functions, components and tests. This example co-orders the chain with the signed roof, studies how strongly the roof should pull, and then asks how much of the characteristic order survives when the ratings of the house are treated as uncertain, as this chapter recommends.

The example is the script examples/book/ch07b_signed_uncertain.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch07b_signed_uncertain.html) shows it with its outputs and offers it as a notebook.

#### 7.9.1 The chain and its signed roof

The roof is a one-mode relation of the characteristics with negative entries, so the schema marks it as signed; it enters as a context relation with coupling 0.5.

```
import numpy as np

from cocross import CoCross, datasets, metrics, rank, weights

s, truth = datasets.[traceability_qfd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.traceability_qfd.html)(random_state=0)
for r in s.relations:
    print(
        f"{r.name:12s} {r.source:>14s} - {r.target:<14s}"
        f" role {r.role:8s} signed {r.signed}"
    )
roof = s.relation("roof").matrix
pos, neg = weights.[split_signed](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.split_signed.html)(roof)
print(
    "roof: synergy links",
    pos.nnz,
    " conflict links",
    neg.nnz,
    " negative share",
    round(weights.[negative_share](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.negative_share.html)(roof), 2),
)
```

```
qfd             requirement - characteristic role core     signed False
roof         characteristic - characteristic role context  signed True
allocation      requirement - function       role core     signed False
realisation        function - component      role core     signed False
interfaces        component - component      role core     signed False
verification      component - test           role core     signed False
roof: synergy links 8  conflict links 12  negative share 0.62
```

#### 7.9.2 Co-ordering the chain

One fit orders all five sets. The characteristic order is printed with the labels; conflicting characteristics should end up far apart and synergies close together.

```
model = CoCross(random_state=0).fit(s)
for k, v in model.crossing_ratios_.items():
    print(f"{k:12s} crossing ratio {v:.2f}")
lab = s.sets["characteristic"].labels
order = model.orders_["characteristic"]
print([lab[i][:3] for i in order])


def gaps(model):
    """Mean distance of synergy and conflict pairs in the order."""
    p = np.argsort(model.orders_["characteristic"])
    w = np.triu(roof.toarray())
    d = {
        sign: [abs(p[i] - p[j]) for i, j in np.argwhere(sel)]
        for sign, sel in (("+", w > 0), ("-", w < 0))
    }
    return np.mean(d["+"]), np.mean(d["-"])


print("mean gap of synergies %.2f, of conflicts %.2f" % gaps(model))
```

```
qfd          crossing ratio 0.20
roof         crossing ratio 0.57
allocation   crossing ratio 0.29
realisation  crossing ratio 0.09
interfaces   crossing ratio 0.47
verification crossing ratio 0.08
[’C09’, ’C11’, ’C07’, ’C02’, ’C01’, ’C04’, ’C03’, ’C08’, ’C10’, ’C05’, ’C06’]
mean gap of synergies 1.25, of conflicts 2.50
```

#### 7.9.3 How strongly should the roof pull?

The coupling of the roof is swept from 0 (supplementary: only drawn) to 1 (core). The house becomes less clean as the roof gains influence, and the conflicts are pushed apart. The helper changes the role of the roof in a copy of the schema; the original keeps its roof as context.

```
def with_roof(c):
    """A copy of the chain with the roof at coupling c (0: supplementary)."""
    sc = s.copy()
    roof_rel = sc.relation("roof")
    if c == 0:
        roof_rel.role = "supplementary"
    elif c == 1:
        roof_rel.role, roof_rel.coupling = "core", 1.0
    else:
        roof_rel.role, roof_rel.coupling = "context", c
    return sc


print("coupling  house  roof   gap+  gap-")
for c in (0.0, 0.25, 0.5, 0.75, 1.0):
    m = CoCross(random_state=0).fit(with_roof(c))
    g = gaps(m)
    print(
        f"{c:8.2f}  {m.crossing_ratios_[’qfd’]:.2f}"
        f"   {m.crossing_ratios_[’roof’]:.2f}   {g[0]:.2f}  {g[1]:.2f}"
    )
```

```
coupling  house  roof   gap+  gap-
    0.00  0.12   0.63   1.75  3.00
    0.25  0.14   0.60   1.50  2.83
    0.50  0.20   0.57   1.25  2.50
    0.75  0.21   0.49   1.25  2.83
    1.00  0.23   0.38   1.25  3.00
```

#### 7.9.4 Uncertain importance ratings

The ratings of the house of quality are judgements: a 9 might be a 7. [sample_weights](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.sample_weights.html) draws perturbed copies of the schema; only the house is perturbed, as triangular fuzzy numbers around each rating with a relative half-width of 30 per cent.

```
samples = weights.[sample_weights](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.sample_weights.html)(
    s, n=30, scale=0.3, how="fuzzy", rng=0, relations=["qfd"]
)
orders = [
    CoCross(random_state=0, n_init=2).fit(x).orders_ for x in samples
]
stab = metrics.[stability](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.stability.html)(orders, undirected=True)
for k, v in stab.items():
    print(f"{k:14s} stability {v:.3f}")
```

```
requirement    stability 0.988
characteristic stability 0.970
function       stability 0.995
component      stability 0.989
test           stability 0.935
```

#### 7.9.5 Parameter study: how uncertain may the ratings be?

The stability of the characteristic and requirement orders for growing half-widths of the fuzzy ratings, and for the bootstrap of links, which also doubts whether a link exists at all.

```
print("noise          characteristic  requirement")
for sc in (0.1, 0.3, 0.6):
    xs = weights.[sample_weights](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.sample_weights.html)(
        s, n=20, scale=sc, how="fuzzy", rng=0, relations=["qfd"]
    )
    st = metrics.[stability](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.stability.html)(
        [CoCross(random_state=0, n_init=2).fit(x).orders_ for x in xs],
        undirected=True,
    )
    print(
        f"fuzzy {sc:.1f}      {st[’characteristic’]:14.3f}"
        f"  {st[’requirement’]:11.3f}"
    )
xs = weights.[sample_weights](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.weights.sample_weights.html)(
    s, n=20, how="bootstrap", rng=0, relations=["qfd"]
)
st = metrics.[stability](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.stability.html)(
    [CoCross(random_state=0, n_init=2).fit(x).orders_ for x in xs],
    undirected=True,
)
print(
    f"bootstrap      {st[’characteristic’]:14.3f}"
    f"  {st[’requirement’]:11.3f}"
)
```

```
noise          characteristic  requirement
fuzzy 0.1               0.998        1.000
fuzzy 0.3               0.970        0.989
fuzzy 0.6               0.962        0.983
bootstrap               0.705        0.822
```

#### 7.9.6 Rank intervals of the characteristics

[rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html) repeats the perturbation and fit for one set and returns the median position and a 90 per cent interval per element. With fuzzy noise on every relation it shows which characteristics have a firm place in the chain.

```
df = rank.[rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html)(
    s,
    "characteristic",
    n_boot=40,
    noise="fuzzy",
    scale=0.3,
    random_state=0,
    n_init=2,
)
df["label"] = [str(x)[:22] for x in df["label"]]
print(
    df[["label", "median", "lower", "upper", "width"]].to_string(
        index=False
    )
)
```

```
                 label  median  lower  upper  width
  C09 Braking distance     1.0   1.00    5.2   4.20
   C11 Lock resistance     2.0   1.00    3.0   2.00
        C07 Total mass     3.0   3.00    6.1   3.10
    C02 Charging power     4.5   4.00    6.1   2.10
  C01 Battery capacity     5.0   4.00    5.1   1.10
       C04 Motor noise     6.0   4.00    6.0   2.00
      C03 Motor torque     7.0   7.00    9.0   2.00
C08 Ingress protection     8.0   2.95    9.0   6.05
  C10 Service interval     9.0   2.00   10.0   8.00
C05 Control response t    10.0   9.00   10.0   1.00
  C06 Display contrast    11.0  11.00   11.0   0.00
```

#### 7.9.7 The picture

```
from cocross import viz

fig = viz.[rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html)(df, labels=list(df["label"]), title="")
```

![Figure 7.17](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch07b_1.png)

Figure 7.17. Rank intervals of the eleven engineering characteristics of the QFD chain under fuzzy ratings: median position (dot) and 90 per cent interval (bar).

#### 7.9.8 What to do next

Characteristics with narrow intervals have a firm place between the requirements they serve and the conflicts they are part of; those with wide intervals sit between two groups and could be discussed with either. If the order of a pair matters for a decision, check whether their intervals overlap before acting on it. Chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010) turns the same intervals into leagues of a ranking.

In a nutshell: Weights, signs and uncertainty

- A weight can sit on a link, on a relation or on an element; each acts differently on the barycentre and on the cost of a crossing.
- In a multipartite network the relation weighting decides which table shapes the shared order: no scaling and the inverse size let a large dense table dominate, equal mass gives every table the same total pull, balanced tension shares the crossings. Pair the weighting of the update with the matching objective.
- Heavy-tailed values are tamed by the logarithm or the rank transform; the chi-square transform is the metric of correspondence analysis, of which the barycentre is a rank-normalised discrete relative.
- A negative link pulls towards the mirror position 1−x; signed one-mode tables are drawn with one order on both axes, and a signed roof can be a context relation inside a chain.
- Missing values are not zeros: they are no links for the fit, but they must be kept out of centring and other transforms.
- Element weights protect heavy elements at the expense of light ones; uncertain weights give rank intervals and a stability index.
