# Preface

> Most data that matter in engineering and management do not come as one table. A factory keeps a list of which products need which tools, a second list of which tools sit in which machine magazines, and a third of which operators…

Source: https://complexsystemsintelligence.github.io/cocross/book/preface.html

## Preface



Most data that matter in engineering and management do not come as one table. A factory keeps a list of which products need which tools, a second list of which tools sit in which machine magazines, and a third of which operators are trained on which machines. A systems engineer links requirements to functions, functions to components, components to tests, and the components to one another. A ranking agency scores universities on indicators, groups the indicators into areas, and repeats the exercise every year. A knowledge graph links products, components, materials, suppliers and markets in one web of typed relations. Each table on its own is easy to read once its rows and columns are put in a sensible order. The tables together are not, because a good order for one of them is rarely a good order for its neighbours, and the sets they share must be shown in one order everywhere.

This book is about finding those orders. It treats a collection of linked tables as a drawing in which every set is a line of points and every non-zero entry a link between two points, and it looks for the orders in which the links cross as little as possible. A drawing with few crossings shows the blocks, bands and exceptions of every table at once, and the same orders can be cut into cells, read as rankings, or used to reveal where the data contradict themselves. The method grew out of a co-clustering algorithm for production flow analysis that the author published with Csaba Pigler and Ágnes Fogarassy-Vathy in 2016 [[1]]. That algorithm handled a star: one central set and a few attribute tables around it. The cocross package generalises it to any schema of linked tables, with chains, cycles, one-mode tables such as design structure matrices, signed and uncertain link values, element weights, context tables that only nudge the order, anchors that point it towards a goal, and sequences of tables over time.

### How the book is organised

The fifteen chapters are grouped into four parts, which follow the workflow of an analysis. Part I, Foundations, builds the vocabulary: tables as drawings with crossings, link values and element weights, schemas of linked tables and knowledge graphs, the kinds of bipartite and multipartite structure, and the precise theory of crossings and barycentric coordinates. Part II, Algorithms, orders a single table and then co-orders any schema of tables. Part III, Extensions, deals with weights, signs and uncertainty, context tables, anchors and time, the cutting of orders into cells, rankings, multi-criteria decisions, the catalogue of views, and anomalies and tests. Part IV, Applications and evaluation, presents case studies and evaluates the method and its software. Section [1.11] draws this map chapter by chapter. Five appendices give an overview of the software (chapter [A]), every function at a glance (chapter [B]), the data and generators (chapter [C]), the parameters of every function (chapter [D]) and the proofs of the results that the chapters use (chapter [E]).

### How to read the book

The chapters are written to be read in order, but several shorter paths lead through them. A reader who wants to use the package on data of their own can read chapters [1] and [2], skim chapters [4] and [5], read chapter [6], and then go straight to the chapter of Part III that fits the question at hand, to the views of chapter [12] and to the case study closest to the data; chapter [15] tells when to distrust the result. A reader interested in the theory will find the definitions in chapters [3] and [4], the algorithms in chapters [5] and [6] and the derivations in chapter [E]. Readers from ranking and decision analysis can follow chapters [1], [4], [10] and [11], and engineers who work with design structure and multiple-domain matrices chapters 1 to 3, [6] and [9].

Every chapter follows the same plan. It opens with a short roadmap of what the reader will be able to do after it. The method chapters then start from a small example that can be checked by hand, drawn with the numbers written on the figure, show the code that produces the same result with its real output, and only then introduce the little formalism that is needed, followed by variants, applications and the cases in which the method fails. Each chapter ends with one or two worked examples, complete scripts that take one analysis from the data to an interpretation with a small study of its parameters, and with a summary.

### Conventions

Entity sets are written A, B, C with nA elements, a relation between two sets is a matrix W with link values wij, and the element weights of the row and column sets are v and u. An order of a set is written π or σ and the position of element i is pπ(i); positions start at 0 in code and at 1 in the hand-worked examples, and the text says which. Vectors are set in bold lower case and matrices in bold upper case. Small results are stated as equations in the text; longer derivations are collected in chapter [E].

Algorithms are given in numbered boxes and the calls and parameters of the main functions in boxes of their own, so that a reader who only wants to use the package can skip the derivations. Hints for practice appear in orange boxes. Code is set in a typewriter font; listings are short, have been run, and are followed by their real output. In the drawings, the elements of the first set are dark circles and those of the second set rounded squares, crossings are marked by small vermilion dots, and the layer that has just been re-sorted is green, as in the views of the package. Most chapters of Parts I and II return to the same running example, a table of six machines and seven parts with two planted groups, an exceptional entry and a void, so that the reader meets familiar numbers in new settings.

Every number that is quoted from a computation, every computed figure and every worked example is produced by scripts in the repository that call the package (chapter [A]); the book cannot disagree with the software it describes. Several statements connect co-ordering to older methods: the barycentre update as an exact step of coordinate descent on a quadratic energy, reciprocal averaging and correspondence analysis, the linear ordering problem and Kemeny’s consensus ranking, and the net flow of PROMETHEE. They are stated with their derivations so that the reader can check them; they explain why a heuristic from graph drawing works as well as it does on tables, and they suggest when it will not.

### Acknowledgements

The co-ordering method started from the joint work with Csaba Pigler and Ágnes Fogarassy-Vathy, and several chapters build on papers written with colleagues: the multi-block clustering with Zsolt T. Kosztyán and András Telcs [[2]], the tool assignment problem with András Darányi, Tímea Czvetkó, Alex Kummer and Tamás Ruppert [[3]], and the visualisation of rankings with Ádám Ipkovich and Károly Héberger [[4]]. The author thanks them, and the students and colleagues at the University of Pannonia whose questions shaped the presentation.

The research was supported by the National Research, Development and Innovation Office (NKFIH), project ADVANCED_26 – 157695.

Veszprém, December 2026 János Abonyi
