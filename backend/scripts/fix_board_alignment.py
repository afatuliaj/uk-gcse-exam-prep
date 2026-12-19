"""Correct six maths questions that are off-spec for their exam board.

Evidence for each change:
  * AQA A-Level mechanics: across seven real 7357/2 papers every moments question is a
    horizontal uniform rod or plank on supports. AQA never sets a ladder against a wall.
    -> the two ladder questions become AQA-style plank/rod problems.
  * Stratified sampling was removed from GCSE 9-1 entirely (Pearson states this outright).
    -> the two GCSE "calculate a stratified sample" questions become on-spec sampling and
       bias questions, and a stray "stratified" suggestion is dropped from a model answer.
  * OCR H240 2.01d: learners must be familiar with stratified sampling "but will not be
    required to carry them out". Edexcel and AQA DO examine the calculation, so only the
    OCR question changes, and it becomes explain/critique rather than calculate.

Usage:  python scripts/fix_board_alignment.py [--apply]
"""
import json
import os
import sys

POOLS = os.path.join(os.path.dirname(__file__), "..", "data", "pools")

AQA_PLANK = {
    "question_text": (
        "In this question use g = 9.8 m s⁻². A uniform plank PQ has length 8 m and mass 30 kg. "
        "The plank rests horizontally in equilibrium on two supports at X and Y, where PX = 1 m and QY = 3 m.\n"
        "(a) Show that the reaction force on the plank at Y is 22.5g newtons.\n"
        "(b) Hence find the reaction force on the plank at X, giving your answer in terms of g."
    ),
    "question_type": "structured",
    "correct_answer": "(a) 22.5g N; (b) 7.5g N",
    "model_answer": (
        "The plank is uniform, so its weight 30g newtons acts at the midpoint, 4 m from P. "
        "X is 1 m from P and Y is 8 − 3 = 5 m from P. Taking moments about X, the weight acts 3 m from X "
        "and Y is 4 m from X, so 4 × R(Y) = 30g × 3 = 90g, giving R(Y) = 22.5g newtons. "
        "Resolving vertically, R(X) + R(Y) = 30g, so R(X) = 30g − 22.5g = 7.5g newtons."
    ),
    "marking_points": [
        {"text": "Weight 30g acts at the midpoint, 4 m from P", "marks": 1,
         "accepted_variants": ["30g", "midpoint", "4 m from P"],
         "feedback": "The plank is uniform, so its weight acts at its centre."},
        {"text": "Takes moments about X: 4 R(Y) = 30g × 3", "marks": 1,
         "accepted_variants": ["moments about X", "4R = 90g", "30g × 3"],
         "feedback": "Take moments about one support so that its reaction does not appear."},
        {"text": "R(Y) = 22.5g newtons", "marks": 1,
         "accepted_variants": ["22.5g", "220.5"],
         "feedback": "Divide 90g by 4."},
        {"text": "Resolves vertically: R(X) + R(Y) = 30g", "marks": 1,
         "accepted_variants": ["resolve vertically", "R(X) + R(Y) = 30g"],
         "feedback": "The two reactions together support the whole weight."},
        {"text": "R(X) = 7.5g newtons", "marks": 1,
         "accepted_variants": ["7.5g", "73.5"],
         "feedback": "Subtract R(Y) from the total weight."},
    ],
    "explanation": (
        "Weight 30g acts 4 m from P. Moments about X (1 m from P), with Y 5 m from P: "
        "4 R(Y) = 30g × 3, so R(Y) = 22.5g N. Vertically R(X) = 30g − 22.5g = 7.5g N."
    ),
    "marks": 5,
    "difficulty": "A2",
    "subcategory": "Moments on a uniform rod",
}

AQA_ROD = {
    "question_text": (
        "A uniform rod AB has length 7 m and mass 4 kg. The rod rests horizontally in equilibrium on a "
        "single support at C, where AC = 2 m. A particle of mass m kg is attached to the rod at A. "
        "Find the value of m."
    ),
    "question_type": "calculation",
    "correct_answer": "3 kg",
    "numeric_answer": 3,
    "tolerance": 0,
    "unit": "kg",
    "explanation": (
        "The rod is uniform, so its weight 4g newtons acts at the midpoint, 3.5 m from A. "
        "Taking moments about C, the particle is 2 m from C and the rod's weight is 3.5 − 2 = 1.5 m from C. "
        "For equilibrium, m g × 2 = 4g × 1.5, so 2m = 6 and m = 3 kg."
    ),
    "marks": 3,
    "difficulty": "A2",
    "subcategory": "Moments on a uniform rod",
}

OCR_STRATIFIED = {
    "question_text": (
        "A college has 1250 students, of whom 500 are in Year 12 and 750 are in Year 13. "
        "The principal is deciding between a simple random sample of 50 students and a sample of 50 "
        "students stratified by year group.\n"
        "(a) Explain what is meant by a sample that is stratified by year group.\n"
        "(b) Give one advantage of the stratified sample in this situation.\n"
        "(c) Give one practical disadvantage of the stratified sample."
    ),
    "question_type": "structured",
    "correct_answer": (
        "(a) each year group appears in the sample in the same proportion as in the college; "
        "(b) it guarantees both year groups are represented in proportion, so the sample reflects the college; "
        "(c) the year group of every student must be known first, so it takes longer to organise"
    ),
    "model_answer": (
        "(a) In a stratified sample the population is split into groups, here the two year groups, and the "
        "sample contains members of each group in the same proportion as they occur in the whole college. "
        "(b) It guarantees that both year groups are represented in proportion to their size, whereas a simple "
        "random sample could by chance contain very few Year 12 students. "
        "(c) The principal must know which year group every student is in before sampling, so it takes more "
        "time and information to organise than a simple random sample."
    ),
    "marking_points": [
        {"text": "Explains proportional representation of each group", "marks": 1,
         "accepted_variants": ["same proportion", "in proportion", "proportional"],
         "feedback": "A stratified sample keeps each group's share of the sample equal to its share of the population."},
        {"text": "Advantage: both year groups certain to be represented fairly", "marks": 1,
         "accepted_variants": ["represented", "reflects the college", "not by chance", "more representative"],
         "feedback": "Think about what a simple random sample might miss."},
        {"text": "Disadvantage: needs the year group of every student, so more work", "marks": 1,
         "accepted_variants": ["takes longer", "need to know", "more information", "time consuming", "harder to organise"],
         "feedback": "Consider what extra information you must have before you can stratify."},
    ],
    "explanation": (
        "OCR expects students to understand and critique stratified sampling rather than carry it out. "
        "The key ideas are proportional representation, the guarantee that each stratum appears, and the "
        "extra information needed to organise it."
    ),
    "marks": 3,
    "difficulty": "AS",
    "subcategory": "Sampling methods",
}

AQA_GCSE_SAMPLING = {
    "question_text": (
        "A school has 1200 students. The head teacher wants to find out how students travel to school. "
        "She asks the first 30 students who arrive at the school gate one morning.\n"
        "(a) Give one reason why this sample may be biased.\n"
        "(b) Describe a better method she could use to choose a sample of 30 students."
    ),
    "question_type": "structured",
    "correct_answer": (
        "(a) students who arrive early are more likely to walk or live nearby, so the sample is not "
        "representative; (b) number every student on the school roll and use random numbers to pick 30"
    ),
    "model_answer": (
        "(a) The students who arrive first are more likely to live close to the school or to walk, so their "
        "answers will not represent students who travel further, for example by bus. "
        "(b) A better method is to list all 1200 students on the school roll, give each one a number, and use "
        "a random number generator to choose 30 of them, so every student has an equal chance of being asked."
    ),
    "marking_points": [
        {"text": "Identifies that early arrivals are not representative of all students", "marks": 1,
         "accepted_variants": ["arrive early", "live close", "walk", "not representative", "biased"],
         "feedback": "Think about what the students who arrive first have in common."},
        {"text": "Describes listing or numbering all students", "marks": 1,
         "accepted_variants": ["list", "number every student", "school roll", "all students"],
         "feedback": "A fair sample must be chosen from the whole school."},
        {"text": "Uses random numbers so every student has an equal chance", "marks": 1,
         "accepted_variants": ["random number", "randomly", "equal chance", "at random"],
         "feedback": "Say how the 30 are actually picked."},
    ],
    "explanation": (
        "Asking whoever arrives first is a form of opportunity sampling and is biased towards students who "
        "live nearby. A simple random sample from the full school roll gives every student an equal chance."
    ),
    "marks": 3,
    "difficulty": "higher",
    "subcategory": "Sampling and bias",
}

EDX_GCSE_SAMPLING = {
    "question_text": (
        "A youth club has 240 members. The manager wants a sample of 30 members to complete a survey "
        "about opening hours. She decides to use a simple random sample.\n"
        "(a) Describe how she could select a simple random sample of 30 members.\n"
        "(b) Give one advantage of using a random sample rather than asking the first 30 members to arrive."
    ),
    "question_type": "structured",
    "correct_answer": (
        "(a) number all 240 members and use random numbers to select 30, ignoring repeats; "
        "(b) every member has an equal chance of being chosen, so the sample is less likely to be biased"
    ),
    "model_answer": (
        "(a) She should list all 240 members and give each one a number from 1 to 240. She then generates "
        "random numbers in that range and selects the members with those numbers, ignoring any repeats, "
        "until she has 30 different members. "
        "(b) In a random sample every member has an equal chance of being chosen, so the sample is less "
        "likely to be biased. Asking the first 30 to arrive would over-represent members who come early."
    ),
    "marking_points": [
        {"text": "Numbers all 240 members", "marks": 1,
         "accepted_variants": ["number", "list", "1 to 240", "all members"],
         "feedback": "Start from a complete list of the population."},
        {"text": "Uses random numbers, ignoring repeats, to choose 30", "marks": 1,
         "accepted_variants": ["random number", "randomly", "ignore repeats", "generator"],
         "feedback": "Say how the members are actually selected."},
        {"text": "Advantage: equal chance for every member, so less bias", "marks": 1,
         "accepted_variants": ["equal chance", "less biased", "unbiased", "representative", "fair"],
         "feedback": "Compare with who would be picked by asking early arrivals."},
    ],
    "explanation": (
        "A simple random sample requires a full list of the population, a number for each member, and random "
        "selection so that every member is equally likely to be chosen."
    ),
    "marks": 3,
    "difficulty": "higher",
    "subcategory": "Sampling and bias",
}

# file -> {index: (replacement dict or None for a targeted text edit)}
REPLACEMENTS = [
    ("mathematics_alevel_aqa_forces_newtons_laws_and_moments.json", 32, AQA_PLANK),
    ("mathematics_alevel_aqa_forces_newtons_laws_and_moments.json", 33, AQA_ROD),
    ("mathematics_alevel_ocr_probability_and_statistical_distributions.json", 6, OCR_STRATIFIED),
    ("mathematics_gcse_aqa_statistics.json", 29, AQA_GCSE_SAMPLING),
    ("mathematics_gcse_edexcel_statistics.json", 29, EDX_GCSE_SAMPLING),
]


def main():
    apply = "--apply" in sys.argv
    for fname, idx, new in REPLACEMENTS:
        path = os.path.join(POOLS, fname)
        d = json.load(open(path, encoding="utf-8"))
        old = d["questions"][idx]
        merged = dict(new)
        merged["variation_number"] = old.get("variation_number", 1)
        print(f"{fname}[{idx}]")
        print(f"   was: {old.get('question_text','')[:72]}")
        print(f"   now: {merged['question_text'][:72]}")
        if apply:
            d["questions"][idx] = merged
            json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    # Drop the off-spec "stratified" suggestion from one GCSE Edexcel model answer.
    path = os.path.join(POOLS, "mathematics_gcse_edexcel_statistics.json")
    d = json.load(open(path, encoding="utf-8"))
    q = d["questions"][28]
    before = q.get("model_answer", "")
    after = before.replace(
        ", or by taking a stratified sample across the year groups", ""
    ).replace(" or by taking a stratified sample across the year groups", "")
    if after != before:
        print("mathematics_gcse_edexcel_statistics.json[28] model_answer: dropped stratified suggestion")
        if apply:
            q["model_answer"] = after
            json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    else:
        print("mathematics_gcse_edexcel_statistics.json[28]: no 'stratified' phrase matched, check manually")
    print("\n" + ("applied" if apply else "dry run, pass --apply"))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
