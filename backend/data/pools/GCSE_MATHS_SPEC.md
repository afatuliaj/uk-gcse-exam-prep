# GCSE Maths authoring spec (from real AQA / Edexcel / OCR papers)

Derived from ten real papers: AQA 8300 1F/1H/2F/2H (Jun 2022), Edexcel 1MA1 1F/1H/2H (Jun 2024),
OCR J560 02/04/05 (Jun 2023). Content is set by DfE, so **the maths is identical across all three
boards**. Only the packaging differs (see "Board voice" at the end).

## Tier rules (same on every board)

Higher-only content: surds, recurring decimals to fractions, algebraic fractions, functions
(composite/inverse), graph transformations, iteration, quadratic inequalities, circle theorems,
sine/cosine rule, 3D Pythagoras, vectors as geometry proofs, histograms, cumulative frequency,
box plots, conditional probability, stratified sampling, capture-recapture.

Difficulty field: `"foundation"` or `"higher"`. Roughly 25 to 30 per cent of Foundation content is
"crossover" and also appears on Higher, so plenty of `foundation` questions are legitimate.

## Mark profile to aim for

- **Foundation:** about 60 to 75 per cent short items of 1 to 2 marks, plus three to five longer
  4 to 6 mark contextual problems.
- **Higher:** only 15 to 30 per cent short items; 20 to 35 per cent of parts worth 4 or more.
- Multi-step worded problems carry the phrase "You must show your working".
- Include 1 to 2 "show that" / proof questions per topic at Higher.

## Subtopic inventories

Use these as the `subcategory` values. Use the EXACT strings below so mastery tracking is
consistent, and give **every subcategory at least 2 questions** (2 to 3 is ideal).

### Number
Place value and rounding | Four operations | Negative numbers | Order of operations |
Factors, multiples, HCF and LCM | Fractions | Fractions of an amount | Fractions, decimals and percentages |
Powers and roots | Standard form | Estimation | Bounds and error intervals | Surds (H) |
Recurring decimals (H) | Money problems | Properties of number

### Algebra
Solving linear equations | Expanding brackets | Factorising | Solving quadratics |
Simultaneous equations | Sequences and nth term | Straight line graphs | Rearranging formulae |
Substitution | Inequalities | Quadratic and other graphs | Algebraic fractions (H) |
Functions (H) | Graph transformations (H) | Algebraic proof | Completing the square (H)

### Ratio, Proportion and Rates of Change
Writing and simplifying ratios | Sharing in a ratio | Combining ratios | Percentages of an amount |
Percentage change | Reverse percentages | Simple interest | Compound interest and depreciation |
Speed, distance and time | Density and pressure | Direct and inverse proportion | Unitary method |
Best value | Unit conversion | Rates from graphs

### Geometry and Measures
Angle facts | Angles in parallel lines | Angles in polygons | Area and perimeter |
Circles, arcs and sectors | Volume and surface area | Pythagoras | Trigonometry |
Sine and cosine rule (H) | Transformations | Similar shapes and congruence | Circle theorems (H) |
Vectors | Constructions and loci | Bearings and scale drawings | Plans and elevations

### Probability
Single event probability | Probability scale (F) | Probabilities summing to 1 | Listing outcomes |
Expected frequency | Relative frequency | Two-way tables | Frequency trees | Tree diagrams |
Conditional probability (H) | Venn diagrams | Combined events | Product rule for counting |
Algebraic probability (H)

### Statistics
Averages and range | Reverse mean | Mean from a frequency table | Estimated mean from grouped data |
Modal class | Bar charts and pictograms (F) | Pie charts (F) | Scatter graphs and correlation |
Stem and leaf diagrams (F) | Cumulative frequency (H) | Box plots (H) | Histograms (H) |
Comparing data sets | Sampling and bias | Frequency polygons and time series

## Figures

Real papers print a figure on roughly 90 per cent of Geometry questions, 80 per cent of Statistics,
50 per cent of Probability, 25 per cent of Algebra and under 15 per cent of Number and Ratio.

Attach a `diagram_kind` + `diagram_spec` (see `DIAGRAMS.md`) wherever the question describes a shape,
a coordinate scenario or a graph, using ONLY the documented types. Geometry questions in particular
should nearly always carry one.

**When a figure type we do not support would be needed** (bar chart, pie chart, scatter graph,
histogram, cumulative frequency curve, box plot, tree diagram, Venn diagram, two-way table, stem and
leaf, number machine, transformation grid, parallel lines with a transversal, constructions):
write the question so it is **fully answerable from the text**. Put the data directly in
`question_text` as a clearly formatted list or simple text table, exactly as papers do for
list-based questions. For example:

  "Here are the heights, in centimetres, of seven children.
   98, 103, 91, 85, 159, 102, 91
   Write down the median height."

  "The table shows the number of goals scored in 30 matches.
   Goals: 0, 1, 2, 3
   Frequency: 8, 11, 7, 4
   Work out the mean number of goals per match."

Never write a question that cannot be answered without a figure we cannot draw. Do NOT write
"Use the histogram to estimate..." or "Complete the tree diagram" unless the data is fully given
in the text.

## Board-specific content rules (verified against the published specifications)

These are real content differences, not styling. Get them wrong and the question is off-spec.

**Excluded from ALL three boards (9-1 specs):**
- **Stratified sampling.** Removed from GCSE Maths entirely (it survives only in the separate GCSE
  Statistics qualification). Sampling questions must be about *bias*, *simple random sampling* and
  the limitations of a sample, never stratified sampling.
- Moving averages.

**OCR explicitly excludes the following. Do NOT write these for OCR:**
- Stem and leaf diagrams
- Frequency polygons
- Function notation f(x) (OCR uses **function machines** instead)
- Iteration formulae (OCR uses systematic sign-change / decimal search instead)
- The ambiguous case of the sine rule
- Venn set-notation operators. OCR states questions "will be asked using words", so never write
  ∩, ∪ or A′ in an OCR stem. Simple set definition braces are fine, e.g. A = {even numbers}.

**Set notation by board:** Edexcel requires formal set notation (∪, ∩, A′) at **both** tiers.
AQA uses it at **Higher** only. OCR uses **none** (words only).

**Product rule for counting:** AQA and Edexcel file it under Number; **OCR files it under
Probability**. Tag it to match the board's own topic.

**Capture-recapture:** Edexcel **Higher only**. Do not write it for AQA or OCR.

**Correlation vocabulary:** AQA expects weak/strong as well as positive/negative/no correlation.
Edexcel expects only positive/negative/none.

## Command words by board (measured across 12 real papers)

This is the single cheapest way to make a stem read as authentic for its board.

- **AQA: never writes "Calculate" or "Find" as a command word.** Zero occurrences across six full
  papers. Use **"Work out"** for essentially every calculation instruction, plus "Write down" for
  1-mark recall and "Show that". AQA also folds accuracy into the command ("Work out, to 1 decimal
  place, ...") rather than adding a separate rounding sentence.
- **Edexcel:** "Work out" dominant, but "Find" and "Calculate" are both used. Always writes
  "You must show **all** your working" (with "all"), and "Give your answer correct to 3 significant
  figures" as a separate sentence.
- **OCR:** the flattest command vocabulary. Find, Work out, Calculate, Show that, Solve and Explain
  all in regular use. Highest rate of reasoning verbs ("Explain", "Describe", "Determine"). Prefers
  "in terms of π" and "1 decimal place" for answer precision.

## Question shape (copy this from real papers)

Real statistics and probability questions are almost always **multi-part with escalating marks**:
(a) read or complete something [1 to 3], (b) calculate [2 to 3], (c) interpret or criticise in
words [1 to 2]. Isolated single-skill questions do not look like a real paper. Where our schema
allows, use `structured` questions with `marking_points` to mirror that shape, and make sure each
topic contains several genuine "interpret or criticise" items, not only calculations.

## Board voice (the only real difference between boards)

**AQA** leans on short selected-response items. Use noticeably more `mcq` questions, phrased as
"Circle your answer" style stems, and include a few 1-mark recall items. Flattest mark profile:
most 1 and 2 mark parts, fewest long questions. Diagram convention "Not drawn accurately".

**Edexcel** chains topics inside one question and favours multi-step contextual problems of 4 to 5
marks. It is the board that asks "Is your answer an underestimate or an overestimate? Give a
reason." Use "Find", "Write down", "Estimate", "You must show your working".

**OCR** is the reasoning and critique board, and this is the sharpest difference. OCR routinely
asks students to find someone else's mistake and to state their own assumptions. Include several
`structured` or `short_answer` questions per topic in these shapes:
- "A student says ... Describe the student's error and find the correct value."
- "Here is the first line of an incorrect solution. Describe the error made."
- "Use this information to show that ... [4]  What assumption did you make? [1]"
- "Sam thinks the mass is about 2.4 kg. Use estimation to decide if Sam's answer is reasonable.
  Show how you decide."
OCR also runs longer questions (its papers are 100 marks, not 80), so allow more 5 to 6 mark items.
