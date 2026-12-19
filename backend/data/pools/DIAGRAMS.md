# Diagram spec vocabulary — adding figures to maths questions

Add a figure ONLY to questions that describe a shape, geometric figure, or coordinate scenario
(rectangles, squares, triangles, circles, cuboids, angles, coordinate points/lines/graphs). LEAVE
pure number, algebra, statistics, probability and worded questions WITHOUT a diagram.

To add a figure, put two fields on the question object:
```json
"diagram_kind": "<type>",
"diagram_spec": { "type": "<type>", "params": { ... } }
```
Figures are **not to scale** — reference figures using the question's given values as labels.

## Supported types (use ONLY these; anything else will not render)

**rectangle** — rectangle/square with labelled sides.
`{ "type": "rectangle", "params": { "width": 14, "height": 8, "unit": "cm" } }`

**right_triangle** — right-angled triangle (Pythagoras, trig, area). Right angle at bottom-left; `base` = bottom leg, `height` = left leg, `hyp` = hypotenuse, `angle` = acute angle at the bottom-right vertex. Include only the values the question gives; any value may be a number or `"?"` for the unknown being found.
`{ "type": "right_triangle", "params": { "base": 5, "height": 12, "hyp": "?", "unit": "cm" } }` (Pythagoras)
`{ "type": "right_triangle", "params": { "hyp": 12, "height": "?", "angle": 30, "unit": "cm" } }` (find a side by trig)
`{ "type": "right_triangle", "params": { "height": 8, "hyp": 17, "angle": "?", "unit": "cm" } }` (find an angle)
(back-compat: `"unknown": "hypotenuse"` still marks the hypotenuse `?`.)

**triangle** — general (non-right) triangle for sine/cosine rule or angle work. Label sides and/or the angle at each vertex.
`{ "type": "triangle", "params": { "unit": "cm", "labels": { "ab": 7, "ac": 9, "bc": "?" }, "angle": 40 } }`
(ab = bottom side A→B, ac = left side A→C, bc = right side B→C; any label a number or "?". `angle` = angle at vertex A.)
For angle-only figures (e.g. two angles given, find the third) use `angles` instead: `{ "type": "triangle", "params": { "angles": { "a": 40, "b": 65, "c": "?" } } }` (a = bottom-left, b = bottom-right, c = top; number or "?").

**circle** — circle with radius shown.
`{ "type": "circle", "params": { "radius": 5, "unit": "cm", "show": "radius" } }`

**cuboid** — 3D cuboid (volume, surface area).
`{ "type": "cuboid", "params": { "width": 4, "height": 5, "depth": 8, "unit": "cm" } }`

**sector** — a sector of a circle (arc length, sector area, radians). `unknown:true` labels the angle θ.
`{ "type": "sector", "params": { "radius": 6, "angle": 60, "unit": "cm" } }`
(angle in degrees, 10–330; for a radians question convert to degrees for the figure only.)

**polygon** — a regular polygon (interior/exterior angles). Optional `side` label.
`{ "type": "polygon", "params": { "sides": 6, "side": 8, "unit": "cm" } }`
(sides 3–12; omit `side` if no side length is given.)

**coordinate_grid** — grid with points and/or line segments. Auto-fits its range to the coordinates you give (all four quadrants; negative and large values are fine). Give at least one point or line.
`{ "type": "coordinate_grid", "params": { "points": [ {"x":-2,"y":1,"label":"A"}, {"x":5,"y":6,"label":"B"} ], "lines": [ {"from":[-2,1],"to":[5,6]} ] } }`
(`size` is ignored/optional; the grid draws the axes and scales itself. Coordinates within ±100. Use for distance/midpoint/gradient/vector questions, plotting the given points and the segment between them.)

**angle** — a single angle between two rays. `unknown:true` labels it x instead of the value.
`{ "type": "angle", "params": { "degrees": 130, "unknown": true } }`

## Statistics and probability types (Maths)

Real papers print a figure on about 80 per cent of Statistics questions and 50 per cent of
Probability questions, so use these heavily in those topics.

**bar_chart** — categories with frequencies. Axes, gridlines and y-numbers are drawn for you.
`{ "type": "bar_chart", "params": { "categories": ["Walk","Bus","Car"], "values": [7,5,8], "x_label": "Method of travel", "y_label": "Frequency" } }`

**pie_chart** — sectors sized by value, with a legend. Angles are computed for you.
`{ "type": "pie_chart", "params": { "categories": ["Perch","Bream","Carp"], "values": [10,23,39] } }`

**histogram** — unequal class widths. Give raw frequencies; **frequency density is computed for you**.
`{ "type": "histogram", "params": { "bars": [ {"from":0,"to":10,"frequency":20}, {"from":10,"to":30,"frequency":70} ], "x_label": "Time (minutes)" } }`

**cumulative_frequency** — plots (upper class boundary, cumulative frequency) points and joins them.
`{ "type": "cumulative_frequency", "params": { "points": [[50,10],[100,25],[150,50]], "x_label": "Profit (£)" } }`

**box_plot** — one plot, or two for a comparison question. Give the five-figure summary.
`{ "type": "box_plot", "params": { "plots": [ {"label":"Group A","min":4,"lq":10,"median":14,"uq":19,"max":30}, {"label":"Group B","min":6,"lq":12,"median":17,"uq":21,"max":28} ], "x_label": "Time (minutes)" } }`
(A single plot may instead use flat params: `{"min":..,"lq":..,"median":..,"uq":..,"max":..}`.)

**scatter** — bivariate points, optional least-squares line of best fit (computed for you).
`{ "type": "scatter", "params": { "points": [[2,14],[3,18],[5,26]], "line_of_best_fit": true, "x_label": "Revision time (hours)", "y_label": "Score" } }`

**stem_leaf** — stem and leaf with a key. **Not for OCR** (OCR excludes stem and leaf).
`{ "type": "stem_leaf", "params": { "rows": [ {"stem":1,"leaves":[5,7,8]}, {"stem":2,"leaves":[0,2,4]} ], "key": "1 | 5 means 15 cm" } }`

**two_way_table** — a table grid. Use `null` for a cell the student must fill in.
`{ "type": "two_way_table", "params": { "corner": "", "col_headers": ["Walk","Bus","Total"], "row_headers": ["Boys","Girls","Total"], "cells": [[12,null,30],[15,18,33],[27,36,63]] } }`

**tree_diagram** — two-stage probability tree. `second` holds one list per first-stage branch, so
conditional (without replacement) trees work.
`{ "type": "tree_diagram", "params": { "first": [ {"label":"W","p":0.3}, {"label":"L","p":0.7} ], "second": [ [ {"label":"W","p":0.35}, {"label":"L","p":0.65} ], [ {"label":"W","p":0.35}, {"label":"L","p":0.65} ] ] } }`
Leave a `p` out entirely to print a blank branch for the student to complete.

**frequency_tree** — same shape carrying counts instead of probabilities. Use `n`, and `total` for the root.
`{ "type": "frequency_tree", "params": { "total": 72, "first": [ {"label":"Adults","n":32}, {"label":"Children","n":40} ], "second": [ [ {"label":"Pass","n":20}, {"label":"Fail","n":12} ], [ {"label":"Pass","n":34}, {"label":"Fail","n":6} ] ] } }`

**venn** — 2 or 3 sets. Region keys are the set letters joined, plus `none` for outside.
`{ "type": "venn", "params": { "sets": ["F","S"], "regions": { "F": 31, "S": 36, "FS": 24, "none": 4 } } }`
Three sets use keys like `"A"`, `"AB"`, `"ABC"`, `"none"`.
**For OCR, phrase the question in words** ("how many study both") and never use ∩, ∪ or A′ in the stem.

### Answer-leak rule for these types
If the question asks the student to *complete* a diagram or read off a value, leave that value out
rather than printing it: omit a `p` on a tree branch, use `null` in a `two_way_table` cell, or omit
a Venn region. Never print the quantity the question asks for.

## Science types (Physics, Chemistry, Biology)

Only add these where a real exam paper would print a figure. Pure calculation and recall
questions ("calculate the de Broglie wavelength", "state the unit of power") get NO diagram.

**punnett** — genetics cross, 2×2 offspring grid (Biology). Alleles are single letters, uppercase = dominant.
`{ "type": "punnett", "params": { "parent1": "Tt", "parent2": "Tt", "blank": true } }`
Use for any monohybrid cross ("two heterozygous tall plants are crossed", "Bb × bb"). Give only the two parent
genotypes exactly as the question states them; the grid works out the gametes and fills itself in.
**Dihybrid crosses** work too: pass 4-letter genotypes (`"parent1": "RrYy", "parent2": "RrYy"`) and it draws the
full 4×4 grid with gamete headers (RY, Ry, rY, ry).
**Set `"blank": true` whenever the question asks for the offspring genotypes, the ratio, or a probability** —
it then prints an empty grid with just the parent alleles, exactly as a real paper does ("complete the Punnett
square"). A filled grid would hand the student the answer. Only omit `blank` when the cross itself is given
and the question asks about something else entirely.

**reaction_profile** — energy level diagram (Chemistry). `type` is the only required param.
`{ "type": "reaction_profile", "params": { "type": "exothermic", "activation_energy": "50 kJ/mol", "enthalpy_change": "-92 kJ/mol" } }`
(`type`: "exothermic" (products lower) or "endothermic" (products higher). `activation_energy`/`enthalpy_change`
are optional label strings — include the units. `reactants`/`products` optionally rename the two labels,
e.g. "N₂ + 3H₂" and "2NH₃".) Use for activation energy, enthalpy change, catalyst and exo/endo questions.

**line_graph** — labelled axes with one curve. Covers most science graph questions.
`{ "type": "line_graph", "params": { "curve": "decay", "x_label": "Time (hours)", "y_label": "Activity (Bq)", "half_life_marks": true } }`
`curve` must be one of:
- `decay` — radioactive decay / half-life, cooling, reactant used up
- `rise` — rise to a plateau: volume of gas produced, product formed over time
- `peak` — a curve that peaks then falls: enzyme rate vs temperature or pH
- `s_curve` — sigmoid: population growth, titration curve
- `linear` — directly proportional (e.g. Hooke's law, current vs p.d. for a resistor)
Always set `x_label`/`y_label` with the quantity AND unit from the question. `half_life_marks: true` adds
dashed half-life guide lines (decay curves only).

**maxwell_boltzmann** — Maxwell-Boltzmann energy distribution (A-Level Chemistry kinetics). All params optional.
`{ "type": "maxwell_boltzmann", "params": { "curves": 2, "show_ea": true } }`
(`curves`: 2 draws a second, higher-temperature curve (lower, broader, shifted right, equal area) for
"explain the effect of temperature on rate" questions; 1 draws a single curve. `show_ea` adds the dashed
activation-energy line. `ea_label`, `low_label`, `high_label`, `x_label`, `y_label` override the text.)

**circuit** — circuit diagram (Physics).
`{ "type": "circuit", "params": { "arrangement": "series", "emf": "6.0 V", "components": [ {"type":"resistor","label":"2.5 Ω"}, {"type":"ammeter"} ] } }`
(`arrangement`: "series" or "parallel". `emf` labels the cell. `components`: up to 3, each `type` one of
resistor, lamp, ammeter, voltmeter, cell, switch, with an optional `label` such as a resistance or reading.
In "parallel" the first two components go on the two branches and a third goes in the main line.)

## Rules
- **A figure must never give away the answer.** If the question asks the student to determine the very thing the
  diagram would label, either use the type's blank/unknown mode (`"blank": true`, `"?"`, `"unknown": true`) or add
  no diagram at all. Examples: don't label a profile "exothermic" when the question asks whether it is exothermic
  or endothermic; don't fill in a Punnett square when the question asks for the offspring ratio; mark an unknown
  side or angle `"?"` rather than printing its value.
- Match the figure's numbers to the question's given values (e.g. a "14 cm by 8 cm rectangle" → width 14, height 8).
- If the answer is a side/angle, mark it `"?"` (triangle/right_triangle `unknown`) or `unknown:true` (angle).
- Do not invent diagrams for questions that don't describe a figure.
- Keep the question's other fields unchanged; only add `diagram_kind` + `diagram_spec`.
