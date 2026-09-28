# QUESTION STYLES

Evidence levels: **[seen]** = observed in official IITM exam exports or the third-party banks NV uploaded. **[inferred]** = derived from the official syllabus plus general practice; NV should verify against real GA screenshots and fix. Nothing here is copied from any paper. Archetypes are abstract patterns.

## 1. Answer formats on the official platform [seen]
- **MCQ**: one correct option (usually 4 options; some 5).
- **MSQ**: one or more correct; "max selectable options 0" means no cap. Marks awarded for the full correct set.
- **SA / NAT (numeric)**: two grading modes: exact value, or accepted range (e.g. "0.05 to 0.11"). Stems say "correct to two decimal places", "nearest integer", or "enter -1 if it does not exist" (sentinel trick).
- **Comprehension**: one shared stem, 2-5 sub-questions, often escalating (domain -> range -> property). Sub-questions may mix MCQ/MSQ/NAT and carry different marks (1, 1.5, 2, 3).
- **Matching** encoded as MCQ: a table of items in columns A/B/C, options like "i->b->1, ii->c->3, iii->a->2".
- **Serial-number entry**: from a list of numbered statements, enter the chosen serial numbers concatenated in increasing order (e.g. `1012`), or fill blanks A-F with option numbers.
- **Marks** per question: 1 to 4 (also 0.5, 1.5, 5 in some sources). Sections seen had 0 negative marking. A calculator flag exists per question.
- Each paper opens with a 0-mark "confirm your subject" item (ignore for datasets).

## 2. Assessment types
| Type | Coverage | Style |
|---|---|---|
| Weekly graded assignment (GA) | one week (some courses several) | objective (MCQ/MSQ/NAT); practice-heavy; direct application of that week's method [inferred from official structure] |
| Quiz 1 | weeks 1-4 | mix of MCQ/MSQ/NAT, comprehension groups |
| Quiz 2 | weeks 1-8 | same, cumulative |
| End term | all weeks, 1.5 h | 20-ish questions, comprehension-heavy, 1-5 marks each [seen: Maths 2 section = 17 questions / 50 marks] |
| OPPE / programming exam | Python, Java, PDSA, System Commands, etc. | write or complete code against hidden tests; auto-graded [inferred; OPPE banks seen list function-name + spec + reference solution] |

## 3. Cross-cutting design rules for generated questions
1. **One skill per question**; comprehension groups chain skills.
2. **Traps are deliberate** [seen]: almost-singular matrices, same-degree limits that look like they exist, "partials exist but not differentiable", sentinel answers. Include a trap in about 1 of 3 questions.
3. **Distractors come from real mistakes** (sign errors, forgetting to normalize, swapping row/column, using n instead of n-1).
4. **Numeric answers are computed by code**, not by the model.
5. Difficulty mix per week: 35% easy (direct formula), 45% medium (2-3 steps or one trap), 20% hard (multi-step, comprehension, or subtle theory).
6. Format mix per week: about 40% MCQ, 20% MSQ, 30% NAT, 10% comprehension children.

## 4. Archetypes by course (abstract)

### Maths 2 (BSMA1003) [seen]
Statement-truth pairs (P/Q true-false); consistency condition on b for Ax=b; identify an orthonormal basis of a span; MSQ on spanning sets/bases; determinant of a polynomial in A; rank/nullity of a parametrized matrix; dimension of a solution's affine subspace; rotation of a vector, then sum components; matrix of a transformation; kernel/image; inverse transformation matrix; equivalent/similar matrices; projection onto a plane; existence of partials/directional derivatives for piecewise functions at origin; limit with -1 sentinel; choose constant for continuity; steepest ascent direction; tangent plane / tangent line in a direction; critical points and Hessian classification; constrained optimization (product/sum-of-squares); domain and range of a 2-variable function (comprehension).

### Stats 2 (BSMA1004) [seen: Quiz 2 mock, End Term samples]
Standardize to Z and pick the F_Z expression; MGF of a sum of iid discrete RVs; mean/variance of linear combinations; covariance of affine transforms of a Poisson; conditional probability from a continuous joint; marginal density for a uniform region; mixture marginal; CLT model choice (mean, variance); CLT tail probability to find a threshold; variance of difference of sample means, back out sigma, then Chebyshev bound; normalizing constant then probability; fill-in-the-blank derivations (options 1-12); confidence interval bounds and width vs n; MLE for Bernoulli/Poisson; MoM; posterior mean; hypothesis-test decision from given statistics.

### Maths 1 (BSMA1001) [seen: practice papers]
Set/relation/function properties; line equations, slopes, parallel/perpendicular, straight-line fit; quadratic vertex/extrema; polynomial roots/multiplicity/end behaviour; composite and inverse functions; log/exp equation solving; limits and continuity (piecewise constants); derivative computations and critical points; integrals as area; graph algorithms traced by hand (BFS, DFS, Dijkstra, Bellman-Ford, Floyd-Warshall, Prim, Kruskal, topological order).

### Stats 1 (BSMA1002) [inferred from syllabus + practice-paper titles]
Classify data types/scales; frequency tables; mean/median/mode/quartiles/IQR/variance; contingency-table association; correlation coefficient; counting (permutations/combinations); probability rules; conditional probability and Bayes; PMF/CDF; expectation/variance; binomial/Poisson; uniform/exponential areas.

### Computational Thinking (BSCS1001) [inferred]
Trace pseudocode/flowcharts (iteration, filtering, counting, max/min); nested loops and counts; list/dictionary/table lookups; insertion sort steps; graph/matrix representations; DFS/backtracking traces; OOP concepts (encapsulation, access specifiers); concurrency vocabulary (race, deadlock, atomicity); decision-tree prediction.

### Python (BSCS1002) [inferred + OPPE banks seen]
Predict output (loops, conditionals, ranges, slicing); list/tuple/dict/set operations; string handling; file read/parse tasks; module usage; pandas/numpy one-liners; function-writing tasks with hidden tests (spec + name + examples).

### DBMS (BSCS2001) [inferred]
Predict the result of a SQL query on a small table (joins, GROUP BY/HAVING, subqueries, NULL traps); pick the correct query for a requirement; relational algebra expressions; ER -> relational mapping; keys and functional dependencies (closure, candidate keys); highest normal form; lossless / dependency-preserving decomposition; transaction schedules (conflict serializability graphs, 2PL); index/B+ tree sizing; storage and hashing; recovery logs.

### PDSA (BSCS2002) [inferred]
Big-O of snippets; trace sorting/searching; stack/queue/hash operations; BFS/DFS/Dijkstra/MST traces; union-find; heap and BST operations; balanced-tree rotations; greedy vs DP choice; DP table cell values; divide-and-conquer recurrences; string matching; max-flow value.

### Java (BSCS2005) [inferred]
Predict output with inheritance/overriding/polymorphism; abstract-class rules; will-it-compile; collections and iterators; generics; exception flow with finally; serialization/cloning behaviour; thread interleavings, locks, synchronized behaviour.

### MAD I (BSCS2003) [inferred]
HTTP/HTML/CSS basics (selectors, box model); Jinja template output; Flask route/method behaviour; REST semantics and status codes; SQL/ORM mapping; auth and security (XSS, CSRF, hashing); testing; deployment concepts.

### MLF (BSCS2004) [inferred]
Hand-compute a gradient-descent step; least squares / normal equations; eigenvalues, symmetric matrices, SVD facts; PCA variance explained; convexity checks; Lagrange multiplier setups; logistic regression as optimisation; exponential-family identification; EM step reasoning.

### MAD II (BSCS2006) [inferred]
JavaScript semantics (scope, closures, async/await, promises, event loop, array methods); Vue directives/reactivity/computed/watch; component props/emit; Vuex/Pinia state flow; API design (REST verbs, status codes, auth: tokens/JWT/sessions); Celery-style async jobs; webhooks and messaging; caching and performance measures.

### System Commands (BSSE2001) [inferred; 8 weeks]
Predict output of commands and pipelines; file permission arithmetic (chmod symbolic/numeric); links (hard vs symbolic) and inodes; redirection and pipes; grep/egrep and regex matches; find with -exec; bash script tracing (variables, if/else, loops, functions, arguments); awk and sed one-liners on given input; make targets; tar/gzip options; networking basics (IP, ports, DNS); Git workflow (branch, merge, pull request) reasoning. All outputs computed by actually running the commands.

### Business Data Management (BSMS2001) [inferred]
Demand/supply curves and elasticity calculations; equilibrium shifts; B2C vs B2B buying behaviour; Excel formula/output questions; accounting equation, balance sheet vs income statement classification; ratio computations (liquidity, solvency, profitability); cost classification and break-even style problems; B2B selling steps ordering; negotiation traps; service-recovery concepts.

### Business Analytics (BSMS2002) [inferred; 8 weeks]
Choose the right summary/visual; interpret hypothesis test outputs (chi-square, t, ANOVA); regression coefficient/R-squared/residual interpretation and diagnostics; logistic regression odds and classification thresholds; repeated-measures ANOVA setup; time-series components and forecasting basics.

### MLT (BSCS2007) [inferred]
PCA/kernel PCA steps and variance; K-means iteration by hand; GMM/EM step reasoning; MLE vs Bayesian estimate; ridge/LASSO effects; K-NN and decision-tree splits (entropy/Gini computed); Naive Bayes computations; perceptron update; logistic regression; SVM margin/support vectors; bagging vs boosting; neural network forward pass.

### MLP (BSCS2008) [inferred; code-reading heavy]
Predict scikit-learn outputs or shapes; pick correct pipeline/API call; interpret train/test metrics (precision, recall, F1, confusion matrix); regularization and cross-validation code reasoning; tree/forest hyperparameter effects; clustering API usage.

### Intro to DL and GenAI (BSDA2001) [inferred]
Neural net parameter/shape counts; activation and loss choice; CNN output-size arithmetic (kernel, stride, padding, pooling); RNN/LSTM gate reasoning; VAE/GAN/diffusion concepts and loss terms; transformer attention shapes; tokenization; LoRA/PEFT ideas; prompting technique selection.

### Tools in Data Science (BSSE2002) [LOW PRIORITY]
Challenge-based, LLM-graded, changes every term. If generated, keep to conceptual tool-knowledge (bash, git, curl/APIs, SQL, pandas, regex, Docker, FastAPI, visualization choice). Do not mimic course challenges.

### English I / II (BSHS1001 / BSHS1002) [inferred]
Original passages written by the generator (never copy published text): vowel/consonant sounds and word stress from given phonetic descriptions; parts of speech identification; phrases and idioms in context; tense and subject-verb agreement correction; common-error spotting; skimming/scanning/comprehension questions on an original passage; inference and tone; sentence pattern identification (English II); email/report/essay structure and register choices; presentation and group-discussion etiquette scenarios; social-skills scenarios (workplace communication).
