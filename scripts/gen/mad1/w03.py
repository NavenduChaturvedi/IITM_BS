"""MAD I Week 3: Presentation layer: view (official title).

Derived sub-topics: MVC separation | Jinja templates (variables, for-loops and the loop object, if/else, filters,
autoescaping, template inheritance with blocks and super()).
Every output is computed by rendering the template with Jinja2 using Flask's settings for .html templates
(autoescape on). Whitespace is normalised in stems and options so only the rendered content matters.
"""
from __future__ import annotations

import random
import re

from jinja2 import DictLoader, Environment

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.mad1._util import KNOW, Week, meta

W = 3
wk = Week(W)


def render(tpl: str, ctx: dict, extra: dict | None = None) -> str:
    env = Environment(loader=DictLoader({"page.html": tpl, **(extra or {})}), autoescape=True)
    return env.get_template("page.html").render(**ctx)


def squash(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def code(t: str, lang: str = "jinja") -> str:
    return f"```{lang}\n{t}\n```"


def ctx_md(ctx: dict) -> str:
    return "Context passed to `render_template`: " + ", ".join(f"`{k} = {v!r}`" for k, v in ctx.items())


LOOPS = [
    ("<ul>{% for s in students %}<li>{{ loop.index }}. {{ s }}</li>{% endfor %}</ul>", {"students": ["Asha", "Bilal", "Chitra"]}),
    ("{% for n in marks %}{% if n >= 40 %}{{ n }} {% endif %}{% endfor %}", {"marks": [35, 72, 40, 18, 90]}),
    ("{% for c in cities %}{{ c|upper }}{% if not loop.last %}, {% endif %}{% endfor %}", {"cities": ["pune", "kochi", "agra"]}),
    ("{% for x in items %}{{ loop.index0 }}{% endfor %}", {"items": ["a", "b", "c", "d"]}),
    ("{% for p in products if p.stock > 0 %}{{ p.name }};{% else %}none{% endfor %}", {"products": [{"name": "pen", "stock": 0}, {"name": "ink", "stock": 3}, {"name": "pad", "stock": 1}]}),
    ("{{ names|sort|join(' / ') }}", {"names": ["zoya", "arun", "meera"]}),
    ("{{ title|default('Untitled') }} ({{ tags|length }})", {"tags": ["x", "y"]}),
    ("Hi {{ user.name }}{% if user.admin %} (admin){% endif %}!", {"user": {"name": "dev", "admin": False}}),
]


def distractors(tpl, ctx, out):
    """Plausible wrong renders: common student slips, each checked to differ from the true output."""
    cands = []
    if "loop.index" in tpl:
        cands.append(squash(render(tpl.replace("loop.index0", "@@").replace("loop.index", "loop.index0").replace("@@", "loop.index"), ctx)))
    if "loop.last" in tpl:
        cands.append(squash(render(tpl.replace("{% if not loop.last %}, {% endif %}", ", "), ctx)))
    if "|upper" in tpl:
        cands.append(squash(render(tpl.replace("|upper", ""), ctx)))
    if ">= 40" in tpl:
        cands.append(squash(render(tpl.replace(">= 40", "> 40"), ctx)))
    if "|sort" in tpl:
        cands.append(squash(render(tpl.replace("|sort", ""), ctx)))
        cands.append(squash(render(tpl.replace("|sort", "|sort(reverse=true)"), ctx)))
    if "default(" in tpl:
        cands.append(squash(render(tpl.replace("{{ title|default('Untitled') }}", "{{ title }}"), ctx)) or "(2)")
        cands.append("None (2)")
    if "p.stock > 0" in tpl:
        cands += ["pen;ink;pad;", "ink;", "none"]
    if "user.admin" in tpl:
        cands += ["Hi dev (admin)!", "Hi user.name!", "Hi !"]
    cands += [out + " " + out.split(" ")[-1]]
    seen, outl = set(), []
    for c in cands:  # the stem says whitespace does not matter, so a distractor must differ in more than spacing
        if c and c.replace(" ", "") != out.replace(" ", "") and c not in seen:
            seen.add(c)
            outl.append(c)
    return outl[:3]


def jinja_output(rng, diff):
    tpl, ctx = wk.draw(rng, LOOPS)
    out = squash(render(tpl, ctx))
    wrong = distractors(tpl, ctx, out)
    if len(wrong) < 3:
        wrong += [w for w in ["(empty output)", out.upper(), " ".join(out.split(" ")[:-1]) or "(empty output)"] if w.replace(" ", "") != out.replace(" ", "") and w not in wrong][: 3 - len(wrong)]
    trap = ("loop.index starts at 1, loop.index0 at 0" if "loop.index" in tpl else "`if` inside `for` filters items" if "if" in tpl else
            "an undefined variable renders as an empty string, so `default` applies" if "default(" in tpl else None)
    m = meta(W, "jinja-templates", "rendering Jinja", "m1w3-jinja-output", diff, methods=["trace-template"], trap=trap,
             hint="Evaluate the template top to bottom with the given context.", expl=f"Rendering gives `{out}` (whitespace collapsed).")
    return mcq(m, f"{code(tpl)}\n\n{ctx_md(ctx)}\n\nWhat is the rendered output (ignore whitespace differences)?", f"`{out}`", [f"`{w}`" for w in wrong], rng)


def jinja_count(rng, diff):
    n = rng.randint(4, 8)
    lim = rng.randint(2, n - 1)
    vals = rng.sample(range(10, 99), n)
    tpl = f"<ul>\n{{% for v in values %}}\n  {{% if v > {lim * 10} and loop.index is odd %}}<li>{{{{ v }}}}</li>{{% endif %}}\n{{% endfor %}}\n</ul>"
    out = render(tpl, {"values": vals})
    cnt = out.count("<li>")
    kept = re.findall(r"<li>(\d+)</li>", out)
    m = meta(W, "jinja-templates", "loops and conditions", "m1w3-jinja-loop", diff, methods=["trace-template"], trap="loop.index is 1-based, so 'odd' means the 1st, 3rd, ... item",
             hint="Check both conditions for every item; loop.index counts from 1.", expl=f"Items kept: {', '.join(kept) or 'none'}, so {cnt} `<li>` elements.")
    return nat(m, f"{code(tpl)}\n\nContext: `values = {vals}`\n\nHow many `<li>` elements are rendered?", cnt)


def nested_count(rng, diff):
    a, b = rng.randint(2, 4), rng.randint(3, 5)
    cond = rng.choice(["i < j", "(i + j) is even", "(i * j) % 3 == 0", "i != j"])
    tpl = f"{{% for i in range({a}) %}}{{% for j in range({b}) %}}{{% if {cond} %}}*{{% endif %}}{{% endfor %}}{{% endfor %}}"
    n = render(tpl, {}).count("*")
    m = meta(W, "jinja-templates", "loops and conditions", "m1w3-jinja-nested", diff, methods=["trace-template"], trap="range(n) runs 0 .. n-1",
             hint="Count the (i, j) pairs that satisfy the condition.",
             expl=f"i runs 0..{a - 1} and j runs 0..{b - 1}; the pairs satisfying `{cond}` are "
                  + ", ".join(f"({i},{j})" for i in range(a) for j in range(b) if eval(cond.replace(" is even", " % 2 == 0"), {"i": i, "j": j})) + f": {n} stars.")
    return nat(m, f"{code(tpl)}\n\nHow many `*` characters does this template render?", n)


def autoescape(rng, diff):
    comment = wk.draw(rng, ["<b>great</b>", "<script>alert(1)</script>", "Tom & Jerry", "<i>ok</i>"])
    safe = rng.choice([False, True])
    tpl = "<p>{{ comment" + ("|safe" if safe else "") + " }}</p>"
    out = render(tpl, {"comment": comment})
    raw = "<p>" + comment + "</p>"
    esc = render("<p>{{ comment }}</p>", {"comment": comment})
    m = meta(W, "jinja-templates", "autoescaping", "m1w3-jinja-escape", diff, trap="Flask autoescapes .html templates; |safe turns it off (and allows XSS)",
             hint="With autoescape, < > & \" ' are replaced by HTML entities unless the value is marked safe.", expl=f"The template renders `{out}`.")
    return mcq(m, f"In a Flask app, `page.html` contains:\n\n{code(tpl)}\n\nand is rendered with `comment = {comment!r}`. What HTML is sent to the browser?",
               f"`{out}`", [f"`{w}`" for w in dict.fromkeys([raw if out != raw else esc, "<p>comment</p>", "<p></p>", "<p>" + comment.upper() + "</p>"]) if w != out][:3], rng)


BASE = """<html><title>{% block title %}Shop{% endblock %}</title>
<body>{% block content %}Welcome{% endblock %} | {% block footer %}(c) Shop{% endblock %}</body></html>"""
CHILDREN = [
    ('{% extends "base.html" %}{% block title %}Cart{% endblock %}', "title and footer"),
    ('{% extends "base.html" %}{% block content %}Your cart{% endblock %}{% block footer %}{{ super() }} 2026{% endblock %}', "footer with super()"),
    ('{% extends "base.html" %}{% block title %}{{ super() }} - Cart{% endblock %}{% block content %}3 items{% endblock %}', "title with super()"),
    ('{% extends "base.html" %}Stray text outside blocks{% block content %}Hi{% endblock %}', "text outside blocks"),
]


def inheritance(rng, diff):
    child, _ = wk.draw(rng, CHILDREN)
    out = squash(Environment(loader=DictLoader({"base.html": BASE, "child.html": child}), autoescape=True).get_template("child.html").render())
    body = re.search(r"<body>(.*)</body>", out).group(1).strip()
    title = re.search(r"<title>(.*)</title>", out).group(1)
    ask = rng.choice(["body", "title"])
    val = body if ask == "body" else title
    wrong_pool = ["Welcome | (c) Shop", "Your cart | 2026", "Your cart | (c) Shop 2026", "Hi | (c) Shop", "Stray text outside blocks Hi | (c) Shop",
                  "3 items | (c) Shop", "Welcome | (c) Shop 2026"] if ask == "body" else ["Shop", "Cart", "Shop - Cart", "- Cart", "Cart - Shop"]
    m = meta(W, "jinja-templates", "template inheritance", "m1w3-jinja-inherit", diff, trap="a child's text outside blocks is ignored; super() keeps the parent's block content",
             hint="The child replaces only the blocks it defines; `super()` inserts the parent's version of that block.", expl=f"The {ask} renders as `{val}`.")
    return mcq(m, f"`base.html`:\n\n{code(BASE)}\n\n`child.html`:\n\n{code(child)}\n\nWhen `child.html` is rendered, what is the text inside `<{ask}>`?",
               f"`{val}`", [f"`{w}`" for w in rng.sample([w for w in wrong_pool if w != val], 3)], rng)


MVC = [
    ("A Python function that checks a coupon code and computes the discounted price", "Controller"),
    ("An HTML template that shows the cart with a loop over items", "View"),
    ("A class `Product` mapped to the `product` table with name and price", "Model"),
    ("The code that decides which page to show after a form is submitted", "Controller"),
    ("CSS rules that colour out-of-stock items grey", "View"),
    ("The database table storing orders and the rules for valid orders", "Model"),
]


def mvc(rng, diff):
    case, ans = wk.draw(rng, MVC)
    m = meta(W, "mvc-pattern", "MVC separation", "m1w3-mvc", diff, source=KNOW, hint="Model = data and its rules; View = presentation; Controller = request handling and application logic.",
             expl=f"{ans}.")
    return mcq_fixed(m, f"In the MVC pattern, where does this belong?\n\n> {case}", ["Model", "View", "Controller"], ans)


THEORY = [
    ("In Jinja, `{{ ... }}` outputs a value while `{% ... %}` runs a statement such as a loop.", True, "Expressions vs statements."),
    ("Jinja templates are executed in the user's browser.", False, "They are rendered on the server; the browser receives HTML."),
    ("A child template can override only the blocks defined in its parent.", True, "Content outside blocks in a child is ignored."),
    ("Marking user input with `|safe` is a good way to prevent XSS.", False, "It disables escaping and enables XSS."),
    ("`{# ... #}` is a Jinja comment and does not appear in the output.", True, "Comments are removed at render time."),
    ("In the MVC pattern, the view should contain the SQL queries.", False, "Data access belongs to the model."),
    ("`loop.length` gives the number of items in the sequence being looped over.", True, "It is part of the loop object."),
    ("`render_template` looks for templates in a folder named `static` by default.", False, "Flask looks in `templates`."),
]


def comp_group(rng):
    tpl = """<h2>{{ course|upper }}</h2>
<ol>
{% for s in students %}
  <li class="{{ 'pass' if s.score >= cutoff else 'fail' }}">{{ s.name }}: {{ s.score }}</li>
{% endfor %}
</ol>
<p>{{ students|length }} students, {{ students|selectattr('score', 'ge', cutoff)|list|length }} passed</p>"""
    studs = [{"name": n, "score": rng.randint(20, 95)} for n in rng.sample(["Asha", "Bilal", "Chitra", "Dev", "Esha", "Farhan"], 5)]
    cutoff = rng.choice([40, 50, 60])
    ctx = {"course": "mad i", "students": studs, "cutoff": cutoff}
    out = render(tpl, ctx)
    npass = out.count('class="pass"')
    heading = re.search(r"<h2>(.*)</h2>", out).group(1)
    para = squash(re.search(r"<p>(.*)</p>", out).group(1))
    pm = meta(W, "jinja-templates", "rendering one template", "m1w3-comp-jinja", "medium", methods=["trace-template"], hint="Render it once and read off the parts.",
              expl="Computed by rendering the template.")
    shared = f"{code(tpl)}\n\nContext: `course = 'mad i'`, `cutoff = {cutoff}`, `students = {[(s['name'], s['score']) for s in studs]}` (each a dict with keys name and score)."
    c1 = nat(meta(W, "jinja-templates", "conditional expressions", "m1w3-comp-jinja-a", "easy", trap="the comparison is >=, so a score equal to the cutoff passes",
                  hint="Compare every score with the cutoff.", expl=f"{npass} list items get class pass."), 'How many `<li>` elements have `class="pass"`?', npass)
    c2 = mcq(meta(W, "jinja-templates", "filters", "m1w3-comp-jinja-b", "easy", hint="What does the upper filter do?", expl=f"`{heading}`."),
             "What does the `<h2>` contain?", f"`{heading}`", ["`Mad I`", "`mad i`", "`{{ course|upper }}`"], rng)
    c3 = mcq(meta(W, "jinja-templates", "filters", "m1w3-comp-jinja-c", "medium", hint="length counts the list; selectattr keeps items passing the test.", expl=f"`{para}`."),
             "What does the `<p>` contain?", f"`{para}`", [f"`{len(studs)} students, {len(studs) - npass} passed`", f"`{len(studs)} students, {len(studs)} passed`",
                                                           f"`5 students, {npass + 1} passed`" if npass + 1 != len(studs) - npass else f"`5 students, 0 passed`"], rng)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [
        jinja_output(rng, "easy"), jinja_output(rng, "medium"), jinja_output(rng, "medium"), jinja_output(rng, "hard"),
        jinja_count(rng, "medium"), jinja_count(rng, "hard"), nested_count(rng, "medium"), nested_count(rng, "hard"), autoescape(rng, "medium"), autoescape(rng, "hard"),
        inheritance(rng, "medium"), inheritance(rng, "hard"), mvc(rng, "easy"), mvc(rng, "easy"),
        wk.theory_pq(rng, "easy", THEORY, "jinja-templates", "templates and MVC facts", "m1w3-theory-pq"),
        wk.theory_pq(rng, "medium", THEORY, "mvc-pattern", "templates and MVC facts", "m1w3-theory-pq"),
    ]
    items += comp_group(rng)
    return items
