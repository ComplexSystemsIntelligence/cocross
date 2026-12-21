# 10 Orders as rankings

> An order that puts similar things next to each other is not yet a ranking: a ranking also needs a direction, and when several judges rank the same items, it needs a rule that turns their rankings into one.

Source: https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html

## Chapter 10
Orders as rankings

An order that puts similar things next to each other is not yet a ranking: a ranking also needs a direction, and when several judges rank the same items, it needs a rule that turns their rankings into one. This chapter gives orders a direction, then works one small example of five judges and six items through every common aggregation rule by hand: Borda, median rank, Copeland, the Markov chain MC4, Kemeny, SerialRank and the co-ordering consensus. It shows that crossings are disagreements, explains when and why the rules give different answers, and then turns to the questions that follow a ranking: how certain its places are (rank intervals), which elements are comparable at all (leagues), how far a ranking lies from a reference (the sum of ranking differences with its random reference), and in which order layers and axes should be drawn.

### 10.1 An order is not yet a ranking

A seriation has no direction. Reversing both orders of a co-ordered table reverses every pair of links, so every crossing stays a crossing and every other pair stays uncrossed: the reversed orders are exactly as good. On the university table used later in this chapter the co-ordered orders have 13945.7 weighted crossings and their reverses 13945.7. Crossing minimisation therefore cannot tell whether the best university comes first or last, and the words first and last mean nothing until a direction has been chosen.

The direction must come from outside the crossings, and fig. [10.1] shows the three usual sources. A reference score, such as the mean of the indicators, turns the order so that it correlates positively with the score; rank.[oriented](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.oriented.html)(order, reference=scores) does this, and reference_order does the same with a reference order. An anchor fixes the order of a second set whose direction is known, for example the places 1,…,n of section [10.5], and the co-ordered set inherits the direction through its links. Finally, the analyst may simply decide, which is honest as long as it is said. On the university table the co-ordered order already runs from the highest mean to the lowest, so orienting it changes nothing and university U28 stays first; with another random start the same call would have reversed it.

![Figure 10.1](https://complexsystemsintelligence.github.io/cocross/book/main_web89x.svg)

Figure 10.1. An order and its reverse have the same crossings, so co-ordering gives no direction. A reference score (right) orients the order so that high scores come first; only then is the order a ranking.

A second difference is subtler. A seriation puts similar elements next to each other; a ranking puts better elements before worse ones. The two coincide when the data have one dominant gradient, as most performance tables have, and they part when the data contain groups of different kinds. A table of universities with research-intensive and teaching-oriented profiles has blocks that a seriation shows side by side, while a ranking by a mean score interleaves them. Section [10.9] returns to this distinction.

### 10.2 Five judges, six items

Rank aggregation starts from a profile: several judges rank the same items, and one ranking should summarise them. The judges can be people, criteria, search engines, years or bootstrap samples; what they share is that each produces a complete order of the same items. Every method of this chapter is worked on the profile of table [10.1], five judges ranking six items A to F. It was chosen because the methods disagree on it, in ways that are typical of real profiles and can be followed by hand.

Table 10.1. The example profile: five judges rank six items, best first.

| judge | 1st | 2nd | 3rd | 4th | 5th | 6th |
|---|---|---|---|---|---|---|
| J1 | A | D | B | C | F | E |
| J2 | A | E | C | B | D | F |
| J3 | B | A | F | E | C | D |
| J4 | B | A | F | C | D | E |
| J5 | B | D | A | E | C | F |

The profile already shows the two sources of disagreement. Item A is first for judges J1 and J2 but only second or third for the others, while B is first for three judges and third or fourth for the other two: A is never far from the top, B is more often at the very top. Among C, D, E and F the judges hardly agree on anything. Figure [10.2] draws the profile and the seven aggregations of this chapter as a bump chart, one column per ranking and one line per item; A and B are highlighted. Every crossing of two lines between neighbouring columns is a pair of items that the two rankings order differently. Six of the seven methods put B first; one puts A first. Below the top, the lines of C, D, E and F cross in almost every column.

![Figure 10.2](https://complexsystemsintelligence.github.io/cocross/book/figures/ch10_bump.png)

Figure 10.2. The profile of five judges (left of the dotted line) and the seven aggregations of this chapter (right) as a bump chart. Each line is an item, each column a ranking; A and B are highlighted. A crossing between neighbouring columns is a pair on which the two rankings disagree.

### 10.3 Positional methods: Borda and the median rank

Positional methods score each item by its places alone. The Borda count gives an item n−1 points for a first place, n−2 for a second and so on, and averages the points over the judges; the consensus sorts the items by their mean points. In the notation of chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) the Borda score is the mean position, the barycentre of the item over the judges,

| ba=1J∑j=1J(n−pj(a)), | (10.1) |
|---|---|

with pj(a) the place (1-based) that judge j gives item a. Table [10.2] lists the places of every item and its points. Item A collects 21 points (mean 4.2), item B 20 (mean 4), so Borda puts A first: its two first places and its consistent second and third places outweigh B’s three first places, because B’s fourth place for J2 costs it three points against A. The order of the rest follows the points: D before C, then E and F, giving ABDCEF.

Table 10.2. The places (1 = first) each judge gives each item, the total and mean Borda points, the median place and the median-rank score (number of items minus one minus the median place counted from zero).

| item | J1 | J2 | J3 | J4 | J5 | points | Borda | median pos. | score |
|---|---|---|---|---|---|---|---|---|---|
| A | 1 | 1 | 2 | 2 | 3 | 21 | 4.2 | 2 | 4 |
| B | 3 | 4 | 1 | 1 | 1 | 20 | 4.0 | 1 | 5 |
| C | 4 | 3 | 5 | 4 | 5 | 9 | 1.8 | 4 | 2 |
| D | 2 | 5 | 6 | 5 | 2 | 10 | 2.0 | 5 | 1 |
| E | 6 | 2 | 4 | 6 | 4 | 8 | 1.6 | 4 | 2 |
| F | 5 | 6 | 3 | 3 | 6 | 7 | 1.4 | 5 | 1 |

The median rank replaces the mean place by the median place, which ignores how far an outlying judge is from the others. B has places 3, 4, 1, 1, 1 and median place 1; A has median place 2. The median therefore puts B first: B’s two bad places count only as places below the median, not by their size. Among the rest the median produces ties (C and E share median place 4, D and F place 5), which the package breaks by the Borda score, giving BACEDF. The median rank is robust against a single extreme judge, which is why it is popular in meta-search, but its many ties make the lower places arbitrary.

### 10.4 Pairwise methods: Copeland, MC4, Kemeny and SerialRank

Pairwise methods look at every pair of items and ask how many judges put one before the other. Figure [10.3](a) shows the counts Pab, the number of judges placing a before b; since every judge orders every pair, Pab+Pba=5. Panel (b) draws the majority graph, an arrow from a to b when a majority puts a first. B beats A by 3 to 2 and beats every other item, so B is the Condorcet winner: it wins every pairwise majority vote. Borda’s choice of A is the classical failure of positional methods, analysed by Saari, who showed that pairwise and positional rules can disagree for every number of items [[74](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@saari:1996)]. Lower down, the graph has a cycle: C beats D (3 to 2), D beats E (3 to 2), and E beats C (3 to 2). No order of C, D and E agrees with all three majorities, and every pairwise method must break the cycle somewhere.

![Figure 10.3](https://complexsystemsintelligence.github.io/cocross/book/figures/ch10_majority.png)

Figure 10.3. Pairwise comparisons of the example profile. (a) The number of judges who put the row item before the column item; bold entries are majorities. (b) The majority graph: an arrow from the winner to the loser of every pair, strong majorities dark, narrow ones light, and the cycle among C, D and E in vermilion.

Copeland’s method counts, for every item, the pairwise majorities it wins minus those it loses [[74](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@saari:1996)]. B wins all five (5), A wins four and loses one (3); C and D each win two and lose three (−1), E and F win one (−3). The cycle shows up as ties, which the Borda score breaks, and the result is BADCEF. Copeland always puts a Condorcet winner first, but it uses only the direction of each majority, not its size.

MC4, one of the Markov chain methods of Dwork, Kumar, Naor and Sivakumar [[75](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@dwork:2001)], turns the majority graph into a random walk. From the current item, pick another item uniformly at random and move to it if a majority prefers it; otherwise stay. Items that beat many others are hard to leave, so the walk spends most of its time on them, and the stationary probabilities rank the items. In the example the walk sits on B with probability 0.8, on A with 0.109, and on the rest with a few per cent each (0.029 for C, 0.027 for D). The package adds a small uniform jump (damping=0.05), as in PageRank, so that every item keeps a positive probability and the chain has a unique stationary distribution; Dwork and co-authors’ original chain has none, which is noted in the API. The order is BACDEF.

Kemeny’s rule chooses the ranking that disagrees with the judges as rarely as possible, counting one disagreement for every judge and every pair that the judge orders the other way [[76](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@young:1978)]. Young and Levenglick characterised it as the only rule that is neutral, consistent and Condorcet: it extends majority rule to rankings. With cab=Pba the number of judges who put b before a, the Kemeny cost of an order π is

| K(π)=∑abefore bin πcab, | (10.2) |
|---|---|

which is a linear ordering problem [[36](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@marti:2011)]. Every pair costs at least its minority, min ⁡(Pab,Pba), so no ranking of the example costs less than 18; a ranking reaches this bound only when it follows every majority, which the cycle forbids. The Kemeny ranking BACDFE costs 19: one disagreement above the bound, the price of breaking the cycle once. Kemeny’s rule is NP-hard in general; rank.[aggregate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.aggregate.html) solves it exactly by dynamic programming over subsets up to twelve items (rank.[kemeny_exact](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kemeny_exact.html)) and by adjacent swaps and insertions from the Borda order above that (rank.[kemeny_refine](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kemeny_refine.html)).

SerialRank of Fogel, d’Aspremont and Vojnovic reads the comparisons as a similarity [[77](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@fogel:2014)]. Two items are similar when they win and lose against the same other items; the similarity of their comparison records is a symmetric, non-negative matrix, and its spectral seriation (chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005)) orders the items along a line, which is then oriented by the share of wins. In the example B and A have the highest scores (0.67 and 0.46) and the rest form a second group with negative scores, ordered BADCFE. SerialRank keeps the size of the majorities through the similarity, and section [10.7] shows its real strength: comparisons that are incomplete.

rank.[aggregate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.aggregate.html)(rankings, method="borda", weights=None, *, from_orders=None, damping=0.05, exact_max_n=12)

rankings: a list of orders (item indices, best first) or a judges × items score matrix (array or DataFrame; ties allowed). method: "borda", "copeland", "median", "mc4", "kemeny" or "serialrank". weights: weight of every judge (weight two equals a duplicated judge). damping: uniform jump of MC4. exact_max_n: largest number of items solved exactly by Kemeny. Returns Aggregation(order, scores); ties in the scores are broken by Borda, then by index. Related: rank.[compare_aggregations](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.compare_aggregations.html)(rankings, methods=None, weights=None, ...) returns one row per method with the Kemeny cost, the mean and largest Kendall distance to the judges, the top item, the distance to the Kemeny ranking and the distance to every judge; attrs["orders"] and attrs["scores"] hold the results.

### 10.5 Crossings are disagreements

Kemeny’s disagreements are crossings, and seeing them as crossings connects rank aggregation to the rest of the book. Draw two rankings as two columns and link every item to itself. Two links cross exactly when the two rankings order the pair differently, so the number of crossings is the Kendall distance between the rankings [[47](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@kendall:1938)]. Figure [10.4](a) draws judges J1 and J3 this way: their links cross 7 times, and the Kendall distance is 7. The bump chart of fig. [10.2] is a chain of such drawings.

![Figure 10.4](https://complexsystemsintelligence.github.io/cocross/book/main_web90x.svg)

Figure 10.4. Crossings are disagreements. (a) Two judges drawn as columns with every item linked to itself: the crossings are the pairs the judges order differently, their Kendall distance. (b) A judge as a relation from the items to the fixed places: with the items in the Kemeny order on top, the crossings of the judge’s links are the judge’s disagreements with that order.

The consensus problem becomes a co-ordering when the places are made a set of their own. Let the items be one set and the places 1,…,n a second set, fixed by an anchor in their natural order, and add one relation per judge that links every item to the place the judge gives it. Within one relation, two links cross exactly when the order of the items puts them the other way round from the judge, as panel (b) shows for judge J1 against the Kemeny order: 3 crossings, the three pairs on which J1 disagrees with the consensus. The crossings of all judge relations together are therefore the Kemeny cost of the item order. This is the coloured one-sided crossing problem of Biedl, Brandenburg and Deng, in which only crossings of links of the same colour count [[39](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@biedl:2006)]. The barycentre of an item over all relations is its mean place, so the barycentre heuristic of chapter [6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1610006) is the Borda count, and the median heuristic is the median rank (chapter [E](https://complexsystemsintelligence.github.io/cocross/book/e-proofs.html#x22-707000E)).

Figure [10.5] shows the same construction as one table: the item × place table counts how many judges put each item in each place, and co-ordering with the places fixed sorts the items. The plain co-ordering, barycentre sweeps without refinement, gives BACEFD with Kemeny cost 22, no better than Borda, as the theory predicts. With sifting refinement (refine="sifting"), which moves one item at a time to its best place, the co-ordering reaches the Kemeny ranking BACDFE with cost 19. This is the co-ordering consensus of the comparisons below. Its advantage over a dedicated Kemeny solver is not on a single profile but in a schema: the judge relations can sit next to other relations of the items, such as their links to features, and the consensus is then a ranking that also respects those tables.

![Figure 10.5](https://complexsystemsintelligence.github.io/cocross/book/figures/ch10_coorder.png)

Figure 10.5. The example profile as an item×place table: each entry counts the judges who put the item in that place. (a) Items in alphabetical order. (b) Items co-ordered against the fixed places with sifting refinement, which gives the Kemeny ranking.

### 10.6 When and why the methods disagree

Seen side by side, the aggregations of the example agree more than their different orders suggest. Table [10.3] collects them, computed with rank.[compare_aggregations](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.compare_aggregations.html), together with the co-ordering consensus. Six of them put B first and only Borda puts A first. The Kemeny cost ranges from 19 (Kemeny and the co-ordering consensus) to 22 (Borda), the mean Kendall distance to the judges from 3.8 to 4.4 of the 15 pairs, and the largest distance to a single judge from 5 (median, MC4) to 7 (Borda, SerialRank). The last column, the distance to the Kemeny ranking, shows that the methods differ from it by at most 3 pairs, almost all of them below the top two.

Table 10.3. The aggregations of the example profile: the order, its Kemeny cost (disagreements with the judges), the mean and largest Kendall distance to a judge, and the Kendall distance to the Kemeny ranking.

| method | order | Kemeny cost | mean dist. | max dist. | to Kemeny |
|---|---|---|---|---|---|
| Borda | ABDCEF | 22 | 4.4 | 7 | 3 |
| Copeland | BADCEF | 21 | 4.2 | 6 | 2 |
| median rank | BACEDF | 21 | 4.2 | 5 | 2 |
| MC4 | BACDEF | 20 | 4.0 | 5 | 1 |
| Kemeny | BACDFE | 19 | 3.8 | 6 | 0 |
| SerialRank | BADCFE | 20 | 4.0 | 7 | 1 |
| co-ordering | BACDFE | 19 | 3.8 | 6 | 0 |

Figure [10.6] shows the same in one picture, the Kendall distances between all aggregations and all judges. The block of the methods (top left) is light: no two methods differ by more than 3 pairs. The block of the judges (bottom right) is dark: two judges differ by up to 8 pairs. The rules disagree far less with each other than the judges do, and every rule lies near the middle of the judges, which is what an aggregation should do.

![Figure 10.6](https://complexsystemsintelligence.github.io/cocross/book/figures/ch10_method_distances.png)

Figure 10.6. Kendall distances (pairs ordered differently) between the seven aggregations and the five judges of the example. The vermilion lines separate the methods from the judges.

The reasons for the disagreements are three, and the example shows each. The first is positional against pairwise information. Borda uses the size of every place difference, so a judge who puts B fourth costs B more than a narrow pairwise defeat would; pairwise methods count only who wins each pair. Saari’s analysis shows that the two families can disagree on any profile with three or more items, and that Borda is the positional rule that disagrees least with the pairwise majorities [[74](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@saari:1996)]. The second is cycles. Where majorities form a cycle, as C, D and E do, every pairwise method must break it, and each breaks it differently: Copeland by Borda ties, MC4 by the time its walk spends on each item, Kemeny by the cheapest set of reversed majorities, SerialRank by the similarity of records. The third is ties and thin majorities: the median ties C with E and D with F, and three-to-two majorities can be reversed by one judge.

Do these differences matter in practice? Figure [10.7] answers with a simulation: a true ranking of 10 items, 7 judges who see the true scores plus Gaussian noise, and 25 profiles for every noise level. Panel (a) shows the normalised Kendall distance of each aggregation to the truth. All rules are far closer to the truth than a single judge: at noise two a judge is at 0.159, while every aggregation is between 0.053 (Borda) and 0.058 (SerialRank). With score noise Borda is as good as any rule, because the mean place uses the size of the disagreements, which here carries information. Panel (b) shows the Kemeny cost above the best ranking of the profile. Kemeny is optimal by construction; Copeland and MC4 stay close, 0.24 disagreements above the optimum at noise two, while Borda and the median are 1.36 and 1.12 above. The two panels together say that the choice of rule depends on the question. If the judges are noisy measurements of one truth, Borda is a good estimator; if the consensus must respect as many pairwise majorities as possible, for example in a vote or an audit, Kemeny, Copeland or MC4 is the right rule.

![Figure 10.7](https://complexsystemsintelligence.github.io/cocross/book/figures/ch10_noise.png)

Figure 10.7. Aggregations of noisy judges in a simulation with a planted true ranking: (a) normalised Kendall distance to the truth, with the mean single judge for comparison; (b) Kemeny cost above the best ranking of each profile.

### 10.7 Rankings from incomplete comparisons

Some rankings start from pairwise comparisons rather than from complete orders: matches between teams, preferences of a panel, the comparison matrices of the analytic hierarchy process of chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011). Often not every pair is compared, and some comparisons are wrong. rank.[serialrank](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.serialrank.html)(pairwise) takes a matrix with +1 when the row item beat the column item, −1 when it lost and 0 when the pair was not compared. The detour through similarities is what makes this work. The comparison matrix is antisymmetric, so a barycentre that attracted along one entry and repelled along the other would cancel them; the similarity of two items, the number of other items on which their records agree, is symmetric and non-negative and can be seriated like any one-mode table.

Figure [10.8] shows a tournament of 14 teams in which only 55 of the 91 pairs played, and fifteen per cent of the results went against the true strength. In the recorded order the similarity matrix shows no pattern (panel a); in the SerialRank order it becomes a band along the diagonal (panel b), the mark of a consistent ranking. The normalised Kendall distance of the SerialRank order to the true ranking is 0.066. A seriation alone would not know which end is the top; SerialRank orients the order by the share of wins, and the reversed order would be at 0.934.

![Figure 10.8](https://complexsystemsintelligence.github.io/cocross/book/figures/ch10_serial.png)

Figure 10.8. SerialRank on an incomplete and partly wrong tournament of fourteen teams. The similarity of the win–loss records (dark = similar) in the recorded order (a) and in the SerialRank order (b), where it forms a band along the diagonal.

### 10.8 Rank intervals

A ranking printed as a list of places suggests a precision the data rarely have. The rank intervals of chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007) show it honestly: perturb the link values, co-order again, and report for every element the range of places it takes. Two elements whose intervals overlap widely should not be called better and worse, and a headline about a university that moved up three places means little if its interval spans ten. rank.[rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html)(schema, set_name, n_boot, noise, scale, reference=...) returns, for every element, its place in the baseline co-ordered order (oriented by the reference), the median, lower and upper place over the resamples and the width of the interval, and viz.[rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html) draws them as bars.

Figure [10.9] shows the twenty best of 60 universities of the synthetic ranking data set, scored on 9 indicators, after 40 resamples with multiplicative noise of ten per cent on the indicator values. The first university, U28, stays between places 1 and 2; the second, U38, between 2 and 5. The mean width of the ten best intervals is 2.7 places, the mean over all universities 7.1 and the widest 15.4: the middle of a ranking is far less certain than its top. The stability index, one minus the mean normalised Kendall distance of the resampled orders to the baseline, is 0.957. The intervals do not widen smoothly with the noise: the second worked example shows that at twenty per cent noise some resamples produce a co-ordered order of a different character, and the intervals of the top suddenly span most of the ranking. A ranking read from a seriation is only as stable as the dominance of the gradient it follows.

![Figure 10.9](https://complexsystemsintelligence.github.io/cocross/book/figures/ch10_intervals.png)

Figure 10.9. Rank intervals of the twenty best universities of the synthetic ranking data set under ten per cent multiplicative noise on the indicators: the bar spans the fifth to the ninety-fifth percentile of the places, the dot marks the median place.

### 10.9 Leagues

Leagues are the coarse version of the same idea. Instead of asking for the place of every element, they ask which elements are comparable at all. The cells of chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009), cut along a ranking, are groups of consecutive elements with similar profiles; the order of the cells is the ranking of the leagues and the order within a cell the ranking within the league. rank.[leagues](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.leagues.html)(cells, model, reference) turns a segmentation into such a table, with league, place in the league and overall place. Leagues are the order-based counterpart of joint ranking and clustering in heterogeneous networks, such as RankClus and NetClus [[18](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@sun:2009b), [60](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@sun:2009a)].

Figure [10.10] ranks the universities by their mean indicator value and cuts this ranking with the mean squared residue objective, since the indicator values are real numbers without zeros (section [9.3](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2920009.3)), with at least four universities per league. The cut gives 8 leagues of sizes 12, 7, 6, 4, 9, 7, 6, 9. Panel (b) shows the mean profile of every league: the leagues fall steadily in their mean value, but their profiles differ in shape, so that two leagues of similar mean can be strong in different indicators. The same cut applied to the co-ordered order, which is a seriation, gives 6 groups whose mean values do not fall monotonically, because the seriation groups universities by the shape of their profile rather than by its level. Which one is wanted depends on the question: leagues of a ranking answer who is comparable with whom on a scale, groups of a seriation answer who is similar to whom.

![Figure 10.10](https://complexsystemsintelligence.github.io/cocross/book/figures/ch10_leagues.png)

Figure 10.10. Leagues of the synthetic universities. (a) The university×indicator table in the ranking by mean value, with the league boundaries found by the residue objective (vermilion lines). (b) The mean indicator profile of every league, in hundredths.

### 10.10 Comparing rankings with a random reference

Two rankings are compared by the number of pairs they order differently, the Kendall distance, which is again a crossing count. The sum of ranking differences of Héberger compares many rankings with one reference by the sum of the absolute differences of places [[78](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@heberger:2010)]. The reference is often the mean or median over all rankings, a consensus that does not favour any single one. SRD is normalised by its largest possible value, so that it runs from zero (identical) to one hundred (reversed), and it is validated against the distribution of the same sum for random rankings: a ranking whose SRD is not smaller than that of most random rankings carries no information about the reference. rank.[srd](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.srd.html) computes the values and, with n_random, the share of random rankings that come at least as close; rank.[srd_random](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.srd_random.html) returns the random distribution itself.

Figure [10.11] applies SRD to the university data: every indicator ranks the universities, Borda and Kemeny aggregate the indicators, and the reference is the mean of the indicator values. Random rankings of sixty items have a mean SRD of 66.5, and five per cent of them fall below 57.4 (dashed line). The two aggregations are closest to the reference, Kemeny at 4.1 and Borda at 6.7, as they should be. The best single indicator, P top1, is at 17.7; the worst, PP industry, is at 58.6, beyond the five per cent line, so its ranking cannot be distinguished from a random one with respect to the mean, and a share of 0.066 of the random rankings comes at least as close.

![Figure 10.11](https://complexsystemsintelligence.github.io/cocross/book/figures/ch10_srd.png)

Figure 10.11. Sum of ranking differences of the nine indicators and two aggregations (vermilion) against the mean ranking of the synthetic universities. (a) The normalised values, with the fifth percentile of random rankings (dashed). (b) The distribution of the values of random rankings, with the observed values as vertical lines.

The Kendall distance and SRD answer two different questions. The Kendall distance asks how many pairwise decisions two rankings disagree on; it is the natural loss of the consensus problem, because it is what Kemeny’s rule minimises. SRD asks how far the places of the items move, and because it is a sum over the items, it also shows which items a ranking places most differently from the reference; those items are the ones to look at.

### 10.11 The order of layers and axes

When several rankings or criteria are drawn side by side, the order of the columns is a choice too. In parallel coordinates each axis is a criterion and each line an alternative; only neighbouring axes are compared by the eye, so two criteria that rank the alternatives similarly should be neighbours, and the trade-offs should appear between neighbours only once. Ipkovich, Héberger and Abonyi ordered the axes by SRD so that neighbouring axes cross little [[4](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@ipkovich:2021)]. With crossings the problem is a shortest Hamiltonian path through the conflict matrix of the criteria, whose entries count the alternatives’ line crossings between two axes. mcdm.[axis_order](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.mcdm.axis_order.html) solves it exactly up to twelve criteria by the Held–Karp dynamic programme and by 2-opt search above that; chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011) uses the conflict matrix for decision problems.

Figure [10.12] draws the twenty best universities on the 9 indicator axes, in the recorded order (a) and in the order with the fewest crossings between neighbours (b), with the crossings between every pair of neighbouring axes written above it. The recorded order has 4089 crossings between neighbours, the best order 3978. The gain looks small, but the arrangement is different: the best order puts the indicators that agree, such as the publication counts, next to each other at one end and the industry indicator, which conflicts with most others, at the other end, so the eye sees one gradient and one trade-off instead of a tangle in every gap. In a co-ordered schema the same question arises one level up: when the sets are drawn as parallel lists (chapter [12](https://complexsystemsintelligence.github.io/cocross/book/12-a-catalogue-of-views.html#x14-40200012)), the order of the sets can be chosen to keep the crossings between neighbouring sets small.

![Figure 10.12](https://complexsystemsintelligence.github.io/cocross/book/figures/ch10_axis.png)

Figure 10.12. Parallel coordinates of the twenty best synthetic universities on nine indicators: (a) in the recorded axis order, (b) in the order with the fewest crossings between neighbouring axes. The numbers above each gap are the crossings between the two axes.

### 10.12 Worked example: aggregating rankings: six rules compared

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch10a_aggregation.ipynb)[This example in the gallery, with its notebook and script: `ch10a_aggregation.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10a_aggregation.html)

This chapter aggregates the rankings of several judges into one. This example plants a true ranking, lets noisy judges rank the items, and compares the six rules of rank.[aggregate](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.aggregate.html) as the noise grows. It then builds the classical Condorcet profile where Borda disagrees with the pairwise rules, studies the effect of judge weights, and checks the co-ordering consensus against the exact Kemeny ranking.

The example is the script examples/book/ch10a_aggregation.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10a_aggregation.html) shows it with its outputs and offers it as a notebook.

#### 10.12.1 Noisy judges

Twelve items with true scores 11, 10, ..., 0 and nine judges who see the scores plus Gaussian noise. [compare_aggregations](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.compare_aggregations.html) runs every rule and reports its Kemeny cost (disagreements with the judges), the mean and largest Kendall distance to a judge and the distance to the Kemeny ranking.

```
import numpy as np

from cocross import CoCross, Schema
from cocross.rank import (
    AGGREGATION_METHODS,
    aggregate,
    compare_aggregations,
    kendall_tau_distance,
    kemeny_exact,
    kemeny_refine,
    linear_ordering_cost,
)

n, judges = 12, 9
truth = np.arange(n)


def profile(noise, seed):
    rng = np.random.default_rng(seed)
    return [
        np.argsort(-(-truth + noise * rng.standard_normal(n)))
        for _ in range(judges)
    ]


prof = profile(2.0, 0)
df = compare_aggregations(prof)
print(
    df[
        [
            "kemeny_cost",
            "kendall_mean",
            "kendall_max",
            "top",
            "to_kemeny",
        ]
    ]
    .round(2)
    .to_string()
)
```

```
            kemeny_cost  kendall_mean  kendall_max  top  to_kemeny
method
borda              72.0          8.00         12.0    0        1.0
copeland           71.0          7.89         11.0    0        0.0
median             71.0          7.89         11.0    0        0.0
mc4                71.0          7.89         11.0    0        0.0
kemeny             71.0          7.89         11.0    0        0.0
serialrank         72.0          8.00         12.0    0        1.0
```

#### 10.12.2 Disagreement of every judge with the consensus

The Kendall distance of a judge to the Kemeny ranking counts the pairs the judge orders the other way, the crossings of the judge’s links in the co-ordering view. Their sum is the Kemeny cost of the consensus.

```
kem = aggregate(prof, "kemeny").order
d = [int(kendall_tau_distance(o, kem)) for o in prof]
print("distance of each judge:", d, " sum:", sum(d))
```

```
distance of each judge: [4, 11, 6, 11, 6, 10, 9, 6, 8]  sum: 71
```

#### 10.12.3 Distance to the truth as the noise grows

Mean normalised Kendall distance to the true ranking over ten profiles per noise level. Every rule is much closer to the truth than a single judge; with score noise the positional rules (Borda, median) are as good as the pairwise ones.

```
print(
    "noise  judge  "
    + "  ".join(f"{m:>10s}" for m in AGGREGATION_METHODS)
)
for noise in (1.0, 2.0, 4.0):
    dist = {m:  for m in AGGREGATION_METHODS}
    single = 
    for seed in range(10):
        p = profile(noise, seed)
        single.append(
            np.mean([kendall_tau_distance(o, truth, True) for o in p])
        )
        for m in AGGREGATION_METHODS:
            o = aggregate(p, m).order
            dist[m].append(kendall_tau_distance(o, truth, True))
    print(
        f"{noise:5.1f}  {np.mean(single):5.3f}  "
        + "  ".join(
            f"{np.mean(dist[m]):10.3f}" for m in AGGREGATION_METHODS
        )
    )
```

```
noise  judge       borda    copeland      median         mc4      kemeny  serialrank
  1.0  0.053       0.005       0.005       0.002       0.005       0.005       0.005
  2.0  0.137       0.041       0.042       0.038       0.042       0.045       0.042
  4.0  0.259       0.100       0.111       0.115       0.109       0.124       0.105
```

#### 10.12.4 A Condorcet profile

Three judges rank A > B > C and two judges B > C > A. A beats B and C in pairwise majorities, so A is the Condorcet winner; Borda prefers B, whose places are never bad. Every pairwise rule puts A first.

```
cond = [[0, 1, 2]] * 3 + [[1, 2, 0]] * 2
for m in AGGREGATION_METHODS:
    a = aggregate(cond, m)
    print(
        f"{m:10s} order {’’.join(’ABC’[i] for i in a.order)}"
        f"  scores {np.round(a.scores, 3)}"
    )
```

```
borda      order BAC  scores [1.2 1.4 0.4]
copeland   order ABC  scores [ 2.  0. -2.]
median     order ABC  scores [2. 1. 0.]
mc4        order ABC  scores [0.909 0.067 0.024]
kemeny     order ABC  scores [2. 1. 0.]
serialrank order ABC  scores [ 0.61   0.166 -0.775]
```

#### 10.12.5 Judge weights

A weight of two counts a judge twice. Giving the two B > C > A judges weight two each turns the majority between A and B, and every rule now puts B first.

```
w = [1, 1, 1, 2, 2]
for m in ("borda", "copeland", "kemeny"):
    a = aggregate(cond, m, weights=w)
    print(
        f"{m:10s} weighted order {’’.join(’ABC’[i] for i in a.order)}"
    )
```

```
borda      weighted order BAC
copeland   weighted order BCA
kemeny     weighted order BCA
```

#### 10.12.6 Scores instead of orders

The judges may give scores instead of orders: a judges x items matrix, higher is better, ties allowed. A tie never counts as a preference.

```
scores = np.array([[3, 2, 1, 1], [3, 3, 2, 1], [1, 3, 2, 0]])
for m in ("borda", "median", "kemeny"):
    a = aggregate(scores, m)
    print(f"{m:8s} {a.order.tolist()}  {np.round(a.scores, 2)}")
```

```
borda    [1, 0, 2, 3]  [2.17 2.5  1.17 0.17]
median   [1, 0, 2, 3]  [2.5 2.5 1.  0. ]
kemeny   [0, 1, 2, 3]  [3. 2. 1. 0.]
```

#### 10.12.7 The co-ordering consensus

Items and places are two sets, every judge a relation from the items to the places, and the places are fixed by an anchor. The crossings of the judge relations are the Kemeny disagreements. Plain barycentre sweeps give Borda-level orders; sifting refinement reaches the Kemeny ranking or comes close.

```
pos = np.array([np.argsort(o) for o in prof])
cost = (pos[:, :, None] > pos[:, None, :]).sum(0).astype(float)
s = Schema()
s.add_set("item", labels=[f"i{k}" for k in range(n)])
s.add_set("place", labels=[str(k + 1) for k in range(n)])
for j, o in enumerate(prof):
    m = np.zeros((n, n))
    m[o, np.arange(n)] = 1
    s.add_relation("item", "place", m, name=f"judge{j}")
s.anchor("place", order=np.arange(n), fixed=True)
print("method             Kemeny cost")
for refine in (None, "adjacent", "sifting"):
    o = CoCross(random_state=0, refine=refine).fit(s).orders_["item"]
    print(
        f"co-ordering {str(refine):8s} {linear_ordering_cost(o, cost):5.0f}"
    )
for m in ("borda", "kemeny"):
    o = aggregate(prof, m).order
    print(f"{m:18s} {linear_ordering_cost(o, cost):5.0f}")
```

```
method             Kemeny cost
co-ordering None        72
co-ordering adjacent    71
co-ordering sifting     71
borda                 72
kemeny                71
```

#### 10.12.8 Exact Kemeny and local search

The Kemeny rule is a linear ordering problem on the cost matrix of the profile. [kemeny_exact](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kemeny_exact.html) solves it by dynamic programming over subsets; [kemeny_refine](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.kemeny_refine.html) improves a given order by adjacent swaps and insertions, the method used above twelve items. Started from the Borda order it reaches the exact optimum here.

```
borda = aggregate(prof, "borda").order
ref = kemeny_refine(borda, cost)
exact = kemeny_exact(cost)
for name, o in (("Borda", borda), ("refined", ref), ("exact", exact)):
    print(f"{name:8s} cost {linear_ordering_cost(o, cost):5.0f}")
```

```
Borda    cost    72
refined  cost    71
exact    cost    71
```

#### 10.12.9 What next

Choose the rule by the question: Borda when the judges are noisy measurements of one truth, Kemeny (or Copeland, MC4) when the consensus must respect pairwise majorities. Then ask how certain the places are, which the second worked example does with rank intervals.

### 10.13 Worked example: rank intervals, leagues and SRD for a university ranking

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch10b_intervals_srd.ipynb)[This example in the gallery, with its notebook and script: `ch10b_intervals_srd.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html)

This chapter asks how certain the places of a ranking are, which elements are comparable, and how far a ranking lies from a reference. This example takes the synthetic university data, orients the co-ordered order, computes rank intervals under growing noise, cuts the ranking into leagues and compares the indicators and two aggregations by the sum of ranking differences with its randomisation test.

The example is the script examples/book/ch10b_intervals_srd.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch10b_intervals_srd.html) shows it with its outputs and offers it as a notebook.

#### 10.13.1 The data and the orientation

Sixty universities, nine indicators, five fields and four stakeholder groups in a star. Co-ordering gives an order without a direction; [oriented](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.oriented.html) turns it so that the mean indicator value falls along it.

```
import numpy as np

from cocross import CoCross, viz
from cocross.cells import segment
from cocross.datasets import university_ranking
from cocross.rank import (
    aggregate,
    leagues,
    oriented,
    rank_intervals,
    srd,
    srd_random,
)

s, truth = university_ranking(random_state=0)
perf = s.relation("performance").matrix.toarray()
names = s.sets["university"].labels
model = CoCross(random_state=0).fit(s)
mean = perf.mean(axis=1)
order = oriented(model.orders_["university"], reference=mean)
print(s)
print("first five:", [names[i] for i in order[:5]])
print("last five: ", [names[i] for i in order[-5:]])
```

```
Schema(sets=[university(60), indicator(9), field(5), stakeholder(4)], relations= ...
first five: [’U28’, ’U38’, ’U39’, ’U10’, ’U27’]
last five:  [’U05’, ’U34’, ’U58’, ’U08’, ’U11’]
```

#### 10.13.2 Rank intervals

Thirty resamples with ten per cent multiplicative noise on the link values; for every university its baseline place, the median and the fifth and ninety-fifth percentile of its places.

```
ri = rank_intervals(
    s,
    "university",
    n_boot=30,
    scale=0.1,
    reference=mean,
    random_state=0,
)
print(ri.head(8).round(1).to_string(index=False))
print(f"stability {ri.attrs.get(’stability’, float(’nan’)):.3f}")
```

```
 element label  rank  median  lower  upper  mean  width
      27   U28     1     1.0    1.0    2.5   1.4    1.5
      37   U38     2     3.0    2.0    5.0   3.2    3.0
      38   U39     3     3.0    1.0    4.0   2.7    3.0
       9   U10     4     3.0    1.5    5.0   3.1    3.6
      26   U27     5     5.0    4.0    5.0   4.7    1.0
      12   U13     6     6.5    6.0    8.0   6.7    2.0
      15   U16     7     7.0    6.0    8.0   7.2    2.0
      16   U17     8     8.0    6.0    9.0   8.0    3.0
stability 0.952
```

#### 10.13.3 How the noise widens the intervals

The mean width of the intervals of the ten best and of all universities for growing noise. Up to ten per cent noise the top of the ranking is far more certain than its middle. At twenty per cent the intervals of the top suddenly span most of the ranking: in some resamples the co-ordered order changes character, and the oriented order then puts other universities first. A ranking read from a seriation is stable only while the dominant gradient of the table stays dominant.

```
print("scale  width top 10  width all  stability")
for scale in (0.05, 0.1, 0.2, 0.4):
    r = rank_intervals(
        s,
        "university",
        n_boot=20,
        scale=scale,
        reference=mean,
        random_state=0,
    )
    print(
        f"{scale:5.2f}  {r.head(10)[’width’].mean():12.1f}"
        f"  {r[’width’].mean():9.1f}"
        f"  {r.attrs.get(’stability’, float(’nan’)):9.3f}"
    )
```

```
scale  width top 10  width all  stability
 0.05           1.3        4.0      0.975
 0.10           3.2        7.6      0.951
 0.20          44.7       31.9      0.855
 0.40          45.3       35.5      0.787
```

#### 10.13.4 Leagues

The universities ranked by their mean value are cut by the residue objective into leagues of at least four. The table gives the league, the place within the league and the overall place.

```
ranking = {
    "university": np.argsort(-mean, kind="stable"),
    "indicator": model.orders_["indicator"],
}
c = segment(
    ranking,
    s,
    on="university",
    relation="performance",
    objective="msr",
    min_size=4,
)
lg = leagues(c, ranking, reference=mean)
print(lg.head(10).to_string(index=False))
print("league sizes:", lg.groupby("league").size().tolist())
```

```
 element label  league  rank_in_league  rank
      16   U17       1               1     1
       1   U02       1               2     2
      39   U40       1               3     3
       3   U04       1               4     4
      47   U48       1               5     5
      44   U45       1               6     6
      34   U35       1               7     7
      55   U56       1               8     8
      45   U46       1               9     9
      48   U49       1              10    10
league sizes: [12, 7, 6, 4, 9, 7, 6, 9]
```

#### 10.13.5 League means

The mean indicator value of every league falls from the first league to the last, so the leagues are ordered groups of comparable universities.

```
for L, grp in lg.groupby("league"):
    print(
        f"league {L}: {len(grp):2d} universities, "
        f"mean {mean[grp[’element’]].mean():.3f}"
    )
```

```
league 1: 12 universities, mean 0.737
league 2:  7 universities, mean 0.626
league 3:  6 universities, mean 0.568
league 4:  4 universities, mean 0.519
league 5:  9 universities, mean 0.483
league 6:  7 universities, mean 0.428
league 7:  6 universities, mean 0.362
league 8:  9 universities, mean 0.252
```

#### 10.13.6 The sum of ranking differences

Every indicator ranks the universities; Borda and Kemeny aggregate the indicators. The reference is the mean value. p_random is the share of random rankings that come at least as close to the reference.

```
X = np.column_stack(
    [
        perf,
        aggregate(perf.T, "borda").scores,
        aggregate(perf.T, "kemeny").scores,
    ]
)
labels = list(s.sets["indicator"].labels) + ["Borda", "Kemeny"]
tab = srd(
    X, reference="mean", names=labels, n_random=2000, random_state=0
)
print(tab.sort_values("srd_normalized").round(3).to_string())
```

```
                  srd  srd_normalized  p_random
method
Kemeny           74.0           4.111     0.000
Borda           121.0           6.722     0.000
P_top1          318.0          17.667     0.000
P_top10         394.0          21.889     0.000
P               650.0          36.111     0.000
PP_top1         722.0          40.111     0.000
PP_top10        770.0          42.778     0.000
PP_collab       832.0          46.222     0.000
PP_int_collab   878.0          48.778     0.001
PP_OA           998.0          55.444     0.017
PP_industry    1054.0          58.556     0.066
```

#### 10.13.7 The random reference

The distribution of the normalised SRD of random rankings of sixty items: a ranking beyond its fifth percentile is no closer to the reference than chance.

```
rnd = srd_random(60, n_random=5000, random_state=0)
print(
    f"random SRD: mean {rnd.mean():.1f}, "
    f"5th percentile {np.percentile(rnd, 5):.1f}"
)
```

```
random SRD: mean 66.5, 5th percentile 57.4
```

#### 10.13.8 The intervals drawn

```
top = ri.head(20).set_index("label")
fig = viz.[rank_intervals](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.rank.rank_intervals.html)(
    top[["lower", "upper", "median"]],
    title="The twenty best universities",
)
```

![Figure 10.13](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch10b_1.png)

Figure 10.13. Rank intervals of the twenty best universities: bars from the fifth to the ninety-fifth percentile of the places, dots at the median place.

#### 10.13.9 What next

Report a ranking with its intervals or its leagues, never as bare places, and check every single indicator against the consensus with SRD before using it alone. Chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011) turns the conflicts between indicators into a decision problem.

In a nutshell: Orders as rankings

- A seriation has no direction; a reference score, an anchor or an explicit decision orients it into a ranking.
- Positional methods (Borda, median rank) score items by their places; pairwise methods (Copeland, MC4, Kemeny, SerialRank) by the majorities of every pair. They disagree because of positional against pairwise information, majority cycles and thin majorities; Borda can miss a Condorcet winner.
- With the judges as relations to a fixed set of places, crossings are Kemeny disagreements, the barycentre is the Borda count, and co-ordering with refinement reaches the Kemeny ranking.
- With noisy measurements Borda is a good estimator; when the consensus must respect pairwise majorities, Kemeny, Copeland or MC4 is the rule to use. SerialRank ranks from incomplete and partly wrong comparisons.
- Rank intervals show which places the data support, leagues cut a ranking into groups of comparable elements, SRD with its random reference shows whether a ranking says anything about a reference, and the order of axes is a shortest path through the conflict matrix.
