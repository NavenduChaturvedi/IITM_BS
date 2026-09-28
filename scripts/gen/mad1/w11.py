"""MAD I Week 11: HTML evolution and beyond HTML (official title).

Derived sub-topics: HTML5 semantic elements, forms and constraint validation, browser APIs (localStorage) |
beyond HTML: SPAs and component frameworks (concepts) | other markup and data formats (XML, JSON).
Form validity is computed by an explicit implementation of the HTML constraint rules used here (required, min/max,
pattern = full match; maxlength is avoided because browsers stop the user typing past it); XML and JSON answers come from Python's parsers.
"""
from __future__ import annotations

import json
import random
import re
import xml.etree.ElementTree as ET

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.mad1._util import KNOW, Week, meta

W = 11
wk = Week(W)

FORM = """<form>
  <input name="roll" required pattern="[0-9]{2}f[0-9]{7}">
  <input name="age" type="number" min="16" max="60">
  <input name="name" required>
</form>"""
RULES = {"roll": {"required": True, "pattern": r"[0-9]{2}f[0-9]{7}"}, "age": {"min": 16, "max": 60}, "name": {"required": True}}


def valid(sub: dict) -> bool:
    for name, r in RULES.items():
        v = sub.get(name, "")
        if r.get("required") and v == "":
            return False
        if v == "":
            continue  # empty optional fields are not checked further
        if "pattern" in r and not re.fullmatch(r["pattern"], v):
            return False
        if "min" in r and float(v) < r["min"]:
            return False
        if "max" in r and float(v) > r["max"]:
            return False
    return True


SUBS = [
    {"roll": "21f1000123", "age": "20", "name": "Asha"}, {"roll": "21F1000123", "age": "20", "name": "Bilal"}, {"roll": "21f1000123", "age": "", "name": "Chitra"},
    {"roll": "", "age": "30", "name": "Dev"}, {"roll": "22f2000456", "age": "61", "name": "Esha"}, {"roll": "22f2000456", "age": "16", "name": ""},
    {"roll": "22f20004567", "age": "40", "name": "Farhan"}, {"roll": "23f3000789", "age": "60", "name": "Gauri"},
]


def form_count(rng, diff):
    chosen = rng.sample(SUBS, rng.choice([4, 5]))
    n = sum(valid(s) for s in chosen)
    rows = "\n".join(f"{i + 1}. roll = `{s['roll'] or '(empty)'}`, age = `{s['age'] or '(empty)'}`, name = `{s['name'] or '(empty)'}`" for i, s in enumerate(chosen))
    m = meta(W, "html5-features", "form constraint validation", "m1w11-form-valid", diff, trap="pattern must match the WHOLE value and is case-sensitive; empty optional fields pass",
             hint="Check required, then pattern (whole value) and min/max; an empty optional field is not checked.",
             expl="Valid submissions: " + ", ".join(str(i + 1) for i, s in enumerate(chosen) if valid(s)) + f" ({n}).")
    return nat(m, f"```html\n{FORM}\n```\n\nHow many of these submissions pass the browser's built-in validation?\n\n{rows}", n)


def form_msq(rng, diff):
    chosen = rng.sample(SUBS, 4)
    flags = [valid(s) for s in chosen]
    if all(flags) or not any(flags):
        return form_msq(rng, diff)
    m = meta(W, "html5-features", "form constraint validation", "m1w11-form-msq", diff, trap="the pattern is anchored: extra characters fail",
             hint="Check each field against its constraints.", expl="Valid: " + "; ".join(f"roll={s['roll']!r}" for s, f in zip(chosen, flags) if f) + ".")
    return msq(m, f"```html\n{FORM}\n```\n\nSelect all submissions that pass the browser's built-in validation.",
               [(f"roll = `{s['roll'] or '(empty)'}`, age = `{s['age'] or '(empty)'}`, name = `{s['name'] or '(empty)'}`", f) for s, f in zip(chosen, flags)], rng)


XML = """<library>
  <book id="b1" lang="en"><title>Guide</title><year>1958</year></book>
  <book id="b2" lang="ta"><title>Ponniyin Selvan</title><year>1955</year></book>
  <book id="b3" lang="en"><title>Swami</title></book>
  <magazine id="m1"><title>Weekly</title></magazine>
</library>"""
XML_Q = [
    ("How many `<book>` elements are direct children of `<library>`?", lambda r: len(r.findall("book"))),
    ("How many `<title>` elements does the document contain in total?", lambda r: len(r.findall(".//title"))),
    ("How many books have `lang=\"en\"`?", lambda r: len(r.findall("book[@lang='en']"))),
    ("How many `<book>` elements have no `<year>` child?", lambda r: sum(1 for b in r.findall("book") if b.find("year") is None)),
]


def xml_q(rng, diff):
    q, f = wk.draw(rng, XML_Q)
    root = ET.fromstring(XML)
    val = f(root)
    books = root.findall("book")
    detail = {0: "books b1, b2, b3 (the magazine is not a book)", 1: "three book titles plus the magazine's title",
              2: "b1 and b3", 3: "only b3 has no year"}[[x[0] for x in XML_Q].index(q)]
    m = meta(W, "markup-formats", "reading XML", "m1w11-xml", diff, trap="a magazine also has a title" if "title" in q else None, hint="Walk the element tree.",
             expl=f"{val}: {detail}.")
    return nat(m, f"```xml\n{XML}\n```\n\n{q}", val)


def json_xml(rng, diff):
    doc = {"course": "MAD I", "weeks": 12, "tools": ["Flask", "Jinja", "SQLite"], "project": {"graded": True, "marks": 20}}
    expr = rng.choice(['len(d["tools"])', 'd["project"]["marks"] + d["weeks"]', 'len(json.dumps(d["tools"]))'])
    val = eval(expr, {"d": doc, "json": json})
    m = meta(W, "markup-formats", "reading JSON", "m1w11-json", diff, trap="json.dumps adds quotes, commas and spaces" if "dumps" in expr else None,
             hint="`json.loads` turns the text into dicts and lists.", expl=f"`{expr}` = {val}.")
    return nat(m, f"```json\n{json.dumps(doc)}\n```\n\nAfter `d = json.loads(text)` on this text, what is `{expr}`?", val)


SEMANTIC = [
    ("the site's main navigation links", "`<nav>`"), ("a self-contained blog post that could be syndicated on its own", "`<article>`"),
    ("the page's copyright line and contact links at the bottom", "`<footer>`"), ("a sidebar with related links", "`<aside>`"),
    ("the dominant content of the page, used once per page", "`<main>`"),
]
SEM_ALL = ["`<nav>`", "`<article>`", "`<footer>`", "`<aside>`", "`<main>`", "`<div>`", "`<section>`"]


def semantic(rng, diff):
    case, ans = wk.draw(rng, SEMANTIC)
    m = meta(W, "html5-features", "semantic elements", "m1w11-semantic", diff, source=KNOW, hint="Pick the element whose meaning matches the content.", expl=f"{ans}.")
    return mcq(m, f"Which HTML5 element best marks up {case}?", ans, rng.sample([s for s in SEM_ALL if s != ans], 3), rng)


INPUT_TYPES = [("an email address, with a keyboard and check suited to email", "`<input type=\"email\">`"), ("a date picked from a calendar", "`<input type=\"date\">`"),
               ("a value chosen with a slider between 0 and 10", "`<input type=\"range\" min=\"0\" max=\"10\">`"), ("a password shown as dots", "`<input type=\"password\">`")]


def input_type(rng, diff):
    case, ans = wk.draw(rng, INPUT_TYPES)
    m = meta(W, "html5-features", "HTML5 input types", "m1w11-input-type", diff, source=KNOW, hint="HTML5 added typed inputs.", expl=f"{ans}.")
    return mcq(m, f"Which input collects {case}?", ans, [t for _, t in INPUT_TYPES if t != ans], rng)


THEORY = [
    ("`localStorage` keeps data in the browser after the tab is closed, until it is cleared.", True, "localStorage persists until cleared (sessionStorage is the one that ends with the tab)."),
    ("Data in `localStorage` is sent to the server with every request, like a cookie.", False, "It stays in the browser."),
    ("In a single-page application, navigating usually updates the page with JavaScript instead of loading a new HTML document.", True, "That is what makes it single-page."),
    ("Browser-side validation (like `required`) is enough; the server does not need to validate.", False, "Users can bypass it; always validate on the server."),
    ("XML documents must be well-formed: every element must be closed.", True, "Unlike HTML, XML parsers reject unclosed tags."),
    ("JSON supports comments.", False, "Standard JSON has no comments."),
    ("Semantic elements like `<nav>` help screen readers and search engines understand the page.", True, "That is their purpose."),
    ("HTML5 removed the need for a doctype.", False, "HTML5 uses the short `<!DOCTYPE html>`."),
]


def comp_group(rng):
    root = ET.fromstring(XML)
    n_book = len(root.findall("book"))
    years = [int(b.find("year").text) for b in root.findall("book") if b.find("year") is not None]
    pm = meta(W, "markup-formats", "reading one XML document", "m1w11-comp-xml", "medium", hint="Parse the tree.", expl="Computed with an XML parser.")
    c1 = nat(meta(W, "markup-formats", "reading XML", "m1w11-comp-xml-a", "easy", trap="the magazine is not a book", hint="Count book elements.", expl=f"{n_book} books."),
             "How many `<book>` elements are there?", n_book)
    c2 = nat(meta(W, "markup-formats", "reading XML", "m1w11-comp-xml-b", "medium", trap="one book has no year", hint="Only books with a year count.", expl=f"Earliest year {min(years)}."),
             "What is the earliest `<year>` value?", min(years))
    c3 = mcq(meta(W, "markup-formats", "XML vs JSON", "m1w11-comp-xml-c", "medium", source=KNOW, hint="Attributes become keys; repeated children become a list.",
                  expl="Repeated `<book>` children become a list of objects; attributes such as id and lang become keys."),
             "Which JSON shape represents the books most naturally?", '`{"books": [{"id": "b1", "lang": "en", "title": "Guide", "year": 1958}, ...]}`',
             ['`{"book": "b1", "book": "b2", "book": "b3"}`', '`["library", "book", "title"]`', '`{"b1": "en", "b2": "ta"}`'], rng)
    return comprehension(pm, f"```xml\n{XML}\n```", [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [
        form_count(rng, "medium"), form_msq(rng, "hard"), xml_q(rng, "easy"), xml_q(rng, "medium"), xml_q(rng, "hard"), json_xml(rng, "medium"),
        semantic(rng, "easy"), semantic(rng, "medium"), input_type(rng, "easy"),
        wk.theory_pq(rng, "easy", THEORY, "html5-features", "HTML5 and data-format facts", "m1w11-theory-pq"),
        wk.theory_pq(rng, "medium", THEORY, "web-components-spa", "HTML5 and data-format facts", "m1w11-theory-pq"),
        wk.theory_pq(rng, "medium", THEORY, "markup-formats", "HTML5 and data-format facts", "m1w11-theory-pq"),
    ]
    items += comp_group(rng)
    return items
