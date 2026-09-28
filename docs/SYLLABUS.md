# SYLLABUS (official week structure)

Source: IIT Madras BS course pages (study.iitm.ac.in/ds/course_pages/<CODE>.html), fetched 2026-09-28. Machine-readable: `syllabus/official_syllabus.json`.
Rules: week titles are OFFICIAL. Sub-topics inside a week are often not listed; generators use standard textbook content and mark `syllabus_confidence: inferred`. Course pages change between terms; re-check before a big generation run.

## Assessment structure (official, study.iitm.ac.in/ds/academics.html#AC4)
- Weekly online graded assignments (GA); average of best 5 of the first 9 must be >= 40/100 for end-term eligibility.
- Two invigilated quizzes: Quiz 1 = weeks 1-4, Quiz 2 = weeks 1-8.
- End term: 1.5 h, 50% of course score. Pass: quiz average (/50) + end term (/50) >= 50.
- Some courses add programming exams (OPPE), projects, vivas, take-home work.

## Structure (21 courses with syllabus; 5 project courses are not question banks)
Foundation (8 courses, 32 credits): BSMA1001, BSMA1002, BSCS1001, BSHS1001, BSMA1003, BSMA1004, BSCS1002, BSHS1002.
Diploma in Programming: BSCS2001 DBMS, BSCS2002 PDSA, BSCS2003 MAD-I (+P), BSCS2005 Java, BSCS2006 MAD-II (+P), BSSE2001 System Commands (8 weeks, 3 credits).
Diploma in Data Science: BSCS2004 MLF, BSMS2001 BDM (+P), BSCS2007 MLT, BSCS2008 MLP (+P), BSSE2002 TDS (module-based), then Option 1 BSMS2002 Business Analytics (8 weeks) or Option 2 BSDA2001 Intro DL and GenAI.
Course length: most are 12 weeks; Maths 2 is 11; System Commands and Business Analytics are 8; TDS is 8 modules over 12 weeks.

## BSMA1001  Mathematics for Data Science I  (foundation, 4 credits)
Prereq: none | Coreq: none
- W1: Set Theory: number system, sets and operations; relations and functions (types)
- W2: Rectangular coordinate system, straight lines: slope, parallel/perpendicular, representations, general equation, straight-line fit
- W3: Quadratic functions: minima, maxima, vertex, slope; quadratic equations
- W4: Algebra of polynomials: +,-,x,/ ; algorithms; graphs: x-intercepts, multiplicities, end behavior, turning points; graphing and polynomial creation
- W5: Functions: horizontal and vertical line tests; exponential; composite; inverse functions
- W6: Logarithmic functions: properties, graphs, exponential equations, logarithmic equations
- W7: Sequences and limits; function of one variable: graphs and tangents, limits for sequences, limits for functions, limits and continuity
- W8: Derivatives, tangents, critical points: differentiability and the derivative, computing derivatives and L'Hopital's rule, tangents and linear approximation, local maxima/minima
- W9: Integral of a function of one variable: areas, area under a curve, integral; derivatives and integrals
- W10: Graph theory: representation, BFS, DFS, applications; DAGs; complexity of BFS/DFS; topological sorting
- W11: Longest path, transitive closure, matrix multiplication; shortest paths (Dijkstra, Bellman-Ford), all-pairs (Floyd-Warshall), minimum spanning trees (Prim, Kruskal)
- W12: Revision
Outcomes: Recall basics of sets and number systems; Use coordinate system, plot straight lines; Properties/differences of linear, quadratic, polynomial, exponential, logarithmic functions; Find roots, maxima and minima of polynomials algorithmically; Represent sets/relations as graphs; Formulate and solve common real-life problems on graphs.

## BSMA1002  Statistics for Data Science I  (foundation, 4 credits)
Prereq: none | Coreq: none
- W1: Introduction and types of data; descriptive vs inferential statistics; scales of measurement
- W2: Describing categorical data: frequency distribution, graphing best practices, mode and median for categorical variable
- W3: Describing numerical data: frequency tables; mean, median, mode; quartiles, percentiles; range, variance, SD, IQR; five-number summary
- W4: Association between two variables: contingency tables and relative frequencies; scatterplot, covariance, Pearson correlation, point bi-serial correlation
- W5: Basic principles of counting: addition rule, multiplication rule, factorials
- W6: Permutations and combinations
- W7: Probability: basic definitions, events, properties of probability
- W8: Conditional probability: multiplication rule, independence, law of total probability, Bayes' theorem
- W9: Random variables: random experiment, sample space; discrete and continuous; PMF, CDF
- W10: Expectation and variance of a discrete random variable; standard deviation
- W11: Binomial and Poisson random variables: Bernoulli trials, iid, binomial (expectation, variance), Poisson
- W12: Introduction to continuous random variables: area under curve, properties of PDF, uniform, exponential
Outcomes: Create, download, manipulate, analyse data sets; Frame questions in terms of variables and cases; Numerical summaries and visual representations; Estimate chance via laws of probability; Translate problems into probability models; Expectation and variance of a random variable; Binomial and Normal distributions.
Note: Official page lists Normal distribution among outcomes but the weekly table ends at uniform/exponential; Normal likely appears in Stats 2 / late Stats 1. Reconcile with exam papers.

## BSCS1001  Computational Thinking  (foundation, 4 credits)
Prereq: none | Coreq: none
- W1: Variables, initialization, iterators, filtering, datatypes, flowcharts, sanity of data
- W2: Iteration, filtering, selection, pseudocode, finding max and min, AND operator
- W3: Multiple iterations (non-nested), three prizes problem, procedures, parameters, side effects, OR operator
- W4: Nested iterations, birthday paradox, binning
- W5: List, insertion sort
- W6: Table, dictionary
- W7: Graph, matrix
- W8: Adjacency matrix, edge-labelled graph
- W9: Backtracking, tree, depth first search (DFS), recursion
- W10: Object oriented programming: class, object, encapsulation, abstraction, information hiding, access specifiers
- W11: Message passing, RPC, cache memory, parallelism, concurrency, polling, preemption, multithreading, producer-consumer, atomicity, consistency, race condition, deadlock, broadcasting
- W12: Top-down and bottom-up approach, decision tree, numerical prediction, behaviour analysis, classification
Outcomes: Procedural approach to real-life problems; Flowcharts and pseudo-code; Abstractions: variables, iteration, accumulation, filtering, parametrised procedures, polymorphism, state; Data structures: lists, trees, matrices, graphs; Algorithmic techniques: searching, sorting, indexing, matching; Decomposition: recursion, divide and conquer; Predict behaviour, design tests, simple debugging.

## BSHS1001  English I  (foundation, 4 credits)
Prereq: none | Coreq: none
- W1: Sounds and words (vowel and consonant sounds)
- W2: Parts of speech
- W3: Sentences (phrases and idioms)
- W4: Speaking skills (spoken English preliminaries)
- W5: Tenses and agreement in English sentences
- W6: Reading skills (skimming, scanning, comprehension)
- W7: Listening skills
- W8: Aspiration, word stress and syllabification
- W9: Speaking skills (presentation and group discussion)
- W10: Grammar (common errors) and writing skills
- W11: Writing skills (basics of writing)
- W12: Writing skills (professional writing)
Outcomes: Wide vocabulary and linguistic competence; Basic sentence types and structural accuracy; Conventions of language use in speaking and listening; Creative reading and writing with precision.
Note: Text-testable weeks: 1,2,3,5,6,8,10,11,12. Weeks 4,7,9 (speaking, listening, presentation) can only be tested through text scenarios (etiquette, phonetic symbols, purpose of skills). Prescribed: Oxford Modern English Grammar, English Grammar in Use, Short Fiction from South India, English and Soft Skills.

## BSMA1003  Mathematics for Data Science II  (foundation, 4 credits)
Prereq: BSMA1001 | Coreq: none
- W1: Vectors and matrices: vectors; matrices; systems of linear equations; determinants (parts 1, 2)
- W2: Solving linear equations: determinants (part 3); Cramer's rule; solutions with invertible coefficient matrix; echelon form; row reduction; Gaussian elimination
- W3: Introduction to vector spaces: properties; linear dependence; linear independence (parts 1, 2)
- W4: Basis and dimension: what is a basis; finding bases; rank/dimension; rank and dimension using Gaussian elimination
- W5: Rank and nullity of a matrix; introduction to linear transformation: null space (finding nullity and a basis); linear mapping; linear transformation
- W6: Linear transformation, kernel and images: linear transformations, ordered bases and matrices; image and kernel; examples of bases for kernel and image
- W7: Equivalent and similar matrices; introduction to inner products: equivalence and similarity; affine subspaces and affine mappings; lengths and angles; inner products and norms
- W8: Orthogonality, orthonormality, Gram-Schmidt: orthogonality and linear independence; orthonormal basis; projections using inner products; Gram-Schmidt; orthogonal transformations and rotations
- W9: Multivariable functions, partial derivatives, limit, continuity, directional derivatives: visualization; partial derivatives; directional derivatives; limits; continuity; directional derivative via gradient
- W10: Directional ascent and descent, tangent (hyper)plane, critical points: steepest ascent/descent; tangents; tangent hyperplane; critical points
- W11: Higher-order partial derivatives, Hessian and local extrema (f(x,y) and f(x,y,z)); differentiability for multivariable functions; review of Maths 2
Outcomes: Matrix algebra and elementary row operations; Gaussian elimination: solve systems, test linear independence, write dependencies, find subspaces with bases and ranks; Distances and angles using norms and inner products; Orthonormal basis via Gram-Schmidt; Maxima/minima of single-variable functions via derivatives; Maxima/minima of multivariate functions via vector calculus.
Note: Course page states 11 weeks of coursework. Lagrange multipliers / constrained optimisation are NOT in the listed weeks but appear in past exams: treat as possible bonus/exam topic, flag for review.

## BSMA1004  Statistics for Data Science II  (foundation, 4 credits)
Prereq: BSMA1002, BSMA1001 | Coreq: BSMA1003
- W1: Multiple random variables: two random variables, multiple random variables and distributions
- W2: Multiple random variables: independence; functions of random variables (visualization, functions of multiple RVs)
- W3: Expectations: expected value, variance and SD, covariance and correlation, inequalities
- W4: Continuous random variables: discrete vs continuous, density functions, expectations
- W5: Multiple continuous random variables: two continuous RVs, averages of RVs, limit theorems, jointly Gaussian RVs; probability models for data
- W6: Refresher week
- W7: Estimation and inference I
- W8: Estimation and inference II
- W9: Bayesian estimation
- W10: Hypothesis testing I
- W11: Hypothesis testing II
- W12: Revision week
Outcomes: Statistical modeling, description of data; Apply probability distributions to data sets; Estimation of parameters; Point and interval estimation; Testing of hypothesis for mean and variance; Simple regression models and hypothesis tests.
Note: Weeks 7-11 are titles only on the official page. Sub-topics (MoM, MLE, bias/risk, confidence intervals, z/t tests, regression) inferred from exam papers; flag derived.

## BSCS1002  Programming in Python  (foundation, 4 credits)
Prereq: BSCS1001 | Coreq: none
- W1: Introduction to algorithms
- W2: Conditionals
- W3: Conditionals (continued)
- W4: Iterations and ranges
- W5: Iterations and ranges (continued)
- W6: Basic collections in Python
- W7: Basic collections (continued)
- W8: Basic collections (continued)
- W9: File operations
- W10: File operations (continued)
- W11: Module system in Python
- W12: Basic Pandas and NumPy processing of data
Outcomes: Variables, expressions, loops, conditionals, functions; Lists, tuples, dictionaries; Libraries: random, math, datetime, scipy, matplotlib, pandas; Cast real-life activities as programming problems; Readable code and debugging; Small applications.
Note: Assessments include OPPE-style programming exams (see question styles).

## BSHS1002  English II  (foundation, 4 credits)
Prereq: BSHS1001 | Coreq: none
- W1: Patterns in sentences
- W2: Patterns in sentences (continued)
- W3: Patterns in sentences (continued)
- W4: Listening skills
- W5: Listening skills (continued)
- W6: Speaking skills
- W7: Speaking skills (continued)
- W8: Reading skills
- W9: Writing skills
- W10: Writing skills (continued)
- W11: Social skills
- W12: Social skills (continued)
Outcomes: Advanced language skills for clear, detailed writing; Advanced vocabulary; socio-linguistic competence; Grammatical accuracy and fluent viewpoint expression; Comprehending underlying meaning in spoken discourse.
Note: Week titles only on the official page. Original reading passages (short literary pieces) are needed: generate original passages, never reproduce published texts.

## BSCS2001  Database Management Systems  (diploma, 4 credits)
Prereq: none | Coreq: none
- W1: Course overview
- W2: Relational model and basic SQL
- W3: Intermediate and advanced SQL
- W4: Relational query languages and database design
- W5: Functional dependency and normal forms
- W6: Functional dependency and normal forms (cont.)
- W7: Application development
- W8: Storage management
- W9: Indexing and hashing
- W10: Transactions
- W11: Backup and recovery
- W12: Query optimization and conclusion
Outcomes: Intro to databases, database management, security, integrity, concurrency, data warehousing.
Note: Weeks from official page snippet (instructor: Prof. Partha Pratim Das; textbook Silberschatz-Korth-Sudarshan). Sub-topics inside weeks not listed officially.

## BSCS2002  Programming, Data Structures and Algorithms using Python  (diploma, 4 credits)
Prereq: none | Coreq: none
- W1: Python refresher
- W2: Complexity, notations, sorting and searching algorithms
- W3: Arrays, lists, stacks, queues, hashing
- W4: Graph algorithms
- W5: Graph algorithms (continued)
- W6: Union-find data structure, priority queue, heap, binary search tree
- W7: Balanced search tree, greedy algorithms
- W8: Divide and conquer
- W9: Dynamic programming
- W10: String / pattern matching algorithms
- W11: Network flows, linear programming, class of algorithms
- W12: Summary
Outcomes: Asymptotic upper bounds, big O; Standard data structures: lists, arrays, stacks, queues, heaps; Compare sorting and searching algorithms; Represent, manipulate, analyse graphs; Divide and conquer, dynamic programming; Linear programming and network flows.

## BSCS2003  Modern Application Development I  (diploma, 4 credits)
Prereq: none | Coreq: BSCS2001
- W1: Basic terminologies of the Web
- W2: Webpages in HTML and CSS
- W3: Presentation layer: view
- W4: Models: introduction to databases
- W5: Controllers: business logic
- W6: APIs and REST APIs
- W7: Backend systems
- W8: Application frontend
- W9: Application security
- W10: Testing of web applications
- W11: HTML evolution and beyond HTML
- W12: Application deployment
Outcomes: Design a web application; Distinguish frontend, backend, database activities; Create such an application with Python and MySQL.
Note: Project course BSCS2003P (2 credits): HTML, CSS, JavaScript, Flask, API implementation, SQLite. Project is not question-bank material.

## BSCS2005  Programming Concepts using Java  (diploma, 4 credits)
Prereq: none | Coreq: none
- W1: Basic OOP: class hierarchy
- W2: Basic OOP: inheritance, overriding
- W3: Basic OOP: polymorphism
- W4: Basic OOP: abstract classes
- W5: Collections, iterators
- W6: Generics, callbacks
- W7: Cloning, I/O serialization, packages
- W8: Cloning, I/O serialization, packages (continued)
- W9: Exception handling
- W10: Concurrent programming
- W11: Concurrent programming (continued)
- W12: Concurrent programming (continued)
Outcomes: Simple OO programs in Java; Encapsulation; interface vs implementation; Abstraction via class/object hierarchy; Errors and exceptions; Concurrent access control: locks, semaphores, monitors.

## BSCS2006  Modern Application Development II  (diploma, 4 credits)
Prereq: BSCS2003 | Coreq: none
- W1: Basics of JavaScript
- W2: Advanced JavaScript
- W3: Introduction to web frontend
- W4: Introduction to VueJS
- W5: Vue with APIs
- W6: Advanced Vue.js
- W7: Advanced state management
- W8: Authentication and designing APIs
- W9: Asynchronous jobs
- W10: Inter-service messaging and webhooks
- W11: Performance
- W12: Project
Outcomes: Highly interactive frontends using Vue; Integrate Vue frontend with backend via APIs; Best practices for designing web APIs; authentication mechanisms; Handle asynchronous backend jobs; Caching and performance measurement; Distinguish frontend, backend and database activities.
Note: Week 12 is the project; no question bank for it. Project course BSCS2006P is separate.

## BSSE2001  System Commands  (diploma, 3 credits)
Prereq: none | Coreq: none
- W1: GNU/Linux intro; setting up environment; command line; hardware info commands (hwinfo, lshw, df, free); OS/software info; installed/available packages; input/output redirection
- W2: Packages and repositories; apt; file types and commands; file permissions and access modes (symbolic and numeric); environment variables ($HOME, $USER, $PATH)
- W3: Shell variables; prompt strings; symbolic and hard links, inode numbers; root file system; shell shortcuts; slicing output; managing running programs; local/remote shell access
- W4: Redirection to script/variable/logging; pipes; regex and egrep; find and -exec; command line editors (nano, vi, emacs); simple Bash scripts
- W5: How scripts are interpreted; variables in scripts; command-line arguments; conditionals if/else/fi; loops; functions; startup/periodic/recurring tasks
- W6: AWK: statistics on data files, regex in awk, awk as a language; sed: line-by-line replacement, placeholders for matched regex
- W7: make: targets, dependencies, actions, conditional compilation, shell variables to make; packaging: compress, tar, zip, gzip, bzip2, xz; networking: IP, localhost, intranet/public, ports/services, DNS, diagnostics; scripting log analysis
- W8: RAID; Git: workflow, branches, repositories, forks, pull requests, personal access tokens, local vs remote changes; team collaboration on private repositories, issues
Outcomes: System command line use; Shell scripting; Text processing: grep/awk/sed; make, packaging, networking basics; Git workflow.
Note: Official course page states 8 weeks of coursework, 3 credits.

## BSCS2004  Machine Learning Foundations  (diploma, 4 credits)
Prereq: none | Coreq: none
- W1: Introduction to machine learning
- W2: Calculus
- W3: Linear algebra: least squares regression
- W4: Linear algebra: eigenvalues and eigenvectors
- W5: Linear algebra: symmetric matrices
- W6: Linear algebra: singular value decomposition; PCA in image processing
- W7: Unconstrained optimisation
- W8: Convex sets, functions, and optimisation problems
- W9: Constrained optimisation and Lagrange multipliers; logistic regression as an optimisation problem
- W10: Examples of probabilistic models in ML
- W11: Exponential family of distributions
- W12: Parameter estimation; expectation maximization
Outcomes: Recognise ML problems; Break ML problems into calculus/linear algebra/probability/optimisation; Equation solving, projection, least squares; Eigenvalues/vectors, dimensionality reduction; Gradient descent: use, failure modes, programming, debugging; Gaussian mixture models.

## BSMS2001  Business Data Management  (diploma, 4 credits)
Prereq: none | Coreq: none
- W1: Introduction to economics; basic concepts
- W2: Demand and supply: curves, demand elasticity, supply elasticity
- W3: Business basics; B2C vs B2B; services; organisational buying behaviour; B2B buying situations; decision-making unit; sales techniques
- W4: Excel live sessions: basics to advanced
- W5: Finance and accounts: basic concepts; balance sheet asset/liability side; capital and accounting equation; income statement; timing concepts and dividends; case study
- W6: Financial statements: types of accounts; recording transactions; classification; inventory valuation; depreciation; income statement, balance sheet, cash flow; impact of transactions
- W7: Financial statement analysis: ratio analysis; liquidity and solvency; efficiency and profitability; market valuation ratios
- W8: Case study on financial statement analysis
- W9: Management accounting: applications; classification of costs and profits
- W10: 7 steps of B2B professional selling: prospecting, approach, needs analysis, offer, objections/negotiation, conclusion, after-sales
- W11: Negotiation in business: negotiation traps, dashboard ownership and KPI control, managing conflict, data protection and trust
- W12: Service failure and recovery: B2C vs B2B
Outcomes: Economics, business basics and terminology; Financial accounting, statements, statement analysis, management accounting; MS Excel basics; 7-step B2B selling process; Negotiation in business; Service failure and recovery, B2C vs B2B.
Note: Official page (fetched 2026-09-28) shows an updated syllabus; older snippets differed (case-study style). Trust this list.

## BSCS2007  Machine Learning Techniques  (diploma, 4 credits)
Prereq: none | Coreq: BSCS2004
- W1: Introduction; unsupervised learning: representation learning, PCA
- W2: Kernel PCA
- W3: Clustering: K-means, kernel K-means
- W4: Estimation: MLE recap, Bayesian estimation; Gaussian mixture model, EM algorithm
- W5: Supervised regression: least squares; Bayesian view
- W6: Regression: Ridge / LASSO
- W7: Classification: K-NN, decision tree
- W8: Classification: generative models, Naive Bayes
- W9: Discriminative models: perceptron; logistic regression
- W10: Support vector machines
- W11: Ensemble methods: bagging, boosting (AdaBoost)
- W12: Artificial neural networks; multiclass classification
Outcomes: Model, loss, optimisation, evaluation of ML algorithms; Underfitting/overfitting remedies; Choosing among algorithms; Unsupervised learning techniques.
Note: Older snippets showed a different week order (Ashish Tendulkar version). Current official page (Arun Rajkumar) is used here.

## BSCS2008  Machine Learning Practice  (diploma, 4 credits)
Prereq: BSCS2004, BSCS2007 | Coreq: none
- W1: End-to-end ML project on scikit-learn
- W2: End-to-end ML project on scikit-learn (continued)
- W3: Regression on scikit-learn: linear regression, gradient descent (batch and stochastic)
- W4: Polynomial regression; regularized models
- W5: Logistic regression
- W6: Classification: binary classifier
- W7: Classification: multiclass classifier
- W8: Support vector machines using scikit-learn
- W9: Decision trees, ensemble learning, random forests
- W10: Decision trees, ensemble learning, random forests (continued)
- W11: Neural network models in scikit-learn
- W12: Unsupervised learning
Outcomes: ML project life cycle and tools; Solve practical problems with scikit-learn and TensorFlow; Regularization, feature selection, better models; Evaluate ML algorithms and decide next steps.
Note: Companion of MLT. Week 2 of the /ds page shows a copy-paste glitch ('Graph Theory (VOL 3)'); the /diploma page says 'End-to-end ML project (continued)'. Using the latter. Code/practice-heavy: best served by code-reading and output-prediction questions.

## BSSE2002  Tools in Data Science  (diploma, 3 credits)
Prereq: none | Coreq: BSCS2004
- M1: Module 1: Discover the data
- M2: Module 2: Get the data
- M3: Module 3: Prepare the data
- M4: Module 4: Model the data
- M5: Module 5: Modern tools to simplify deep learning models
- M6: Module 6: Design your output
- M7: Module 7: Narrate a story
- M8: Module 8: Deploy the results
Outcomes: Source, transform, model, visualize, deploy data science work with practical tools.
Note: Module-based (8 modules over 12 weeks), 3 credits per the academics page. Public course site (tds.s-anand.net) is challenge-based, LLM-graded and changes every term: LOW priority for a generated question bank. If generated at all, keep to conceptual/tool-knowledge questions (bash, git, curl/APIs, SQL, pandas, regex, Docker, FastAPI basics) rather than mirroring course challenges. Content changes each term; do not claim it is official.

## BSMS2002  Business Analytics (Option 1)  (diploma, 4 credits)
Prereq: BSMS2001 | Coreq: none
- W1: Data dashboarding; insights from data summary
- W2: Can summarizing the data provide insights?
- W3: Do people in different cities prefer different brands? (hypothesis / association tests)
- W4: Predicting stock returns: regression basics
- W5: Regression diagnostics; path variables
- W6: Logistic regression; connection with classification
- W7: Repeated measures ANOVA
- W8: Time series modelling
Outcomes: Apply statistical techniques to business problems; Extrapolate with statistical robustness; Build data-centric business models.
Note: 8 weeks. Option 1 of the Data Science diploma. Week titles are question-style headings on the official page; underlying methods (summary stats, chi-square/t/ANOVA, regression, logistic, time series) are inferred.

## BSDA2001  Introduction to Deep Learning and Generative AI (Option 2)  (diploma, 4 credits)
Prereq: none | Coreq: BSCS2008
- W1: ANN theory: intro to deep learning, artificial neurons, networks, layers, activation functions, loss metrics
- W2: ANN practice: simple networks in TensorFlow/Keras; activation functions and optimisation experiments
- W3: Vision CNN theory: convolution, pooling, architecture basics
- W4: CNN practice: image classification (MNIST, CIFAR-10)
- W5: Sequential data theory: sequence models, RNN, LSTM
- W6: Sequential data practice: sentiment analysis with LSTM, text generation, time series prediction
- W7: Generative AI for vision: autoencoders, VAEs, GANs
- W8: Diffusion models: probabilistic models, training and inference
- W9: Generative vision practice: GANs and pretrained diffusion models
- W10: LLMs: transformer architecture, word embeddings, tokenization, attention
- W11: LLMs: encoder, decoder, encoder-decoder; BERT-like models; text generation; machine translation; fine-tuning (PEFT, LoRA)
- W12: LLMs practice: prompting techniques, prompt fine-tuning
Outcomes: Build, train, evaluate neural networks for vision and NLP; CNNs, RNNs/LSTMs; Autoencoders, VAEs, GANs, diffusion, LLMs.
Note: Option 2 of the Data Science diploma. Project course BSDA2001P is separate.

## Project courses (no question bank)
BSCS2003P, BSCS2006P, BSCS2008P, BSMS2001P, BSDA2001P.
