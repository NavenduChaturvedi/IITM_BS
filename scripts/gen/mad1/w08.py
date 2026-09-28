"""MAD I Week 8: Application frontend (official title).

Derived sub-topics: JavaScript basics in the browser (types, equality, scope, array methods, closures) | the event
loop (sync code, promises, timers) | DOM selection and events | calling APIs with fetch.
Every JavaScript output is computed by running the snippet in Node.js (same language semantics as the browser for
this code); DOM selector counts are computed with a CSS selector engine.
"""
from __future__ import annotations

import random
import subprocess

from bs4 import BeautifulSoup

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.mad1._util import KNOW, Week, meta

W = 8
wk = Week(W)


def node(js: str) -> str:
    r = subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=20)
    if r.returncode:
        raise RuntimeError(r.stderr)
    return r.stdout.strip()


def code(t: str, lang: str = "javascript") -> str:
    return f"```{lang}\n{t}\n```"


SNIPPETS = [
    ('console.log(1 + "2" + 3);', "string concatenation", "once a string appears, + concatenates"),
    ('console.log("5" * "2" + 1);', "type coercion", "* converts strings to numbers"),
    ('console.log(0 == "0", 0 === "0");', "== vs ===", "=== also compares types"),
    ('console.log(typeof null, typeof []);', "typeof", "typeof null is 'object'"),
    ('let a = [3, 1, 10, 2];\na.sort();\nconsole.log(a.join(","));', "default sort", "default sort compares as strings"),
    ('const xs = [1, 2, 3, 4, 5];\nconsole.log(xs.filter(x => x % 2).map(x => x * x).reduce((s, x) => s + x, 0));', "array methods", None),
    ('for (var i = 0; i < 3; i++) {}\nconsole.log(i);', "var scope", "var is function-scoped, so i survives the loop"),
    ('function counter() { let n = 0; return () => ++n; }\nconst c = counter();\nc(); c();\nconsole.log(c());', "closures", "each call shares the same n"),
    ('const o = {a: 1};\nconst p = o;\np.a = 5;\nconsole.log(o.a);', "references", "objects are shared by reference"),
    ('console.log([1, 2, 3].includes("2"), [1, 2, 3].indexOf(2));', "array search", "includes uses strict equality"),
    ('let s = "hello";\ns[0] = "H";\nconsole.log(s);', "immutable strings", "strings cannot be changed in place"),
    ('console.log([..."abc"].reverse().join("") + [1, 2].length);', "spread and join", None),
]


def js_output(rng, diff):
    js, sub, trap = wk.draw(rng, SNIPPETS)
    out = node(js)
    alts = {"1 + \"2\" + 3": ["6", "33", "15"], "\"5\" * \"2\"": ["\"52\"1", "521", "10"], "0 == \"0\"": ["true true", "false false", "false true"],
            "typeof null": ["null array", "object array", "null object"], "a.sort()": ["1,2,3,10", "10,3,2,1", "3,1,10,2"],
            "filter(x => x % 2)": ["55", "20", "9"], "var i": ["undefined", "2", "ReferenceError"], "counter()": ["1", "2", "0"], "p.a = 5": ["1", "undefined", "TypeError"],
            "includes(\"2\")": ["true 1", "false 2", "true 2"], "s[0] = \"H\"": ["Hello", "H", "TypeError"], "reverse()": ["abc2", "cba", "c,b,a2"]}
    wrong = next(v for k, v in alts.items() if k in js)
    wrong = [w for w in wrong if w != out][:3]
    while len(wrong) < 3:
        wrong.append(out + " " + str(len(wrong)))
    m = meta(W, "javascript-basics", sub, "m1w8-js-output", diff, trap=trap, hint="Apply JavaScript's rules for types, coercion and scope step by step.", expl=f"Node prints `{out}`.")
    return mcq(m, f"What does this print?\n\n{code(js)}", f"`{out}`", [f"`{w}`" for w in wrong], rng)


ORDERS = [
    'console.log("A");\nsetTimeout(() => console.log("B"), 0);\nPromise.resolve().then(() => console.log("C"));\nconsole.log("D");',
    'setTimeout(() => console.log("1"), 0);\nconsole.log("2");\nPromise.resolve().then(() => console.log("3")).then(() => console.log("4"));\nconsole.log("5");',
    'async function f() { console.log("x"); await null; console.log("y"); }\nf();\nconsole.log("z");',
    'console.log("a");\nsetTimeout(() => console.log("b"), 10);\nsetTimeout(() => console.log("c"), 0);\nconsole.log("d");',
]


def event_order(rng, diff):
    js = wk.draw(rng, ORDERS)
    out = node(js).split("\n")
    lines = [ln.split('"')[1] for ln in js.split("console.log(")[1:]]
    order = " ".join(out)
    import itertools
    perms = [" ".join(p) for p in itertools.permutations(out) if list(p) != out]
    naive = " ".join(lines)
    wrong = ([naive] if naive != order else []) + rng.sample([p for p in perms if p != naive], 3)
    m = meta(W, "fetch-api", "the event loop", "m1w8-event-order", diff, trap="promise callbacks (microtasks) run before timer callbacks, even with 0 ms",
             hint="Run all synchronous code first, then promise callbacks, then timers.", expl=f"Node prints: {order}.")
    return mcq(m, f"In what order are the values printed?\n\n{code(js)}", order, wrong[:3], rng)


def js_number(rng, diff):
    a = [rng.randint(1, 9) for _ in range(rng.randint(5, 7))]
    k = rng.randint(3, 6)
    js = f"const xs = {a};\nconst r = xs.filter(x => x >= {k}).map(x => x * 2);\nconsole.log(r.length * 100 + r.reduce((s, x) => s + x, 0));"
    val = int(node(js))
    m = meta(W, "javascript-basics", "array methods", "m1w8-js-number", diff, hint="filter keeps items, map transforms them, reduce folds them.", expl=f"Node prints {val}.")
    return nat(m, f"What number does this print?\n\n{code(js)}", val)


HTML = """<ul id="todo">
  <li class="task done">Buy milk</li>
  <li class="task">Pay bills</li>
  <li class="task done urgent">Call Dev</li>
  <li class="note">Remember keys</li>
</ul>
<button id="add">Add</button>"""
DOM_SEL = ["#todo .task", "li.done", ".task:not(.done)", "#todo > li", "li.urgent, li.note", "ul li:last-child"]


def dom_count(rng, diff):
    sel = wk.draw(rng, DOM_SEL)
    n = len(BeautifulSoup(HTML, "html.parser").select(sel))
    m = meta(W, "dom-events", "selecting DOM elements", "m1w8-dom-count", diff, trap="querySelectorAll takes a CSS selector; a comma means OR" if "," in sel else None,
             hint="`document.querySelectorAll` returns every element matching the CSS selector.", expl=f"`{sel}` matches {n} element(s).")
    return nat(m, f"```html\n{HTML}\n```\n\nWhat is `document.querySelectorAll(\"{sel}\").length`?", n)


FETCH_GOOD = '''fetch("/api/books", {
  method: "POST",
  headers: {"Content-Type": "application/json"},
  body: JSON.stringify({title: "Guide"})
})'''
FETCH_WRONG = [
    'fetch("/api/books", {method: "POST", body: {title: "Guide"}})',
    'fetch("/api/books?title=Guide", {method: "GET", body: JSON.stringify({title: "Guide"})})',
    'fetch("/api/books", {method: "POST", headers: {"Content-Type": "text/html"}, body: "title=Guide"})',
]


def fetch_mcq(rng, diff):
    m = meta(W, "fetch-api", "calling APIs with fetch", "m1w8-fetch", diff, source=KNOW, trap="the body must be a string: JSON.stringify the object",
             hint="POST, a JSON Content-Type header, and a JSON string body.", expl="Only the first form sends a JSON body that `request.get_json()` can read.")
    return mcq(m, "A Flask endpoint reads `request.get_json()`. Which call sends `{title: \"Guide\"}` to it correctly?",
               f"`{FETCH_GOOD}`", [f"`{w}`" for w in FETCH_WRONG], rng)


THEORY = [
    ("`let` and `const` are block-scoped, while `var` is function-scoped.", True, "That is the difference."),
    ("`fetch` returns a Promise.", True, "It resolves to a Response."),
    ("`addEventListener('click', f)` calls `f` immediately.", False, "It registers f to run on each click."),
    ("JavaScript in the browser can read any file on the user's disk.", False, "Browsers sandbox scripts."),
    ("`===` compares both value and type without coercion.", True, "Strict equality."),
    ("Changing `element.textContent` re-renders that part of the page without a full reload.", True, "The DOM is live."),
    ("A `const` array cannot have elements pushed to it.", False, "const fixes the binding, not the contents."),
    ("`event.preventDefault()` in a form's submit handler stops the browser's normal form submission.", True, "Often used before sending with fetch."),
]


def comp_group(rng):
    js = 'const cart = [{p: 40, q: 2}, {p: 15, q: 4}, {p: 99, q: 0}];\nconst lines = cart.filter(i => i.q > 0);\nconst total = lines.reduce((s, i) => s + i.p * i.q, 0);\nconsole.log(lines.length, total, total > 100 ? "free" : "paid");'
    out = node(js).split()
    pm = meta(W, "javascript-basics", "tracing one script", "m1w8-comp-js", "medium", hint="Run it line by line.", expl="Computed by running the script in Node.")
    c1 = nat(meta(W, "javascript-basics", "array methods", "m1w8-comp-js-a", "easy", trap="q = 0 is filtered out", hint="Which items have q > 0?", expl=f"{out[0]} lines."),
             "What is `lines.length`?", int(out[0]))
    c2 = nat(meta(W, "javascript-basics", "array methods", "m1w8-comp-js-b", "medium", hint="Sum of p × q over the kept lines.", expl=f"The item with q = 0 is filtered out, so total = 40×2 + 15×4 = {out[1]}."), "What is `total`?", int(out[1]))
    c3 = mcq_fixed(meta(W, "javascript-basics", "conditional operator", "m1w8-comp-js-c", "easy", hint="Compare total with 100.", expl=f"It prints `{out[2]}`."),
                   "What is the last word printed?", ["free", "paid", "undefined"], out[2])
    return comprehension(pm, code(js), [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [
        js_output(rng, "easy"), js_output(rng, "medium"), js_output(rng, "medium"), js_output(rng, "hard"),
        event_order(rng, "medium"), event_order(rng, "hard"), js_number(rng, "medium"), js_number(rng, "hard"), dom_count(rng, "easy"), fetch_mcq(rng, "medium"),
        wk.theory_pq(rng, "easy", THEORY, "javascript-basics", "frontend facts", "m1w8-theory-pq"),
        wk.theory_pq(rng, "medium", THEORY, "dom-events", "frontend facts", "m1w8-theory-pq"),
    ]
    items += comp_group(rng)
    return items
