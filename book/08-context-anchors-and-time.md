# 8 Context, anchors and time

> Not every table of a schema should shape the orders equally, sometimes the analyst knows in advance what an order should follow, and tables that are repeated over time should be read as one story.

Source: https://complexsystemsintelligence.github.io/cocross/book/08-context-anchors-and-time.html

## Chapter 8
Context, anchors and time

Not every table of a schema should shape the orders equally, sometimes the analyst knows in advance what an order should follow, and tables that are repeated over time should be read as one story. After this chapter the reader can give each table a role (core, context or supplementary) and choose the coupling of a context table, show descriptive tables in a finished order and test whether they agree with it, pull a set towards a goal with a soft or a fixed anchor, let every table keep a local order tied to a consensus, use the relations implied by a chain, co-order a sequence of periods so that the pictures stay comparable and a structural break still shows, and place new elements without a refit. Every section is a small case study that states the task, explains the algorithm, shows the implementation, presents the result and evaluates it.

### 8.1 Not every table should pull equally

Tables arrive in rounds and with different standing. An analyst of university performance starts with the indicator table, adds the publication profile by field because it explains some of the differences, and is asked at the end how the priorities of different stakeholders fit the picture. If every table entered the objective with full weight, each addition would reshuffle the orders, and the picture built around the first table would dissolve. The role of a relation, introduced in section [2.6](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-380002.6) and tried on a tiny star in section [6.6](https://complexsystemsintelligence.github.io/cocross/book/06-co-ordering-many-tables.html#x8-1810006.6), controls this: a small circle of core tables decides the orders, context tables refine them with a reduced pull, and supplementary tables are only drawn in the finished orders. An anchor acts on a set instead of a relation and pulls its order towards a goal. Table [8.1] summarises the four, and fig. [8.1] draws them on the schema used in the first half of this chapter.

Table 8.1. Roles of relations and anchors of sets.

| Role | Shapes the order? | When | Analogy |
|---|---|---|---|
| Core | with full weight | the tables the question is about | – |
| Context | with its couplingκ∈(0,1] | background that should refine | side information in clustering |
| Supplementary | no; placed afterwards | interpretation and testing | supplementary points in correspondence analysis |
| Anchor (of a set) | pulls towards or fixes a target order | goal-oriented views, time | semi-supervised ranking |

![Figure 8.1](https://complexsystemsintelligence.github.io/cocross/book/main_web77x.svg)

Figure 8.1. The roles on the university schema. The performance table (universities by indicators) is core; the publication profile (universities by fields) is context with couplingκ; the stakeholder weights of the indicators are supplementary; an anchor of strengthμcan pull the university order towards a goal such as citation impact.

The schema comes from datasets.[university_ranking](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.university_ranking.html): 60 universities with 9 bibliometric indicators of the kind published by the Leiden ranking, their publication profile over 5 broad fields, and the weights that 4 stakeholder groups give to the indicators. The data are synthetic but follow the structure of real rankings: four latent university types (comprehensive, technical, medical and social), a size, a region and a latent impact. The roles are stored with the schema, and the strength of a relation is its weight times its coupling, zero for a supplementary table:

```
from cocross import CoCross, datasets

s, truth = datasets.[university_ranking](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.university_ranking.html)()
for r in s.relations:
    print(f"{r.name:20s} {r.source}-{r.target:12s}"
          f" {r.role:13s} strength {r.strength:.2f}")
m = CoCross(random_state=0).fit(s)
print({k: round(v, 3) for k, v in m.crossing_ratios_.items()})
```

```
performance          university-indicator    core          strength 1.00
profile              university-field        context       strength 0.50
stakeholder weights  stakeholder-indicator    supplementary strength 0.00
{’performance’: 0.848, ’profile’: 0.629, ’stakeholder weights’: 0.652}
```

The crossing ratios of the dense performance table are high, around 0.848, because almost every university has a value on every indicator: in a dense table most pairs of links cross whatever the order (chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004)), so differences between orders show in the second decimal. The profile table, with a few dominant fields per university, reaches lower values. Changing one role at a time shows what each role does to these numbers.

### 8.2 Context tables and their coupling

The task is to order the universities by their indicator profile and to let the publication profile refine the order without taking it over. Two universities with similar indicators should end up next to each other if they also publish in the same fields, but the field profile alone should not move a university away from its indicator neighbours. A context relation with coupling κ does exactly this: it enters every barycentre with κ times its normal pull.

#### 8.2.1 A context link pulls with reduced strength

The algorithm is easiest to see on one element, drawn in fig. [8.2]. A unit u has two core links, to features at positions 0.1 and 0.2, and one context link, to a region at position 0.9. With all relations unscaled, the barycentre of u is

| bu(κ)=∑corewuvxv+κ∑contextwuvxv∑corewuv+κ∑contextwuv=0.1+0.2+0.9κ2+κ, | (8.1) |
|---|---|

which is 0.15 for κ=0, 0.3 for κ=0.5 and 0.4 for κ=1. The context link moves u towards the region, but never further than a core link of the same weight would. In a real fit the relations are also balanced by the relation weighting of chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007), and the coupling multiplies the balanced pull, so that κ=0.5 means half the pull of a core table of the same size.

![Figure 8.2](https://complexsystemsintelligence.github.io/cocross/book/main_web78x.svg)

Figure 8.2. A context link pulls with a reduced strength. Unituhas core links to features f1 and f2 at positions0.1and 0.2and a context link to region r at 0.9. Its barycentre moves from 0.15(context ignored) to 0.3(κ=0.5) and 0.4(κ=1, the context link counts like a core link).

The package gives the same numbers with order.[set_pull](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.set_pull.html), here without relation scaling so that the hand calculation applies:

```
import numpy as np
from cocross import Schema, order

x = {"unit": np.array([0.5]), "feature": np.array([0.1, 0.2, 0.7]),
     "region": np.array([0.9])}
for kappa in (0.0, 0.5, 1.0):
    s = Schema()
    s.add_relation("unit", "feature", np.array([[1.0, 1.0, 0.0]]))
    if kappa == 0:
        s.add_relation("unit", "region", [[1.0]], role="supplementary")
    else:
        s.add_relation("unit", "region", [[1.0]], role="context",
                       coupling=kappa)
    num, den = order.[set_pull](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.order.set_pull.html)(s, "unit", x, "none")
    print(f"kappa {kappa:.1f}: barycentre {num[0] / den[0]:.3f}")
```

```
kappa 0.0: barycentre 0.150
kappa 0.5: barycentre 0.300
kappa 1.0: barycentre 0.400
```

#### 8.2.2 The coupling traces a trade-off curve

The implementation is one argument of add_relation(..., role="context", coupling=kappa); the coupling sweep below rebuilds the university schema with the profile table supplementary (κ=0), as context with seven couplings and as core (κ=1). Figure [8.3] plots the crossing ratios of the two tables. At κ=0 the profile table is only drawn in the order chosen by the indicators and has a ratio of 0.928, close to random; the performance table has its best value, 0.806. As the coupling grows, the profile table becomes cleaner and the performance table pays, until at κ=1 the ratios are 0.578 and 0.878. The right panel draws the same numbers as a trade-off curve, with the coupling written at each point.

![Figure 8.3](https://complexsystemsintelligence.github.io/cocross/book/figures/ch08_coupling_sweep.png)

Figure 8.3. The coupling of the profile table. Left: crossing ratios of the core performance table and the context profile table as the coupling grows from 0 (supplementary) to 1 (core). Right: the same as a trade-off curve, with the coupling at each point; the first small couplings buy much clarity of the profile for little loss on performance.

Figure [8.4] shows the two tables at three couplings, the universities in rows and in the same order in both tables. Without coupling, the profile table is a speckled pattern; at κ=0.3 its dominant fields begin to form vertical runs; at κ=1 they are clear, while the performance table on the left of each pair keeps its broad gradient from strong to weak universities, a little blurred.

![Figure 8.4](https://complexsystemsintelligence.github.io/cocross/book/figures/ch08_coupling_heat.png)

Figure 8.4. The performance table (left of each pair, universities by nine indicators) and the profile table (right of each pair, universities by five fields) at couplings 0, 0.3 and 1 of the profile table. Each pair shares the university order; the number above a panel is its crossing ratio.

#### 8.2.3 Choosing the coupling at the knee

The trade-off curve is steep at first and flat later, and the knee is where to stop. At κ=0.3 the profile table has gained 26 % of its crossing ratio, while the performance table has lost 3 %; beyond κ=0.5 every further gain on the profile costs as much on the performance table. The coupling does not hide the disagreement between the two tables: it stays visible in the crossings of both, and context.[tension](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.tension.html) reports it in one number per table (chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007)). At the default κ=0.5 the tensions are 1.09 for performance and 0.81 for profile: the core table carries a little more than its share of the crossings, which is the intended asymmetry of the roles.

### 8.3 Supplementary tables: drawn, not fitted

The task is to show tables in the finished orders that must not change them: the weights that stakeholders give to the indicators, the type of each university and its region. They are there to interpret the order, and the question is whether they agree with it.

The algorithm treats a supplementary relation as one with strength zero. It never enters a barycentre of a set that has active relations, so the orders of the core and context tables are exactly those of the fit without it. A set that is touched only by supplementary relations, such as the stakeholders, gets its order in a single barycentre step from the finished orders of its neighbours, as supplementary rows are projected onto the axes of a correspondence analysis. The implementation is the role argument:

```
s.add_relation("university", "type", T, name="is of type",
               role="supplementary")
s.add_relation("university", "region", R, name="located in",
               role="supplementary")
```

where T and R are binary university-by-type and university-by-region tables. Fitting the extended schema gives the same university, indicator and field orders as the fit without the two tables, as it should.

Figure [8.5] shows the result. The stakeholder weights, top left, are drawn with the indicators in the co-ordered order, PP_top10, PP_top1, P_top1, P_top10, P, PP_int_collab, PP_collab, PP_OA, PP_industry, which runs from the size-independent excellence indicators to the collaboration, open-access and industry indicators; the projection puts the research funder, who weights excellence most, first and the industry partner last. The strips at the top right draw the type and the region of every university in the co-ordered university order. The types form long runs, with the social-science universities at one end and the medical ones at the other; the regions are scattered over the whole order.

![Figure 8.5](https://complexsystemsintelligence.github.io/cocross/book/figures/ch08_supplementary.png)

Figure 8.5. Supplementary tables in the finished orders of the university schema. Top left: stakeholder weights of the indicators. Top right: university type and region along the co-ordered university order. Bottom: crossing ratio of the type and the region tables in the fitted order (vertical line) against 300 random university orders (histogram).

The evaluation turns the visual impression into a test. If a supplementary table agrees with the order, its crossing ratio in the fitted order is lower than in random orders of the shared set. The bottom panels compare the observed ratio with 300 random university orders, in each of which the columns of the supplementary table are placed by the same barycentre step (seriate.[one_sided](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.one_sided.html)). The type table has a ratio of 0.279 against a random mean of 0.831, and no random order comes close (empirical p=0.003): the indicator and field profiles explain the type of a university. The region table has 0.783 against 0.803 (p=0.382): the region plays no role in the order, and a reader who sees two neighbouring universities from the same region should not read anything into it. Chapter [13](https://complexsystemsintelligence.github.io/cocross/book/13-anomalies-and-statistical-tests.html#x15-42600013) turns this comparison into a general test of structure.

### 8.4 Anchors and goal-oriented views

The task is to order the universities by citation impact, the goal of many rankings, while keeping the indicator table readable. A ranking by impact alone sorts one column; a co-ordering alone ignores the goal. An anchor gives the set a target position tu for every element and adds a spring towards it.

#### 8.4.1 An anchor adds a spring to the target

With an anchor, the energy of chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) gains a term μ(xu−tu)2 for every element of the anchored set, and the barycentre update becomes the minimiser of the energy plus this term (chapter [E](https://complexsystemsintelligence.github.io/cocross/book/e-proofs.html#x22-707000E)),

| xu←∑mλm∑vwuvxv+μtu∑mλm∑vwuv+μ, | (8.2) |
|---|---|

a weighted mean of the barycentre of the links and the target. Figure [8.6] draws it for one element whose links put it at 0.2 and whose target is 0.8. The strength μ is given relative to the average pull of the set, so that strength one means that the goal pulls as hard as the links of a typical element; an element with few links follows the goal more readily than one with many. With fixed=True the set keeps the target order exactly and is never updated, which is how a priority order of criteria or the sequence of periods enters a schema. The objective of the estimator adds the anchor cost, the mean squared distance of the anchored positions from their targets (metrics.[anchor_cost](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.anchor_cost.html)), so the run it returns is the best compromise between crossings and goal.

![Figure 8.6](https://complexsystemsintelligence.github.io/cocross/book/main_web79x.svg)

Figure 8.6. A soft anchor. The links ofuput its barycentre at 0.2; a spring of strength μpulls it towards its target 0.8. With the links pulling with total weight one, the new position is(0.2+0.8μ)∕(1+μ):0.2without anchor, 0.5for μ=1,0.65for μ=3.

Schema.anchor(set_name, target=None, order=None, strength=1.0, fixed=False)

target: a score per element; the target order sorts it ascending (pass the negative score to put the highest first). order: the target order itself, element indices first to last. strength: the pull μ towards the target, relative to the average pull of the set’s links. fixed: keep the target order exactly. metrics.[anchor_cost](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.anchor_cost.html)(schema, orders) reports how far the anchored sets are from their targets. An anchored set is skipped by refinement unless refine_orders(..., include_anchored=True) is asked for.

#### 8.4.2 Anchoring the universities to impact

The implementation anchors the universities to the negative impact score, so that the highest impact comes first, and refits:

```
impact = truth["impact"][-1]
goal = s.copy()
goal.anchor("university", target=-impact, strength=1.0)
m = CoCross(random_state=0).fit(goal)
tau = kendalltau(m.positions_["university"], -impact).statistic
print(f"tau with impact {tau:.2f}",
      f"performance ratio {m.crossing_ratios_[’performance’]:.3f}",
      f"anchor cost {metrics.[anchor_cost](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.anchor_cost.html)(goal, m.orders_):.3f}")
```

```
tau with impact 0.89 performance ratio 0.843 anchor cost 0.105
```

Figure [8.7] repeats the fit for seven strengths. Without an anchor the university order agrees with the impact order only moderately (Kendall’s τ=0.45), because impact is one of several directions in the indicator table. At strength one the agreement is 0.89, at strength four 0.97, and the fixed anchor reaches 1 by construction. The right panel shows who pays. The performance table hardly notices: its ratio moves between 0.848 and 0.85, because impact is itself a direction of the indicator profile. The profile table pays the full price, from 0.629 to 0.872: universities of similar impact come from different fields, and an impact order mixes the field groups.

![Figure 8.7](https://complexsystemsintelligence.github.io/cocross/book/figures/ch08_anchor_sweep.png)

Figure 8.7. Anchoring the universities to citation impact. Left: Kendall’s tau between the university order and the impact order as the anchor strength grows; the dotted line is the fixed anchor. Right: crossing ratios of the performance table (core) and the profile table (context).

Figure [8.8] shows the performance table with a strip of the impact score beside it, without anchor, at strength one and with a fixed anchor. Without anchor the impact strip is mottled; at strength one it is a smooth gradient with a few exceptions, and the table above and below keeps its blocks of similar indicator profiles; with the fixed anchor the strip is perfectly sorted.

![Figure 8.8](https://complexsystemsintelligence.github.io/cocross/book/figures/ch08_anchor_heat.png)

Figure 8.8. The performance table with the impact score of every university (narrow strip, dark = high) without anchor, with a soft anchor of strength one and with a fixed anchor. The soft anchor sorts the strip almost completely while the table keeps its blocks.

#### 8.4.3 Reading the exceptions to the goal

The anchored view is most informative between the extremes. At strength one the anchor cost is 0.105, which means that most universities sit close to their impact rank and a few are held away from it by their links. Those few are the interesting ones: a university whose indicator profile resembles that of universities with much higher or lower impact is pulled towards its profile neighbours and appears as a break in the smooth impact strip. A fixed anchor hides them, and no anchor hides the goal. The choice of strength is therefore a choice of how many exceptions the reader wants to see, and a strength between 0.5 and 1 is a good start when the goal and the tables are of similar importance.

### 8.5 Contextual orders: one order per table

The task is to find out which table would like a different university order. The coupling of section [8.2] and the tension of chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007) answer it indirectly, through crossings; contextual orders answer it directly, with orders.

One order per set is the strongest form of agreement between tables. Van Beusekom, Meulemans and Speckmann showed for a collection of graphs on one vertex set that an order designed for the whole collection is at least as good as ordering the union graph [[68](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@beusekom:2022)], and later relaxed the requirement: every graph may have its own order, tied to a common one, so that small local differences are allowed where they make a graph much clearer [[69](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@beusekom:2024)]. context.[contextual_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.contextual_orders.html) generalises the relaxation to schemas (algorithm [8.1]). Every active relation gets its own local orders of the sets it touches; each local fit anchors its sets to the consensus order with strength c∕(1−c) for a coupling c∈[0,1) (a fixed anchor at c=1); the consensus is then updated as the strength-weighted mean position of the local orders. With coupling zero every table is ordered on its own, with coupling one there is a single order.

![Algorithm](https://complexsystemsintelligence.github.io/cocross/book/main_web80x.svg)

The implementation is a single call; the result reports the bending of every set in every relation and the crossing ratio of every relation under its local orders:

```
co = context.[contextual_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.contextual_orders.html)(s, coupling=0.05, random_state=0)
for rel, bend in co.bending.items():
    b = {k: round(v, 3) for k, v in bend.items()}
    print(f"{rel:12s} bending {b}  ratio {co.crossing_ratios[rel]:.3f}")
```

```
performance  bending {’university’: 0.113, ’indicator’: 0.0}  ratio 0.814
profile      bending {’university’: 0.244, ’field’: 0.0}  ratio 0.546
```

Figure [8.9] follows the bending and the local ratios as the coupling grows. The profile table bends the university order about twice as much as the performance table at every weak coupling (0.28 against 0.13 at zero), and its local ratio, 0.546 at coupling 0.05, is much better than the 0.601 it has once both tables share the consensus. From coupling 0.2 on the bending vanishes: an anchor of strength 0.25 already holds the local fits at the consensus, because the profile table pulls only weakly on sixty universities with five columns.

![Figure 8.9](https://complexsystemsintelligence.github.io/cocross/book/figures/ch08_contextual.png)

Figure 8.9. Contextual orders of the university schema. Left: bending (normalised Kendall distance from the consensus) of the university order in each table as the coupling to the consensus grows. Right: crossing ratio of each table under its local orders.

Figure [8.10] makes the bending visible. Its three columns are the local university order of the performance table, the consensus and the local order of the profile table at coupling 0.05, joined by bands; a crossing of two bands is a pair of universities that swap places. There are 200 swaps between the performance order and the consensus and 432 between the consensus and the profile order. The three highlighted universities, U23, U01, U06, are those whose positions differ most between the two local orders (up to 40 places): their field profile places them among universities with quite different indicators.

![Figure 8.10](https://complexsystemsintelligence.github.io/cocross/book/figures/ch08_contextual_alluvial.png)

Figure 8.10. Local university order of the performance table, the consensus and the local order of the profile table (coupling 0.05), joined by bands. The three highlighted universities move most between the two local orders.

The evaluation is a statement about the tables, not about the method. A table that bends the common order much has a structure of its own that the other tables do not share; here the profile table organises the universities by field, the performance table by strength, and the consensus is a compromise that serves the performance table better. If the bending of a table is large and its local ratio much better than its ratio in the consensus, it deserves a picture of its own; if both are small, one order for all tables loses nothing.

### 8.6 Derived relations: what a chain implies

The task is to see a table that was never recorded. Recipes are linked to their ingredients and ingredients to their key aroma compounds, so recipes are linked to compounds through their ingredients. The same composition appears in ecology, where sites are linked to environmental variables and to species and species to traits, and the indirect link between traits and environment through the sites is the fourth-corner problem [[31](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@doledec:1996), [32](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@dray:2008)].

The algorithm composes the chain. For sets A, B and C with relations WAB and WBC, the derived relation is

| WAC=WABWBC,(wAC)ik=∑j(wAB)ij(wBC)jk, | (8.3) |
|---|---|

the number (or weight) of paths from i to k through the middle set. Figure [8.11] computes it on a small example. Two normalisations are offered: "row" divides each row of WAB by its sum first, so that a recipe with many ingredients does not get large values everywhere, and "mean" divides by the size of the middle set.

![Figure 8.11](https://complexsystemsintelligence.github.io/cocross/book/main_web81x.svg)

Figure 8.11. A derived relation counts paths through the middle set. Element a1 reaches c1 through b1 and b2 (two paths) and c2 through b2 (one path), so its row of the derived table is(2,1).

The implementation is context.[derived_relation](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.derived_relation.html)(schema, a, b, c), which returns the matrix, and context.[add_derived](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.add_derived.html), which adds it to the schema, by default as a supplementary relation. On the synthetic flavour network of datasets.[flavour_network_synthetic](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.flavour_network_synthetic.html), 48 recipes of four cuisines, 33 ingredients and 18 compounds:

```
from cocross import CoCross, context, datasets

base, truth = datasets.[flavour_network_synthetic](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.flavour_network_synthetic.html)(random_state=0)
s = base.copy()
rel = context.[add_derived](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.add_derived.html)(s, "recipe", "ingredient", "compound",
                          name="recipe-compound")
print(rel.role, rel.matrix.shape, "links", rel.matrix.nnz)
m = CoCross(random_state=0).fit(s)
for k, v in m.crossing_ratios_.items():
    print(f"{k:19s} ratio {v:.3f}")
```

```
supplementary (48, 18) links 290
recipe-ingredient   ratio 0.233
ingredient-compound ratio 0.278
recipe-compound     ratio 0.522
```

The derived table is much denser than the two it comes from (density 0.34, path counts up to 3), because every shared ingredient adds a link. Figure [8.12] shows the recipe–ingredient table and the derived recipe–compound table in the orders of the chain, first with the derived table supplementary and then as a context relation with coupling 0.5. As a supplementary table it measures how far the indirect structure follows the direct one: a ratio of 0.522 says that recipes of one cuisine share compounds, but less clearly than they share ingredients. As context it pulls the compounds into an order that makes the indirect table cleaner (0.464), and the recipe–ingredient table loses nothing.

![Figure 8.12](https://complexsystemsintelligence.github.io/cocross/book/figures/ch08_derived.png)

Figure 8.12. The recipe–ingredient table and the derived recipe–compound table in the co-ordered orders of the chain recipe–ingredient–compound, with the derived table supplementary (left pair) and as context with coupling 0.5 (right pair). The numbers give the crossing ratios.

Table [8.2] evaluates the four roles of the derived table. Its own ratio falls as its coupling grows, the recipe–ingredient table stays where it is, and the ingredient–compound table pays, because compounds shared across cuisines can no longer sit where their ingredients alone would put them. With the derived table as core, the four cuisines come out as four clean runs of recipes (contiguity 1); the context couplings in between are not monotone in this respect, a reminder that contiguity of planted groups and crossings measure different things. A derived table is therefore an ally when the question is about the end sets of the chain, and a supplementary view otherwise.

Table 8.2. The derived recipe–compound table as supplementary, context and core relation: crossing ratios of the three tables and block contiguity of the four cuisines in the recipe order.

| derived table as | rec.–ingr. | ingr.–comp. | rec.–comp. | cuisines |
|---|---|---|---|---|
| supplementary | 0.233 | 0.278 | 0.522 | 0.60 |
| context 0.25 | 0.239 | 0.278 | 0.498 | 0.43 |
| context 0.5 | 0.234 | 0.295 | 0.464 | 0.60 |
| core | 0.224 | 0.307 | 0.457 | 1.00 |

### 8.7 Time: a sequence of tables

Tables that are repeated over time form a sequence of schemas with the same sets, and the reader wants to follow the elements from one period to the next. Ordering every period alone gives the best single pictures but a sequence that is hard to follow; linking the periods trades a little clarity within each period for comparability across them, and the link must not be so strong that it hides real change. A record of suppliers and parts with one planted change shows all three effects.

#### 8.7.1 Suppliers and parts over six periods

A purchasing department records every period which supplier delivers which parts and how often. The data of datasets.[supplier_timeline](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.supplier_timeline.html) imitate such a record: 6 periods, 24 suppliers and 40 parts in 4 families that lie on a line, so that a supplier of one family also delivers a few parts of the neighbouring families. About 169 supplier–part pairs are active in a period, with delivery counts as link weights. From period to period a few parts drift to a neighbouring family and volumes change; at period 4 one supplier, S19, changes its business and jumps from family 1 to family 3. The task is to draw the six tables so that the stable structure is easy to follow and the break is easy to see.

#### 8.7.2 Ordering every period alone

The naive solution co-orders every period on its own. Figure [8.13] shows the six tables as small multiples (viz.[small_multiples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.small_multiples.html)). Each is a clean band of four families with a crossing ratio between 0.15 and 0.18, and each is the best picture of its period. Read as a sequence they are harder to follow: the families are in the same places, but the suppliers inside them trade places from period to period, and between periods 4 and 5 the whole order is reversed, which the note under the panel reports as a change of most pairs.

![Figure 8.13](https://complexsystemsintelligence.github.io/cocross/book/figures/ch08_time_independent.png)

Figure 8.13. The supplier–part table of six periods, each co-ordered on its own. The panel title gives the crossing ratio; the note under a panel gives the share of supplier pairs whose order changed since the previous period. Between periods 4 and 5 the order is reversed.

The reversal is harmless for a single picture, since an order and its reverse are the same seriation, but it destroys the comparison. Figure [8.14] measures the change between consecutive periods with dynamic.[temporal_drift](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.temporal_drift.html), the normalised Kendall distance between consecutive orders. Counted with direction, the drift between periods 4 and 5 is 0.92, nearly a complete reversal; ignoring the direction (undirected=True) the drift is at most 0.08, so the independent orders do change from period to period, but mostly within the families. The coupled fit of the next subsection keeps the drift at an average of 0.008.

![Figure 8.14](https://complexsystemsintelligence.github.io/cocross/book/figures/ch08_time_drift.png)

Figure 8.14. Drift of the supplier order between consecutive periods (normalised Kendall distance): independent fits with the direction kept and ignored, and the coupled fit with temporal coupling 0.25.

Figure [8.15] (top) follows the suppliers through the independent orders with viz.[alluvial](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.alluvial.html): a box per supplier and period, bands joining a supplier across periods, the number of swapped pairs under each gap. The independent orders are turned to agree with the previous period before drawing, so the reversal is removed, and still 72 pairs swap over the five gaps. The switching supplier S19 (highlighted) wanders: it moves down within its family between periods 2 and 3 and jumps to its new family between periods 3 and 4, among many smaller moves of other suppliers.

![Figure 8.15](https://complexsystemsintelligence.github.io/cocross/book/figures/ch08_time_alluvial_a.png)
![Figure 8.15](https://complexsystemsintelligence.github.io/cocross/book/figures/ch08_time_alluvial_b.png)

Figure 8.15. The supplier orders of six periods as rank flows. Top: independent fits (each turned to agree with the previous period). Bottom: fits linked by a temporal coupling of 0.25. The switching supplier is highlighted; the numbers under the gaps count swapped pairs.

#### 8.7.3 Linking each period to the previous one

The algorithm of dynamic.[fit_sequence](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.fit_sequence.html) co-orders the periods one after the other and anchors every set to its order in the previous period (fig. [8.16]). From the second period on, each element u that existed in the previous period gets as its target tu its scaled position in the previous order, matched by label; an element that is new gets the neutral target 0.5. The anchor is soft, with the temporal coupling μ as its strength in eq. ([8.2]), and the previous order is also the starting point of the sweeps. A strong coupling keeps the orders stable, a weak one lets them follow the data. The price is counted in temporal crossings, the pairs of elements that swap between two periods, which are the crossings of the bands of the alluvial view: dynamic.[temporal_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.temporal_crossings.html)(order1, order2) returns their number, the unnormalised Kendall distance.

![Figure 8.16](https://complexsystemsintelligence.github.io/cocross/book/main_web82x.svg)

Figure 8.16. The temporal coupling of [fit_sequence](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.fit_sequence.html). Every period is co-ordered on its own schema; from the second period on, each set is anchored with strengthμto its order in the previous period (matched by element labels, new elements in the middle) and the sweeps start from that order.

The implementation fits the six schemas alone and linked, and compares the drift and the mean crossing ratio:

```
import numpy as np
from cocross import CoCross, datasets, dynamic

schemas, truth = datasets.[supplier_timeline](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.supplier_timeline.html)(random_state=0)
alone = [CoCross(random_state=0).fit(s) for s in schemas]
linked = dynamic.[fit_sequence](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.fit_sequence.html)(schemas, temporal_coupling=0.25,
                              random_state=0)
for name, ms in (("alone", alone), ("linked", linked)):
    drift = dynamic.[temporal_drift](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.temporal_drift.html)(ms, "supplier", undirected=True)
    ratio = np.mean([m.crossing_ratios_["supplies"] for m in ms])
    print(f"{name:6s} drift {np.round(drift, 3)}  mean ratio {ratio:.3f}")
```

```
alone  drift [0.029 0.047 0.069 0.083 0.033]  mean ratio 0.163
linked drift [0.011 0.    0.029 0.    0.   ]  mean ratio 0.169
```

dynamic.[fit_sequence](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.fit_sequence.html)(schemas, temporal_coupling=0.5, coupling=None, sets=None, **cocross_kw)

schemas: one schema per period; sets matched by name, elements by label. temporal_coupling: strength of the soft anchor to the previous order (0 fits every period alone; coupling is an alias). sets: the sets to stabilise (all shared sets by default; sets with a user anchor keep it). Returns one fitted [CoCross](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.estimator.CoCross.html) per period. dynamic.[temporal_drift](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.temporal_drift.html)(models, set_name=None, undirected=False) gives the normalised Kendall distance between consecutive orders (per set when set_name is omitted), dynamic.[temporal_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.temporal_crossings.html)(order1, order2) the number of swapped pairs, and metrics.[stability](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.stability.html)(orders) one minus the mean pairwise distance of any collection of orders.

#### 8.7.4 Stable pictures with a visible break

The linked fits are drawn as small multiples in fig. [8.17]. The tables look alike from period to period, so that a reader can compare the same region of two panels, and the notes under the panels report changes of a few per cent at most. The mean crossing ratio rises only from 0.163 to 0.169. The rank flows of fig. [8.15] (bottom) show what was bought: 11 swaps instead of 72, three of the five gaps without a single swap, and one clean jump of the switching supplier between periods 3 and 4, from the band of its old family to that of its new one.

![Figure 8.17](https://complexsystemsintelligence.github.io/cocross/book/figures/ch08_time_coupled.png)

Figure 8.17. The supplier–part tables of fig. [8.13]fitted as a sequence with temporal coupling 0.25. The orders stay comparable between panels, and the changes are a few per cent of the supplier pairs.

Figure [8.18] turns the rank flows into a table of jumps: for every supplier and every pair of consecutive periods, the number of positions it moved in the linked fit. Most cells are empty or pale. The column of S19, framed, has a single dark cell at the transition into period 4, a jump of 7 positions, while the second largest jump at that transition is 2. A structural break thus appears as an isolated large jump in a quiet table, which is easy to find automatically by ranking the jumps.

![Figure 8.18](https://complexsystemsintelligence.github.io/cocross/book/figures/ch08_time_break.png)

Figure 8.18. Jumps of every supplier (columns, in the order of period 1) between consecutive periods (rows) in the linked fit. The framed column is the switching supplier; its single large jump marks the structural break.

#### 8.7.5 Choosing the strength of the link

The temporal coupling trades stability against faithfulness, and fig. [8.19] measures both over six values. The left panel plots the temporal crossings of the whole sequence against the mean crossing ratio within the periods. Independent fits have 72 swaps; a coupling of 0.1 removes most of them (19) without raising the ratio; 0.25 and 0.5 leave 11; from coupling one on the orders are frozen, with no swap at all and a mean ratio of 0.232. The right panel asks whether the break is still visible: it compares the jump of the switching supplier at the break with the largest jump of any other supplier at any transition. Up to 0.25 the switching supplier makes the largest jump (7 against 2); at 0.5 its jump comes one period late; from one on it does not move at all, and the break is hidden.

![Figure 8.19](https://complexsystemsintelligence.github.io/cocross/book/figures/ch08_time_tradeoff.png)

Figure 8.19. Choosing the temporal coupling. Left: temporal crossings (swaps over all periods) against the mean crossing ratio within periods, with the coupling at each point. Right: jump of the switching supplier at the break and the largest jump of any other supplier; strong couplings freeze the orders and hide the break.

The evaluation gives a rule that holds beyond this example: choose the weakest coupling that removes the reversals and most of the small swaps, and check with the jumps that known or suspected changes are still visible. Here that is 0.1 to 0.25. A coupling large enough to freeze the orders turns the sequence into one picture repeated six times; it is useful for a presentation, where the reader should compare values in fixed places, but not for discovery.

### 8.8 New elements arriving

The task is to keep a fitted order up to date when new elements arrive between full refits, for example new suppliers in a live dashboard. A refit may move every element, which confuses users who know where to look; placing the new elements without moving the old ones keeps the picture familiar.

The algorithm of dynamic.[insert_elements](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.insert_elements.html) computes the barycentre of each new element from its links to the fitted orders of the other sets, with the same relation scaling and mirror rule as the fit, and inserts it between the old elements whose positions enclose its barycentre; several new elements in one gap are sorted by their barycentres, and elements without links go last. Nothing else moves. With inplace=True the model itself is extended: its schema gets the new rows, and its orders, positions and crossing ratios are updated.

The implementation holds out four of the 24 suppliers of the last period, fits the remaining twenty and inserts the four:

```
model = CoCross(random_state=0).fit(old)          # 20 suppliers
order = dynamic.[insert_elements](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.insert_elements.html)(model, "supplier", {"supplies": W[hold]},
                                labels=["new1", "new2", "new3", "new4"],
                                inplace=True)
print("positions of the new suppliers:",
      [int(np.where(order == 20 + k)[0][0]) for k in range(4)])
print("ratio after insertion", round(model.crossing_ratios_["supplies"], 3))
```

```
positions of the new suppliers: [21, 5, 16, 8]
ratio after insertion 0.201
```

Figure [8.20] shows the result. In the table on the left the four inserted suppliers, S7, S12, S15, S18 (marked in the row labels), sit inside the bands of their families. The crossing ratio after insertion is 0.201, against 0.183 for a full refit of all twenty-four suppliers, and the order after insertion agrees with the refit order to 0.93 (one minus the undirected Kendall distance).

![Figure 8.20](https://complexsystemsintelligence.github.io/cocross/book/figures/ch08_insert.png)

Figure 8.20. New suppliers placed without a refit. Left: the supplier–part table of the last period after inserting four held-out suppliers (red labels) into the order fitted on the other twenty. Right: crossing ratio after inserting a growing number of held-out suppliers and after a full refit (mean of three random hold-outs).

The evaluation on the right of the figure asks how long insertion is good enough. With up to eight new suppliers, a third of the set, the ratio after insertion stays within a few hundredths of the refit (0.211 for four); with twelve new suppliers, half the set, it has risen to 0.4 against 0.183 for the refit, and the agreement with the refit order has fallen to 0.6. The old order was fitted on too few elements to give the new ones a good frame. A practical rule is to insert while the new elements are a small minority, and to refit with [fit_sequence](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.fit_sequence.html), anchored to the current order, when they are no longer.

### 8.9 Worked example: roles, a supplementary test and a goal in a product knowledge graph

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch08a_context_anchor.ipynb)[This example in the gallery, with its notebook and script: `ch08a_context_anchor.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html)

The product knowledge graph of chapter [2](https://complexsystemsintelligence.github.io/cocross/book/02-linked-tables-labelled-graphs-and.html#x4-290002) links fourteen products of four families to their components, standards and markets, and the components to materials, suppliers and substitutes. This example gives the tables the roles of this chapter: the bill of materials is core, the standards are context, the markets are only shown. It tests whether the markets agree with the order, anchors the products to their annual volume and reads which products resist the goal.

The example is the script examples/book/ch08a_context_anchor.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08a_context_anchor.html) shows it with its outputs and offers it as a notebook.

#### 8.9.1 The data

Six sets and six relations, read from the Turtle file that ships with the package. The families of the products and components are stored in the schema metadata; annual volumes are element weights of the products.

```
import textwrap

import numpy as np
from scipy.stats import kendalltau

from cocross import CoCross, context, datasets, metrics, seriate

kg = datasets.[product_knowledge_graph](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.product_knowledge_graph.html)()
for r in kg.relations:
    print(
        f"{r.name:13s} {r.source:>9s} - {r.target:<9s} links {r.matrix.nnz}"
    )
family = np.asarray(kg.meta["families"]["Product"])
names = kg.meta["family_names"]
products = kg.sets["Product"].labels
volume = np.asarray(kg.sets["Product"].weights)
```

```
hasComponent    Product - Component links 59
compliesWith    Product - Standard  links 20
soldIn          Product - Market    links 19
madeOf        Component - Material  links 20
suppliedBy    Component - Supplier  links 21
substitutes   Component - Component links 8
```

#### 8.9.2 Giving the tables their roles

The question is about the bill of materials (products, components and what the components are made of and supplied by). Standards are background and become context; markets are only drawn. The function roles returns a copy of the graph with the standards at a given coupling.

```
def roles(kappa):
    s = kg.copy()
    s.relation("soldIn").role = "supplementary"
    std = s.relation("compliesWith")
    if kappa == 0:
        std.role = "supplementary"
    elif kappa < 1:
        std.role, std.coupling = "context", kappa
    return s


def family_runs(order):
    return datasets.[block_contiguity](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.block_contiguity.html)(order, family)


print("kappa  hasComponent  compliesWith  soldIn  product families")
for kappa in (0.0, 0.25, 0.5, 1.0):
    m = CoCross(random_state=0).fit(roles(kappa))
    r = m.crossing_ratios_
    print(
        f"{kappa:5.2f}  {r[’hasComponent’]:12.3f}  {r[’compliesWith’]:12.3f}"
        f"  {r[’soldIn’]:6.3f}  {family_runs(m.orders_[’Product’]):.2f}"
    )
```

```
kappa  hasComponent  compliesWith  soldIn  product families
 0.00         0.278         0.252   0.263  0.75
 0.25         0.232         0.093   0.088  1.00
 0.50         0.234         0.093   0.088  1.00
 1.00         0.234         0.093   0.088  1.00
```

#### 8.9.3 Reading the coupling study

The standards are an ally of the bill of materials: as soon as they pull, even weakly, the component table becomes cleaner and the four product families come out whole. Beyond a coupling of 0.25 nothing changes, so the choice is easy; 0.5 is kept. The markets, never fitted, are nevertheless almost free of crossings in the finished order, and the products run family by family.

```
model = CoCross(random_state=0).fit(roles(0.5))
print(
    textwrap.fill(
        ", ".join(products[i] for i in model.orders_["Product"]),
        width=70,
    )
)
```

```
Blender, CoffeeMaker, Toaster, Kettle, LeafBlower, HedgeTrimmer,
Lawnmower, KickScooter, SeatedScooter, CommuterScooter, CargoBike,
CityBike, FoldingBike, TrekkingBike
```

#### 8.9.4 Testing the supplementary market table

Does the order explain the markets? The crossing ratio of the market table in the fitted product order is compared with 500 random product orders, each with the markets placed by one barycentre step.

```
M = kg.relation("soldIn").matrix.toarray()
observed = metrics.[crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html)(
    M, model.orders_["Product"], model.orders_["Market"]
)
rng = np.random.default_rng(0)
rand = 
for _ in range(500):
    p = rng.permutation(len(products))
    rand.append(
        metrics.[crossing_ratio](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.crossing_ratio.html)(
            M, p, seriate.[one_sided](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.seriate.one_sided.html)(M, p, side="col")
        )
    )
rand = np.asarray(rand)
print(
    f"observed {observed:.3f}  random mean {rand.mean():.3f}"
    f"  share of random orders as good: {np.mean(rand <= observed):.3f}"
)
```

```
observed 0.088  random mean 0.615  share of random orders as good: 0.000
```

#### 8.9.5 A goal: high volume first

The product manager wants the products ordered by annual volume, the biggest first, but not at any price. The anchor strength is swept; the table gives the agreement with the volume order, whether the families stay whole, the ratio of the component table and the anchor cost. Up to strength 0.5 the families move as blocks, so the agreement depends on which block comes first and need not grow; from strength 1 on the families break up and the component table pays.

```
print("strength  tau  families  hasComponent  anchor cost")
for mu in (0.0, 0.25, 0.5, 1.0, 2.0, "fixed"):
    s = roles(0.5)
    if mu == "fixed":
        s.anchor("Product", target=-volume, fixed=True)
    elif mu > 0:
        s.anchor("Product", target=-volume, strength=mu)
    m = CoCross(random_state=0).fit(s)
    tau = kendalltau(m.positions_["Product"], -volume).statistic
    cost = metrics.[anchor_cost](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.anchor_cost.html)(s, m.orders_)
    print(
        f"{mu!s:>8}  {tau:4.2f}  {family_runs(m.orders_[’Product’]):8.2f}"
        f"  {m.crossing_ratios_[’hasComponent’]:12.3f}  {cost:11.3f}"
    )
```

```
strength  tau  families  hasComponent  anchor cost
     0.0  0.52      1.00         0.234        0.000
    0.25  0.65      1.00         0.266        0.088
     0.5  0.54      1.00         0.237        0.231
     1.0  0.85      0.38         0.378        0.154
     2.0  0.91      0.38         0.450        0.176
   fixed  1.00      0.33         0.502        0.000
```

#### 8.9.6 Which products resist the goal?

At strength 1 the products are listed with their volume rank and their position. A product far from its volume rank is held back by its components: it shares them with products of quite different volume.

```
s1 = roles(0.5)
s1.anchor("Product", target=-volume, strength=1.0)
m1 = CoCross(random_state=0).fit(s1)
vrank = np.argsort(np.argsort(-volume))
for pos, i in enumerate(m1.orders_["Product"]):
    print(
        f"{pos:2d}  {products[i]:16s} {names[family[i]]:10s}"
        f" volume rank {vrank[i]:2d}"
    )
```

```
 0  Kettle           kitchen    volume rank  0
 1  Blender          kitchen    volume rank  1
 2  Toaster          kitchen    volume rank  2
 3  CoffeeMaker      kitchen    volume rank  3
 4  HedgeTrimmer     garden     volume rank  6
 5  KickScooter      e-scooter  volume rank  4
 6  LeafBlower       garden     volume rank  7
 7  CommuterScooter  e-scooter  volume rank  8
 8  Lawnmower        garden     volume rank 10
 9  CityBike         bicycle    volume rank  5
10  TrekkingBike     bicycle    volume rank  9
11  SeatedScooter    e-scooter  volume rank 12
12  FoldingBike      bicycle    volume rank 11
13  CargoBike        bicycle    volume rank 13
```

#### 8.9.7 One order for all tables?

Contextual orders let every table keep its own product order, tied to a consensus. The bending of the product order shows which table would like a different picture; the tension tells the same in crossings. Even when every table is ordered on its own (coupling 0) the component and standard tables give exactly the consensus order of the products: one order for all tables loses nothing here. The tension is highest for the substitutes, a sparse one-mode table that links components across families, and for the component table, which carries most links.

```
co = context.[contextual_orders](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.contextual_orders.html)(roles(0.5), coupling=0.0, random_state=0)
for rel, bend in co.bending.items():
    if "Product" in bend:
        print(
            f"{rel:13s} bending of the product order {bend[’Product’]:.3f}"
        )
t = context.[tension](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.context.tension.html)(model.schema_, model.orders_)
print(
    "tension:",
    textwrap.fill(
        ", ".join(f"{k} {v:.2f}" for k, v in t.items()),
        width=60,
        subsequent_indent="  ",
    ),
)
```

```
hasComponent  bending of the product order 0.000
compliesWith  bending of the product order 0.000
tension: hasComponent 1.69, compliesWith 0.67, soldIn 0.64, madeOf
  0.17, suppliedBy 0.22, substitutes 2.07
```

#### 8.9.8 The picture

The products anchored to their volume (strength 1) are drawn with their components and their markets. The component table shows where the families were broken up to follow the goal; the market table, still supplementary, shows that markets follow the families, not the volume.

```
import matplotlib.pyplot as plt

from cocross import viz

fig, axs = plt.subplots(
    1, 2, figsize=(4.98, 3.2), gridspec_kw={"width_ratios": [20, 6]}
)
viz.[heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html)(
    m1, relation="hasComponent", ax=axs[0], colorbar=False, title=""
)
viz.[heatmap](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.heatmap.html)(m1, relation="soldIn", ax=axs[1], colorbar=False, title="")
axs[1].set_yticklabels()
fig.tight_layout()
```

![Figure 8.21](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch08a_1.png)

Figure 8.21. Products anchored to their annual volume (strength 1), with their components (left) and their markets (right) in the fitted orders.

#### 8.9.9 What to do next

The anchored view answers the product manager’s question and shows the exceptions in one picture. To follow the products over several years, fit one graph per year with dynamic.[fit_sequence](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.fit_sequence.html) (this chapter); to decide which components to standardise, cut the component order into cells (chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009)).

### 8.10 Worked example: finding the elements that move

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/cocross/blob/gh-pages/notebooks/auto_examples/book/ch08b_time.ipynb)[This example in the gallery, with its notebook and script: `ch08b_time.py`](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08b_time.html)

A table of fifty units and thirty features is recorded in five periods. Between two periods five units change their group; everything else stays, apart from noise. This example co-orders the periods as a sequence, as this chapter explains, and asks a question with a known answer: do the largest jumps in the linked orders point at the units that really moved? The temporal coupling is chosen by that criterion, and a unit that arrives late is placed without a refit.

The example is the script examples/book/ch08b_time.py of the repository; the [example gallery of the documentation](https://complexsystemsintelligence.github.io/cocross/auto_examples/book/ch08b_time.html) shows it with its outputs and offers it as a notebook.

#### 8.10.1 The data

datasets.[make_temporal](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_temporal.html) plants four groups of units and features and moves a share of 0.1 of the units to a neighbouring group between consecutive periods. The truth records which units moved.

```
import numpy as np

from cocross import CoCross, Schema, datasets, dynamic

schemas, truth = datasets.[make_temporal](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.datasets.make_temporal.html)(random_state=0)
labels = schemas[0].sets["unit"].labels
print(len(schemas), "periods;", schemas[0])
for t, moved in enumerate(truth["moved"]):
    print(
        f"periods {t + 1}-{t + 2}: moved units {sorted(moved.tolist())}"
    )
```

```
5 periods; Schema(sets=[unit(50), feature(30)], relations=[unit-feature[core]],  ...
periods 1-2: moved units [11, 25, 34, 35, 43]
periods 2-3: moved units [11, 17, 21, 23, 31]
periods 3-4: moved units [4, 19, 35, 43, 47]
periods 4-5: moved units [8, 17, 19, 31, 47]
```

#### 8.10.2 Alone or linked

Every period is co-ordered on its own, and the five periods are fitted as a sequence with a temporal coupling of 0.25. The drift is the normalised Kendall distance between consecutive unit orders, ignoring their direction.

```
alone = [CoCross(random_state=0).fit(s) for s in schemas]
linked = dynamic.[fit_sequence](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.fit_sequence.html)(
    schemas, temporal_coupling=0.25, random_state=0
)
for name, ms in (("alone", alone), ("linked", linked)):
    d = dynamic.[temporal_drift](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.temporal_drift.html)(ms, "unit", undirected=True)
    r = np.mean([m.crossing_ratios_["unit-feature"] for m in ms])
    print(f"{name:6s} drift {np.round(d, 3)}  mean ratio {r:.3f}")
```

```
alone  drift [0.436 0.42  0.468 0.422]  mean ratio 0.329
linked drift [0.14  0.188 0.164 0.188]  mean ratio 0.358
```

#### 8.10.3 Jumps and their precision

The positions of every period are turned to agree with the previous period. The jump of a unit between two periods is the number of positions it moves; the five largest jumps of a transition are the suspects, and their precision is the share of suspects that really moved.

```
def positions(models):
    out, prev = , None
    for m in models:
        pos = np.argsort(m.orders_["unit"]).astype(float)
        if prev is not None and np.corrcoef(pos, prev)[0, 1] < 0:
            pos = len(pos) - 1 - pos
        out.append(pos)
        prev = pos
    return np.array(out)


def precision(P, k=5):
    J = np.abs(np.diff(P, axis=0))
    hits = [
        len(set(np.argsort(-J[t])[:k]) & set(truth["moved"][t]))
        for t in range(len(J))
    ]
    return np.mean(hits) / k
```

#### 8.10.4 Parameter study: the temporal coupling

For six couplings the table gives the swaps of the unit order over the four transitions, the mean crossing ratio within the periods and the precision of the five largest jumps.

```
print("coupling  swaps  ratio  precision")
fits = {}
for mu in (0.0, 0.1, 0.25, 0.5, 1.0, 2.0):
    ms = (
        alone
        if mu == 0
        else dynamic.[fit_sequence](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.fit_sequence.html)(
            schemas, temporal_coupling=mu, random_state=0
        )
    )
    fits[mu] = ms
    P = positions(ms)
    swaps = sum(
        dynamic.[temporal_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.temporal_crossings.html)(
            np.argsort(P[t]), np.argsort(P[t + 1])
        )
        for t in range(len(ms) - 1)
    )
    ratio = np.mean([m.crossing_ratios_["unit-feature"] for m in ms])
    print(f"{mu:8.2f}  {swaps:5d}  {ratio:.3f}  {precision(P):9.2f}")
```

```
coupling  swaps  ratio  precision
    0.00   2138  0.329       0.20
    0.10   1003  0.348       0.85
    0.25    833  0.358       0.90
    0.50    191  0.485       0.20
    1.00      0  0.543       0.05
    2.00      0  0.543       0.05
```

#### 8.10.5 Reading the study

Independent orders swap thousands of pairs, and the movers drown in the noise: only one suspect in five is a true mover. A coupling between 0.1 and 0.25 removes half of the swaps and lets the true movers stand out. Stronger couplings hold the movers in place as well, the precision collapses, and from coupling 1 on the orders are frozen. The criterion picks 0.25.

#### 8.10.6 The suspects of every transition

With the chosen coupling the five largest jumps of every transition are listed, with a star for a true mover.

```
P = positions(fits[0.25])
J = np.abs(np.diff(P, axis=0))
for t in range(len(J)):
    top = np.argsort(-J[t])[:5]
    marks = [
        f"{labels[i]}({int(J[t, i])}){’*’ if i in truth[’moved’][t] else ’’}"
        for i in top
    ]
    print(f"periods {t + 1}-{t + 2}: " + "  ".join(marks))
```

```
periods 1-2: unit_35(20)*  unit_11(19)*  unit_34(12)*  unit_43(12)*  unit_26(11)
periods 2-3: unit_17(30)*  unit_21(28)*  unit_23(20)*  unit_11(19)*  unit_31(19)*
periods 3-4: unit_47(31)*  unit_43(30)*  unit_4(28)*  unit_19(14)*  unit_35(13)*
periods 4-5: unit_17(27)*  unit_31(22)*  unit_8(21)*  unit_19(18)*  unit_48(16)
```

#### 8.10.7 The picture

The linked tables look alike from period to period; the movers are the few rows that leave one block and appear in the neighbouring one.

```
from cocross import viz

fig = viz.[small_multiples](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.viz.small_multiples.html)(
    fits[0.25],
    relation="unit-feature",
    names=[f"period {t + 1}" for t in range(5)],
    ncols=3,
    title="",
)
fig.set_size_inches(4.98, 3.4)
for ax in fig.axes:  # shorter notes under the panels
    ax.set_xlabel(
        ax.get_xlabel().replace("order change of unit: ", "change ")
    )
```

![Figure 8.22](https://complexsystemsintelligence.github.io/cocross/book/figures/worked_ch08b_1.png)

Figure 8.22. The unit-feature table of five periods linked by a temporal coupling of 0.25, as small multiples.

#### 8.10.8 Units that arrive late

Suppose a unit is recorded only from the last period on. The last period is fitted without it and its row is inserted at its barycentre. Repeating this for every unit in turn (leave one out) measures how often a unit lands next to a unit of its own planted group, compared with the full refit of the last period.

```
last = schemas[-1]
W = last.relations[0].matrix.toarray()
group = np.asarray(truth["labels"][-1]["unit"])


def same_group_neighbour(seq, k):
    """Is a neighbour of element k in the sequence from k’s group?"""
    p = list(seq).index(k)
    nb = [seq[q] for q in (p - 1, p + 1) if 0 <= q < len(seq)]
    return any(group[j] == group[k] for j in nb)


hits = 0
for k in range(len(labels)):
    keep = [i for i in range(len(labels)) if i != k]
    old = Schema()
    old.add_set("unit", labels=[labels[i] for i in keep])
    old.add_set("feature", labels=last.sets["feature"].labels)
    old.add_relation("unit", "feature", W[keep], name="unit-feature")
    model = CoCross(random_state=0, n_init=2).fit(old)
    order = dynamic.[insert_elements](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.dynamic.insert_elements.html)(
        model, "unit", {"unit-feature": W[[k]]}
    )
    seq = [keep[i] if i < len(keep) else k for i in order]
    hits += same_group_neighbour(seq, k)
full = CoCross(random_state=0).fit(last).orders_["unit"]
ref = sum(
    same_group_neighbour(list(full), k) for k in range(len(labels))
)
print(f"inserted: {hits}/{len(labels)} units next to their own group")
print(f"refit:    {ref}/{len(labels)} units next to their own group")
```

```
inserted: 39/50 units next to their own group
refit:    43/50 units next to their own group
```

#### 8.10.9 What to do next

A precision of 0.9 means that the largest jumps of a well linked sequence are worth a look, one by one. A late unit placed at its barycentre lands next to its own group almost as often as in a full refit, so single arrivals can wait for the next refit of the sequence. On real data the truth is not known; the same study can be run on a copy of the data with planted moves (move a few rows to another group and refit) to choose the coupling before the real movers are read.

In a nutshell: Context, anchors and time

- Core tables decide the orders, context tables refine them with a coupling κ, supplementary tables are placed in the finished orders; the coupling moves the compromise along a trade-off curve whose knee is the natural choice.
- A supplementary table can be tested: its crossing ratio in the fitted order against random orders tells whether the order explains it.
- An anchor adds a spring of strength μ towards a target order; a soft anchor shows the goal and its exceptions, a fixed anchor imposes the goal.
- Contextual orders give every table a local order tied to a consensus; the bending shows which table would like a different picture.
- A chain of relations implies derived relations, WAC=WABWBC, which can be shown or used as context.
- A sequence of periods is co-ordered with a temporal coupling: the weakest coupling that removes reversals and most swaps keeps the pictures comparable and leaves a structural break visible as an isolated jump.
- New elements are inserted at their barycentres without moving the old ones while they are a minority; then refit.
