"""Question generators — pure Python, no API, no LLM.

Each generator takes a random.Random and returns a question dict (same shape as an authored
pool question). At setup we expand each generator into several fresh variations and store them
like any other question, so grading, mastery and the practice flow are unchanged. Re-running
setup reshuffles the numbers.

Registry key: (subject, year_group, exam_board, topic).
"""
import math
import random
from typing import Callable, Dict, List, Tuple

Gen = Callable[[random.Random], dict]


def _mcq(rng, question_text, correct, distractors, subcategory, difficulty="foundation", marks=1, explanation=""):
    opts = [correct] + list(distractors)
    order = list(range(4))
    rng.shuffle(order)
    letters = "ABCD"
    labeled = [f"{letters[i]}) {opts[order[i]]}" for i in range(4)]
    return {
        "question_text": question_text,
        "question_type": "mcq",
        "options": labeled,
        "correct_answer": labeled[order.index(0)],
        "subcategory": subcategory,
        "difficulty": difficulty,
        "marks": marks,
        "explanation": explanation,
    }


def _calc(question_text, numeric_answer, subcategory, unit=None, tolerance=0, marks=2,
          difficulty="foundation", explanation="", correct_answer=None):
    if correct_answer:
        disp = correct_answer
    elif unit == "£":
        disp = f"£{numeric_answer:g}"
    elif unit:
        disp = f"{numeric_answer:g} {unit}"
    else:
        disp = f"{numeric_answer:g}"
    q = {
        "question_text": question_text,
        "question_type": "calculation",
        "numeric_answer": numeric_answer,
        "tolerance": tolerance,
        "correct_answer": disp,
        "subcategory": subcategory,
        "difficulty": difficulty,
        "marks": marks,
        "explanation": explanation,
    }
    if unit:
        q["unit"] = unit
    return q


# ---------------- Number ----------------
def g_rounding(rng):
    x = round(rng.uniform(2, 89) + rng.choice([0.1482, 0.7513, 0.3846, 0.6295, 0.0517]), 4)
    dp = rng.choice([1, 2, 3])
    ans = round(x, dp)
    return _calc(f"Round {x} to {dp} decimal place{'s' if dp > 1 else ''}.", ans, "Rounding",
                 marks=1, explanation=f"{x} to {dp} d.p. is {ans:g}.")


def g_percent_of(rng):
    pct = rng.choice([5, 10, 15, 20, 25, 30, 40, 60, 75])
    amt = rng.choice([40, 60, 80, 120, 150, 200, 240, 360])
    ans = round(amt * pct / 100, 2)
    return _calc(f"Work out {pct}% of £{amt}.", ans, "Percentages", unit="£", marks=2,
                 explanation=f"{pct}% of {amt} = {ans:g}.")


def g_percent_change(rng):
    amt = rng.choice([80, 120, 150, 200, 250, 90, 140])
    pct = rng.choice([10, 15, 20, 25, 30])
    inc = rng.choice([True, False])
    ans = round(amt * (1 + pct / 100 if inc else 1 - pct / 100), 2)
    verb = "increased" if inc else "reduced"
    return _calc(f"A £{amt} item is {verb} by {pct}%. Work out the new price.", ans, "Percentages",
                 unit="£", marks=2, difficulty="higher",
                 explanation=f"{amt} {'x' if inc else '−'} {pct}% = £{ans:g}.")


def g_indices(rng):
    base = rng.choice([2, 3, 4, 5, 6, 10])
    exp = rng.choice([2, 3, 4])
    ans = base ** exp
    return _calc(f"Work out the value of {base}^{exp}.", ans, "Indices", marks=1,
                 explanation=f"{base}^{exp} = {ans}.")


def g_hcf(rng):
    a = rng.choice([12, 18, 24, 36, 48, 60])
    b = rng.choice([16, 20, 30, 40, 45, 54])
    return _calc(f"Find the highest common factor (HCF) of {a} and {b}.", math.gcd(a, b),
                 "Factors and multiples", marks=2, explanation=f"HCF of {a} and {b} is {math.gcd(a, b)}.")


def g_lcm(rng):
    a = rng.choice([4, 6, 8, 9, 12])
    b = rng.choice([5, 6, 10, 15, 14])
    ans = a * b // math.gcd(a, b)
    return _calc(f"Find the lowest common multiple (LCM) of {a} and {b}.", ans,
                 "Factors and multiples", marks=2, explanation=f"LCM of {a} and {b} is {ans}.")


def g_negatives(rng):
    a = rng.randint(-12, -2)
    b = rng.randint(3, 15)
    return _calc(f"Work out {a} + {b}.", a + b, "Negative numbers", marks=1,
                 explanation=f"{a} + {b} = {a + b}.")


def g_standard_form(rng):
    exp = rng.choice([3, 4, 5, 6])
    mant = rng.choice([15, 25, 32, 45, 48, 63, 72, 84]) / 10
    n = int(round(mant * 10 ** exp))
    correct = f"{mant:g} × 10^{exp}"
    distractors = [f"{mant:g} × 10^{exp + 1}", f"{mant:g} × 10^{exp - 1}", f"{mant * 10:g} × 10^{exp - 1}"]
    return _mcq(rng, f"Which of these is {n:,} written in standard form?", correct, distractors,
                "Standard form", difficulty="higher", marks=1, explanation=f"{n:,} = {mant:g} × 10^{exp}.")


# ---------------- Algebra ----------------
def g_solve_linear(rng):
    a = rng.choice([2, 3, 4, 5])
    x = rng.randint(2, 9)
    b = rng.randint(1, 12)
    return _calc(f"Solve {a}x + {b} = {a * x + b}.", x, "Solving equations", marks=2,
                 explanation=f"{a}x = {a * x}, so x = {x}.")


def g_substitute(rng):
    a = rng.choice([2, 3, 4, 5])
    b = rng.randint(1, 9)
    x = rng.randint(2, 8)
    return _calc(f"Find the value of {a}x + {b} when x = {x}.", a * x + b, "Substitution", marks=2,
                 explanation=f"{a}×{x} + {b} = {a * x + b}.")


def g_nth_term(rng):
    a = rng.choice([2, 3, 4, 5, 6])
    b = rng.randint(1, 7)
    n = rng.choice([8, 10, 12, 15, 20])
    return _calc(f"The nth term of a sequence is {a}n + {b}. Find the {n}th term.", a * n + b,
                 "Sequences", marks=2, explanation=f"{a}×{n} + {b} = {a * n + b}.")


def g_formula(rng):
    u = rng.randint(2, 10)
    acc = rng.randint(2, 6)
    t = rng.randint(2, 6)
    return _calc(f"Using v = u + at, find v when u = {u}, a = {acc} and t = {t}.", u + acc * t,
                 "Formulae", unit="m/s", marks=2, explanation=f"{u} + {acc}×{t} = {u + acc * t} m/s.")


# ---------------- Ratio, Proportion and Rates of Change ----------------
def g_share_ratio(rng):
    p, q = rng.choice([(2, 3), (1, 4), (3, 5), (2, 7), (3, 7), (1, 3), (4, 5)])
    part = rng.choice([10, 15, 20, 25, 30, 40])
    total = (p + q) * part
    ans = part * max(p, q)
    return _calc(f"Share £{total} in the ratio {p}:{q}. How much is the larger share?", ans,
                 "Ratio", unit="£", marks=2,
                 explanation=f"{p + q} parts of £{part}; larger share = {max(p, q)} × {part} = £{ans}.")


def g_unit_price(rng):
    n = rng.choice([4, 5, 6])
    unit = rng.choice([0.4, 0.5, 0.6, 0.8])
    m = rng.choice([7, 8, 9, 10, 12])
    return _calc(f"{n} pens cost £{n * unit:g}. Work out the cost of {m} pens.", round(m * unit, 2),
                 "Proportion", unit="£", marks=2, explanation=f"One pen = £{unit:g}, so {m} pens = £{m * unit:g}.")


def g_speed(rng):
    speed = rng.choice([30, 40, 45, 50, 60, 75])
    t = rng.choice([2, 3, 4])
    d = speed * t
    return _calc(f"A car travels {d} km in {t} hours. Work out its average speed.", speed,
                 "Rates of change", unit="km/h", marks=2, explanation=f"{d} ÷ {t} = {speed} km/h.")


def g_proportion_time(rng):
    workers1 = rng.choice([2, 3, 4])
    days = rng.choice([12, 18, 24, 36])
    workers2 = workers1 * rng.choice([2, 3])
    ans = round(workers1 * days / workers2, 2)
    return _calc(
        f"{workers1} workers build a wall in {days} days. Assuming the same rate, how long would "
        f"{workers2} workers take?", ans, "Proportion", unit="days", marks=2, difficulty="higher",
        explanation=f"{workers1}×{days} ÷ {workers2} = {ans:g} days.")


# ---------------- Statistics ----------------
def _dataset(rng, n=5, lo=1, hi=20):
    return [rng.randint(lo, hi) for _ in range(n)]


def g_mean(rng):
    data = _dataset(rng)
    ans = round(sum(data) / len(data), 2)
    return _calc(f"Find the mean of: {', '.join(map(str, data))}.", ans, "Mean", marks=2,
                 explanation=f"Sum {sum(data)} ÷ {len(data)} = {ans:g}.")


def g_median(rng):
    data = _dataset(rng)
    ans = sorted(data)[len(data) // 2]
    return _calc(f"Find the median of: {', '.join(map(str, data))}.", ans, "Median", marks=2,
                 explanation=f"Ordered middle value is {ans}.")


def g_range(rng):
    data = _dataset(rng)
    ans = max(data) - min(data)
    return _calc(f"Find the range of: {', '.join(map(str, data))}.", ans, "Range", marks=1,
                 explanation=f"{max(data)} − {min(data)} = {ans}.")


# ---------------- Probability ----------------
def g_prob_single(rng):
    r = rng.randint(2, 6)
    b = rng.randint(2, 6)
    ans = round(r / (r + b), 2)
    return _calc(
        f"A bag contains {r} red and {b} blue counters. One is taken at random. "
        f"Work out the probability it is red, as a decimal.", ans, "Single events", marks=2,
        explanation=f"{r} ÷ {r + b} = {ans:g}.")


def g_prob_complement(rng):
    p = rng.choice([0.2, 0.25, 0.3, 0.4, 0.35, 0.15])
    return _calc(f"The probability it rains is {p:g}. Work out the probability it does not rain.",
                 round(1 - p, 2), "Complementary events", marks=1, explanation=f"1 − {p:g} = {1 - p:g}.")


def g_prob_spinner(rng):
    n = rng.choice([6, 8, 10])
    evens = n // 2
    ans = round(evens / n, 2)
    return _calc(
        f"A fair spinner has {n} equal sections numbered 1 to {n}. Work out the probability of "
        f"landing on an even number, as a decimal.", ans, "Equally likely outcomes", marks=2,
        explanation=f"{evens} even out of {n} = {ans:g}.")


TOPIC_GENERATORS: Dict[Tuple[str, str, str, str], List[Gen]] = {
    ("Mathematics", "GCSE", "AQA", "Number"): [
        g_rounding, g_percent_of, g_percent_change, g_indices, g_hcf, g_lcm, g_negatives, g_standard_form,
    ],
    ("Mathematics", "GCSE", "AQA", "Algebra"): [g_solve_linear, g_substitute, g_nth_term, g_formula],
    ("Mathematics", "GCSE", "AQA", "Ratio, Proportion and Rates of Change"): [
        g_share_ratio, g_unit_price, g_speed, g_proportion_time,
    ],
    ("Mathematics", "GCSE", "AQA", "Statistics"): [g_mean, g_median, g_range],
    ("Mathematics", "GCSE", "AQA", "Probability"): [g_prob_single, g_prob_complement, g_prob_spinner],
}


def generate_for_topic(key: Tuple[str, str, str, str], per: int, rng: random.Random) -> List[dict]:
    """Generate `per` fresh variations of each subtopic generator for a topic."""
    out: List[dict] = []
    for gen in TOPIC_GENERATORS.get(key, []):
        for _ in range(per):
            out.append(gen(rng))
    return out
