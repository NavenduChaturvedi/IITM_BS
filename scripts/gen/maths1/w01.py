"""Maths 1 Week 1: Set theory, relations and functions (official title).
Patterns: set operations and cardinalities, three-set Venn (inclusion-exclusion), counting subsets, relation properties,
counting functions (all / one-one / onto). Answers come from Python set operations and brute-force checks."""
from __future__ import annotations

import itertools
import math
import random

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.maths1._util import KNOW, Week, meta, near

W = 1
wk = Week(W)


def sset(s) -> str:
    return "\\{" + ", ".join(map(str, sorted(s))) + "\\}" if s else "\\emptyset"


def set_ops(rng, diff):
    U = set(range(1, 16))
    A, B = set(rng.sample(sorted(U), 7)), set(rng.sample(sorted(U), 6))
    kind = wk.draw(rng, ["union", "diff", "symdiff", "comp"])
    val, what, trap = {
        "union": (len(A | B), "A \\cup B", "count common elements once"),
        "diff": (len(A - B), "A \\setminus B", "A − B keeps elements of A that are not in B"),
        "symdiff": (len(A ^ B), "A \\,\\triangle\\, B", "the symmetric difference excludes the common elements"),
        "comp": (len(U - (A | B)), "(A \\cup B)^c", "complement is taken inside the universal set U"),
    }[kind]
    m_ = meta(W, "sets-venn", "set operations", "m1-set-ops", diff, trap=trap, hint="List the elements, then count.",
              expl=f"$A \\cup B = {sset(A | B)}$, $A \\cap B = {sset(A & B)}$; the count is {val}.")
    return nat(m_, f"Let $U = \\{{1, 2, \\ldots, 15\\}}$, $A = {sset(A)}$ and $B = {sset(B)}$. Find $|{what}|$.", val)


def venn3(rng, diff):
    """Survey counts -> inclusion-exclusion."""
    while True:
        only = [rng.randint(3, 20) for _ in range(3)]
        two = [rng.randint(1, 9) for _ in range(3)]  # AB only, AC only, BC only
        all3 = rng.randint(1, 6)
        none = rng.randint(0, 15)
        a, b, c = only[0] + two[0] + two[1] + all3, only[1] + two[0] + two[2] + all3, only[2] + two[1] + two[2] + all3
        ab, ac, bc = two[0] + all3, two[1] + all3, two[2] + all3
        total = sum(only) + sum(two) + all3 + none
        if total <= 120:
            break
    ask = rng.choice(["none", "exactly-one", "exactly-two"])
    val = {"none": none, "exactly-one": sum(only), "exactly-two": sum(two)}[ask]
    q = {"none": "How many students like none of the three?", "exactly-one": "How many students like exactly one of the three?",
         "exactly-two": "How many students like exactly two of the three?"}[ask]
    m_ = meta(W, "sets-venn", "three-set Venn diagram", "m1-venn-3", diff,
              trap="the pairwise counts already include the students who like all three" if ask != "none" else "|A ∪ B ∪ C| = sum of singles − sum of pairs + triple",
              hint="Fill the Venn diagram from the centre outwards.",
              expl=f"Only one: {only}; exactly two: {two}; all three: {all3}; none: {none}. Answer {val}.")
    return nat(m_, f"In a survey of {total} students, {a} like cricket, {b} like football and {c} like hockey; {ab} like cricket and football, "
                   f"{ac} like cricket and hockey, {bc} like football and hockey, and {all3} like all three. {q}", val)


def set_count(rng, diff):
    kind = wk.draw(rng, ["subsets", "proper", "k-subsets", "power-product"])
    if kind == "subsets":
        n = rng.randint(4, 8)
        val, q, why = 2 ** n, f"How many subsets does a set with {n} elements have?", f"$2^{{{n}}} = {2 ** n}$."
    elif kind == "proper":
        n = rng.randint(4, 7)
        val, q, why = 2 ** n - 1, f"How many proper subsets does a set with {n} elements have?", f"$2^{{{n}}} - 1$ (every subset except the set itself)."
    elif kind == "k-subsets":
        n, k = rng.randint(6, 9), rng.randint(2, 4)
        val, q, why = math.comb(n, k), f"How many subsets with exactly {k} elements does a set with {n} elements have?", f"$\\binom{{{n}}}{{{k}}} = {math.comb(n, k)}$."
    else:
        a, b = rng.randint(2, 3), rng.randint(2, 3)
        val, q, why = 2 ** (a * b), f"If $|A| = {a}$ and $|B| = {b}$, how many elements does the power set of $A \\times B$ have?", f"$|A \\times B| = {a * b}$, so $2^{{{a * b}}} = {2 ** (a * b)}$."
    m_ = meta(W, "sets-venn", "counting subsets", "m1-set-count", diff, trap="a proper subset excludes the set itself" if kind == "proper" else None,
              hint="Each element is either in or out of a subset.", expl=why)
    return nat(m_, q, val)


PROPS = ["reflexive", "symmetric", "transitive", "antisymmetric"]


def props(R, S):
    return {
        "reflexive": all((a, a) in R for a in S),
        "symmetric": all((b, a) in R for a, b in R),
        "transitive": all((a, d) in R for a, b in R for c, d in R if b == c),
        "antisymmetric": all(not ((b, a) in R and a != b) for a, b in R),
    }


def relation_props(rng, diff):
    S = [1, 2, 3, 4]
    for _ in range(500):
        base = {(a, a) for a in S if rng.random() < 0.75}
        extra = set(rng.sample([(a, b) for a in S for b in S if a != b], rng.randint(1, 4)))
        if rng.random() < 0.4:
            extra |= {(b, a) for a, b in extra}
        R = base | extra
        p = props(R, S)
        if 1 <= sum(p.values()) <= 3:
            break
    rs = ", ".join(f"({a}, {b})" for a, b in sorted(R))
    m_ = meta(W, "relations-functions", "properties of a relation", "m1-relation-props", diff,
              trap="reflexive needs (a, a) for EVERY element of the set, not just some",
              hint="Check each definition pair by pair.", expl="; ".join(f"{k}: {'yes' if v else 'no'}" for k, v in p.items()) + ".")
    return msq(m_, f"On $S = \\{{1, 2, 3, 4\\}}$, let $R = \\{{{rs}\\}}$. Select all properties that $R$ has.", [(k.capitalize(), p[k]) for k in PROPS], rng, keep_order=True)


def surjections(m, n):
    return sum((-1) ** k * math.comb(n, k) * (n - k) ** m for k in range(n + 1))


def function_count(rng, diff):
    kind = wk.draw(rng, ["all", "one-one", "onto"])
    if kind == "all":
        m, n = rng.randint(2, 4), rng.randint(2, 4)
        val, why = n ** m, f"Each of the {m} elements has {n} choices: ${n}^{{{m}}} = {n ** m}$."
    elif kind == "one-one":
        m, n = rng.randint(2, 3), rng.randint(4, 6)
        val, why = math.perm(n, m), f"$\\frac{{{n}!}}{{{n - m}!}} = {math.perm(n, m)}$."
    else:
        m, n = rng.randint(4, 5), rng.randint(2, 3)
        val, why = surjections(m, n), f"Inclusion-exclusion: $\\sum_k (-1)^k \\binom{{{n}}}{{k}} ({n}-k)^{{{m}}} = {surjections(m, n)}$."
    word = {"all": "functions", "one-one": "one-one (injective) functions", "onto": "onto (surjective) functions"}[kind]
    m_ = meta(W, "relations-functions", "counting functions", "m1-function-count", diff,
              trap="onto functions: subtract the ones that miss some element of the codomain" if kind == "onto" else None,
              hint="Count choices for each element of the domain.", expl=why)
    return nat(m_, f"How many {word} are there from a set with {m} elements to a set with {n} elements?", val)


def number_types(rng, diff):
    pool = [("$\\sqrt{49}$", True), ("$\\sqrt{50}$", False), ("$0.\\overline{36}$", True), ("$\\pi$", False), ("$-\\frac{7}{3}$", True),
            ("$\\sqrt{2} \\cdot \\sqrt{8}$", True), ("$1 + \\sqrt{3}$", False), ("$\\frac{22}{7}$", True), ("$\\sqrt[3]{27}$", True), ("$e$", False)]
    opts = rng.sample(pool, 5)
    while not (any(o[1] for o in opts) and any(not o[1] for o in opts)):
        opts = rng.sample(pool, 5)
    m_ = meta(W, "sets-venn", "number systems", "m1-number-types", diff, trap="a recurring decimal is rational; √2·√8 = 4",
              hint="Rational = p/q with integers p, q (q ≠ 0).", expl="Rational: " + ", ".join(t for t, r in opts if r) + ".")
    return msq(m_, "Select all rational numbers.", opts, rng)


THEORY = [
    ("Every equivalence relation is reflexive, symmetric and transitive.", True, "That is the definition."),
    ("The empty set is a subset of every set.", True, "It has no element that could fail."),
    ("A function from A to B can map one element of A to two elements of B.", False, "Each input has exactly one output."),
    ("If |A| = 3 and |B| = 2, there is a one-one function from A to B.", False, "Pigeonhole: 3 inputs, 2 outputs."),
    ("$A \\cap (B \\cup C) = (A \\cap B) \\cup (A \\cap C)$ for all sets.", True, "Distributive law."),
    ("$(A \\cup B)^c = A^c \\cup B^c$ for all sets.", False, "De Morgan: $(A \\cup B)^c = A^c \\cap B^c$."),
]


def comp_group(rng):
    only = [rng.randint(4, 15) for _ in range(3)]
    two = [rng.randint(2, 8) for _ in range(3)]
    all3 = rng.randint(1, 5)
    a, b, c = only[0] + two[0] + two[1] + all3, only[1] + two[0] + two[2] + all3, only[2] + two[1] + two[2] + all3
    ab, ac, bc = two[0] + all3, two[1] + all3, two[2] + all3
    union = sum(only) + sum(two) + all3
    pm = meta(W, "sets-venn", "one Venn diagram, three questions", "m1-comp-venn", "medium", hint="Start from the centre region.", expl="Filled Venn diagram.")
    shared = f"Sets $P$, $Q$, $R$ have $|P| = {a}$, $|Q| = {b}$, $|R| = {c}$, $|P \\cap Q| = {ab}$, $|P \\cap R| = {ac}$, $|Q \\cap R| = {bc}$ and $|P \\cap Q \\cap R| = {all3}$."
    c1 = nat(meta(W, "sets-venn", "inclusion-exclusion", "m1-comp-venn-a", "medium", trap="add back the triple intersection", hint="Inclusion-exclusion.",
                  expl=f"{a}+{b}+{c}−{ab}−{ac}−{bc}+{all3} = {union}."), "Find $|P \\cup Q \\cup R|$.", union)
    c2 = nat(meta(W, "sets-venn", "exactly one set", "m1-comp-venn-b", "medium", hint="Only-P + only-Q + only-R.", expl=f"{only[0]}+{only[1]}+{only[2]} = {sum(only)}."),
             "How many elements are in exactly one of the three sets?", sum(only))
    c3 = nat(meta(W, "sets-venn", "set difference", "m1-comp-venn-c", "easy", hint="Elements of P that are in neither Q nor R.", expl=f"Only P: {only[0]}."),
             "Find $|P \\setminus (Q \\cup R)|$.", only[0])
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [set_ops(rng, "easy"), set_ops(rng, "medium"), venn3(rng, "medium"), venn3(rng, "hard"), set_count(rng, "easy"), set_count(rng, "medium"),
             relation_props(rng, "medium"), relation_props(rng, "hard"), function_count(rng, "medium"), function_count(rng, "hard"), number_types(rng, "easy"),
             wk.theory_pq(rng, "easy", THEORY, "sets-venn", "set and function facts", "m1-theory-pq")]
    return items + comp_group(rng)
