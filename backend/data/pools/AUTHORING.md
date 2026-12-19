# Question-pool authoring spec

You are writing UK exam-practice question pools for a study app. One JSON file = one
(subject, year_group, exam_board, topic). The app grades **deterministically** against the
mark scheme you write, so accuracy and complete rubrics are essential.

## File format

```json
{
  "subject": "<exact subject>",
  "year_group": "<GCSE | A-Level>",
  "exam_board": "AQA",
  "topic": "<EXACT topic string given to you>",
  "questions": [ <question objects> ]
}
```

The `subject`, `year_group`, `exam_board` and `topic` strings MUST match exactly (case,
spelling, punctuation, apostrophes) — they key the database. Output **valid JSON only** (double
quotes, no trailing commas, no comments).

## Question object fields

Common: `question_text` (str), `question_type` (`mcq|calculation|structured|short_answer|extended`),
`correct_answer` (str, human-readable, include the unit if any), `explanation` (str, mark-scheme
rationale), `marks` (int), `difficulty` (`foundation|higher` for GCSE, `AS|A2` for A-Level),
`subcategory` (str, the sub-topic), `variation_number` (int).

Per type, ALSO include:
- **mcq**: `options` (4 strings like `"A) ..."`, `"B) ..."`), and `correct_answer` = the full
  correct option (e.g. `"B) 24 cm"`).
- **calculation**: `numeric_answer` (number), `tolerance` (number; 0 for exact, else a sensible
  absolute tolerance), and — if the answer has a unit — `unit` (e.g. `"cm"`, `"cm²"`, `"N"`,
  `"J"`, `"mol"`, `"m/s"`, `"£"`). See units rule below.
- **short_answer**: `accepted_answers` (list of acceptable exact/near-exact strings, include
  common synonyms), plus `correct_answer`.
- **structured**: `marking_points` (list of `{ "text": "...", "marks": n, "accepted_variants":
  ["keyword", "phrase"], "feedback": "..." }`). The marks across points should sum to `marks`.
  Also give a `model_answer`.
- **extended** (essays): set `"self_mark": true`, give a `model_answer` and 3–5 `marking_points`.
  Use the appropriate exam tariff, up to **30 marks**. The app accepts a validated numeric self-score.
  For humanities, clearly label indicative plans and practice rubrics. Use `marks: 0` on
  non-additive checklist points so they are not presented as an official point-based scheme.

## Multi-part questions (`multi_part`) — how real papers look

A real exam question is usually ONE scenario with a shared figure and several lettered parts,
each with its own answer line and mark tariff, with the marks escalating: (a) read or state
something [1 to 2], (b) calculate [2 to 3], (c) interpret, compare or criticise [1 to 2].
Use `"question_type": "multi_part"` for these. The student gets a separate answer box per part.

```json
{
  "question_text": "The table shows the times, t minutes, taken by 60 students to complete a puzzle.",
  "question_type": "multi_part",
  "marks": 6,
  "difficulty": "higher",
  "subcategory": "Estimated mean from grouped data",
  "variation_number": 1,
  "correct_answer": "(a) 20 < t ≤ 30; (b) 24.5 minutes; (c) the mean uses midpoints, not the actual times",
  "explanation": "Modal class is the one with the highest frequency. Estimated mean = Σfx ÷ Σf using midpoints.",
  "diagram_kind": "two_way_table",
  "diagram_spec": { "type": "two_way_table", "params": { "corner": "Time (t min)", "col_headers": ["0<t≤10","10<t≤20","20<t≤30","30<t≤40"], "row_headers": ["Frequency"], "cells": [[8, 14, 26, 12]] } },
  "parts": [
    { "label": "(a)", "text": "Write down the modal class.", "marks": 1,
      "question_type": "short_answer", "correct_answer": "20 < t ≤ 30",
      "accepted_answers": ["20 < t <= 30", "20<t≤30", "20 to 30"] },
    { "label": "(b)", "text": "Work out an estimate for the mean time.", "marks": 3,
      "question_type": "calculation", "correct_answer": "24.5 minutes",
      "numeric_answer": 24.5, "tolerance": 0.1, "unit": "minutes" },
    { "label": "(c)", "text": "Explain why your answer to part (b) is only an estimate.", "marks": 2,
      "question_type": "structured", "correct_answer": "the midpoint is used, not the actual times",
      "marking_points": [
        { "text": "midpoints are used", "marks": 1, "accepted_variants": ["midpoint", "middle value"] },
        { "text": "the actual values within each class are unknown", "marks": 1, "accepted_variants": ["exact", "actual", "not known"] }
      ] }
  ]
}
```

Rules for `multi_part`:
- **`marks` MUST equal the sum of the part marks.** The validator enforces this.
- At least 2 parts. Label them `"(a)"`, `"(b)"`, `"(c)"`, or `"(b)(i)"` style where a part splits.
- Each part carries its own `question_type` and answer fields, exactly as a standalone question
  would: `calculation` needs `numeric_answer`/`tolerance` (and `unit` when the answer has one,
  in which case that part needs >= 2 marks); `mcq` needs 4 `options`; `structured` needs
  `marking_points` summing to the part's marks; `short_answer` needs `accepted_answers`.
- The shared stem goes in `question_text`, and any figure on the parent question, NOT on a part.
- Set the parent `correct_answer` to a readable summary like `"(a) ...; (b) ...; (c) ..."`.
- Later parts may depend on earlier ones ("Hence...", "Use your answer to part (a)...").
- Include an interpret-or-criticise final part wherever a real paper would.

## Units rule (important)

A numerically-correct answer that omits its unit loses one mark (GCSE/A-Level convention). So for
any `calculation` whose answer has a unit, set the `unit` field and make `marks` ≥ 2 (so a
missing unit scores marks-1). If a value is genuinely unit-less (a ratio, a probability, a count,
n=…), omit `unit`. Put the unit in `correct_answer` too (e.g. `"9.8 m/s²"`).

## Hard constraints

- **Accuracy is critical.** Compute every numeric answer and show the working in `explanation`.
  Double-check arithmetic. Wrong answers make the app teach the wrong thing.
- Real AQA specification content and realistic exam phrasing for the given level.
- **UK spelling.** **No em dashes or en dashes** anywhere (use commas, full stops, or brackets).
- **Diagrams are supported and expected.** Read `DIAGRAMS.md` in this folder. Any question that
  describes a shape, a coordinate/vector scenario, or a graph MUST carry a `diagram_kind` +
  `diagram_spec`, exactly as a real exam paper prints a figure. Use only the documented types and
  params, and never let the figure give away the answer (mark unknowns `"?"`).
- **Coverage, not a fixed count.** Cover every subtopic that the real papers actually examine for
  that topic, with **2 to 3 questions per subtopic** at different difficulties. In practice that is
  roughly **24 to 36 questions per topic file**. Breadth of subtopic beats volume within one
  subtopic.
- `subcategory` is the mastery unit in the app (a subtopic is "mastered" after 3 fully correct
  answers), so name subcategories consistently and give every one at least 2 questions. Use the
  same subcategory string for questions testing the same skill.
- Spread across the question types in the distribution you are given, with a genuine mix of
  `foundation`/`higher` (or `AS`/`A2`) difficulty.

## Examples

Calculation with unit (2 marks):
```json
{ "question_text": "A car travels 150 m in 6 s. Work out its average speed.",
  "question_type": "calculation", "correct_answer": "25 m/s", "numeric_answer": 25,
  "tolerance": 0, "unit": "m/s", "explanation": "speed = distance ÷ time = 150 ÷ 6 = 25 m/s.",
  "marks": 2, "difficulty": "foundation", "subcategory": "Speed", "variation_number": 1 }
```

Structured (3 marks):
```json
{ "question_text": "State three factors that increase the rate of a reaction.",
  "question_type": "structured", "correct_answer": "temperature, concentration, surface area",
  "model_answer": "Increasing temperature, concentration (or pressure for gases), and surface area all increase the rate.",
  "marking_points": [
    { "text": "temperature", "marks": 1, "accepted_variants": ["temperature", "heat"] },
    { "text": "concentration", "marks": 1, "accepted_variants": ["concentration", "pressure"] },
    { "text": "surface area", "marks": 1, "accepted_variants": ["surface area"] }
  ],
  "explanation": "Any three valid rate factors.", "marks": 3, "difficulty": "foundation",
  "subcategory": "Rate of reaction", "variation_number": 1 }
```

Extended essay (self-marked, 8 marks):
```json
{ "question_text": "How does Shakespeare present ambition in Macbeth? Refer to the whole play.",
  "question_type": "extended", "self_mark": true, "correct_answer": "See model answer.",
  "model_answer": "A strong answer traces ambition from Macbeth's first soliloquy through to his tyranny, analysing key quotations, Lady Macbeth's influence, and the moral consequences, with a clear argument and terminology.",
  "marking_points": [
    { "text": "Clear argument about ambition", "marks": 2 },
    { "text": "Uses and analyses relevant quotations", "marks": 2 },
    { "text": "Links to context and consequences", "marks": 2 },
    { "text": "Accurate terminology and structure", "marks": 2 }
  ],
  "explanation": "AO1–AO4: argument, analysis, context, expression.", "marks": 8,
  "difficulty": "higher", "subcategory": "Macbeth", "variation_number": 1 }
```
