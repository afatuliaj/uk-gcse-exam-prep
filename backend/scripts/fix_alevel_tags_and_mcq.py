"""Two corrections to the A-Level maths pools that the authoring pass could not make.

1. AS/A2 tags. The AS/A2 boundary is DfE-prescribed and identical on all boards, but some
   older questions carry the wrong tag (e.g. Exponentials and Logarithms is entirely AS,
   yet several were tagged A2). Retag from the canonical subcategory -> tier map below.

2. Multiple choice on Edexcel and OCR. Real Edexcel and OCR A-Level papers contain ZERO
   multiple-choice questions; only AQA uses them. Convert any leftover `mcq` in an Edexcel
   or OCR A-Level file into a `calculation` (when the correct option is numeric) or a
   `short_answer` (otherwise), keeping the same stem, marks and explanation.

Usage:  python scripts/fix_alevel_tags_and_mcq.py [--apply]
Dry run by default.
"""
import glob
import json
import os
import re
import sys

POOLS = os.path.join(os.path.dirname(__file__), "..", "data", "pools")

# Subcategories that are A2 (Year 2). Everything else in an A-Level file is AS.
A2 = {
    # Algebra and Functions
    "Composite and inverse functions", "Modulus function", "Partial fractions", "Proof by contradiction",
    # Coordinate Geometry
    "Parametric to Cartesian", "Parametric differentiation",
    # Sequences and Series (AS is binomial for positive integer n only)
    "Binomial with fractional or negative index", "Arithmetic sequences", "Arithmetic series",
    "Geometric sequences", "Geometric series", "Sum to infinity", "Sigma notation",
    "Recurrence relations", "Periodic sequences", "Sequences in modelling",
    # Trigonometry
    "Radians, arc and sector", "Small angle approximations", "Reciprocal trigonometric functions",
    "Compound angle formulae", "Double angle formulae", "Harmonic form R cos(θ ± α)",
    "Inverse trigonometric functions", "Trigonometric modelling",
    # Differentiation
    "Chain rule", "Product rule", "Quotient rule", "Implicit differentiation",
    "Connected rates of change", "Differentiating exponentials and trigonometric functions",
    # Integration
    "Integration by substitution", "Integration by parts", "Integration using partial fractions",
    "Trapezium rule", "Differential equations", "Forming a differential equation",
    "Integrating exponentials and trigonometric functions",
    # Vectors
    "3D vectors", "Dividing a line in a ratio",
    # Statistics
    "Venn diagrams and set notation", "Conditional probability", "Independence",
    "Normal distribution", "Inverse normal", "Normal approximation to the binomial",
    "Hypothesis test for a normal mean", "Two-tailed test for a normal mean",
    "Correlation hypothesis test",
    # Mechanics
    "Vector kinematics", "Vector calculus kinematics", "Projectiles from ground level",
    "Projectiles from a height", "Friction on a horizontal plane", "Force applied at an angle",
    "Inclined planes", "Limiting equilibrium", "Equilibrium of coplanar forces",
    "Forces as vectors", "Moments on a uniform rod", "Non-uniform rod", "Ladder problems",
}

# Subcategories that are unambiguously AS. Anything in NEITHER set (e.g. "Solving
# trigonometric equations", which is AS when simple but A2 with multiple angles) is
# left exactly as the author tagged it, rather than forced either way.
AS_ONLY = {
    # Exponentials and Logarithms is entirely AS (only its calculus is A2)
    "Laws of logarithms", "Solving logarithmic equations", "Solving exponential equations",
    "Reduction to linear form", "Exponential growth and decay", "Interpreting model parameters",
    "Limitations of a model", "Half-life and doubling time", "Graphs of exponentials and logarithms",
    # Differentiation / Integration basics
    "Differentiating powers", "Stationary points", "Tangents and normals", "Optimisation",
    "Differentiation from first principles",
    "Indefinite integration", "Definite integrals", "Area under a curve", "Area between curves",
    # Sequences (AS is binomial for positive integer n only)
    "Binomial expansion (positive integer n)", "Binomial specific term",
    # Vectors basics
    "Magnitude of a vector", "Vector arithmetic", "Position vectors", "Distance between two points",
    "Unit vectors", "Parallel vectors and collinearity", "Geometric vector proof",
    # Statistics
    "Sampling methods", "Mean and standard deviation", "Box plots and quartiles", "Outliers",
    "Histograms and cumulative frequency", "Correlation and regression", "Binomial distribution",
    "Binomial modelling assumptions", "Discrete random variables",
    "Binomial hypothesis test one-tailed", "Binomial hypothesis test two-tailed",
    "Critical regions", "Actual significance level", "Stating hypotheses", "Contextual conclusions",
    # Mechanics
    "Constant acceleration (suvat)", "Vertical motion under gravity", "Velocity-time graphs",
    "Variable acceleration by differentiation", "Variable acceleration by integration",
    "Newton's second law", "Connected particles", "Pulley systems", "Lift problems",
}

OPTION_PREFIX = re.compile(r"^\s*[A-D]\)\s*")


def strip_option(s: str) -> str:
    return OPTION_PREFIX.sub("", str(s)).strip()


def numeric_of(s: str):
    t = strip_option(s).replace("−", "-").replace(",", "")
    m = re.search(r"-?\d+\.?\d*", t)
    return float(m.group()) if m else None


def main():
    apply = "--apply" in sys.argv
    retag = mcqfix = 0
    for path in sorted(glob.glob(os.path.join(POOLS, "mathematics_alevel_*.json"))):
        base = os.path.basename(path)
        board_is_aqa = "_aqa_" in base
        try:
            d = json.load(open(path, encoding="utf-8"))
        except Exception as e:  # noqa: BLE001 - file may be mid-write by another process
            print(f"  SKIP {base}: not readable right now ({e.__class__.__name__})")
            continue
        dirty = False
        for i, q in enumerate(d.get("questions", [])):
            # 1. AS/A2, only where the subcategory is unambiguously one tier
            sub = q.get("subcategory")
            want = "A2" if sub in A2 else ("AS" if sub in AS_ONLY else None)
            if want and q.get("difficulty") != want:
                print(f"  TAG  {base}[{i}] {sub!r}: {q.get('difficulty')} -> {want}")
                q["difficulty"] = want
                retag += 1
                dirty = True
            # 2. MCQ on Edexcel / OCR
            if not board_is_aqa and q.get("question_type") == "mcq":
                correct = q.get("correct_answer", "")
                val = numeric_of(correct)
                plain = strip_option(correct)
                if val is not None and re.fullmatch(r"-?[\d.,\s]+[a-zA-Z°²³/²\s]*", plain or ""):
                    q["question_type"] = "calculation"
                    q["numeric_answer"] = val
                    q.setdefault("tolerance", abs(val) * 0.001 if val else 0)
                else:
                    q["question_type"] = "short_answer"
                    q["accepted_answers"] = [plain]
                q["correct_answer"] = plain
                q.pop("options", None)
                print(f"  MCQ  {base}[{i}] -> {q['question_type']} (answer {plain!r})")
                mcqfix += 1
                dirty = True
        if dirty and apply:
            json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"\nretagged: {retag}   mcq converted: {mcqfix}" + ("" if apply else "   (dry run, pass --apply)"))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
