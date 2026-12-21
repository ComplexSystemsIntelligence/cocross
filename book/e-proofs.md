# E Proofs

> This appendix collects the derivations behind the statements that the chapters use without proof. Each section states the result in the notation of the chapter that uses it and proves it in a few lines;

Source: https://complexsystemsintelligence.github.io/cocross/book/e-proofs.html

## Appendix E
Proofs

This appendix collects the derivations behind the statements that the chapters use without proof. Each section states the result in the notation of the chapter that uses it and proves it in a few lines; most arguments need no more than linearity of expectation, the derivative of a quadratic and the rearrangement inequality, and the section on the spectral relaxation adds Lagrange multipliers and the Perron–Frobenius theorem. Throughout, W is a relation with link values wij≥0 between a row set and a column set (signed values appear only in section [E.12]), π and σ are orders of the rows and the columns, pπ(i) and pσ(j) are positions counted from 0, and xj=pσ(j)∕(n−1) is the scaled position of column j on a layer of n elements. The weighted degree of a row is da=∑ ⁡jwaj, its barycentre ba=∑ ⁡jwajxj∕da, and the crossing number C(π,σ) is defined by ([4.1](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-80002r1)): a sum over unordered pairs of links of the product of their values, for the pairs whose rows and columns come in opposite orders.

Table [E.1] lists the results with the chapters that use them.

Table E.1. The results of this appendix and the chapters that use them.

| Result | Used in |
|---|---|
| Crossings are weighted inversions; merge counting (proposition [E.1]) | chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) |
| One-sided problem as linear ordering problem, lower bound, sign–size identity (propositions [E.2]and [E.3]) | chapters [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004)and [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005) |
| Bond energy as two path problems (proposition [E.4]) | chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005) |
| Barycentre and median as exact coordinate steps; anchors, damping, element weights (propositions [E.5]and [E.6]) | chapters [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004)and 6 to 8 |
| Spectral relaxation, reciprocal averaging, affine rescaling (proposition [E.7]) | chapters [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004),[5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005)and [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007) |
| Expected crossings, two-mode and one-mode (propositions [E.8]and [E.9]) | chapters [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004)and [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015) |
| Mirror crossings of one-mode drawings (proposition [E.10]) | chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) |
| Probabilistic and hyperedge crossings | chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) |
| Block bandwidth of chains, cycles and stars (proposition [E.11]) | chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003) |
| Modularity of perfect cells (proposition [E.12]) | chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009) |
| Judge relations, Kemeny cost, Borda and median rank (proposition [E.13]) | chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010) |
| Mirror rule for negative links (proposition [E.14]) | chapters [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004)and [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007) |
| PROMETHEE and DEMATEL rankings as row-sum heuristics (proposition [E.15]) | chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011) |
|  |

### E.1 Crossings as weighted inversions

Chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) counts crossings by reading the links in row order and counting inversions of their column positions. The statement and the correctness of the merge step are as follows.

Proposition E.1. List the links e=(i,j) in increasing order of pπ(i), and within one row in increasing order of pσ(j), and let q1,q2,…,qE be the column positions and w1,…,wE the link values in this sequence. Then

| C(π,σ)=∑s<twswt[qs>qt], |
|---|

the weighted number of inversions of the sequence q.

Proof.Take two links s<t of the sequence, with rows is,it and columns js,jt. If they share a row, the sequence lists them by column, so qs≤qt and they form no inversion; they do not cross either. If they share a column, qs=qt, again no inversion and no crossing. Otherwise pπ(is)<pπ(it), because the sequence is sorted by row, and the product (pπ(is)−pπ(it))(qs−qt) is negative exactly when qs>qt. Every crossing pair is therefore counted once, with the cost wswt, and no other pair is counted. □

The weighted inversions are counted by merging. Split the sequence into a left half L and a right half R; the inversions are those inside L, those inside R, and those with s∈L and t∈R. The last kind contributes ∑ ⁡t∈Rwt ∑s∈L,qs>qtws. When L has been sorted by q (the merge of the previous level does this), the inner sum is the total weight of L minus the cumulative weight of the elements of L with qs≤qt, which a binary search finds; ties qs=qt are not inversions, which is why the search counts the elements that are smaller or equal. Recursing on both halves gives every inversion exactly once. Each level of a balanced recursion costs O(E) with a linear merge, or O(Elog ⁡E) when the counts are found by binary search as in the vectorised code of the package, and there are about log ⁡2E levels, so the count needs O(Elog ⁡E) or O(Elog ⁡2E) operations; accumulator trees give the same bound [[33](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@barth:2004)].

### E.2 The one-sided problem as a linear ordering problem

Fix the column order and let the rows be free. The crossing matrix of the rows is cab=∑ ⁡j ∑lwajwbl[pσ(j)>pσ(l)], the cost of the crossings between the links of a and b when a is placed before b ([4.2](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-83001r2)).

Proposition E.2. For every row order π,

C(π)= ∑a,b:pπ(a)<pπ(b)cab,cab+cba=dadb−∑jwajwbj,C(π)≥∑{a,b}min ⁡(cab,cba).

Proof.Two links of the same row never cross. Two links (a,j) and (b,l) of different rows with a before b cross exactly when pσ(j)>pσ(l), so the crossings between the links of a and b cost cab when a comes first and cba when b comes first; summing over the unordered pairs of rows in the order of π gives the first equation. Adding the two costs, cab+cba=∑ ⁡j ∑lwajwbl([pσ(j)>pσ(l)]+[pσ(j)<pσ(l)])= ∑j≠lwajwbl, which is dadb minus the terms with j=l. Each unordered pair contributes one of its two costs to C(π), never less than the smaller one, which is the bound. □

The bound is reached exactly when some order puts every pair the cheaper way round, that is, when the relation “a before b if cab<cba” has no cycles (pairs with cab=cba may go either way). The next identity compares this pairwise choice with the barycentres.

Proposition E.3. For two free rows a and b,

| cab−cba=∑j∑lwajwblsign⁡(xj−xl),dadb(ba−bb)=∑j∑lwajwbl(xj−xl). |
|---|

If no neighbour of a lies after a neighbour of b, then ba≤bb and cab=0, so the barycentre order is optimal for the pair. If a and b have one link each, the barycentre order is optimal for the pair, and if every free row has one link, sorting by barycentres is optimal for the whole layer.

Proof.The first identity follows from the definition of cab, because [xj>xl]−[xj<xl]= sign ⁡(xj−xl) and the positions x are increasing in pσ. For the second, dadbba=db∑ ⁡jwajxj= ∑j ∑lwajwblxj and in the same way dadbbb=∑ ⁡j ∑lwajwblxl. If xj≤xl for every neighbour j of a and l of b, every term of both sums is non-positive, hence ba≤bb and cab=∑ ⁡wajwbl[xj>xl]=0. With one link each, both sums have a single term, wajwbl times the sign or the difference of the same two positions, so they have the same sign. If every row has one link, every pair is placed the cheaper way round by the barycentre order, and the bound of proposition [E.2] is reached. □

### E.3 Bond energy as two path problems

Chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005) uses the bond energy of McCormick, Schweitzer and White [[7](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@mccormick:1972)], written with every adjacent pair counted once as ([5.5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-124002r5)), and states that it separates into a row part and a column part.

Proposition E.4. Let suv=∑ ⁡jwujwvj be the similarity of rows u and v and tjl=∑ ⁡iwijwil that of columns j and l. Then

| BE(π,σ)=∑l=1nB−1tσlσl+1+∑k=1nA−1sπkπk+1, |
|---|

so the bond energy is the weight of a Hamiltonian path through the columns plus the weight of a Hamiltonian path through the rows, and maximising it means solving the two path problems separately.

Proof.In the first sum of ([5.5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-124002r5)) exchange the order of summation:

| ∑k∑lwπkσlwπkσl+1=∑l∑iwiσlwiσl+1=∑ltσlσl+1, |
|---|

because π runs through all rows. The second sum gives ∑ ⁡ksπkπk+1 in the same way. The first part depends only on σ and the second only on π, and the sequence of consecutive pairs of an order is a Hamiltonian path whose weight is the sum of the similarities along it. □

The separation is the reason why bond energy, and leaf ordering with it, cannot see whether the sequence of row blocks matches the sequence of column blocks (chapters [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005) and [15](https://complexsystemsintelligence.github.io/cocross/book/15-evaluation-limits-and-software-design.html#x17-47500015)): the two paths are optimised independently, and every pair of an optimal row path and an optimal column path has the same bond energy.

### E.4 Barycentre and median as exact coordinate steps

Chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) treats links as springs and defines the quadratic energy of a placement x of all elements of a schema, ([4.6](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-85002r6)),

| E(x)=∑mλm∑(u,v)∈Rmwuv(xu−xv)2, |
|---|

with a weight λm≥0 for each relation Rm. In a two-mode relation u and v belong to different sets; in a one-mode relation to the same set.

Proposition E.5. Fix the coordinates of all elements except u, and let Du=∑ ⁡mλm ∑vwuv>0. Then E is a strictly convex parabola in xu, minimised by the barycentre over all relations,

| xu∗=1Du∑mλm∑vwuvxv. |
|---|

If no relation links two elements of the set A of u (all relations of A are two-mode), replacing every coordinate of A by its barycentre minimises E exactly over all coordinates of A at once, so a sweep over the sets is block coordinate descent (Gauss–Seidel) and never increases E.

Proof.The terms of E that contain xu are ∑ ⁡mλm ∑vwuv(xu−xv)2. Their second derivative is 2Du>0, and the first derivative 2∑ ⁡mλm ∑vwuv(xu−xv) vanishes at xu∗. If no relation links two elements of A, the terms that contain coordinates of A split into one such parabola per element, each depending on a single coordinate of A, and minimising the sum is minimising each parabola. A step that minimises E over a block of variables with the others fixed cannot increase E. □

When a one-mode relation links elements of A, the terms of A form the quadratic xA⊤ ⁡(DA−AAA)xA−2xA⊤ ⁡g+const, with AAA the one-mode stiffnesses and g the pull of the other sets. Its minimiser solves a linear system, and moving all elements of A to their barycentres at once, using the old coordinates of their partners in A, is one Jacobi iteration for that system rather than its solution; this is the remark at the end of the energy section of chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004).

The extensions of the update enter as further quadratic terms. An anchor with strength μu and target coordinate tu adds μu(xu−tu)2, and the minimiser becomes (Duxu∗+μutu)∕(Du+μu), a weighted mean of the barycentre and the target. Damping with weight δ∈[0,1) on the current coordinate xuold is the same construction with the target xuold and μu=δDu∕(1−δ): the update (1−δ)xu∗+δxuold is a proximal step that minimises the energy plus a penalty on moving. Element weights vu and vv multiply the stiffness of a link to wuvvuvv; the factor vu appears in every term of the parabola of u and cancels from its minimiser, so a heavy neighbour pulls harder while the weight of u itself does not change where u goes.

The barycentre heuristic does not keep the minimising coordinates: after each step it sorts them and replaces them by scaled ranks. This projection prevents the collapse to equal coordinates, but it is not part of the minimisation, and in general E may rise after it. In one case the projection is exact.

Proposition E.6. Let the coordinates of the set A be restricted to a permutation of fixed values c0<c1<⋯<cn−1, all other coordinates fixed, all relations of A two-mode, and let all elements of A have the same Du. Then assigning the values in the order of the barycentres (the smallest value to the smallest barycentre) minimises E over all such permutations.

Proof.The terms of A are ∑ ⁡uDu(xu−xu∗)2+const= ∑uDuxu2−2∑uDuxu∗xu+const. With equal Du=D and {xu}={ck}, the first sum is the same for every permutation, so minimising E means maximising ∑ ⁡uxu∗xu. By the rearrangement inequality this sum is largest when the two sequences are sorted alike. □

With unequal degrees the problem is a weighted assignment problem and the sorted barycentres are a heuristic for it; this is one reason why the package checks the crossings after every sweep instead of trusting the energy.

The median has the same role for absolute distances. With u the only free coordinate, F(xu)=∑ ⁡vwuv|xu−xv| is convex and piecewise linear, and its slope at a point that is not a neighbour’s coordinate is ∑ ⁡xv<xuwuv−∑xv>xuwuv. The slope changes from negative to non-negative where the weight of the neighbours on either side first reaches half of Du, which is the definition of the weighted median; where the two halves are exactly equal the slope is zero on a whole segment, and every point of it minimises F, as in the right panel of the energy figure of chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004).

### E.5 The spectral relaxation and reciprocal averaging

Write the energy as a quadratic form. Let A be the symmetric matrix of the stiffnesses λmwuv of the whole schema, with every two-mode link in both off-diagonal positions (the structured block matrix of chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003)), D the diagonal matrix of its row sums and L=D−A its Laplacian. Then E(x)=x⊤ ⁡Lx, because x⊤ ⁡Lx=∑ ⁡u<vauv(xu−xv)2 for any symmetric non-negative A.

Proposition E.7. If the schema graph is connected, the problem min ⁡x⊤ ⁡Lx subject to 1⊤ ⁡Dx=0 and x⊤ ⁡Dx=1 is solved by the eigenvector of the second smallest eigenvalue of Lf=λDf, and its minimum is that eigenvalue.

Proof.At a minimiser the gradient of the objective is a combination of the gradients of the constraints: 2Lx=2λDx+μD1. Multiplying by 1⊤ ⁡ gives 0=2λ1⊤ ⁡Dx+μ1⊤ ⁡D1=μ1⊤ ⁡D1, because 1⊤ ⁡L=0⊤ ⁡ and the first constraint holds; hence μ=0 and Lx=λDx. The objective at such a point is x⊤ ⁡Lx=λx⊤ ⁡Dx=λ. The generalised eigenvalues (here λ denotes an eigenvalue, not a relation weight) satisfy 0=λ1<λ2≤…, the first with the constant eigenvector, which the centring constraint excludes, and with connectivity λ2>0. The eigenvectors can be chosen D-orthonormal, so every admissible x is a combination of the eigenvectors 2,3,… and its objective is at least λ2, with equality at the second eigenvector. □

For a single two-mode table the problem is correspondence analysis. Write PA=DA−1W for the row-to-column averaging and PB=DB−1W⊤ ⁡ for the column-to-row averaging, so that a half-step of barycentres is xA←PAyB and yB←PBxA. The composite map on the rows, M=PAPB, is a row-stochastic matrix with positive diagonal (every row reaches itself through any of its columns). If the table is connected, M is irreducible and aperiodic, so by the Perron–Frobenius theorem Mtx→(constant)1: plain averaging collapses to a constant, as the left panel of the reciprocal averaging figure of chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) shows. The eigenvalues of M are 1=ρ1>ρ2≥⋯≥0, because M is similar to the symmetric positive semidefinite matrix DA−1∕2WDB−1W⊤ ⁡DA−1∕2. Reciprocal averaging applies M and then removes the DA-weighted mean and rescales; removing the mean projects out the eigenvector 1 of ρ1, so the iteration is the power method on the remaining spectrum and converges to the eigenvector of ρ2 whenever ρ2>ρ3 and the start is not DA-orthogonal to it. That eigenvector is the first correspondence axis [[41](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@hill:1973)]. It is also the row part of the Fiedler vector of proposition [E.7] for the bipartite graph of the table: from Lf=λDf with f=(fA,fB) one gets PAfB=(1−λ)fA and PBfA=(1−λ)fB, hence MfA=(1−λ)2fA, and the second smallest λ corresponds to ρ2=(1−λ2)2.

Reciprocal averaging as described in chapter [5](https://complexsystemsintelligence.github.io/cocross/book/05-ordering-a-single-table.html#x7-1110005) rescales the scores to the interval [0,1] after every half-step instead of centring and normalising them. The rescaling changes nothing essential, because averaging commutes with affine maps up to the constant vector: for a row-stochastic P, P(αy+β1)=αPy+β1. By induction the scores after t rounds are αtMtx0+βt1 with αt>0, since rescaling to [0,1] divides by the positive range of the scores. Writing Mtx0=c1+a2ρ2tf2+∑ ⁡k>2akρktfk in the eigenvectors of M, the constant term is removed by the rescaling and the term of ρ2 dominates the others when ρ2>ρ3 and a2≠0. The rescaled scores therefore converge to the first correspondence axis mapped affinely onto [0,1], oriented by the sign of a2, and they sort the rows in the same order as that axis.

### E.6 Expected crossings

The crossing ratio of chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) divides the crossings by their expectation under orders that carry no information. Let S=∑ ⁡ijwij, ri=∑ ⁡jwij and sj=∑ ⁡iwij.

Proposition E.8. If π and σ are independent and uniformly random, then

| 𝔼[C]=12∑{e,f}disjointwewf=14(S2−∑iri2−∑jsj2+∑i,jwij2), |
|---|

where the first sum runs over the unordered pairs of links that share neither a row nor a column. For any other cost of a crossing pair, ϕ(we,wf) instead of wewf, the first form holds with ϕ in place of the product.

Proof.Links that share a row or a column never cross. For links (i,j) and (k,l) with i≠k and j≠l, the events pπ(i)<pπ(k) and pσ(j)<pσ(l) each have probability 12 and are independent, because the orders are; the links cross when exactly one of them occurs, with probability 12. Linearity of expectation gives the first form, for any cost ϕ. For the product cost, the sum over all unordered pairs of distinct links is 12(S2−∑ ⁡wij2); the pairs that share row i contribute 12(ri2−∑ ⁡jwij2) and those that share column j contribute 12(sj2−∑ ⁡iwij2), and no two distinct links share both. Subtracting gives 12(S2−∑ ⁡iri2−∑jsj2+ ∑wij2) for the disjoint pairs, and the factor 12 completes the proof. □

For a binary table with E links and degrees di and dj the formula reads 14(E2−∑ ⁡idi2−∑jdj2+E). A one-mode table is drawn with one order on both layers, the two orders are no longer independent, and the closed form becomes an approximation. The exact value follows from the same argument once the dependent configurations are counted.

Proposition E.9. Let W be a one-mode table with zero diagonal, drawn with the same uniformly random order π on both layers. Two links (i,j) and (k,l) with i≠k and j≠l cross with probability 12 if i,j,k,l are four distinct elements, with probability 1 if they are mirror images (k=j and l=i), and with probability 23 if exactly three distinct elements are involved. The expected crossing number is the sum of these probabilities times wewf over the pairs.

Proof.For four distinct elements, the relative order of {i,k} and that of {j,l} are independent under a uniform permutation, and the argument of proposition [E.8] applies. For a mirror pair the product (pπ(i)−pπ(j))(pπ(j)−pπ(i))=−(pπ(i)−pπ(j))2 is negative for i≠j, so the pair always crosses. With three elements, say l=i, the links are (i,j) and (k,i) and they cross when (pπ(i)−pπ(k))(pπ(j)−pπ(i))<0, that is, when i comes before both j and k or after both; each of the two events has probability 13, because each of the three elements is equally likely to come first or last. The case k=j is the same with the roles of the layers exchanged. □

The mirror pairs and the pairs that share an element make the one-mode expectation larger than the closed form of proposition [E.8], which counts them with probability 12; the five-element example of chapter [4](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-790004) shows the size of the difference.

### E.7 Mirror crossings of one-mode drawings

Proposition E.10. Let W be a symmetric binary one-mode table with zero diagonal and m linked pairs, drawn with the same order on both layers. Then its crossing number is m+2k for an integer k≥0. With weights, the crossing number is ∑ ⁡i<jwij2 plus twice the cost of a set of crossings.

Proof.Each linked pair {i,j} gives two links, (i,j) and its mirror (j,i), and the mirror pair always crosses (proposition [E.9]); this gives m crossings, or ∑ ⁡i<jwijwji= ∑i<jwij2 with weights. The map τ(i,j)=(j,i) exchanges the layers and maps links to links because W is symmetric, and it preserves crossings: (p(i)−p(k))(p(j)−p(l)) is unchanged when both links are mirrored. It therefore maps crossing pairs {e,f} to crossing pairs {τe,τf} of the same cost, and applying it twice gives the identity. A pair is mapped to itself only if τe=e, impossible with a zero diagonal, or τe=f, a mirror pair. All other crossing pairs come in pairs of equal cost, which gives the even remainder 2k. □

### E.8 Probabilistic and hyperedge crossings

If every link e is present with probability pe, independently of the others, and the orders are fixed, the crossing number is ∑ ⁡{e,f}wewf[e,f cross]ZeZf with independent indicators Ze of presence. For e≠f, 𝔼[ZeZf]=pepf, so 𝔼[C]=∑ ⁡{e,f}(pewe)(pfwf)[e,f cross], the crossing number of the table with link values pewe, which is ([4.12](https://complexsystemsintelligence.github.io/cocross/book/04-crossings-and-barycentric-coordinates.html#x6-87035r12)).

A record that passes through one element of each of several ordered axes is drawn as a polyline. Between two neighbouring axes, the segment of a record runs from its element a on the first axis to its element b on the second. Two segments cross when their elements come in opposite orders on the two axes; if they share an element on either axis they meet there but do not cross. Group the records by their pair (a,b) and let Nab be the total weight of the records of a pair. Two records with the same pair never cross, and two records with pairs (a,b) and (a′,b′) cross exactly when the links (a,b) and (a′,b′) of the contingency table N cross. Summing over the records, the crossings in the gap equal the weighted crossing number of N with the product cost, which is how metrics.[hyperedge_crossings](https://complexsystemsintelligence.github.io/cocross/api/generated/cocross.metrics.hyperedge_crossings.html) counts them.

### E.9 Block bandwidth of schema graphs

Chapter [3](https://complexsystemsintelligence.github.io/cocross/book/03-bipartite-and-multipartite-graphs.html#x5-600003) arranges the sets of a schema along the axes of the structured block matrix and measures the arrangement by its block bandwidth, the largest distance, counted in sets, between two linked sets. Relations of a set with itself lie on the diagonal and do not count, and parallel relations count once.

Proposition E.11. A connected schema graph has block bandwidth 1 for some sequence of its sets exactly when it is a chain. A cycle of three or more sets has block bandwidth 2. A star with m leaves has block bandwidth ⌈m∕2⌉, reached by placing the centre in the middle of the sequence.

Proof.With bandwidth 1 every set is linked only to its neighbours in the sequence, so the graph is a subgraph of the path through the sequence, and a connected subgraph of a path that contains all its nodes is the path itself, a chain; conversely a chain in its own sequence has bandwidth 1. A cycle is not a chain, so its bandwidth is at least 2. For the cycle v1,v2,…,vk the zigzag sequence v1,v2,vk,v3,vk−1,v4,…, which takes the sets alternately from the two ends of the path v2,…,vk, puts vi and vi+1 at distance at most two for every i, and vk and v1 at distance two, so the bandwidth 2 is reached; for four sets it is the sequence A,B,D,C of the chapter. In a star, at most 2d sets lie within distance d of the centre in any sequence, d on each side, so the m leaves need 2d≥m, that is d≥⌈m∕2⌉; putting ⌈m∕2⌉ leaves on one side of the centre and the rest on the other reaches the bound. □

### E.10 Modularity of perfect cells

Chapter [9](https://complexsystemsintelligence.github.io/cocross/book/09-from-orders-to-cells.html#x11-2890009) notes that the bipartite modularity of Barber [[65](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@barber:2007)],

| Q=1S∑i,j(wij−risjS)[iand jin the same cell], |
|---|

grows with the number of cells even for perfect cells.

Proposition E.12. If all link weight lies inside K cells and every cell carries the weight S∕K, then Q=1−1∕K.

Proof.The first part of the sum is the weight inside the cells, S. With no weight outside, the row sums of the rows of a cell add up to the weight of the cell, S∕K, and so do the column sums of its columns; the expected part of the cell is (S∕K)(S∕K)∕S=S∕K2, and over the K cells S∕K. Hence Q=(S−S∕K)∕S=1−1∕K. □

### E.11 Rankings as relations to a set of places

Chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010) turns rank aggregation into a co-ordering: the items form one set, the places 0,1,…,n−1 a second set fixed in their natural order, and every judge k a relation Wk that links item i to the place pk(i) the judge gives it.

Proposition E.13. For an order π of the items, the crossings of relation k are the number of item pairs that π and judge k order differently (their Kendall distance), and the crossings of all judge relations together are the Kemeny cost ∑ ⁡kdK(π,pk). With equal relation weights, the barycentre of item i is its mean place, 1K(n−1)∑ ⁡kpk(i), so one barycentre step from the fixed places ranks the items by their Borda scores; the median of item i is its median place.

Proof.Relation k has one link per item, (i,pk(i)), and the places of distinct items are distinct, so no two links share an end. Two links (i,pk(i)) and (j,pk(j)) cross exactly when (pπ(i)−pπ(j))(pk(i)−pk(j))<0, that is, when π and the judge put i and j in opposite orders; counting these pairs gives the Kendall distance, and summing over the judges the Kemeny cost. Item i has one link of value 1 in every relation, to the scaled place pk(i)∕(n−1), so with equal relation weights its barycentre is the mean of these places and its median their median. The Borda score of i is ∑ ⁡k(n−1−pk(i))=K(n−1)−∑kpk(i), a decreasing function of the mean place. The places are fixed, so one sorting step already gives the final order of the barycentre heuristic. □

### E.12 The mirror rule for negative links

For a signed relation, the package draws a negative link (i,j) to the mirror position n−1−pσ(j) of its column, with the value |wij|, and counts the crossings of the resulting drawing; in scaled positions the mirror of xj is 1−xj (chapter [7](https://complexsystemsintelligence.github.io/cocross/book/07-weights-signs-and-uncertainty-in.html#x9-2150007)). Write x~ij=xj for a positive and x~ij=1−xj for a negative link.

Proposition E.14.

1.
The mirror barycentre bi=∑ ⁡j|wij|x~ij∕∑j|wij| is the exact coordinate minimiser of the signed energy E±(x)=∑ ⁡wij>0wij(xi−xj)2+ ∑wij<0|wij|(xi−(1−xj))2.

2.
Reversing both orders leaves the signed crossing number and the signed energy unchanged.

3.
Reversing the column order alone and changing the sign of every link leaves the signed crossing number unchanged.

4.
A negative link between the first row and the last column crosses no other link.

Proof.(1) E± is the energy of proposition [E.5] with every negative link replaced by a positive link of value |wij| to a point at the coordinate 1−xj, and the proof of that proposition applies. The weights |wij|∕∑ ⁡j|wij| are non-negative and sum to one and every target x~ij lies in [0,1], so bi is a convex combination of points of the unit interval and lies in it as well; the mirror rule never moves an element off the line of positions. (2) Reversing both orders maps every row position p to m−1−p and every column position q to n−1−q. A positive link is drawn at n−1−q instead of q, a negative link at n−1−(n−1−q)=q instead of n−1−q; every drawn column position is reflected, as is every row position, and a reflection of both layers maps crossing pairs to crossing pairs. In scaled coordinates every x becomes 1−x and every target x~ becomes 1−x~, so every squared distance in E± is unchanged. (3) After reversing the columns, a link that was positive and is now negative is drawn at n−1−(n−1−q)=q, and a link that was negative and is now positive at n−1−q, its old drawn position; the drawing is the same. (4) The link is drawn from row position 0 to column position n−1−(n−1)=0, and (0−p)(0−q)≥0 for every other link (p,q) of the drawing, so no pair with it crosses. □

The second statement says that the direction of a signed co-ordering is as arbitrary as that of an unsigned one, and the third that the sign convention and the direction of one layer are interchangeable: a table whose negative links dominate is ordered like its negation with one layer reversed. The fourth gives the rule its meaning: a repulsive link costs nothing when its ends are as far apart as the drawing allows, and it costs most when they face each other.

### E.13 PROMETHEE net flow as the row-sum heuristic of the linear ordering problem

Let π(a,b)∈[0,1] be the aggregated preference index of PROMETHEE for alternatives a and b (the weighted mean over the criteria of a preference function of the difference of their scores, chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011)), and let the net flow be ϕ(a)=1n−1∑ ⁡b(π(a,b)−π(b,a)) [[84](https://complexsystemsintelligence.github.io/cocross/book/bibliography.html#cite.0@brans:1985)]. A ranking σ places a before b against the preference π(b,a), so its total disagreement is C(σ)=∑ ⁡a before bπ(b,a), a linear ordering problem with costs cab=π(b,a). With the usual criterion, π(b,a) is the total weight of the criteria that rank b above a, which is the cost of the crossings between the consensus axis and the criterion axes caused by placing a before b (chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011)).

Proposition E.15. Let Nab=π(a,b)−π(b,a) and ra=∑ ⁡bNab=(n−1)ϕ(a).

1.
C(σ)=K−12∑ ⁡a before bNab with a constant K that does not depend on σ, so minimising C means maximising ∑ ⁡a before bNab=12 ∑a≠bNab sign ⁡(pσ(b)−pσ(a)).

2.
Replacing the sign of the position difference by the difference itself, 12∑ ⁡a≠bNab(pσ(b)−pσ(a))=−∑arapσ(a), and this surrogate is maximised exactly by sorting the alternatives by decreasing net flow.

3.
If Nab=sa−sb for some scores s, the net-flow ranking solves the linear ordering problem exactly.

Proof.(1) For a pair with a before b, π(b,a)=12(π(a,b)+π(b,a))−12Nab; summing over the pairs, the first part is the same for every ranking and is the constant K. In the double sum over ordered pairs, the pair (a,b) with a before b contributes Nab and the pair (b,a) contributes Nba⋅(−1)=Nab, which gives the factor 12. (2) Using Nba=−Nab, ∑ ⁡a,bNabpσ(b)=−∑bpσ(b)∑aNba=−∑brbpσ(b) and ∑ ⁡a,bNabpσ(a)= ∑arapσ(a), so half their difference is −∑ ⁡arapσ(a). The positions are a permutation of 0,…,n−1, and by the rearrangement inequality ∑ ⁡arapσ(a) is smallest when the largest ra get the smallest positions, that is, in the order of decreasing net flow. (3) If Nab=sa−sb, then ra=nsa−∑ ⁡bsb, so the net flow sorts by s; in that order every pair with a before b has Nab=sa−sb≥0, and ∑ ⁡a before bNab reaches its upper bound ∑ ⁡{a,b}|Nab|. □

The ranking by net flow is therefore the row-sum heuristic of the linear ordering problem: it orders the alternatives by the row sums of the antisymmetric matrix of net preferences, which solves exactly the relaxation in which every pairwise disagreement is weighted by the distance between the two alternatives instead of counted once. It is optimal when the net preferences are additive, and it can differ from the optimum when they are not, which is what the comparison of PROMETHEE II with the exact crossing-optimal ranking in chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011) measures. With the usual criterion and no ties, ∑ ⁡bπ(a,b) is the weighted number of alternatives that a beats, criterion by criterion, so ra is a linear function of the weighted Borda score of a over the criteria, and PROMETHEE II with the usual criterion ranks like the weighted Borda count of chapter [10](https://complexsystemsintelligence.github.io/cocross/book/10-orders-as-rankings.html#x12-33000010).

The argument of the second statement uses nothing about PROMETHEE except that the net matrix N is antisymmetric, so it applies to every ranking by the row sums of such a matrix. The ranking of DEMATEL factors by Di−Ri=∑ ⁡j(tij−tji) (chapter [11](https://complexsystemsintelligence.github.io/cocross/book/11-crossings-as-conflicts-in-decisions.html#x13-36200011)) is the same construction with N=T−T⊤ ⁡: it is the row-sum heuristic of the linear ordering problem with costs cij=tji, which places a factor early when the total influence it receives from the others is small compared with the influence it exerts, and it solves that problem exactly when the net influences are additive.
