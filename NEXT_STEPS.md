# Next Steps

Tracked technical and product gaps identified from the 19 December 2026 Mathematics backend audit.

## GCSE and A-Level Maths fixes (backend and frontend)

1. **Add Foundation vs Higher tier filtering (and AS vs A2 for A-Level)**
   - Every GCSE Maths question already has `difficulty` (`"foundation"` or `"higher"`), and A-Level has `"AS"` / `"A2"`, but `backend/routers/questions.py`, `frontend/app/practice.tsx`, and `frontend/app/mock.tsx` ignore it.
   - Add tier selection to subject setup / practice / mocks and filter `database.questions.find(...)` by tier (remembering GCSE Higher includes crossover Foundation content, while Foundation must exclude Higher-only content).

2. **Add Calculator vs Non-Calculator tags and realistic mock paper structures**
   - None of the 715 GCSE Maths questions currently carries a `calculator` boolean or paper tag.
   - Tag questions by calculator policy and replace the generic 60-mark / 60-minute mixed mock with actual board paper options:
     - AQA 8300 / Edexcel 1MA1: 80 marks, 90 minutes (Paper 1 Non-Calculator; Papers 2 and 3 Calculator).
     - OCR J560: 100 marks, 90 minutes (Papers 1 and 3 / 4 and 6 Calculator; Paper 2 / 5 Non-Calculator).

3. **Fix `structured` Maths auto-grading in `backend/services/grader.py`**
   - Roughly one-third of GCSE Maths questions (`42` AQA, `95` Edexcel, `101` OCR, plus multi-part items) use naive substring matching against 2 to 3 hardcoded phrases per marking point.
   - Known failure modes:
     - **False negatives:** Correct final answers lose marks if intermediate working is omitted or uses a valid alternative method (for example, `1.2 x 10^4` on `mathematics_gcse_ocr_number.json[5]` scores `1/3`; solving arc length via `1/9` of circumference on `mathematics_gcse_edexcel_geometry_and_measures.json[5]` scores `1/3`; `(x+4)(x+3)` without spaces misses accepted strings on `mathematics_gcse_aqa_algebra.json[5]`).
     - **False positives:** Short numeric variants like `'3'`, `'6'`, `'7'` match regardless of order (`mathematics_gcse_aqa_statistics.json[5]` awards `3/3` for `"mode 7, median 3, range 6"`).
   - Fixes to evaluate:
     - Convert single-answer calculation items from `structured` to `calculation` or `multi_part` (with one clear answer box per markable part).
     - Add symbolic equivalence checking (for example, via `sympy`) for algebraic expressions, factorisations, inequalities, and exact forms instead of raw string matching.
     - Decide how method marks (`M1`/`M2`) and `"Show that"` proofs should be handled on mobile (step-by-step scaffolded boxes, photo upload, or self-check against worked solutions rather than free-text substring matching).

4. **Expand SVG diagram coverage for Geometry, Statistics, and Probability**
   - Only ~33% of GCSE Maths questions (~80 per board) carry a diagram, compared with ~90% of Geometry and ~80% of Statistics on real papers.
   - Add diagram renderers (and update affected questions) for histograms, box plots, cumulative frequency curves, scatter graphs, tree diagrams, Venn diagrams, parallel lines with transversals, and transformation grids.

5. **Verify question provenance and mathematical accuracy**
   - Current pools are original authored questions modelled on 10 reference papers, not licensed past papers.
   - If building a question pipeline from past papers (editing numbers / isomorphic variants), add a deterministic verification step (Python/SymPy solver + independent teacher review) so every numeric answer, mark scheme, diagram label, and tier tag is checked before shipping.
   - Audit and fix any remaining missing-unit issues in Edexcel and OCR A-Level Maths pools.

## Hosting follow-up (Railway Free plan)

- Monitor the Railway **Usage** tab over 2 to 3 days. If background MongoDB heartbeats prevent sleeping and push spend above ~$0.15/day, either close idle Motor connections after inactivity or replace Railway MongoDB with SQLite on a single volume (or MongoDB Atlas free tier) so Railway runs one lightweight container well inside the $5/month free allowance.
