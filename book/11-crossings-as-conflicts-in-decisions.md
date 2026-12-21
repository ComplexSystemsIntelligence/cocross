# 11 Crossings as conflicts in decisions

> Methods of multi-criteria decision making work with linked tables: alternatives against criteria, criteria against criteria, stakeholders against criteria, customer needs against engineering characteristics.

Source: https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html

## Chapter 11
Crossings as conflicts in decisions

Methods of multi-criteria decision making work with linked tables: alternatives against criteria, criteria against criteria, stakeholders against criteria, customer needs against engineering characteristics. The first half of this chapter presents the classical methods one at a time, each worked by hand on a small purchase decision and then reproduced with cocross.mcdm: the decision matrix and its normalisation, the analytic hierarchy process with its pairwise comparisons, consistency ratio and hierarchy, the analytic network process with its supermatrix, DEMATEL, PROMETHEE with its six preference functions, TOPSIS and the house of quality of QFD. The second half reads the same tables through crossings. After the chapter you will be able to draw a decision problem so that its trade-offs become visible, measure how conflicting its criteria are, order criteria axes, co-order decision chains and chains of houses of quality, and explain why the PROMETHEE ranking and the DEMATEL cause–effect ranking are row-sum heuristics of linear ordering problems whose optimum can differ from them.

### 11.1 Decision problems are linked tables

A decision starts with a set of alternatives, a set of criteria and judgements that connect them. A small workshop that wants to buy a machine tool is the running example of this chapter. Four suppliers have made offers, called A, B, C and D, and the buyer judges them on four criteria: the price in thousands of euros, the throughput in parts per hour, the precision on a ten-point scale given by a test cut, and the service on a ten-point scale from references (table [11.1]). Price is a cost, a criterion to be minimised; the other three are benefits. No offer is best on everything: the cheapest machine, C, is the slowest and the least precise, and the fastest, B, is the dearest. This is what makes the choice hard.

Table 11.1. The running decision of the chapter: four offers for a machine tool and the weights of the four criteria. Price is to be minimised, the other criteria are to be maximised.

| offer | price (k€) | throughput (parts/h) | precision (1–10) | service (1–10) |
|---|---|---|---|---|
| A | 120 | 40 | 7 | 6 |
| B | 150 | 55 | 8 | 7 |
| C | 90 | 30 | 5 | 8 |
| D | 135 | 50 | 9 | 5 |
| direction | minimise | maximise | maximise | maximise |
| weight | 0.47 | 0.28 | 0.16 | 0.09 |

Every method of multi-criteria decision making arranges such information in tables and combines the tables into a ranking. The decision matrix is a table of alternatives against criteria. The pairwise comparisons of the analytic hierarchy process are a table of criteria against criteria, its hierarchy a chain of tables from the goal through the criteria to the alternatives. The supermatrix of the analytic network process consists of blocks that link clusters of elements in both directions. DEMATEL works with a table of factors against factors, PROMETHEE with a table of alternatives against alternatives, and quality function deployment with a chain of tables from customer needs through engineering characteristics to parts and processes. In the language of this book, all of these are relations between entity sets, and a decision model is a schema (chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002)).

The methods reduce the tables to one number per alternative, and in doing so they hide the disagreement that the tables contain. Two criteria that order the offers in opposite directions, two stakeholders who weigh the criteria differently, a ranking that contradicts what most criteria say about a pair of offers: all of these are visible as crossings when the tables are drawn, and countable as crossings when they are not. The chapter keeps the two views apart. Sections 11.2 to 11.9 present the methods one by one, with a hand calculation on the four offers and the same calculation in code, because the crossing reading makes sense only once the method is understood. Sections 11.10 to 11.15 then read the methods through crossings, and section [11.16] says what this reading adds and where it stops.

### 11.2 Normalising and weighting a decision matrix

The decision matrix holds the performance gk(a) of every alternative a on every criterion k, with alternatives in rows and criteria in columns. Its columns are measured in different units, so they cannot be added before they are brought to a common scale, and the direction of every criterion has to be fixed first: for a cost such as price a smaller value is better. Three normalisations are in common use. Min–max normalisation maps the worst value of a column to 0 and the best to 1,

| rk(a)=gk(a)−gkmingkmax−gkmin(benefit),rk(a)=gkmax−gk(a)gkmax−gkmin(cost), | (11.1) |
|---|---|

where gkmin and gkmax are the smallest and the largest value of column k. Vector normalisation divides a column by its Euclidean length, and sum normalisation by its sum,

| rk(a)=gk(a)(∑bgk(b)2)1∕2(vector),rk(a)=gk(a)∑bgk(b)(sum). | (11.2) |
|---|---|

TOPSIS uses the vector normalisation (section [11.8]), and the hierarchy of AHP produces the sum normalisation for measured criteria (section [11.4]). Min–max normalisation stretches every column to the full unit interval, so small differences in a column with little spread count as much as large ones in a column with much spread; the other two keep the ratios of the raw values.

![Figure 11.1](https://complexsystemsintelligence.github.io/cocross/book/main_web91x.svg)

Figure 11.1. The decision matrix of the four offers. (a) The recorded values, the direction of every criterion and the weights. (b) The values after min–max normalisation, with the price reversed so that 1 is always best, and the weighted sum of every offer drawn as a bar. The cheapest offer C wins although it is the slowest and the least precise, because price carries almost half of the weight.

The simplest way to combine the columns is the weighted sum s(a)=∑ ⁡kwkrk(a) with weights wk≥0 that sum to one. Figure [11.1] does it by hand for the four offers. In the price column the cheapest offer C (90) gets 1, the dearest B (150) gets 0, and A (120) lies halfway, r=(150−120)∕(150−90)=0.5. With the weights of table [11.1], which the next section derives from pairwise comparisons, the weighted sums are 0.56 for C, 0.502 for D, 0.46 for B and 0.457 for A, so the ranking is C, D, B, A. C wins on price alone, D is a balanced second, and B and A are separated by a few thousandths, which is no difference for practical purposes.

The same calculation in code uses [decision_chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.decision_chain.html), the builder of section [11.12], whose "performance" relation is the min–max normalised matrix (stored as criteria × alternatives, hence the transpose):

```
import numpy as np
import pandas as pd
from cocross import mcdm

X = pd.DataFrame(
    [[120, 40, 7, 6], [150, 55, 8, 7],
     [90, 30, 5, 8], [135, 50, 9, 5]],
    index=list("ABCD"),
    columns=["price", "throughput", "precision", "service"],
)
w = np.array([0.47, 0.28, 0.16, 0.09])
mx = [False, True, True, True]  # price is a cost
chain = mcdm.[decision_chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.decision_chain.html)([w], X, maximise=mx)
R = chain.relation("performance").matrix.toarray().T
print(pd.DataFrame(R, index=X.index, columns=X.columns).round(2))
print("weighted sum:", (R @ w).round(3))
```

```
   price  throughput  precision  service
A   0.50         0.4       0.50     0.33
B   0.00         1.0       0.75     0.67
C   1.00         0.0       0.00     1.00
D   0.25         0.8       1.00     0.00
weighted sum: [0.457 0.46  0.56  0.502]
```

A weighted sum is compensatory: a poor value on one criterion can be bought back by good values on others, at the exchange rate fixed by the weights and the normalisation. The result therefore depends on both. If the weight of price is varied from 0 to 1 while the other three weights keep their proportions, the winner changes twice, at the price weights 0.37, 0.43: B wins below the first, D in the narrow band between them and C above the second. Min–max normalisation also depends on the set of alternatives, because the best and the worst value of every column define the scale: adding a fifth, very cheap offer changes the normalised prices of the four others and can reverse their order, the rank reversal that much of the decision literature discusses. The methods of the next sections handle these difficulties in different ways, and none of them removes the need to choose.

mcdm.[decision_chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.decision_chain.html)(stakeholder_weights, performance, stakeholders=None, criteria=None, alternatives=None, maximise=None, normalise=True, names=("stakeholder", "criterion", "alternative"))

stakeholder_weights: stakeholders × criteria, the weight every stakeholder gives every criterion (one row for a single decision maker). performance: the decision matrix, alternatives × criteria, array or data frame (its labels are used). maximise: one flag per criterion, False for a cost, whose values are reversed. normalise: min–max normalisation of every criterion to [0,1]. Returns a [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html) with the relations "weights" (stakeholder × criterion) and "performance" (criterion × alternative).

### 11.3 Pairwise comparisons and priorities: AHP

Weights are hard to state directly, and the analytic hierarchy process of Saaty [[79](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@saaty:1977), [80](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@saaty:1990)] asks for something easier: for every pair of criteria, how many times more important is the first than the second? The answers are given on a scale from 1 (equally important) to 9 (extremely more important), with the reciprocal values for the reverse direction (table [11.2]). They fill a positive reciprocal matrix A with aij=1∕aji and ones on the diagonal, so only the n(n−1)∕2 entries above the diagonal are judged.

Table 11.2. Saaty’s scale of pairwise judgements. The even values express intermediate judgements; the reciprocal of a value states the reverse comparison.

| aij | criterion icompared with criterion j |
|---|---|
| 1 | equally important |
| 3 | moderately more important |
| 5 | strongly more important |
| 7 | very strongly more important |
| 9 | extremely more important |
| 2, 4, 6, 8 | intermediate judgements |
| 1/3, 1/5, … | the reverse comparisons |

The buyer of the machine tool judges price twice as important as throughput, three times as important as precision and four times as important as service; throughput twice as important as precision and three times as important as service; and precision twice as important as service. Figure [11.2] shows the resulting matrix. If the judgements came from known weights, every entry would be a ratio aij=wi∕wj and the matrix would be consistent, aijajk=aik for all triples. These judgements are not quite consistent: price is twice throughput and throughput twice precision, which would make price four times precision, but the buyer said three. Small inconsistencies like this are normal, and AHP turns the matrix into weights that respect it as well as possible.

![Figure 11.2](https://complexsystemsintelligence.github.io/cocross/book/main_web92x.svg)

Figure 11.2. The pairwise comparison matrix of the four criteria. The shaded entries above the diagonal are the buyer’s judgements, the grey entries below it their reciprocals. The geometric mean of every row, divided by the sum of the geometric means, gives the priorities drawn as bars; one step of the power method from equal weights already comes close to them. The consistency ratio below the matrix is far under Saaty’s limit of 0.1.

Two ways of computing the priorities are standard. Saaty’s eigenvector method rests on the observation that a consistent matrix satisfies Aw=nw: multiplying the matrix by the weight vector gives n times the weights. For a matrix that is nearly consistent, the priorities are taken from the principal eigenvector,

| Aw=λmaxw,∑iwi=1, | (11.3) |
|---|---|

which the power method finds by multiplying any positive start vector by A again and again and rescaling it to sum one. From equal weights, one multiplication gives the row sums of A, which rescale to 0.446, 0.29, 0.171 and 0.093, already near the eigenvector 0.467, 0.277, 0.16, 0.095. The geometric-mean method of Crawford and Williams [[81](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@crawford:1985)] takes the geometric mean of every row and rescales: the row of price gives (1⋅2⋅3⋅4)1∕4=2.213, and dividing the four row means by their sum 4.741 gives the priorities in fig. [11.2]. It is the least-squares solution on the logarithmic scale, and for a consistent matrix the two methods coincide. Here they differ by at most 0.001; rounded to two decimals, with service rounded down so that the weights sum to one, they are the weights 0.47, 0.28, 0.16 and 0.09 used throughout the chapter.

The principal eigenvalue measures the inconsistency. It is at least n for every positive reciprocal matrix and equals n exactly for a consistent one, so Saaty defines the consistency index and the consistency ratio

| CI=λmax−nn−1,CR=CIRI(n), | (11.4) |
|---|---|

where the random index RI(n) is the mean consistency index of reciprocal matrices filled with random judgements (0.58 for three items, 0.90 for four, 1.12 for five). Saaty’s rule of thumb accepts a matrix with CR≤0.1 and asks the decision maker to revise the judgements otherwise. The buyer’s matrix has λmax=4.031, CI=0.0103 and CR=0.0115, comfortably consistent. In code:

```
A = np.array([[1, 2, 3, 4], [1/2, 1, 2, 3],
              [1/3, 1/2, 1, 2], [1/4, 1/3, 1/2, 1]])
w_eig, cr = mcdm.[ahp_priorities](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_priorities.html)(A)
w_geo, _ = mcdm.[ahp_priorities](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_priorities.html)(A, method="geometric")
print("eigenvector:", w_eig.round(3))
print("geometric:  ", w_geo.round(3))
print("CR:", round(cr, 4), " RI(4):", mcdm.RANDOM_INDEX[4])
```

```
eigenvector: [0.467 0.277 0.16  0.095]
geometric:   [0.467 0.278 0.16  0.095]
CR: 0.0115  RI(4): 0.9
```

![Figure 11.3](https://complexsystemsintelligence.github.io/cocross/book/figures/ch11_ahp_cr.png)

Figure 11.3. What one judgement does to the consistency ratio and to the priorities. The judgement of price against precision is moved along the Saaty scale, all other judgements stay as recorded. Left: the consistency ratio, with Saaty’s limit as a dashed line. Right: the priorities by the eigenvector method (solid) and the geometric-mean method (dashed).

How sensitive are the priorities to a single judgement, and when does the consistency ratio raise the alarm? Figure [11.3] moves the judgement of price against precision along the whole Saaty scale on a logarithmic axis and keeps the other five. The consistency ratio (left) is smallest at the recorded value 3, which lies between the 4 implied by the chain price–throughput–precision (2⋅2) and the 2 implied by the chain price–service–precision (4⋅12), and it stays below 0.1 for every value from 1 to 9 (0.076 at 9). Reversing the judgement is another matter: if the buyer had said that precision is three times as important as price, contradicting the other five judgements, the ratio would be 0.244, and at 1/9 it reaches 0.59. The priorities (right) move smoothly with the judgement, price gaining what precision loses, and the eigenvector and geometric-mean priorities never differ by more than 0.065. The figure shows what the consistency ratio is good for: it detects judgements that contradict the others, but it cannot tell whether a consistent set of judgements is right.

mcdm.[ahp_priorities](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_priorities.html)(pairwise, method="eigen")

pairwise: positive reciprocal matrix, aij = how many times i is preferred to j. method: "eigen" (Saaty’s principal eigenvector) or "geometric" (row geometric means). Returns the priorities, summing to one, and Saaty’s consistency ratio, which is a property of the matrix whichever priorities are used. Related: mcdm.[consistency_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.consistency_ratio.html)(pairwise) returns the ratio alone; mcdm.RANDOM_INDEX is Saaty’s table of random indices by size (1.51 above ten items).

### 11.4 A hierarchy of local priorities

AHP organises a decision as a hierarchy: the goal at the top, the criteria below it, possibly sub-criteria below them, and the alternatives at the bottom. Every element of a level receives local priorities for the elements of the next level, obtained from a pairwise comparison matrix of those elements with respect to it. The buyer compares the four criteria with respect to the goal, which gives the weights of the previous section, and then the four offers with respect to every criterion. For a measured criterion the comparison need not be asked: offer B delivers 55∕30 times the throughput of C, so the comparison matrix of the offers is the matrix of ratios g(a)∕g(b), which is consistent, and its priorities are the measurements divided by their sum, the sum normalisation of section [11.2]. For price, a cost, the ratios are taken of the reciprocal prices, so that C, the cheapest, receives the largest local priority.

![Figure 11.4](https://complexsystemsintelligence.github.io/cocross/book/main_web93x.svg)

Figure 11.4. The AHP hierarchy of the purchase. The width of the upper links is the weight of a criterion; under every criterion the local priorities of the four offers are drawn as bars (from ratio comparisons of the measured values, reciprocal for the price). The global priority of an offer, written under it, is the weighted sum of its local priorities.

The global priority of an alternative is the sum, over all paths from the goal to it, of the products of the local priorities along the path. With one level of criteria this is the weighted sum of the local priorities,

| p(a)=∑kwkℓk(a), | (11.5) |
|---|---|

and with more levels it is the product of the local priority matrices, level after level. Figure [11.4] draws the hierarchy of the purchase with its local and global priorities. C leads with 0.259, followed by D (0.251), B (0.25) and A (0.24), the same order as the weighted sum of section [11.2] but with much smaller differences. Sum normalisation keeps ratios, and the ratios of the measurements are modest: the dearest machine costs only 150∕90 times the cheapest, so the local priorities of every criterion lie between 0.17 and 0.33, while min–max normalisation stretched them from 0 to 1. The ranking is the same; how decisive it looks depends on the normalisation.

In code the levels are given as a list of matrices, goal × criteria and then criteria × alternatives, and [ahp_global_priorities](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_global_priorities.html) multiplies them; [ahp_tree](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_tree.html) turns the same list into a schema whose relations are the local priority tables:

```
local = 
for c in X.columns:
    g = X[c].to_numpy(float)
    g = 1 / g if c == "price" else g      # a cost: cheaper is better
    local.append(mcdm.[ahp_priorities](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_priorities.html)(g[:, None] / g[None, :])[0])
levels = [w[None, :], np.array(local)]   # goal x criteria, criteria x offers
print(mcdm.[ahp_global_priorities](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_global_priorities.html)(levels).round(3))
tree = mcdm.[ahp_tree](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_tree.html)(levels, labels={"criterion": list(X.columns),
                                     "alternative": list(X.index)})
print(tree)
```

```
[0.24  0.25  0.259 0.251]
Schema(sets=[goal(1), criterion(4), alternative(4)], relations=[goal-criterion[core], criterion-alternative[core]], kind=’star’)
```

The schema is a chain of three sets (with the criteria in the middle, the package reports it as a star), and deeper hierarchies give longer chains: sub-criteria add a level, and the default set names become goal, criterion, subcriterion, …, alternative. A hierarchy assumes that the criteria are independent of the alternatives and of each other. When they are not, the hierarchy becomes a network, the subject of the next section.

mcdm.[ahp_tree](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_tree.html)(levels, names=None, labels=None)

levels: local priorities level by level; levels[0] is goal × criteria (one row), the last is ⋯× alternatives; row i of a level holds the priorities of the next level under element i. names: set names, one more than the levels. labels: element names per set. Returns a chain [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html). Related: mcdm.[ahp_global_priorities](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_global_priorities.html)(levels) multiplies the levels and returns the global priorities of the last level.

### 11.5 Feedback between clusters: ANP

The analytic network process [[82](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@saaty:2004)] drops the assumption that influence flows only downwards. Its elements are grouped in clusters, and any cluster may influence any other, itself included. The purchase becomes a network with two clusters, the criteria and the offers, and influence in both directions. The offers depend on the criteria as before: under every criterion they have local priorities. The criteria now also depend on the offers: given a particular offer, how important is each criterion? For the dear offer B the buyer would look harder at the price, for the slow offer C at the throughput, for D, whose service is poor, at the service. These feedback judgements are again priority vectors, one per offer, over price, throughput, precision and service: (0.4,0.3,0.2,0.1) for A, (0.5,0.2,0.2,0.1) for B, (0.3,0.4,0.2,0.1) for C and (0.4,0.3,0.1,0.2) for D. Figure [11.5] places both kinds in one matrix.

![Figure 11.5](https://complexsystemsintelligence.github.io/cocross/book/main_web94x.svg)

Figure 11.5. The purchase as a network of two clusters. Left: influence flows from the criteria to the offers (local priorities) and back (feedback). Right: the supermatrix; columnjholds the priorities of all elements with respect to elementj, the empty diagonal blocks say that no criterion influences another criterion and no offer another offer. The shade of a cell is its value; pr, th, pc and sv are price, throughput, precision and service.

The supermatrix W has one row and one column for every element of every cluster. Its column j holds the priorities of all elements with respect to element j, so the block of the offer rows and the criterion columns is the table of local priorities, and the block of the criterion rows and the offer columns is the feedback. Every column sums to one; when a column has entries in several blocks, cluster weights say how the unit is divided among them. The priorities of the network are what remains after influence has travelled through it many times: the limit of Wtx for a large number of steps t. A network of two clusters that influence only each other is periodic, however. After an odd number of steps all the weight sits in one cluster, after an even number in the other, and the powers never converge. The standard remedy is the Cesàro mean, the average of the first t powers, which does converge,

| x¯t=1t∑s=1tWsx0, | (11.6) |
|---|---|

and whose limit, rescaled within each cluster, gives the priorities of the elements of that cluster.

![Figure 11.6](https://complexsystemsintelligence.github.io/cocross/book/figures/ch11_anp_powers.png)

Figure 11.6. Limit priorities of the purchase network. Left: the weight of the four offers in the successive powers of the supermatrix, starting with all weight on price; it alternates between the two clusters and is zero after every even power. Right: the Cesàro mean of the powers, rescaled within the offers, converges within a few steps.

Figure [11.6] shows both. Starting with all weight on the price, the first power moves it to the offers (in proportion to their local priorities on price), the second back to the criteria (in proportion to the feedback), and so on: the offers carry weight only after odd powers (left). The Cesàro mean (right) settles within a few steps. The limit gives the criteria the weights 0.4, 0.3, 0.175 and 0.125. They were not given by the buyer; they follow from the feedback, and price weighs less than in the hierarchy. The offers end in the order B, C, D, A, with B, the fastest and dearest offer, now in front. All four priorities lie within a few hundredths of each other, so the network says above all that the decision is close, and that its outcome depends on how the buyer’s attention shifts with the offers.

```
F = np.array([[0.4, 0.5, 0.3, 0.4], [0.3, 0.2, 0.4, 0.3],
              [0.2, 0.2, 0.2, 0.1], [0.1, 0.1, 0.1, 0.2]])
clusters = {"criterion": list(X.columns), "alternative": list(X.index)}
blocks = {("alternative", "criterion"): np.array(local).T,
          ("criterion", "alternative"): F}
limit = mcdm.[anp_limit_priorities](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.anp_limit_priorities.html)(clusters, blocks)
print("offers:  ", limit["alternative"].round(3))
print("criteria:", limit["criterion"].round(3))
print(mcdm.[anp_supermatrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.anp_supermatrix.html)(clusters, blocks))
```

```
offers:   [0.239 0.256 0.253 0.252]
criteria: [0.4   0.3   0.175 0.125]
Schema(sets=[criterion(4), alternative(4)], relations=[alternative->criterion[core], criterion->alternative[core]], kind=’pair’)
```

The key ("alternative", "criterion") names the block of the offer rows and the criterion columns, as in the supermatrix. As a schema, the network has one set per cluster and one relation per block, here two parallel relations between the same two sets; inner dependence within a cluster becomes a one-mode relation, and feedback among three or more clusters makes the schema a cycle or a general graph, which co-ordering handles as in chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006).

mcdm.[anp_limit_priorities](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.anp_limit_priorities.html)(clusters, blocks, cluster_weights=None, max_power=1000, tol=1e-12)

clusters: cluster name → element names (or their number). blocks: (a, b)→ the supermatrix block of the rows of cluster a and the columns of cluster b. cluster_weights: weights of the blocks; by default every column of the supermatrix is simply rescaled to sum one. max_power, tol: the Cesàro mean of the powers stops when it changes by less than tol or after max_power steps. Returns the priorities of every cluster’s elements, rescaled within the cluster. Related: mcdm.[anp_supermatrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.anp_supermatrix.html)(clusters, blocks, context=()) builds the schema; blocks listed in context get the context role.

### 11.6 Cause and effect among factors: DEMATEL

DEMATEL (decision making trial and evaluation laboratory) looks at a different question: not which alternative is best, but which of several interrelated factors are causes and which are effects [[83](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@si:2018)]. Experts rate the direct influence of every factor on every other on a scale from 0 (none) to 4 (very strong), which gives a square direct influence matrix A. Before the workshop introduces its new machine, the production manager rates four barriers: missing operator skills, maintenance, downtime and scrap. Skills influence maintenance (2), downtime (3) and scrap (3); maintenance influences skills a little (1), downtime strongly (3) and scrap a little (1); downtime influences maintenance (1) and scrap (2); scrap influences downtime (2). Figure [11.7] draws these judgements as a directed graph and as a matrix.

![Figure 11.7](https://complexsystemsintelligence.github.io/cocross/book/main_web95x.svg)

Figure 11.7. The direct influence of four barriers to introducing the new machine, rated from 0 to 4. Left: as a directed graph, arrow width proportional to the rating; the two barriers that turn out to be effects are vermilion. Right: as a matrix with its row and column sums; the largest of them scales the matrix.

Influence propagates: missing skills cause more maintenance work, which causes more downtime. DEMATEL adds up the direct influence and all indirect influences along paths of every length. The matrix is first scaled by the largest row or column sum s, X=A∕s, which makes the powers of X shrink, and the total relation matrix is the sum of the geometric series,

| T=X+X2+X3+⋯=X(I−X)−1. | (11.7) |
|---|---|

Its row sums Di measure how much factor i influences the others, its column sums Ri how much it is influenced. The sum Di+Ri, the prominence, says how central a factor is; the difference Di−Ri, the relation, separates net causes (D−R>0) from net effects (D−R<0). By hand, with s=8: the direct influence of skills on downtime is 3∕8=0.375; paths of length two add (2∕8)(3∕8) through maintenance and (3∕8)(2∕8) through scrap, 0.1875 together; longer paths add the rest of the total t=0.67. In code:

```
direct = np.array([[0, 2, 3, 3], [1, 0, 3, 1],
                   [0, 1, 0, 2], [0, 0, 2, 0]])
barriers = ["skills", "maintenance", "downtime", "scrap"]
schema, table = mcdm.[dematel](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.dematel.html)(direct, labels=barriers)
print(table.round(3))
```

```
                 D      R    D+R    D-R   group
skills       1.661  0.204  1.864  1.457   cause
maintenance  1.114  0.631  1.745  0.482   cause
downtime     0.615  1.642  2.257 -1.027  effect
scrap        0.404  1.316  1.720 -0.912  effect
```

![Figure 11.8](https://complexsystemsintelligence.github.io/cocross/book/figures/ch11_dematel_map.png)

Figure 11.8. The cause–effect diagram of the four barriers: prominenceD+Ragainst relation D−R. Causes lie above the horizontal line, effects below it. Arrows show the total influences above their mean, wider for stronger influence.

The cause–effect diagram of fig. [11.8] plots the prominence against the relation. Skills and maintenance are the causes, downtime and scrap the effects. Downtime is the most prominent barrier, involved in more influence than any other, yet it is an effect: fighting downtime directly treats a symptom, and the diagram points to operator skills, the strongest cause, as the lever. The arrows, drawn for total influences above their mean 0.29, show the routes: from skills to all three others, and from maintenance to downtime. Section [11.15] reads the total relation matrix as a one-mode table and shows that ranking by D−R is, once more, a row-sum heuristic of a linear ordering problem.

mcdm.[dematel](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.dematel.html)(direct, labels=None, name="factor", threshold=None)

direct: square direct influence matrix. labels: factor names. name: the set name of the schema. threshold: drop total relations below it ("mean": the mean of the total relation matrix), the usual way to keep only the strong influences. Returns a one-mode [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html) with the relation "total" (diagonal removed) and a data frame with D, R, D+R, D-R and group (cause or effect) per factor.

### 11.7 Outranking by pairwise preferences: PROMETHEE

PROMETHEE [[84](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@brans:1985)] compares the alternatives in pairs, criterion by criterion, instead of scoring each alternative on its own. For a criterion k and two alternatives a,b, the difference d=gk(a)−gk(b) (reversed for a cost) is turned into a preference degree Pk(d)∈[0,1] by a preference function, and the preferences are aggregated with the weights,

| π(a,b)=∑kwkPk(gk(a)−gk(b)). | (11.8) |
|---|---|

Brans and Vincke proposed six shapes of preference function, the generalised criteria, all zero for d≤0 (fig. [11.9]). The usual criterion gives full preference to any positive difference. The U-shape ignores differences up to an indifference threshold q; the V-shape grows linearly up to a preference threshold p; the level criterion gives one half between q and p and one above p; the linear criterion combines an indifference zone up to q with a linear rise to p; the Gaussian rises smoothly with spread s. The thresholds are in the units of the criterion, which is how PROMETHEE avoids normalisation: a buyer can say that price differences below 5 k€ do not matter and differences above 30 k€ matter fully.

![Figure 11.9](https://complexsystemsintelligence.github.io/cocross/book/figures/ch11_pref_functions.png)

Figure 11.9. The six preference functions of PROMETHEE, drawn for an indifference thresholdq=0.5, a preference threshold p=1.5and a Gaussian spread s=1. Each turns the difference dbetween two alternatives on one criterion into a preference degree between 0 and 1.

From the aggregated preferences PROMETHEE computes, for every alternative, the leaving flow ϕ+(a), the mean preference of a over the others, and the entering flow ϕ−(a), the mean preference of the others over a,

| ϕ+(a)=1n−1∑b≠aπ(a,b),ϕ−(a)=1n−1∑b≠aπ(b,a),ϕ(a)=ϕ+(a)−ϕ−(a). | (11.9) |
|---|---|

PROMETHEE I keeps the two flows apart and ranks a before b only when both flows agree, a partial order that admits incomparable pairs; PROMETHEE II ranks by the net flow ϕ, a complete order.

![Figure 11.10](https://complexsystemsintelligence.github.io/cocross/book/main_web96x.svg)

Figure 11.10. PROMETHEE for the four offers with the usual criterion. Entry(a,b)is the weight of the criteria on which ais strictly better than b; the leaving flow is the mean of a row, the entering flow the mean of a column, and the net flow their difference, drawn as a bar.

With the usual criterion the preference of a over b is simply the weight of the criteria on which a is strictly better. A is cheaper than B and worse on the other three criteria, so π(A,B)=0.47 and π(B,A)=0.28+0.16+0.09=0.53. Figure [11.10] fills the whole matrix and computes the flows. The leaving flow of C is (0.56+0.56+0.56)∕3=0.56, its entering flow 0.44, its net flow 0.12; the ranking by net flow is C, D, A, B. Compared with the weighted sum, A and B have changed places. The usual criterion counts only who is better on a criterion, not by how much, so B’s lead of 15 parts per hour over A counts no more than a lead of one part per hour would. In code, the matrix and the flows are one call each:

```
pi = mcdm.[preference_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.preference_matrix.html)(X, w, maximise=mx)
print(pd.DataFrame(pi, index=X.index, columns=X.index).round(2))
print(mcdm.[promethee_flows](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.promethee_flows.html)(X, w, maximise=mx).round(3))
```

```
      A     B     C     D
A  0.00  0.47  0.44  0.56
B  0.53  0.00  0.44  0.37
C  0.56  0.56  0.00  0.56
D  0.44  0.63  0.44  0.00
   phi_plus  phi_minus    phi  rank
A     0.490      0.510 -0.020     3
B     0.447      0.553 -0.107     4
C     0.560      0.440  0.120     1
D     0.503      0.497  0.007     2
```

Graded preference functions take the size of the differences into account. With V-shaped functions and preference thresholds of 30 k€, 15 parts per hour and 2 points on the two scales, the call promethee_flows(X, w, preference="v-shape", p=[30, 15, 2, 2], maximise=mx) gives the net flows 0.136, 0.026, −0.072 and −0.091 for C, D, A and B, the same order C, D, A, B with larger gaps between C and the rest. A list of types sets one preference function per criterion, and q, p and s accept one value per criterion.

![Figure 11.11](https://complexsystemsintelligence.github.io/cocross/book/figures/ch11_prom_types.png)

Figure 11.11. Ranks of twelve offers under the six preference functions, with thresholds proportional to the spread of each criterion. Each column is a PROMETHEE II ranking (1 = best); the coloured lines are the offers whose ranks change most.

How much does the choice of preference function matter? Figure [11.11] ranks twelve offers of a larger purchase problem (eight criteria, introduced in section [11.11]) with each of the six types, the thresholds set to a quarter of the standard deviation of each criterion for q and one standard deviation for p. Most offers keep their ranks; the changes are local swaps of neighbours, the largest Kendall distance between any two of the six rankings is 4 of the 66 pairs, and the first place goes to one of O06, O10, depending on the function. The choice of function matters less than the weights, but it decides close calls, and the close calls are often what the decision maker cares about. Mareschal and Brans [[85](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@mareschal:1988)] complement the flows with the GAIA plane, a projection of the alternatives and criteria that shows which criteria pull in which direction; the conflict maps of section [11.11] give a related picture through crossings.

mcdm.[promethee_flows](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.promethee_flows.html)(performance, weights=None, preference="usual", q=None, p=None, maximise=None, s=None)

performance: alternatives × criteria. weights: rescaled to sum one; equal by default. preference: one of mcdm.PREFERENCE_FUNCTIONS ("usual", "u-shape", "v-shape", "level", "linear", "gaussian") or one per criterion. q, p, s: indifference threshold (default 0), preference threshold (default 1) and Gaussian spread (default (q+p)∕2), in criterion units, scalars or one per criterion; set them, because the defaults rarely fit. Returns phi_plus, phi_minus, phi and rank (1 = best) per alternative. Related: mcdm.[preference_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.preference_matrix.html)(...) with the same parameters returns the matrix π.

### 11.8 Distance to the ideal: TOPSIS

TOPSIS [[86](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@hwang:1981)] ranks alternatives by their distance to an ideal and an anti-ideal alternative. It normalises every column by its Euclidean length, multiplies it by its weight, vk(a)=wkgk(a)∕∥gk∥, and forms the ideal v+ from the best value of every column (the largest for a benefit, the smallest for a cost) and the anti-ideal v− from the worst. With the Euclidean distances d+(a) and d−(a) of an alternative to the two, the closeness

| C(a)=d−(a)d+(a)+d−(a) | (11.10) |
|---|---|

is 1 for an alternative that coincides with the ideal and 0 for one that coincides with the anti-ideal. For the four offers, the length of the price column is (1202+1502+902+1352)1∕2=251.446, so the weighted normalised price of C is 0.47⋅90∕251.446=0.168, the smallest of the column and the ideal price.

![Figure 11.12](https://complexsystemsintelligence.github.io/cocross/book/figures/ch11_topsis_geometry.png)

Figure 11.12. TOPSIS with two criteria, price (weight 0.6) and throughput (weight 0.4). The offers in the weighted normalised space, the ideal (star) and anti-ideal (cross), and the distances to them (dashed and dotted). The number next to an offer is its closeness.

The geometry is easiest to see with two criteria. Figure [11.12] keeps only price and throughput, with weights 0.6 and 0.4. The ideal combines the price of C with the throughput of B, a machine that does not exist; the anti-ideal combines the price of B with the throughput of C. Offer C lies directly below the ideal and directly left of the anti-ideal, so it is close to the first and far from the second, and its closeness is the largest; the order is C, D, A, B. With all four criteria and the chapter’s weights the calculation is one call:

```
print(mcdm.[topsis](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.topsis.html)(X, w, maximise=mx).round(3))
```

```
   d_plus  d_minus  closeness  rank
A   0.077    0.068      0.468     3
B   0.113    0.086      0.432     4
C   0.089    0.114      0.561     1
D   0.088    0.081      0.479     2
```

TOPSIS gives the order C, D, A, B, the same as PROMETHEE II with the usual criterion. Like the weighted sum it is compensatory, and like min–max normalisation its ideal depends on the set of alternatives, so adding or removing an offer can change the order of the others. Its distances are Euclidean, which penalises a large deficit on one criterion more than several small ones: an offer that is mediocre everywhere can beat one that is excellent on three criteria and poor on the fourth.

mcdm.[topsis](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.topsis.html)(performance, weights=None, maximise=None)

performance: alternatives × criteria, raw values (costs are not negated). weights: rescaled to sum one; equal by default. maximise: one flag per criterion; a cost takes its minimum as the ideal. Returns d_plus, d_minus, closeness and rank (1 = best) per alternative.

### 11.9 The house of quality: QFD

Quality function deployment translates what customers want into what engineers design [[30](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@chan:2002), [87](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@akao:1990)]. Its central table, the house of quality, lists the customer needs in rows with their importance, the engineering characteristics in columns, and in every entry how strongly a characteristic serves a need, conventionally on the scale 9 (strong), 3 (medium), 1 (weak) and 0 (none). A triangular roof above the columns records how the characteristics interact: a positive entry where improving one helps the other, a negative entry where it hurts. The buyer of the machine tool, now in the role of the manufacturer’s customer, has three needs: high output (importance 5), accurate parts (4) and low running cost (3). The manufacturer has four characteristics to work with: spindle speed, frame rigidity, tool-change time and energy use. Figure [11.13] draws the house.

![Figure 11.13](https://complexsystemsintelligence.github.io/cocross/book/main_web97x.svg)

Figure 11.13. A house of quality for the machine tool. Rows: the customer needs with their importance; columns: the engineering characteristics; cells: the strength of every relationship (9, 3, 1). The roof marks a synergy (spindle speed and rigidity,+) and a conflict (spindle speed and energy use,−). The technical importance of a characteristic is the importance-weighted column sum, normalised below it.

The technical importance of a characteristic is the importance-weighted sum of its column, tj=∑ ⁡ivimij. Spindle speed serves high output strongly, accurate parts weakly and low running cost moderately, so t=5⋅9+4⋅1+3⋅3=58; rigidity gets 41, tool change 48 and energy use 27. Divided by their sum 174, they say where the engineering effort should go: spindle speed first (0.333), tool change second (0.276). The roof warns that the most important characteristic conflicts with energy use, which serves the third need: a faster spindle draws more power, and the design has to find a balance.

QFD does not stop at one house. The characteristics become the rows of a second house whose columns are the parts (spindle unit, frame, tool changer, drive), the parts the rows of a third with the processes, and the processes the rows of a fourth with the production operations. The importance travels down the chain, vl+1∝vlMl, house after house:

```
house = pd.DataFrame(
    [[9, 1, 9, 0], [1, 9, 0, 0], [3, 0, 1, 9]],
    index=["high output", "accurate parts", "low running cost"],
    columns=["spindle speed", "rigidity", "tool change", "energy use"])
house2 = np.array([[9, 1, 0, 3], [1, 9, 0, 0], [0, 1, 9, 1], [3, 0, 1, 9]])
roof = np.array([[0, 1, 0, -1], [1, 0, 0, 0],
                 [0, 0, 0, 0], [-1, 0, 0, 0]])
levels = mcdm.[qfd_propagate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.qfd_propagate.html)([5, 4, 3], [house, house2])
for name, v in zip(["needs", "characteristics", "parts"], levels):
    print(f"{name:16s}", v.round(3))
print(mcdm.[qfd_houses](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.qfd_houses.html)([house, house2], roof=roof))
```

```
needs            [0.417 0.333 0.25 ]
characteristics  [0.333 0.236 0.276 0.155]
parts            [0.315 0.233 0.225 0.228]
Schema(sets=[need(3), characteristic(4), part(4)], relations=[house1[core], house2[core], roof[context]], kind=’star’)
```

The spindle unit receives the largest share of the importance (0.315); the other three parts are almost equal. [qfd_houses](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.qfd_houses.html) turns the chain into a schema: the houses are the core relations of a chain of sets, and the roof is a signed one-mode relation on the characteristics with the context role. Section [11.14] co-orders such a chain, and chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014) follows a requirement–function–component–test chain with a house of quality at its head.

mcdm.[qfd_houses](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.qfd_houses.html)(matrices, roof=None, names=None, roof_set=None, roof_coupling=0.5)

matrices: the relationship matrices of the houses (needs × characteristics, characteristics × parts, …), arrays or data frames. roof: signed, symmetric correlation matrix of a set (positive = synergy, negative = conflict). names: set names; default need, characteristic, part, process, operation. roof_set: the set of the roof, default the second. roof_coupling: strength of the roof as a context relation. Returns a [Schema](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.schema.Schema.html) with the relations house1, house2, … and roof. Related: mcdm.[qfd_propagate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.qfd_propagate.html)(importance, matrices) returns the normalised importance of every level, usable as anchors.

### 11.10 Decision models as schemas

Every method of the previous sections works with tables that link sets, and table [11.3] collects them. The decision matrix is a single relation between alternatives and criteria; with several stakeholders it grows into a chain. The AHP hierarchy is a chain of local priority tables, the ANP supermatrix a set of blocks between clusters with feedback, the houses of quality a chain with a signed roof. DEMATEL and PROMETHEE work with one-mode tables, factors against factors and alternatives against alternatives. Once a decision model is a schema, everything in the earlier chapters applies to it: it can be drawn, co-ordered, segmented into cells and anchored.

Table 11.3. Decision methods as schemas, and what the crossing reading adds to them.

| Method | Tables | Schema | What crossings add |
|---|---|---|---|
| Decision matrix | alternative×criterion | pair | crossings between criterion axes are trade-offs; conflict map and index; axis order |
| Decision chain | stakeholder×criterion, criterion×alternative | chain | which stakeholders each group of alternatives serves |
| AHP | local priorities, goal to alternatives | chain (tree) | groups in the hierarchy |
| ANP | blocks of the supermatrix | pair, cycle or general | orders within the clusters |
| PROMETHEE | preference matrix | one-mode | net flow as the row-sum heuristic of a linear ordering problem |
| QFD | houses of quality, signed roof | chain with a signed loop | joint modules of all houses; importance as an anchor |
| DEMATEL | total relation | one-mode, signed net influence | groups of mutually reinforcing factors; causal order as a linear ordering problem |
|  |

What does a crossing mean in a decision table? It depends on the table, and the remaining sections take the cases in turn. Between two criterion axes, a crossing is a pair of alternatives in a trade-off (section [11.11]). In a chain of stakeholders, criteria and alternatives, crossings in the weights table are stakeholders who pull in different directions (section [11.12]). Between a ranking and the criteria, a crossing is a criterion that disagrees with the ranking about a pair, which turns ranking into a linear ordering problem (section [11.13]). In a chain of houses, few crossings mean that needs, characteristics and parts fall into modules (section [11.14]); in a causal table, influences that point backwards are the analogue of crossings (section [11.15]).

### 11.11 Crossings between criteria are trade-offs

Draw every criterion as a vertical axis, place the alternatives on each axis by their normalised performance with the best at the top, and join the places of every alternative by a line: the decision matrix becomes a parallel-coordinates drawing. Between two neighbouring axes, the lines of two alternatives cross exactly when the two criteria order them in opposite directions. A crossing is a trade-off: to have the advantage of one alternative on the first criterion, the decision maker must accept its disadvantage on the second. Figure [11.14] draws the four offers. Between price and throughput all six pairs cross, because every cheaper offer is also slower; between throughput and precision only one pair crosses, because the two criteria largely agree.

![Figure 11.14](https://complexsystemsintelligence.github.io/cocross/book/main_web98x.svg)

Figure 11.14. The four offers as parallel coordinates. Each axis is a criterion with the best value at the top (the price axis reversed), each coloured line an offer, each vermilion dot a crossing: a pair of offers that the two neighbouring criteria order in opposite directions. Right: the conflict matrix counts these crossings for every pair of criteria, neighbours or not (pr, th, pc, sv: price, throughput, precision, service).

The count of crossings does not depend on where the axes stand or how they are scaled; it depends only on the two orders that the criteria induce. For criteria k and l it is

| Kkl=#{{a,b}:(gk(a)−gk(b))(gl(a)−gl(b))<0}, | (11.11) |
|---|---|

the number of discordant pairs of alternatives, which is the Kendall distance between the two rankings (chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010)); ties on either criterion are not conflicts. The matrix K is the conflict matrix of the decision problem. For the four offers it is the matrix on the right of fig. [11.14]: price conflicts with throughput on all 6 pairs and with precision on 5, throughput and precision conflict on 1 pair only, and service conflicts with precision on 5. Because a crossing count is invariant to any increasing transformation of a criterion, the conflict matrix needs no normalisation, and no choice of scale can change it.

Parallel coordinates compare only neighbouring axes, so the order of the axes decides which conflicts the drawing shows. The best order puts criteria that agree next to each other and shows every trade-off between neighbours only once: it is the order with the smallest sum of conflicts between neighbours, a shortest Hamiltonian path through the conflict matrix, which [axis_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.axis_order.html) finds exactly by dynamic programming for up to twelve criteria. For the four offers the recorded order has 6+1+5=12 crossings between neighbours, the best order precision, throughput, service, price only 7:

```
K = mcdm.[conflict_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_matrix.html)(X, maximise=mx)
print(K)
print("conflict index:", round(mcdm.[conflict_index](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_index.html)(X, w, maximise=mx), 3))
order, cost = mcdm.[axis_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.axis_order.html)(K)
print("axis order:", list(X.columns[order]), "crossings:", cost)
```

```
            price  throughput  precision  service
price         0.0         6.0        5.0      2.0
throughput    6.0         0.0        1.0      4.0
precision     5.0         1.0        0.0      5.0
service       2.0         4.0        5.0      0.0
conflict index: 1.467
axis order: [’precision’, ’throughput’, ’service’, ’price’] crossings: 7.0
```

The conflict index summarises the matrix in one number. If the criteria ranked the alternatives independently at random, every pair of criteria would cross on half of the untied pairs of alternatives. The conflict index divides the weighted sum of the observed crossings by the weighted sum of these expectations,

| CIconf=∑k<lwkwlKkl∑k<lwkwl𝔼[Kkl],𝔼[Kkl]=12ukul(n2), | (11.12) |
|---|---|

where uk is the number of pairs that criterion k does not tie. The index is 0 when all criteria agree, about 1 when they are unrelated and above 1 when they are systematically opposed; it makes decision problems of different sizes comparable. The four offers have an index of 1.467: their criteria are opposed, which is why every method found the decision close.

![Figure 11.15](https://complexsystemsintelligence.github.io/cocross/book/figures/ch11_conflict_map.png)

Figure 11.15. Conflict map of a purchase decision with 20 offers and 8 criteria: the share of the 190 pairs of offers that each pair of criteria orders in opposite directions, with the criteria in the order of fewest conflicts between neighbours. Dark cells are strong trade-offs.

A conflict map is the conflict matrix with its criteria ordered so that criteria that agree sit together, which makes the blocks of mutual conflict visible (chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012)). Figure [11.15] shows it for a larger purchase decision: 20 offers judged on 8 criteria, generated so that better machines are also dearer to buy and to run, while delivery time, service and warranty vary independently. The cost-like criteria, price and running cost, form one block, the performance criteria throughput, reliability and precision another; inside each block the conflict is low (price and running cost disagree on only 54 of the 190 pairs), between them it is high (price and precision disagree on 143). Delivery time, service and warranty conflict with everything about half of the time, which is what unrelated criteria do; service and warranty, for instance, disagree on 88 pairs. The real trade-off of this decision is the dark rectangle between the two blocks.

![Figure 11.16](https://complexsystemsintelligence.github.io/cocross/book/figures/ch11_axes.png)

Figure 11.16. The purchase decision of fig. [11.15]as parallel coordinates, in the recorded order of the criteria (top) and in the order with the fewest crossings between neighbouring axes (bottom). Every grey line is an offer, every vermilion dot a crossing; the best value of every criterion is at the top.

Figure [11.16] shows what the axis order does to the drawing. In the recorded order (top) the cost criteria stand at the left, the delivery time between them and the performance criteria, and service and warranty at the right; 519 crossings fill all gaps more or less evenly. In the order of [axis_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.axis_order.html) (bottom), 447 crossings remain, and they are concentrated: the performance criteria stand side by side with few crossings between them, and the gap where the drawing passes from the performance block to the cost block, through the unrelated criteria, carries the trade-off. The total number of crossings is fixed by the conflict matrix; the order decides where the reader meets them.

![Figure 11.17](https://complexsystemsintelligence.github.io/cocross/book/figures/ch11_conflict_rho.png)

Figure 11.17. The conflict index of random decision problems with 15 alternatives and six criteria. Right of zero, all criteria share a common factor of the given strength; left of zero, the factor splits the criteria into two groups of three that it pulls in opposite directions. The line is the mean of 20 problems, the band their 10th to 90th percentiles.

The conflict index behaves as fig. [11.17] shows. With independent criteria it is close to 1 (0.989 at zero factor strength). When all criteria share a common factor, so that good alternatives tend to be good on everything, the index falls, to 0.272 for a factor of strength 0.95: the decision is easy. When the factor splits the criteria into two opposed groups, the index exceeds 1 (1.144 for strength 0.95) but not by much, because the pairs of criteria within a group still agree. The index is an average, and an average can hide structure: the purchase decision of fig. [11.15] has an index of 1.013, the value of unrelated criteria, although its map shows two strongly opposed blocks. The index says how hard a decision is overall; the map says why.

The conflict matrix counts trade-offs per pair of criteria; [trade_off_pairs](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.trade_off_pairs.html) turns the view around and lists the pairs of alternatives in the strongest trade-off. For a pair (a,b) it sums the weights of the criteria favouring a and of those favouring b, and the smaller of the two sums is the strength of the trade-off, zero when one alternative dominates the other:

```
t = mcdm.[trade_off_pairs](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.trade_off_pairs.html)(X, w, maximise=mx, top=3)
print(t[["a", "b", "a_better", "b_better", "strength", "crossings"]])
```

```
   a  b  a_better  b_better  strength  crossings
0  A  B      0.47      0.53      0.47          3
1  A  C      0.44      0.56      0.44          4
2  A  D      0.56      0.44      0.44          4
```

The strongest trade-off of the four offers is between A and B: A is better on price alone, B on the other three criteria, and the two sides weigh almost the same, which is why the methods disagreed about their order. The column [crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossings.html) counts the pairs of criteria between which the two lines cross. In the larger purchase decision the strongest trade-off is between O01–O02, the first better on throughput, precision, reliability, service, the second on price, running cost, delivery time, warranty.

mcdm.[conflict_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_matrix.html)(performance, maximise=None, normalized=False)

performance: alternatives × criteria. maximise: one flag per criterion; costs are reversed first. normalized: divide by the number of pairs of alternatives. Returns the criteria × criteria data frame of crossings (discordant pairs). Related: mcdm.[conflict_index](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_index.html)(performance, weights=None, maximise=None), the weighted conflict over its random expectation; mcdm.[axis_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.axis_order.html)(conflict, exact_max_n=12), the axis order with the fewest crossings between neighbours and that number (exact up to exact_max_n criteria, nearest neighbour with 2-opt above); mcdm.[trade_off_pairs](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.trade_off_pairs.html)(performance, weights=None, maximise=None, top=10), the pairs of alternatives in the strongest trade-off; viz.[conflict_map](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.conflict_map.html) draws the map.

### 11.12 Stakeholders, criteria and alternatives as a decision chain

Real decisions have several decision makers, and they rarely agree on the weights. In the purchase, the production manager cares about throughput and delivery time, the finance department about price, running cost and warranty, maintenance about reliability and service, and quality assurance about precision and reliability. The stakeholders’ weights form a table of stakeholders against criteria, the normalised performance a table of criteria against alternatives, and together they make a chain of three sets, built by [decision_chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.decision_chain.html). Co-ordering the chain places every stakeholder next to the criteria it weighs heavily and every criterion next to the alternatives that are strong on it, so that groups appear that run through all three sets: a group of stakeholders, the criteria they care about, and the alternatives that serve them.

```
from cocross import CoCross
weights = np.array([[0.4, 0.3, 0.2, 0.1],     # production
                    [0.7, 0.1, 0.1, 0.1],     # finance
                    [0.1, 0.2, 0.2, 0.5]])    # maintenance
chain = mcdm.[decision_chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.decision_chain.html)(
    weights, X, maximise=mx,
    stakeholders=["production", "finance", "maintenance"])
model = CoCross(random_state=0).fit(chain)
for s in ("stakeholder", "criterion", "alternative"):
    print(f"{s:12s}", model.labels(s))
```

```
stakeholder  [’finance’, ’production’, ’maintenance’]
criterion    [’price’, ’service’, ’throughput’, ’precision’]
alternative  [’C’, ’A’, ’B’, ’D’]
```

Even the four offers show the pattern: finance sits next to price and price next to C, the cheap offer; maintenance, which weighs service heavily, sits at the other end with throughput and precision and the offers B and D that are strong on them. The orders are not rankings. The order of the offers says which offers are alike in the eyes of the criteria and stakeholders next to them, not which is best; a ranking needs weights, and a ranking of the offers for a particular stakeholder can be imposed with an anchor (chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008)).

![Figure 11.18](https://complexsystemsintelligence.github.io/cocross/book/figures/ch11_chain.png)

Figure 11.18. A decision chain of four stakeholders, eight criteria and twelve offers, co-ordered. Left links: the weights of at least 0.1 that the stakeholders give the criteria. Right links: the offers whose normalised performance on a criterion is at least 0.7. Dots mark crossings; the number of crossings of each table is written above it.

Figure [11.18] co-orders a chain with four stakeholders and twelve offers of the larger purchase problem. To keep the drawing readable, only the weights of at least 0.1 and the performances in the top 30 per cent of each criterion’s range are drawn as links. The stakeholders end in the order quality, production, maintenance, finance and the criteria in the order precision, throughput, reliability, delivery time, warranty, service, running cost, price: quality at one end next to precision and throughput, finance at the other next to running cost and price, production and maintenance in between next to the criteria they weigh. The weights table has a crossing ratio of 0.162, so the stakeholders’ priorities are far from random but not separable; the crossings that remain are the criteria that two stakeholders share, reliability above all, which both maintenance and quality weigh. On the right, the offers that are strong on the cost criteria and those strong on the performance criteria fall to opposite ends, with a crossing ratio of 0.219, the trade-off of fig. [11.15] seen from the alternatives. The stakeholders’ own weighted sums name three different winners: O10 for production, O07 for finance, O01 for maintenance and O10 for quality. The drawing explains why: each winner is linked to the criteria that its stakeholders weigh.

The AHP hierarchy of section [11.4] is the special case of a decision chain with one stakeholder, the goal, and local priorities in place of normalised performance; [ahp_tree](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_tree.html) returns it as the same kind of schema. With sub-criteria the chain becomes longer, and with several decision makers comparing the criteria the goal becomes a set of stakeholders.

### 11.13 PROMETHEE ranks by a row-sum heuristic of a linear ordering problem

A ranking of the alternatives can be drawn as one more axis next to the criterion axes, the consensus axis. Between the consensus axis and a criterion axis, the lines of two alternatives cross when the ranking puts a before b but the criterion prefers b. Weighting every criterion, the crossings that the pair (a,b) causes when a is placed before b cost

| cab=∑kwk[gk(b)>gk(a)]=π(b,a), | (11.13) |
|---|---|

the preference of b over a with the usual criterion of PROMETHEE. The ranking with the fewest weighted crossings minimises the total cost ∑ ⁡a before bcab over all orders: a linear ordering problem, the same problem as the one-sided crossing minimisation of chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) and the weighted Kemeny ranking of chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010) with the criteria as judges. Its optimum is the ranking that contradicts the weighted criteria least.

PROMETHEE II does not solve this problem; it applies a heuristic to it. Write aab=cab−cba=π(b,a)−π(a,b) for the net cost of placing a before b rather than after it. By eq. ([11.9]),

| ϕ(a)=1n−1∑b≠a(π(a,b)−π(b,a))=−1n−1∑b≠aaab, | (11.14) |
|---|---|

so ranking by decreasing net flow is ranking by increasing row sums of the net cost matrix: an alternative goes early when placing it early is cheap on average against all others. This is the row-sum heuristic of the linear ordering problem, the analogue of the Borda count among rank aggregation methods (chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010)). The identity does not depend on the preference function: with graded preferences the costs become cab=π(b,a) with the graded π, and the net flow is still the normalised negative row sum. The row-sum order is optimal when the net preferences are additive, π(a,b)−π(b,a)=sa−sb for some scores s, and it can miss the optimum otherwise, above all when the weighted majorities contain cycles (chapter [E](https://complexsystemsintelligence.github.io/cocross/book/e-proofs.html#x22-707000E)).

![Figure 11.19](https://complexsystemsintelligence.github.io/cocross/book/main_web99x.svg)

Figure 11.19. The four offers as a linear ordering problem. Entry(a,b)is the cost cabof placing abefore b, the weight of the criteria that prefer b. (a) In the net-flow order the shaded upper triangle sums to the cost of the order. (b) The order with the fewest weighted crossings swaps A and D. (c) The weighted majorities of A over D, D over B and B over A form a cycle; an arrow fromxto ycarries the weight of the criteria preferringx.

The four offers already show the difference. Figure [11.19] arranges the cost matrix in two orders. The net-flow order C, D, A, B costs 2.78, the sum of its upper triangle; the order C, A, D, B costs 2.66, and the exact dynamic programme over subsets confirms that no order of the four offers costs less. The reason is a cycle in the weighted majorities (panel c): the criteria preferring A to D weigh 0.56, those preferring D to B 0.63, and those preferring B to A 0.53. No order can respect all three majorities. The optimum breaks the weakest one, B over A, and pays its weight; the net flow breaks A over D, a stronger majority, because the row sums average each alternative’s position against all others, and D’s large advantage over B lifts its row sum above A’s. Every order costs at least the sum of the smaller cost of every pair, 2.6; the optimum pays 2.66 because of the cycle. In code:

```
cmp = mcdm.[promethee_vs_crossing](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.promethee_vs_crossing.html)(X, w, maximise=mx)
print(cmp)
print(cmp.table().T)
```

```
PrometheeComparison(n=4, kendall_distance=1, net_flow_cost=2.7800, crossing_cost=2.6600, exact=True)
               A  B  C  D
net_flow_rank  3  4  1  2
crossing_rank  2  4  1  3
```

How often does the row-sum heuristic miss the optimum, and by how much? Table [11.4] compares the two rankings on random problems with eight alternatives and six criteria with random weights, 40 problems at each strength of a common factor shared by the criteria. With unrelated criteria the net-flow ranking is optimal in only 0.05 of the problems, differs from the optimum in about three of the 28 pairs, and leaves 7.33 per cent more weighted disagreement than necessary. With strongly agreeing criteria it is optimal in 0.35 of the problems and the gap falls to 3.91 per cent. The heuristic is good but rarely exact.

Table 11.4. PROMETHEE II net flow against the crossing-optimal ranking on random decision problems (eight alternatives, six criteria with random weights, 40 problems per row). Columns: the strength of the common factor, the mean conflict index, the share of problems in which the two rankings coincide, the mean and the largest Kendall distance (of 28 pairs), and the mean excess cost of the net-flow ranking.

| factor | conflict index | same ranking | Kendall, mean | Kendall, max | gap (%) |
|---|---|---|---|---|---|
| 0.0 | 1.02 | 0.05 | 3.27 | 6 | 7.3 |
| 0.3 | 0.95 | 0.07 | 2.80 | 6 | 7.4 |
| 0.6 | 0.74 | 0.07 | 1.93 | 7 | 6.7 |
| 0.9 | 0.38 | 0.35 | 0.82 | 2 | 3.9 |

![Figure 11.20](https://complexsystemsintelligence.github.io/cocross/book/figures/ch11_lop_big.png)

Figure 11.20. Net flow against the fewest weighted disagreements for the purchase decision with twenty offers. Left: the two rankings, joined by a line per offer; vermilion lines are the offers whose position changes. Right: the net preference of every offer over every other, in the order with the fewest disagreements; blue cells above the diagonal agree with the order, vermilion cells above it are the disagreements that no order can avoid.

Figure [11.20] compares the two rankings for the twenty offers of the larger purchase problem with equal weights. Twenty offers are too many for the exact dynamic programme, so [promethee_vs_crossing](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.promethee_vs_crossing.html) refines the net-flow order by insertion local search. The two rankings agree at the top and at the bottom and differ in the middle: 10 offers change position, the Kendall distance is 13 of 190 pairs, and the net-flow ranking costs 2.33 per cent more than the refined one. In the net preference matrix on the right, ordered by the refined ranking, the upper triangle is mostly blue; the vermilion cells left above the diagonal are the cycles of the problem.

Which ranking should be reported? The net flow is transparent, can be computed by hand and changes smoothly with the weights; the crossing-optimal ranking is the one that contradicts the weighted criteria least about pairs, but it can jump when a weight changes slightly. Reporting both is cheap. Where they agree, the decision is robust to the choice between the two aggregation principles; where they differ, the differing pairs point to the cycles and other non-additive preferences of the problem, and they are the pairs to discuss.

mcdm.[promethee_vs_crossing](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.promethee_vs_crossing.html)(performance, weights=None, maximise=None, exact_max_n=10)

performance: alternatives × criteria. weights: criterion weights, equal by default. maximise: one flag per criterion. exact_max_n: the largest number of alternatives solved exactly (dynamic programming over subsets); larger problems use insertion local search from the net-flow order. Returns a [PrometheeComparison](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.PrometheeComparison.html) with net_flow_order, crossing_order, [kendall_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.kendall_distance.html), net_flow_cost, crossing_cost, the matrices cost (cab) and net_preference (cab−cba), exact and labels; its method table() gives both ranks per alternative.

### 11.14 A chain of houses of quality, co-ordered

A real QFD study has many needs, characteristics, parts and processes, and its houses are large tables whose structure is hard to see in the order in which the items were listed. [qfd_houses](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.qfd_houses.html) turns the chain into a schema, and co-ordering it orders all four sets at once so that every house becomes as close to block diagonal as the data allow: needs, the characteristics that serve them, the parts that realise those characteristics and the processes that make the parts end up in corresponding positions. The roof enters as a signed one-mode relation with the context role. Its positive entries pull characteristics with synergies together, its negative entries push conflicting characteristics apart by the mirror rule of chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007), and the context coupling (0.5 by default) keeps it from overriding the houses.

![Figure 11.21](https://complexsystemsintelligence.github.io/cocross/book/figures/ch11_qfd_chain.png)

Figure 11.21. A chain of three houses of quality (needs to characteristics, characteristics to parts, parts to processes) with a signed roof on the characteristics, co-ordered. Each block is one table in the co-ordered orders of its two sets; the shade is the relationship strength (9, 3, 1), and in the roof blue marks synergies and vermilion conflicts.

Figure [11.21] co-orders a generated chain of ten needs, twelve characteristics, fourteen parts and nine processes with 3 planted modules, relationship strengths drawn from 9, 3 and 1, and a roof with 8 synergies inside the modules and 9 conflicts between two of them. The first house becomes almost block diagonal (crossing ratio 0.052), the second and third follow with ratios of 0.221 and 0.157, and the planted modules are recovered with a mean contiguity of 0.875. In the roof, the synergies lie in blocks along the diagonal and the conflicts in the off-diagonal corners: the characteristics of the two conflicting modules stand at opposite ends of their order. A reader can now follow a need along the chain to the processes that matter for it, and see which characteristics two modules would fight over.

Co-ordering arranges the houses by their structure, not by importance. To put the most important needs and characteristics first, the importance propagated by [qfd_propagate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.qfd_propagate.html) can be used as an anchor of every set, schema.anchor("characteristic", target=-importance[1], strength=0.5), which pulls the order towards decreasing importance while the houses keep their blocks as far as the anchor strength allows (chapter [8](https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html#x10-2490008)). Chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014) applies both to a traceability chain from requirements to tests.

### 11.15 DEMATEL as a signed one-mode table

The total relation matrix T of DEMATEL is a one-mode table: factors against the same factors. It can be read in two ways, and both are crossing problems. Its symmetric part says which factors influence each other strongly in either direction; co-ordering the table as a one-mode relation (chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006)), after the usual threshold that keeps only the total relations above their mean, places such factors next to each other and reveals groups of mutually reinforcing barriers. Its antisymmetric part, the net influence N=T−TT, is a signed table: nij>0 when i drives j more than j drives i. An order of the factors from causes to effects should make the net influences point forward, positive above the diagonal; the influences that point backward play the role of crossings.

Placing factor i before j leaves the influence tji pointing backward, so the causal order with the least backward influence solves the linear ordering problem with cost cij=tji, the classical triangulation of an input–output table. Ranking by D−R is its row-sum heuristic, exactly as for PROMETHEE: the relation of factor i is

| Di−Ri=∑jtij−∑jtji=∑jnij=−∑j(cij−cji), | (11.15) |
|---|---|

the negative row sum of the net cost matrix, so sorting by decreasing D−R sorts by increasing row sums (chapter [E](https://complexsystemsintelligence.github.io/cocross/book/e-proofs.html#x22-707000E)). For the four barriers the two orders differ already. The relation orders them skills, maintenance, scrap, downtime (D−R of −0.912 for scrap against −1.027 for downtime); the triangulation puts downtime before scrap, because the total influence of downtime on scrap (0.31) is larger than that of scrap on downtime (0.28):

```
from cocross import rank
x = direct / max(direct.sum(1).max(), direct.sum(0).max())
T = x @ np.linalg.inv(np.eye(4) - x)          # total relation
cost = T.T.copy()                             # i before j costs T[j, i]
np.fill_diagonal(cost, 0)
order = rank.[kemeny_exact](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kemeny_exact.html)(cost)
print("causal order:", [barriers[i] for i in order])
print("backward share:", round(rank.[linear_ordering_cost](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.linear_ordering_cost.html)(order, cost)
                               / cost.sum(), 3))
```

```
causal order: [’skills’, ’maintenance’, ’downtime’, ’scrap’]
backward share: 0.184
```

![Figure 11.22](https://complexsystemsintelligence.github.io/cocross/book/figures/ch11_dematel_tables.png)

Figure 11.22. DEMATEL for twelve barriers in three groups. Left and middle: the total relations above their mean in the recorded order and co-ordered as a one-mode table. Right: the net influence (blue, row drives column; vermilion, column drives row) in the causal order that minimises the backward influence.

Figure [11.22] shows both readings for a larger study of 12 barriers, generated in three groups of four with strong mutual influence inside a group and one-way influence from one group to the next, as from organisational to technical to operational barriers. In the recorded order (left) the total relation shows no pattern. Co-ordered as a one-mode table (middle), it falls into the three groups, recovered with contiguity 1, and the influences between groups lie off the diagonal blocks. The causal order (right) makes the net influence point forward: 0.748 of the total influence lies above the diagonal, against 0.582 in the recorded order and 0.721 when the barriers are ranked by D−R. The ranking by D−R differs from the optimum in 13 of the 66 pairs, mostly inside the groups, where mutual influence makes the direction ambiguous. The two readings complement each other: co-ordering finds the groups, the triangulation finds the direction between them.

### 11.16 What the crossing reading adds, and where it stops

The crossing reading does not replace any decision method; it adds three things to them. First, a picture of disagreement: a conflict map, a parallel-coordinates drawing in a good axis order or a co-ordered decision chain shows where the criteria, the stakeholders or the houses pull apart, which a single score per alternative cannot show. Second, a measure: the conflict index says how hard a decision is, on a scale that does not depend on the number of alternatives or on the units of the criteria, and the crossing ratios of a co-ordered chain say how separable the stakeholders’ interests are. Third, an alternative aggregation: the ranking with the fewest weighted crossings is the one that contradicts the criteria least about pairs, and comparing it with the PROMETHEE or D−R ranking locates the cycles of a problem.

The reading has limits that follow from what a crossing is. A crossing counts a pair as discordant whatever the size of the differences, so with many alternatives the conflict matrix is dominated by small differences that may be noise; thresholds in the spirit of the PROMETHEE preference functions, or a coarser scale, help. The conflict index is an average and can be near 1 for a problem with two strongly opposed blocks of criteria (fig. [11.17]), so it should be read with the map. Co-ordering a decision chain finds groups, not winners: the orders say what is alike, and rankings need weights or anchors. The exact linear ordering solutions are limited to about a dozen alternatives; beyond that, local search gives good orders without a proof of optimality. Finally, none of this helps with the hardest part of a decision, choosing the criteria and the weights; what it can do is show the consequences of a choice clearly enough to discuss them.

### 11.17 Worked example: six decision methods on one supplier selection

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch11a_methods.ipynb)[This example in the gallery, with its notebook and script: `ch11a_methods.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html)

This chapter introduces the classical methods of multi-criteria decision making one by one on four machine-tool offers. This example applies all of them to a larger problem, the choice among ten suppliers of a cast part judged on six criteria, and asks the practical questions: how consistent must pairwise judgements be, how far do the methods agree, and how much do the PROMETHEE thresholds matter?

The example is the script examples/book/ch11a_methods.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11a_methods.html) shows it with its outputs and offers it as a notebook.

#### 11.17.1 The decision matrix

Ten suppliers, six criteria. Unit cost, defect rate (parts per million) and lead time are costs; delivery reliability, flexibility and sustainability are benefits. The data are generated from one hidden factor: suppliers with a low unit cost also tend to have few defects and short lead times, but score lower on sustainability. [decision_chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.decision_chain.html) normalises every criterion to [0, 1] with the costs reversed, so that 1 is always best.

```
import numpy as np
import pandas as pd

from cocross import mcdm, rank

rng = np.random.default_rng(11)
z = rng.standard_normal(10)
e = rng.standard_normal((10, 6))
X = pd.DataFrame(
    {
        "unit cost": 20 + 3 * (0.8 * z + 0.6 * e[:, 0]),
        "defects": 400 - 120 * (-0.7 * z + 0.7 * e[:, 1]),
        "lead time": 30 - 6 * (-0.6 * z + 0.8 * e[:, 2]),
        "reliability": 92 + 3 * e[:, 3],
        "flexibility": 6 + 1.5 * e[:, 4],
        "sustainability": 5 + 2 * (0.5 * z + 0.87 * e[:, 5]),
    },
    index=[f"S{i + 1:02d}" for i in range(10)],
).round(1)
mx = [False, False, False, True, True, True]
print(X.to_string())
chain = mcdm.[decision_chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.decision_chain.html)(np.ones((1, 6)), X, maximise=mx)
R = chain.relation("performance").matrix.toarray().T
print("normalised, first three suppliers:")
print(
    pd.DataFrame(R, index=X.index, columns=X.columns).head(3).round(2)
)
```

```
     unit cost  defects  lead time  reliability  flexibility  sustainability
S01       22.9    411.0       26.9         91.6          5.4             5.8
S02       24.7    531.2       35.6         94.1          4.7             3.7
S03       23.7    559.2       43.6         89.6          5.3             4.1
S04       16.1    354.1       23.9         91.3          4.9             5.2
S05       20.6    400.2       26.3         95.1          5.7             3.3
S06       19.4    334.9       22.8         88.1          5.0             3.0
S07       18.2    437.2       29.5         89.8          8.1             7.0
S08       21.0    361.5       25.2         88.0          6.9             6.0
S09       18.6    433.6       33.9         94.3          5.3             5.7
S10       16.2    318.4       20.5         91.7          6.7             2.2
normalised, first three suppliers:
     unit cost  defects  lead time  reliability  flexibility  sustainability
S01       0.21     0.62       0.72         0.51         0.21            0.75
S02       0.00     0.12       0.35         0.86         0.00            0.31
S03       0.12     0.00       0.00         0.23         0.18            0.40
```

#### 11.17.2 Criterion weights from pairwise comparisons

The purchasing team compares the six criteria on Saaty’s scale. The eigenvector and the geometric-mean priorities agree to two decimals, and the consistency ratio is well below Saaty’s limit of 0.1. RANDOM_INDEX holds the random index used for six items.

```
A = np.array(
    [
        [1, 2, 3, 4, 5, 5],
        [1 / 2, 1, 2, 3, 4, 4],
        [1 / 3, 1 / 2, 1, 2, 3, 3],
        [1 / 4, 1 / 3, 1 / 2, 1, 2, 2],
        [1 / 5, 1 / 4, 1 / 3, 1 / 2, 1, 1],
        [1 / 5, 1 / 4, 1 / 3, 1 / 2, 1, 1],
    ]
)
w, cr = mcdm.[ahp_priorities](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_priorities.html)(A)
wg, _ = mcdm.[ahp_priorities](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_priorities.html)(A, method="geometric")
print("eigenvector:", w.round(3))
print("geometric:  ", wg.round(3))
print(f"CR = {cr:.3f} (RI(6) = {mcdm.RANDOM_INDEX[6]})")
```

```
eigenvector: [0.381 0.248 0.157 0.097 0.059 0.059]
geometric:   [0.379 0.249 0.157 0.097 0.059 0.059]
CR = 0.013 (RI(6) = 1.24)
```

#### 11.17.3 How consistent are noisy judgements?

A parameter study: every judgement above the diagonal is multiplied by a random factor exp(sigma * N(0, 1)), rounded to the nearest value of the Saaty scale, and the consistency ratio and the largest change of a priority are recorded over 200 perturbed matrices per noise level. Judgements off by about one step of the scale (sigma near 0.3) keep the ratio acceptable most of the time; at sigma = 0.8, roughly a factor of two in either direction, most matrices would be sent back.

```
scale = np.array([1 / 9, 1 / 7, 1 / 5, 1 / 3, 1, 3, 5, 7, 9])
scale = np.r_[scale, 2, 4, 6, 8, 1 / 2, 1 / 4, 1 / 6, 1 / 8]


def perturb(a, sigma, rng):
    b = np.ones_like(a)
    n = len(a)
    for i in range(n):
        for j in range(i + 1, n):
            v = a[i, j] * np.exp(sigma * rng.standard_normal())
            v = scale[np.argmin(np.abs(np.log(scale) - np.log(v)))]
            b[i, j], b[j, i] = v, 1 / v
    return b


rng = np.random.default_rng(0)
print("sigma  mean CR  share CR > 0.1  max priority change")
for sigma in (0.0, 0.15, 0.3, 0.5, 0.8):
    crs, dw = , 
    for _ in range(200):
        b = perturb(A, sigma, rng)
        crs.append(mcdm.[consistency_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.consistency_ratio.html)(b))
        dw.append(np.abs(mcdm.[ahp_priorities](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_priorities.html)(b)[0] - w).max())
    print(
        f"{sigma:5.2f}  {np.mean(crs):7.3f}"
        f"  {np.mean(np.array(crs) > 0.1):14.2f}"
        f"  {np.mean(dw):19.3f}"
    )
```

```
sigma  mean CR  share CR > 0.1  max priority change
 0.00    0.013            0.00                0.000
 0.15    0.022            0.00                0.017
 0.30    0.045            0.01                0.036
 0.50    0.091            0.40                0.054
 0.80    0.195            0.90                0.081
```

#### 11.17.4 A hierarchy with local priorities

For measured criteria the local priorities of the suppliers are the measurements divided by their sum (reciprocals for the costs): the priorities of a consistent ratio matrix. [ahp_tree](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_tree.html) returns the hierarchy as a chain schema and [ahp_global_priorities](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_global_priorities.html) multiplies the levels.

```
local = 
for k, c in enumerate(X.columns):
    g = X[c].to_numpy(float)
    g = g if mx[k] else 1 / g
    local.append(mcdm.[ahp_priorities](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_priorities.html)(g[:, None] / g[None, :])[0])
levels = [w[None, :], np.array(local)]
glob = mcdm.[ahp_global_priorities](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_global_priorities.html)(levels)
tree = mcdm.[ahp_tree](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.ahp_tree.html)(
    levels,
    labels={"criterion": list(X.columns), "alternative": list(X.index)},
)
print(tree.kind(), list(tree.sets), [r.name for r in tree.relations])
best = pd.Series(glob, index=X.index).sort_values(ascending=False)
print(best.head().round(3).to_dict())
```

```
star [’goal’, ’criterion’, ’alternative’] [’goal-criterion’, ’criterion-alternat ...
{’S10’: 0.118, ’S04’: 0.114, ’S06’: 0.106, ’S07’: 0.105, ’S08’: 0.104}
```

#### 11.17.5 Feedback: the network version

In the network the importance of the criteria also depends on the supplier: the team looks harder at the criterion on which a supplier is weakest, so the feedback block adds 0.2 to that criterion before every column is rescaled. [anp_supermatrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.anp_supermatrix.html) gives the schema, [anp_limit_priorities](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.anp_limit_priorities.html) the Cesaro limit.

```
weak = np.argmin(R, axis=1)
F = np.tile(w[:, None], (1, 10))
F[weak, np.arange(10)] += 0.2
F = F / F.sum(axis=0)
clusters = {"criterion": list(X.columns), "alternative": list(X.index)}
blocks = {
    ("alternative", "criterion"): np.array(local).T,
    ("criterion", "alternative"): F,
}
net = mcdm.[anp_supermatrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.anp_supermatrix.html)(clusters, blocks)
lim = mcdm.[anp_limit_priorities](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.anp_limit_priorities.html)(clusters, blocks)
print(net.kind(), [r.name for r in net.relations])
print("criterion weights in the network:", lim["criterion"].round(3))
anp = lim["alternative"]
```

```
pair [’alternative->criterion’, ’criterion->alternative’]
criterion weights in the network: [0.332 0.221 0.13  0.133 0.1   0.084]
```

#### 11.17.6 Outranking with the six preference functions

PROMETHEE II with each generalised criterion. The thresholds are in criterion units: q is a quarter and p one standard deviation of the criterion, the Gaussian spread half of it. The table lists the first three suppliers of each ranking. [preference_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.preference_matrix.html) gives the aggregated preferences behind the flows.

```
sd = X.std().to_numpy()
q, p, sg = 0.25 * sd, sd, 0.5 * sd
pi = mcdm.[preference_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.preference_matrix.html)(X, w, "v-shape", p=p, maximise=mx)
print("largest preference:", pi.max().round(3))
orders = {}
for kind in mcdm.PREFERENCE_FUNCTIONS:
    f = mcdm.[promethee_flows](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.promethee_flows.html)(X, w, kind, q=q, p=p, s=sg, maximise=mx)
    o = np.lexsort((np.arange(10), -f["phi"].to_numpy()))
    orders[kind] = o
    print(f"{kind:9s}", " ".join(X.index[o[:3]]))
```

```
largest preference: 0.941
usual     S10 S04 S06
u-shape   S10 S04 S06
v-shape   S10 S04 S06
level     S10 S04 S06
linear    S10 S04 S06
gaussian  S10 S04 S06
```

#### 11.17.7 All methods side by side

The weighted sum, the AHP hierarchy, the network, PROMETHEE II with the usual and the linear criterion, and TOPSIS. The table gives the Kendall distance of every ranking to every other (pairs ranked differently, of 45). Five of the six methods put the same supplier first; TOPSIS prefers the runner-up, whose single weakness is small. The largest distances, five pairs, separate TOPSIS from the weighted sum and the network from PROMETHEE with the usual criterion: the network takes its criterion weights from the feedback, and the usual criterion ignores the size of the differences.

```
saw = R @ w
top = mcdm.[topsis](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.topsis.html)(X, w, maximise=mx)["closeness"].to_numpy()
rankings = {
    "SAW": np.argsort(-saw, kind="stable"),
    "AHP": np.argsort(-glob, kind="stable"),
    "ANP": np.argsort(-anp, kind="stable"),
    "PROM usual": orders["usual"],
    "PROM linear": orders["linear"],
    "TOPSIS": np.argsort(-top, kind="stable"),
}
names = list(rankings)
D = pd.DataFrame(0, index=names, columns=names)
for a in names:
    for b in names:
        D.loc[a, b] = rank.[kendall_tau_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kendall_tau_distance.html)(
            rankings[a], rankings[b]
        )
print(D.to_string())
for k, v in rankings.items():
    print(f"{k:12s} first: {X.index[v[0]]}")
```

```
             SAW  AHP  ANP  PROM usual  PROM linear  TOPSIS
SAW            0    3    3           2            3       5
AHP            3    0    2           3            0       2
ANP            3    2    0           5            2       4
PROM usual     2    3    5           0            3       3
PROM linear    3    0    2           3            0       2
TOPSIS         5    2    4           3            2       0
SAW          first: S10
AHP          first: S10
ANP          first: S10
PROM usual   first: S10
PROM linear  first: S10
TOPSIS       first: S04
```

#### 11.17.8 How much do the PROMETHEE thresholds matter?

A second parameter study: the preference threshold p of the linear criterion is scaled from a quarter to three standard deviations (q is a quarter of p). The winner, the Kendall distance to the ranking with the usual criterion and to the weighted sum, and the spread of the net flows are printed. The winner never changes. As p grows, every difference counts only in proportion to its size, the flows shrink and the ranking moves from that of the usual criterion to that of the weighted sum, which it reaches at two standard deviations.

```
print("p / sd  winner  Kendall to usual  Kendall to SAW  flow range")
for m in (0.25, 0.5, 1.0, 2.0, 3.0):
    f = mcdm.[promethee_flows](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.promethee_flows.html)(
        X, w, "linear", q=m * q, p=m * p, maximise=mx
    )
    o = np.lexsort((np.arange(10), -f["phi"].to_numpy()))
    d1 = rank.[kendall_tau_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kendall_tau_distance.html)(o, orders["usual"])
    d2 = rank.[kendall_tau_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kendall_tau_distance.html)(o, rankings["SAW"])
    rng_phi = np.ptp(f["phi"])
    print(
        f"{m:6.2f}  {X.index[o[0]]:6s}  {d1:16.0f}  {d2:14.0f}"
        f"  {rng_phi:10.3f}"
    )
```

```
p / sd  winner  Kendall to usual  Kendall to SAW  flow range
  0.25  S10                    3               3       1.490
  0.50  S10                    3               3       1.448
  1.00  S10                    3               3       1.346
  2.00  S10                    2               0       0.997
  3.00  S10                    2               0       0.655
```

#### 11.17.9 Influence among the criteria: DEMATEL

The team also rates how the criteria influence each other in the supplier’s operation: a low defect rate needs process discipline that also shortens lead times, flexibility costs money, and so on. DEMATEL separates the drivers from the outcomes.

```
direct = np.array(
    [
        [0, 1, 0, 0, 0, 1],
        [2, 0, 2, 3, 0, 1],
        [1, 0, 0, 3, 1, 0],
        [0, 0, 1, 0, 0, 0],
        [2, 0, 2, 2, 0, 0],
        [2, 1, 0, 0, 0, 0],
    ]
)
schema, table = mcdm.[dematel](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.dematel.html)(
    direct, labels=list(X.columns), name="criterion"
)
print(table.round(3).to_string())
```

```
                    D      R    D+R    D-R   group
unit cost       0.530  1.299  1.830 -0.769  effect
defects         1.543  0.471  2.014  1.071   cause
lead time       0.929  1.008  1.936 -0.079  effect
reliability     0.241  1.617  1.858 -1.376  effect
flexibility     1.175  0.251  1.426  0.924   cause
sustainability  0.700  0.471  1.172  0.229   cause
```

#### 11.17.10 From the needs of the buyer to the criteria: QFD

A house of quality links three needs of the buying plant to the six criteria; [qfd_propagate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.qfd_propagate.html) turns the importance of the needs into an importance of the criteria, a check on the pairwise weights above, and [qfd_houses](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.qfd_houses.html) gives the schema with a signed roof (unit cost conflicts with defects and sustainability).

```
house = np.array(
    [
        [9, 3, 1, 0, 0, 0],  # low total cost
        [0, 9, 3, 9, 3, 0],  # stable supply
        [0, 1, 0, 0, 1, 9],  # responsible sourcing
    ]
)
roof = np.zeros((6, 6))
roof[0, 1] = roof[1, 0] = -1
roof[0, 5] = roof[5, 0] = -1
roof[1, 3] = roof[3, 1] = 1
imp = mcdm.[qfd_propagate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.qfd_propagate.html)([5, 4, 2], [house])
print("criterion importance from QFD:", imp[1].round(3))
print("criterion weights from AHP:   ", w.round(3))
qfd = mcdm.[qfd_houses](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.qfd_houses.html)([house], roof=roof, names=["need", "criterion"])
print(qfd.kind(), [(r.name, r.source, r.target) for r in qfd.relations])
```

```
criterion importance from QFD: [0.246 0.29  0.093 0.197 0.077 0.098]
criterion weights from AHP:    [0.381 0.248 0.157 0.097 0.059 0.059]
pair [(’house1’, ’need’, ’criterion’), (’roof’, ’criterion’, ’criterion’)]
```

#### 11.17.11 Reading the results

Every method puts the same few suppliers at the top, and their disagreements concern suppliers in the middle that trade cost against quality. Where a method differs, the reason is its assumption: the network takes its criterion weights from the feedback, PROMETHEE with the usual criterion ignores the size of the differences, TOPSIS penalises one large deficit. The natural next step is to look at the trade-offs themselves, which this chapter does with conflict maps and the worked example that follows.

### 11.18 Worked example: conflicts, decision chains and the least contradictory ranking

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch11b_conflicts.ipynb)[This example in the gallery, with its notebook and script: `ch11b_conflicts.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html)

This chapter reads decision tables through crossings: crossings between criterion axes are trade-offs, crossings between a ranking and the criteria are disagreements, and the ranking with the fewest of them is a linear ordering problem whose row-sum heuristic is the PROMETHEE net flow. This example takes a regional council’s choice among fourteen public investment projects, scored on seven criteria, and walks through the conflict analysis, a stakeholder chain and the comparison of the two rankings, with two parameter studies.

The example is the script examples/book/ch11b_conflicts.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch11b_conflicts.html) shows it with its outputs and offers it as a notebook.

#### 11.18.1 The decision matrix

Fourteen projects, seven criteria. Cost and land use (land) are costs; jobs, tax revenue (tax), emissions saved (emissions), accessibility (access) and social inclusion are benefits. Two hidden factors make the problem realistic: an economic factor drives jobs and tax revenue but also cost and land use, and a social factor drives accessibility, inclusion and emissions saved.

```
import numpy as np
import pandas as pd

from cocross import CoCross, mcdm, rank, viz

rng = np.random.default_rng(12)
eco, soc = rng.standard_normal(14), rng.standard_normal(14)
e = rng.standard_normal((14, 7))
X = pd.DataFrame(
    {
        "cost": 50 + 15 * (0.85 * eco + 0.53 * e[:, 0]),
        "land": 20 + 6 * (0.8 * eco + 0.6 * e[:, 1]),
        "jobs": 300 + 90 * (0.85 * eco + 0.53 * e[:, 2]),
        "tax": 4 + 1.2 * (0.85 * eco + 0.53 * e[:, 3]),
        "emissions": 10 + 4 * (0.8 * soc + 0.6 * e[:, 4]),
        "access": 5 + 2 * (0.85 * soc + 0.53 * e[:, 5]),
        "inclusion": 5 + 2 * (0.85 * soc + 0.53 * e[:, 6]),
    },
    index=[f"P{i + 1:02d}" for i in range(14)],
).round(1)
mx = [False, False, True, True, True, True, True]
print(X.to_string())
```

```
     cost  land   jobs  tax  emissions  access  inclusion
P01  56.0  14.2  338.8  3.6        5.8     2.0        3.3
P02  61.4  25.7  354.6  5.1       20.0     8.5        7.4
P03  67.0  23.1  385.1  5.1       11.9     4.5        6.1
P04  63.6  22.1  376.3  5.4       11.7     7.9        8.3
P05  79.2  32.0  476.2  7.1       10.3     4.9        5.5
P06  27.4   8.6  165.7  3.0       13.1     4.4        4.0
P07  39.5  16.3  249.7  3.8       15.1     6.4        6.8
P08  24.5   9.4  210.2  3.1       10.6     5.0        5.2
P09  55.1  13.2  256.7  4.2        9.8     2.6        5.4
P10  59.2  24.0  389.5  5.5        6.2     5.9        4.9
P11  43.6  18.9  194.1  3.6        8.5     3.2        3.6
P12  55.2  22.6  386.6  4.5        7.5     4.6        6.2
P13  22.9  12.7   78.6  2.9       10.7     5.9        4.5
P14  43.6  23.9  347.2  3.6        4.1     4.2        3.6
```

#### 11.18.2 The conflict matrix and the conflict index

[conflict_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_matrix.html) counts, for every pair of criteria, the pairs of projects that the two criteria order in opposite directions (91 pairs of projects in all). [conflict_index](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_index.html) divides the total by its expectation for criteria that rank independently: about 1 means unrelated criteria.

```
K = mcdm.[conflict_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_matrix.html)(X, maximise=mx)
print(K.astype(int).to_string())
print("conflict index:", round(mcdm.[conflict_index](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_index.html)(X, maximise=mx), 3))
```

```
           cost  land  jobs  tax  emissions  access  inclusion
cost          0    18    78   77         44      46         57
land         18     0    75   72         40      55         55
jobs         78    75     0    9         53      39         33
tax          77    72     9    0         44      34         26
emissions    44    40    53   44          0      25         25
access       46    55    39   34         25       0         20
inclusion    57    55    33   26         25      20          0
conflict index: 0.99
```

#### 11.18.3 A conflict map and the axis order

[axis_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.axis_order.html) finds the order of the criterion axes with the fewest crossings between neighbours (a shortest Hamiltonian path through the conflict matrix). The map in that order shows the trade-off of the economic factor: its benefits (jobs, tax) stand at one end, its costs (cost, land) at the other, with strong conflict between them, and the social criteria lie in between, agreeing with each other and unrelated to both.

```
order, cost = mcdm.[axis_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.axis_order.html)(K)
rec = sum(K.iloc[k, k + 1] for k in range(6))
print("recorded order, crossings between neighbours:", int(rec))
print("best order:", ", ".join(X.columns[order]))
print("crossings between neighbours:", int(cost))
fig = viz.[conflict_map](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.conflict_map.html)(
    mcdm.[conflict_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_matrix.html)(X, maximise=mx, normalized=True), order=order
)
fig.axes[0].set_title("", loc="left")
fig.set_size_inches(4.0, 3.3)
```

```
recorded order, crossings between neighbours: 191
best order: jobs, tax, inclusion, access, emissions, land, cost
crossings between neighbours: 138
```

![Figure 11.23](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch11b_1.png)

Figure 11.23. Conflict map of the fourteen projects: the share of the 91 project pairs that each pair of criteria orders in opposite directions, in the axis order with the fewest crossings between neighbours.

#### 11.18.4 The pairs in the strongest trade-off

[trade_off_pairs](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.trade_off_pairs.html) lists the project pairs where neither project dominates and the criteria favouring each side weigh most equally (equal weights here). These are the pairs a council debate will be about.

```
tp = mcdm.[trade_off_pairs](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.trade_off_pairs.html)(X, maximise=mx, top=5)
print(tp[["a", "b", "a_better", "b_better", "crossings"]].round(3))
```

```
     a    b  a_better  b_better  crossings
0  P02  P04     0.429     0.571         12
1  P02  P10     0.429     0.571         12
2  P02  P12     0.571     0.429         12
3  P03  P05     0.571     0.429         12
4  P03  P06     0.571     0.429         12
```

#### 11.18.5 How the conflict index depends on the problem size

A parameter study on random problems with unrelated criteria: the conflict index stays near 1 whatever the number of alternatives and criteria, while the raw number of crossings grows with both. This is what makes the index comparable across problems.

```
print("alternatives  criteria  mean crossings  mean index")
for n in (6, 12, 24):
    for m in (4, 8):
        cr, ci = , 
        for seed in range(20):
            g = np.random.default_rng(seed).standard_normal((n, m))
            k = mcdm.[conflict_matrix](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_matrix.html)(g).to_numpy()
            cr.append(np.triu(k, 1).sum())
            ci.append(mcdm.[conflict_index](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.conflict_index.html)(g))
        print(
            f"{n:12d}  {m:8d}  {np.mean(cr):14.1f}  {np.mean(ci):10.3f}"
        )
```

```
alternatives  criteria  mean crossings  mean index
           6         4            41.5       0.923
           6         8           209.2       0.996
          12         4           196.3       0.991
          12         8           924.1       1.000
          24         4           819.0       0.989
          24         8          3859.7       0.999
```

#### 11.18.6 Stakeholders as a decision chain

Four groups weigh the criteria differently. [decision_chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.decision_chain.html) links them to the criteria (weights) and the criteria to the projects (min-max normalised performance); co-ordering the chain places every group next to the criteria it weighs and every criterion next to the projects that are strong on it.

```
W = pd.DataFrame(
    [
        [0.30, 0.10, 0.25, 0.25, 0.05, 0.05, 0.00],
        [0.05, 0.25, 0.00, 0.00, 0.40, 0.15, 0.15],
        [0.10, 0.05, 0.20, 0.05, 0.05, 0.25, 0.30],
        [0.20, 0.10, 0.20, 0.20, 0.10, 0.10, 0.10],
    ],
    index=["business", "environment", "residents", "treasury"],
    columns=X.columns,
)
chain = mcdm.[decision_chain](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.decision_chain.html)(W, X, maximise=mx)
model = CoCross(random_state=0).fit(chain)
for s in ("stakeholder", "criterion", "alternative"):
    print(f"{s}:", ", ".join(model.labels(s)))
print({k: round(v, 3) for k, v in model.crossing_ratios_.items()})
R = chain.relation("performance").matrix.toarray()
best = (W.to_numpy() @ R).argmax(axis=1)
for g, b in zip(W.index, X.index[best]):
    print(f"weighted-sum winner of {g}: {b}")
```

```
stakeholder: environment, residents, treasury, business
criterion: emissions, land, inclusion, access, cost, jobs, tax
alternative: P06, P13, P08, P07, P09, P02, P11, P04, P03, P01, P12, P10, P14, P05
{’weights’: 0.46, ’performance’: 0.774}
weighted-sum winner of business: P05
weighted-sum winner of environment: P02
weighted-sum winner of residents: P04
weighted-sum winner of treasury: P02
```

#### 11.18.7 Net flow against the fewest disagreements

With the weights of the treasury, the function [promethee_vs_crossing](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.promethee_vs_crossing.html) compares the PROMETHEE II ranking (usual criterion) with the ranking that minimises the weighted disagreements of the criteria; fourteen projects are solved exactly with exact_max_n=14. table gives both ranks.

```
w = W.loc["treasury"].to_numpy()
cmp = mcdm.[promethee_vs_crossing](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.promethee_vs_crossing.html)(X, w, maximise=mx, exact_max_n=14)
print("Kendall distance:", cmp.[kendall_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.kendall_distance.html), " exact:", cmp.exact)
c1, c2 = cmp.net_flow_cost, cmp.crossing_cost
print(f"costs: {c1:.2f} (net flow), {c2:.2f} (best)")
t = cmp.table()
print(t[t["net_flow_rank"] != t["crossing_rank"]].T.to_string())
```

```
Kendall distance: 6.0  exact: True
costs: 33.60 (net flow), 32.40 (best)
               P04  P05  P06  P07  P10  P12  P13
net_flow_rank    1    6   11    2    4    5   10
crossing_rank    2    5   10    4    1    6   11
```

#### 11.18.8 How often is the net flow optimal?

A parameter study: random problems with unrelated criteria and random weights, 30 per size. With few alternatives the net-flow ranking is often the least contradictory one; as the number of alternatives grows, cycles in the weighted majorities become common and it almost never is, although its excess cost stays small.

```
print("alternatives  same ranking  mean Kendall  cost gap (%)")
for n in (4, 6, 8, 10):
    same, dist, gap = 0, , 
    for seed in range(30):
        r = np.random.default_rng(1000 + seed)
        g = r.standard_normal((n, 5))
        c = mcdm.[promethee_vs_crossing](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.promethee_vs_crossing.html)(g, r.dirichlet(np.ones(5)))
        same += c.kendall_distance == 0
        dist.append(c.kendall_distance)
        gap.append(100 * (c.net_flow_cost / c.crossing_cost - 1))
    print(
        f"{n:12d}  {same / 30:12.2f}  {np.mean(dist):12.2f}"
        f"  {np.mean(gap):12.2f}"
    )
```

```
alternatives  same ranking  mean Kendall  cost gap (%)
           4          0.47          0.53          4.54
           6          0.13          1.67          8.27
           8          0.10          2.83          6.61
          10          0.03          5.90          7.65
```

#### 11.18.9 The cycles behind the disagreement

Even the least contradictory ranking overrules a few weighted majorities, and it does so only where the majorities form cycles. The net preference matrix, ordered by that ranking, shows them: entries below zero above the diagonal are majorities that the ranking has to overrule.

```
o = cmp.crossing_order
a = -cmp.net_preference[np.ix_(o, o)]
iu = np.triu_indices(len(o), 1)
bad = [
    (X.index[o[i]], X.index[o[j]]) for i, j in zip(*iu) if a[i, j] < 0
]
print("overruled majorities:", len(bad), "of", len(iu[0]), "pairs")
print(bad[:6])
print(
    "Kendall distance between the two rankings:", cmp.[kendall_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.kendall_distance.html)
)
d = rank.[kendall_tau_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kendall_tau_distance.html)(cmp.net_flow_order, cmp.crossing_order)
print("check with rank.[kendall_tau_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kendall_tau_distance.html):", d)
```

```
overruled majorities: 2 of 91 pairs
[(’P10’, ’P07’), (’P10’, ’P05’)]
Kendall distance between the two rankings: 6.0
check with rank.[kendall_tau_distance](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kendall_tau_distance.html): 6.0
```

#### 11.18.10 Reading the results

The council’s decision is dominated by one trade-off, the benefits of the economic projects against their cost and land use, and the conflict map shows it at a glance; the conflict index alone, an average over all pairs of criteria, says less. The stakeholder chain shows which groups stand behind which side, and the groups’ own winners differ. Even within one group’s weights the net-flow ranking and the least contradictory ranking differ in six pairs, among them the first place, because the weighted preferences are far from additive there. Those pairs, together with the trade-off pairs above, are the agenda of the debate. Chapter [14](https://complexsystemsintelligence.github.io/cocross/book/14-case-studies.html#x16-44200014) applies the same tools to a university ranking.

In a nutshell: Crossings as conflicts in decisions

- A decision matrix is normalised (min–max, vector or sum) and the directions fixed before columns are combined; the weighted sum is compensatory and depends on both choices.
- AHP derives priorities from pairwise comparisons by the principal eigenvector or row geometric means; the consistency ratio flags contradictory judgements, and a hierarchy multiplies local priorities into global ones.
- ANP adds feedback between clusters; the limit priorities are the Cesàro mean of the powers of the supermatrix.
- DEMATEL turns direct influences into total relations and separates causes (D−R>0) from effects; PROMETHEE ranks by net flows from preference functions; TOPSIS by closeness to the ideal; QFD carries importance through a chain of houses of quality.
- Drawn as parallel axes, crossings between criteria are trade-offs; the conflict matrix, conflict map, conflict index and axis order measure and show them.
- Decision chains, AHP trees, ANP networks and QFD chains are schemas and can be co-ordered; PROMETHEE net flow and DEMATEL D−R are row-sum heuristics of linear ordering problems whose optimum is the least contradictory order.
