"""PDSA Week 1: Python refresher (official title). Sub-topics: gcd and primes, recursion tracing, exceptions,
classes and a linked Node. Outputs are computed by running each snippet."""
from __future__ import annotations

import random

from scripts.gen.lib import comprehension, mcq, mcq_fixed, nat
from scripts.gen.pdsa._util import Week, code_md, meta, near, run_py

W = 1
wk = Week(W)


def gcd_calls(rng, diff):
    m, n = rng.choice([(252, 105), (1071, 462), (144, 89), (360, 84), (987, 610)])
    code = f"""def gcd(m, n):
    global calls
    calls += 1
    if n == 0:
        return m
    return gcd(n, m % n)

calls = 0
g = gcd({m}, {n})
print(g, calls)"""
    g, c = run_py(code).split()
    ask = rng.choice(["g", "calls"])
    val = int(g if ask == "g" else c)
    m_ = meta(W, "python-recap", "Euclid's gcd", f"p1-gcd-{ask}", diff, trap="count the final call with n == 0" if ask == "calls" else None,
              hint="Trace (m, n) -> (n, m % n) until n is 0.", expl=f"The program prints `{g} {c}`.")
    return nat(m_, f"{code_md(code)}\n\nWhat is the {'first' if ask == 'g' else 'second'} number printed?", val)


RECS = [
    ("def f(n):\n    if n <= 1:\n        return 1\n    return f(n - 1) + f(n - 2)\n\nprint(f({k}))", (5, 9)),
    ("def f(n):\n    if n == 0:\n        return 0\n    return n % 10 + f(n // 10)\n\nprint(f({k}))", (4071, 98765)),
    ("def f(a, b):\n    if b == 0:\n        return 1\n    h = f(a, b // 2)\n    return h * h * (a if b % 2 else 1)\n\nprint(f(2, {k}))", (5, 10)),
    ("def f(s):\n    if len(s) <= 1:\n        return s\n    return f(s[1:]) + s[0]\n\nprint(len(f('x' * {k})) + {k})", (3, 7)),
    ("def f(n):\n    if n <= 0:\n        return 0\n    return n + f(n - 2)\n\nprint(f({k}))", (7, 12)),
]


def recursion(rng, diff):
    tpl, ks = wk.draw(rng, RECS)
    code = tpl.format(k=rng.randint(*ks))
    val = int(run_py(code))
    m_ = meta(W, "python-recap", "tracing recursion", "p1-recursion", diff, hint="Unfold the calls down to the base case, then combine on the way back.",
              expl=f"The program prints {val}.")
    return mcq(m_, f"What does this print?\n\n{code_md(code)}", f"`{val}`", [f"`{v}`" for v in near(val, rng)], rng)


def prime_count(rng, diff):
    lo, hi = sorted(rng.sample(range(10, 120), 2))
    val = sum(1 for k in range(lo, hi + 1) if k > 1 and all(k % d for d in range(2, int(k ** 0.5) + 1)))
    m_ = meta(W, "python-recap", "primes", "p1-primes", diff, hint="Check divisibility up to the square root.", expl=f"There are {val} primes in [{lo}, {hi}].")
    return nat(m_, f"How many prime numbers lie between {lo} and {hi} (both inclusive)?", val)


EXC = [
    """try:
    x = int("12a")
    print("A")
except ValueError:
    print("B")
else:
    print("C")
finally:
    print("D")""",
    """def f(L):
    try:
        return L[3]
    except IndexError:
        return -1
    finally:
        print("F", end=" ")

print(f([1, 2]))""",
    """try:
    d = {"a": 1}
    v = d["a"] / 0
except KeyError:
    print("K")
except ZeroDivisionError:
    print("Z")
else:
    print("E")""",
    """count = 0
for s in ["3", "x", "5", "", "7"]:
    try:
        count += int(s)
    except ValueError:
        count += 100
print(count)""",
]


def exceptions(rng, diff):
    code = wk.draw(rng, EXC)
    out = " ".join(run_py(code).split())
    pool = ["A D", "B D", "B C D", "A C D", "F -1", "-1", "F 3", "K", "Z", "E", "Z E", "115", "15", "215", "B"]
    m_ = meta(W, "python-recap", "exception handling", "p1-exceptions", diff, trap="finally always runs; else runs only when no exception was raised",
              hint="Follow which handler (if any) catches the exception, then else/finally.", expl=f"Output: `{out}`.")
    return mcq(m_, f"What does this print (output lines joined by spaces)?\n\n{code_md(code)}", f"`{out}`", [f"`{p}`" for p in rng.sample([p for p in pool if p != out], 3)], rng)


def node_list(rng, diff):
    vals = rng.sample(range(1, 30), rng.randint(4, 6))
    op = rng.choice(["sum", "len-after-pop", "last"])
    tail = {"sum": "t, s = head, 0\nwhile t:\n    s += t.val\n    t = t.next\nprint(s)",
            "len-after-pop": "head = head.next\nt, c = head, 0\nwhile t:\n    c += 1\n    t = t.next\nprint(c)",
            "last": "t = head\nwhile t.next:\n    t = t.next\nprint(t.val)"}[op]
    code = f"""class Node:
    def __init__(self, val, nxt=None):
        self.val = val
        self.next = nxt

head = None
for v in {vals}:
    head = Node(v, head)
{tail}"""
    val = int(run_py(code))
    m_ = meta(W, "python-recap", "classes and a linked Node", "p1-node", diff, trap="each new node is inserted at the FRONT, so the list is reversed",
              hint="Draw the chain of nodes after the loop.", expl=f"The program prints {val}.")
    return nat(m_, f"{code_md(code)}\n\nWhat does this print?", val)


THEORY = [
    ("A class variable is shared by all objects of the class.", True, "Instance variables belong to one object."),
    ("`finally` runs only when no exception was raised.", False, "It always runs."),
    ("Euclid's algorithm computes gcd(m, n) in O(log min(m, n)) steps.", True, "The remainder at least halves every two steps."),
    ("Defining `__str__` changes what `print(obj)` shows.", True, "print calls str()."),
    ("A recursive function without a base case always raises SyntaxError.", False, "It runs until RecursionError."),
    ("Lists are immutable in Python.", False, "Tuples are immutable; lists are not."),
]


def comp_group(rng):
    n = rng.randint(4, 7)
    code = f"""tally = 0
def walk(k):
    global tally
    tally += 1
    if k < 2:
        return k
    return walk(k - 1) + walk(k - 2)

print(walk({n}), tally)"""
    v, c = map(int, run_py(code).split())
    pm = meta(W, "python-recap", "tracing one recursive function", "p1-comp-rec", "medium", hint="Draw the call tree.", expl="Computed by running the code.")
    c1 = nat(meta(W, "python-recap", "tracing recursion", "p1-comp-rec-a", "easy", hint="Fibonacci values.", expl=f"walk({n}) = {v}."), "What is the first number printed?", v)
    c2 = nat(meta(W, "python-recap", "tracing recursion", "p1-comp-rec-b", "hard", trap="every call counts, including repeated ones", hint="Count the nodes of the call tree.",
                  expl=f"The call tree has {c} nodes."), "What is the second number printed?", c)
    c3 = mcq_fixed(meta(W, "python-recap", "cost of naive recursion", "p1-comp-rec-c", "medium", hint="How does the call count grow with n?", expl="The call count grows exponentially (like the Fibonacci numbers)."),
                   "How does the number of calls grow with n?", ["Linearly", "Quadratically", "Exponentially", "Logarithmically"], "Exponentially")
    return comprehension(pm, code_md(code), [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [gcd_calls(rng, "easy"), gcd_calls(rng, "medium"), recursion(rng, "medium"), recursion(rng, "hard"), recursion(rng, "medium"), prime_count(rng, "easy"),
             exceptions(rng, "medium"), exceptions(rng, "hard"), exceptions(rng, "medium"), node_list(rng, "medium"), node_list(rng, "hard"),
             wk.theory_pq(rng, "easy", THEORY, "python-recap", "Python facts", "p1-theory-pq")]
    return items + comp_group(rng)
