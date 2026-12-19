# A-Level Maths authoring spec (from real AQA / Edexcel / OCR papers)

Derived from 16 real papers (Edexcel 9MA0, AQA 7357, OCR H240, 2018 to 2024) plus all three
specifications. Content and the AS/A2 split are DfE-prescribed and **identical on all three
boards**. Differences are packaging, not substance.

## OFF-SPEC: removed in the 2017 reform. Never write these.

- **Scalar (dot) product**, and finding the angle between two vectors with it. Further Maths only.
- **Vector equation of a line** (r = a + λb).
- **Volume of revolution** (rotating a region about an axis).

Angles in vector questions come from trigonometry and bearings instead.

## AS vs A2 (the `difficulty` field: "AS" or "A2")

Commonly mis-tagged. These are **A2 (Year 2)**, not AS:
arithmetic series, geometric series, sigma notation, recurrence relations, radians / arc / sector,
small angle approximations, sec / cosec / cot, compound and double angle formulae, R cos(θ ± α),
partial fractions, composite and inverse functions, the modulus function, parametric equations,
proof by contradiction, trapezium rule, Newton-Raphson, normal distribution, conditional
probability, Venn diagrams, friction, moments, projectiles, 2D vector suvat, and all of
product / quotient / chain rule, implicit and parametric differentiation, integration by
substitution and by parts.

**AS "Sequences and series" is binomial expansion for positive integer n only.**
**Exponentials and logarithms is entirely AS** (only its calculus is A2).

## Exam structure

| | Edexcel 9MA0 | AQA 7357 | OCR H240 |
|---|---|---|---|
| Paper 1 | Pure | Pure | Pure |
| Paper 2 | Pure | Pure + **Mechanics** | Pure + **Statistics** |
| Paper 3 | **Stats + Mechanics** | Pure + **Statistics** | Pure + **Mechanics** |

**Calculators are allowed in every paper on every board.** There is no non-calculator A-Level paper.

## Subtopic inventories

Use these EXACT strings as `subcategory`, and give every one at least 2 questions.

### Algebra and Functions
Factor theorem and algebraic division | Discriminant | Graph transformations | Quadratic modelling |
Completing the square | Inequalities | Surds and indices | Disguised quadratics | Sketching polynomials |
Proof by deduction and counter-example | Composite and inverse functions | Modulus function |
Partial fractions | Proof by contradiction

### Coordinate Geometry
Equation of a circle | Tangents to a circle | Straight line equations | Perpendicular bisector |
Line meets circle | Distance between two points | Tangents and normals using calculus |
Log-linear models | Parametric to Cartesian | Parametric differentiation | Points of intersection

### Sequences and Series
Binomial expansion (positive integer n) | Binomial specific term | Binomial with fractional or negative index |
Arithmetic sequences | Arithmetic series | Geometric sequences | Geometric series | Sum to infinity |
Sigma notation | Recurrence relations | Periodic sequences | Sequences in modelling

### Trigonometry
Sine rule | Cosine rule | Area of a triangle | Solving trigonometric equations |
Trigonometric identities | Trigonometric graphs | Radians, arc and sector | Small angle approximations |
Reciprocal trigonometric functions | Compound angle formulae | Double angle formulae |
Harmonic form R cos(θ ± α) | Trigonometric modelling | Inverse trigonometric functions

### Exponentials and Logarithms
Laws of logarithms | Solving logarithmic equations | Solving exponential equations |
Reduction to linear form | Exponential growth and decay | Interpreting model parameters |
Limitations of a model | Half-life and doubling time | Graphs of exponentials and logarithms

### Differentiation
Differentiating powers | Stationary points | Tangents and normals | Optimisation |
Differentiation from first principles | Increasing and decreasing functions |
Differentiating exponentials and trigonometric functions | Chain rule | Product rule | Quotient rule |
Implicit differentiation | Parametric differentiation | Connected rates of change

### Integration
Indefinite integration | Definite integrals | Area under a curve | Area between curves |
Integrating exponentials and trigonometric functions | Integration by substitution |
Integration by parts | Integration using partial fractions | Trapezium rule |
Differential equations | Forming a differential equation

### Vectors
Magnitude of a vector | Vector arithmetic | Position vectors | Distance between two points |
Unit vectors | Parallel vectors and collinearity | Geometric vector proof | 3D vectors |
Dividing a line in a ratio
(Vectors is genuinely low-frequency in real papers, about 3 to 5 per cent of a paper, so ~20
questions is plenty here.)

### Probability and Statistical Distributions
Sampling methods | Mean and standard deviation | Box plots and quartiles | Outliers |
Histograms and cumulative frequency | Correlation and regression | Binomial distribution |
Binomial modelling assumptions | Discrete random variables | Venn diagrams and set notation |
Conditional probability | Independence | Normal distribution | Inverse normal |
Normal approximation to the binomial

### Hypothesis Testing
Binomial hypothesis test one-tailed | Binomial hypothesis test two-tailed | Critical regions |
Actual significance level | Stating hypotheses | Contextual conclusions |
Hypothesis test for a normal mean | Two-tailed test for a normal mean | Correlation hypothesis test |
Validity of a test

The 5 marked steps: state H₀ and H₁ with the correct parameter (p, μ or ρ); state the significance
level and tail; compute the test statistic or critical region; compare and state reject / do not
reject H₀; give a **non-assertive contextual conclusion** ("there is evidence that ...").

### Kinematics
Constant acceleration (suvat) | Vertical motion under gravity | Velocity-time graphs |
Variable acceleration by differentiation | Variable acceleration by integration |
Vector kinematics | Vector calculus kinematics | Projectiles from ground level |
Projectiles from a height

### Forces, Newton's Laws and Moments
Newton's second law | Connected particles | Pulley systems | Lift problems |
Friction on a horizontal plane | Force applied at an angle | Inclined planes | Limiting equilibrium |
Equilibrium of coplanar forces | Forces as vectors | Moments on a uniform rod | Non-uniform rod |
Ladder problems

## Figures

Attach `diagram_kind` + `diagram_spec` (see `DIAGRAMS.md`) using ONLY documented types.
Realistic figure rate is 2 to 6 printed figures per 100-mark paper, so figures are much rarer than
at GCSE. Use them for: triangles (sine/cosine rule), circles, sectors, coordinate/vector scenarios,
inclined planes (use `right_triangle`), and velocity-time graphs (`line_graph` with `linear`).

Where a figure we cannot draw would be needed (force diagrams with multiple labelled arrows,
pulleys, ladders, box plots, histograms, Venn diagrams, tree diagrams, shaded regions under curves),
write the question so it is **fully answerable from the text** and give all data in `question_text`.
Never write "use the diagram" when no diagram is attached.

## Board voice

**AQA is the ONLY board that uses multiple choice at A-Level.** Every AQA paper has 4 to 5 one-mark
"Circle your answer" items, including inside the mechanics and statistics sections. So: use `mcq`
freely for AQA, and **write NO `mcq` questions for Edexcel or OCR A-Level** (they contain zero).
AQA is also the most granular and nested, with many 1 and 2 mark parts.

**Calculator-blocking instructions** (all boards allow calculators, so they block shortcuts with
wording). Use the right one for the board on "exact value" and proof questions:
- **OCR:** "In this question you must show detailed reasoning."
- **Edexcel:** "In this question you must show all stages of your working. Solutions relying entirely
  on calculator technology are not acceptable."
- **AQA:** "Fully justify your answer."

**OCR** sets the chunkiest unstructured questions (single parts of up to 9 marks) and uses
three-figure bearings in mechanics. **Edexcel** scaffolds into (a)/(b)/(c) and is the most
formulaic. Answer accuracy: Edexcel accepts 2 or 3 s.f., **OCR requires 3 s.f.**

**Large data set questions differ completely by board.** Edexcel = UK and overseas weather stations;
AQA = cars (mass, CO₂ emissions, previous owners); OCR = 2001 and 2011 UK censuses (travel to work).
Write at most one LDS-flavoured question per statistics file, and use the right data set for the
board. Always print any needed extract in the question text.

## Style targets

Assessment objectives, identical on all boards: **AO1 about 50 per cent** (routine technique),
**AO2 about 25 per cent** (reasoning, proof, interpretation), **AO3 about 25 per cent** (modelling
and problem solving).

- **"Show that" is the dominant style**: 4 to 11 per 100-mark paper. The target is printed, so
  include several per topic. Put the target in `question_text` and the derivation in `explanation`.
- Modelling questions almost always carry a **1-mark criticism tail**: "State one limitation of the
  model", "Suggest a refinement", "State how you have used the assumption that the string is light".
  Use `short_answer` or `structured` for these, and make the accepted answer attack THIS model in
  THIS context (generic answers and negations score nothing in real mark schemes).
- Demand **exact values** (surds, π, e, ln, rational coefficients) on 1 to 5 questions per topic.
