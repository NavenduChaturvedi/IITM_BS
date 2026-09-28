"""MAD I Week 2: Webpages in HTML and CSS (official title).

Derived sub-topics: HTML structure (elements, attributes, nesting, block vs inline) | CSS selectors, specificity and
the cascade | box model (content, padding, border, margin; box-sizing).
Selector matches are computed with a real CSS selector engine (soupsieve over BeautifulSoup); specificity with the
(ids, classes/attributes/pseudo-classes, elements) rule; box sizes with the box-model formulas.
"""
from __future__ import annotations

import random
import re

from bs4 import BeautifulSoup

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.mad1._util import KNOW, Week, meta

W = 2
wk = Week(W)

PAGES = [
    """<div id="main" class="card">
  <h1 class="title">Menu</h1>
  <p class="note">Open daily</p>
  <ul class="items">
    <li class="item veg">Idli</li>
    <li class="item">Dosa</li>
    <li class="item veg hot">Upma</li>
  </ul>
  <p>Call us</p>
</div>""",
    """<section class="posts">
  <article class="post featured">
    <h2>Welcome</h2>
    <p class="lead">First post</p>
    <a href="/one" class="more">Read</a>
  </article>
  <article class="post">
    <h2>Update</h2>
    <p>Second post</p>
    <a href="/two">Read</a>
  </article>
</section>""",
    """<form id="signup">
  <label for="u">User</label>
  <input id="u" type="text" name="user" required>
  <input type="password" name="pwd" required>
  <input type="checkbox" name="terms">
  <button type="submit" class="btn primary">Join</button>
  <button type="reset" class="btn">Clear</button>
</form>""",
]
SELECTORS = {
    0: ["li.veg", "ul > li", "div p", "div > p", ".item.hot", "#main .title", "p.note + ul", "li:first-child", "h1 ~ p", "li:not(.veg)"],
    1: ["article p", "article > a.more", ".post.featured h2", "a[href]", "article:first-child a", "h2 + p", "section > article", "p.lead ~ a"],
    2: ["input[required]", "input[type=text]", ".btn", "button.btn.primary", "form > input", "label + input", "input:not([required])", "#signup button"],
}


def selector_hint(sel: str) -> str:
    parts = []
    if " " in sel.replace(" > ", ">").replace(" + ", "+").replace(" ~ ", "~"):
        parts.append("a space means descendant at any depth")
    if ">" in sel:
        parts.append("`>` means direct child")
    if "+" in sel:
        parts.append("`+` means the immediately following sibling")
    if "~" in sel:
        parts.append("`~` means any later sibling")
    if re.search(r"\.[\w-]+\.[\w-]", sel):
        parts.append("`.a.b` needs both classes on one element")
    if ":" in sel:
        parts.append("pseudo-classes such as `:first-child` and `:not()` filter the matches")
    if "[" in sel:
        parts.append("`[attr]` / `[attr=value]` test attributes")
    return ("In this selector, " + "; ".join(parts) + ".") if parts else "Find every element that carries this class or tag."


def count_matches(html: str, sel: str) -> int:
    return len(BeautifulSoup(html, "html.parser").select(sel))


def selector_count(rng, diff):
    i = wk.draw(rng, [("page", k) for k in range(len(PAGES))])[1]  # one selector question per page, so no two read alike
    sel = wk.draw(rng, SELECTORS[i])
    n = count_matches(PAGES[i], sel)
    trap = ("`>` means direct child only" if ">" in sel else "`+` is the immediately following sibling only" if "+" in sel else
            "`.a.b` needs BOTH classes on one element" if re.search(r"\.\w+\.\w", sel) else None)
    m = meta(W, "css-selectors", "matching selectors", "m1w2-selector-count", diff, trap=trap,
             hint=selector_hint(sel),
             expl=f"`{sel}` matches {n} element(s) in this markup (checked with a CSS selector engine).")
    return nat(m, f"```html\n{PAGES[i]}\n```\n\nHow many elements does the CSS selector `{sel}` match?", n)


def specificity(sel: str) -> tuple:
    s = re.sub(r":not\(([^)]*)\)", r" \1", sel)  # :not() itself counts nothing; its argument counts
    ids = len(re.findall(r"#[\w-]+", s))
    classes = len(re.findall(r"\.[\w-]+", s)) + len(re.findall(r"\[[^\]]+\]", s)) + len(re.findall(r":(?!:)[\w-]+", s))
    s2 = re.sub(r"#[\w-]+|\.[\w-]+|\[[^\]]+\]|::?[\w-]+", " ", s)
    elems = len(re.findall(r"[a-zA-Z][\w-]*", s2)) + len(re.findall(r"::[\w-]+", s))
    return ids, classes, elems


SPEC_SETS = [
    ["#nav a", ".menu li a", "ul li a", "a.active"],
    ["div.card p", "#main p", "p.note", "body div p"],
    [".btn.primary", "button.btn", "form button", "#signup .btn"],
    ["li:first-child", "ul li.item", ".items .item", "li"],
    ["a[href]", "a:hover", "nav a", ".links a.more"],
]


def spec_winner(rng, diff):
    sels = wk.draw(rng, SPEC_SETS)
    specs = {s: specificity(s) for s in sels}
    best = max(specs.values())
    winners = [s for s in sels if specs[s] == best]
    if len(winners) > 1:
        return spec_winner(rng, diff)
    w = winners[0]
    m = meta(W, "css-selectors", "specificity", "m1w2-specificity", diff, methods=["specificity-count"], trap="one id beats any number of classes",
             hint="Compare (ids, classes/attributes/pseudo-classes, elements) from left to right.",
             expl="Specificities: " + "; ".join(f"`{s}` = {specs[s]}" for s in sels) + f". `{w}` wins.")
    return mcq(m, "All four rules set `color` on the same element and all match it. Which selector's rule wins (no `!important`, all in one stylesheet)?",
               f"`{w}`", [f"`{s}`" for s in sels if s != w], rng)


def spec_value(rng, diff):
    sel = rng.choice(["#main .items li.veg", "div#main > ul li:first-child", ".card .items .item.hot", "section article.post > a[href]",
                      "form#signup input[type=text]", "ul li a:hover", "#nav .menu > li.open a"])
    a, b, c = specificity(sel)
    m = meta(W, "css-selectors", "specificity", "m1w2-spec-value", diff, methods=["specificity-count"], trap="attributes and pseudo-classes count as classes",
             hint="Count ids, then classes + attributes + pseudo-classes, then element names.",
             expl=f"`{sel}`: {a} id(s), {b} class/attribute/pseudo-class selector(s), {c} element name(s), so ({a}, {b}, {c}); combinators like `>` count nothing.")
    wrong = {(a, b + 1, c), (a, b, c + 1), (a + 1, b - 1 if b else b + 2, c), (a, max(b - 1, 0), c + 1), (a, b + c, 0)} - {(a, b, c)}
    return mcq(m, f"What is the specificity of the selector `{sel}`, written as (ids, classes, elements)?", f"$({a}, {b}, {c})$",
               [f"$({x}, {y}, {z})$" for x, y, z in sorted(wrong)[:3]], rng)


def box(rng, diff, sizing):
    w_ = rng.choice([200, 240, 300, 320, 400])
    pad = rng.choice([8, 10, 12, 16, 20])
    bor = rng.choice([1, 2, 3, 4, 5])
    mar = rng.choice([0, 5, 10, 15, 20])
    if sizing == "content-box":
        total = w_ + 2 * pad + 2 * bor
        expl = f"content-box: width is the content only, so {w_} + 2×{pad} + 2×{bor} = {total} px (margin is outside the border box)."
    else:
        total = w_
        expl = f"border-box: width already includes padding and border, so the border box is {w_} px; the content is {w_ - 2 * pad - 2 * bor} px."
    m = meta(W, "css-box-model", "box model", f"m1w2-box-{sizing}", diff, trap="margin is not part of the rendered box width" if sizing == "content-box" else "border-box includes padding and border in width",
             hint="Rendered (border-box) width = content + left/right padding + left/right border.", expl=expl)
    css = f"div {{ box-sizing: {sizing}; width: {w_}px; padding: {pad}px; border: {bor}px solid black; margin: {mar}px; }}"
    return nat(m, f"```css\n{css}\n```\n\nWhat is the rendered width of the div's border box (from left border edge to right border edge), in px?", total)


def box_space(rng, diff):
    w_ = rng.choice([100, 150, 200, 250])
    pad = rng.choice([5, 10, 15])
    bor = rng.choice([1, 2, 4])
    mar = rng.choice([5, 10, 20])
    total = w_ + 2 * (pad + bor + mar)
    m = meta(W, "css-box-model", "box model", "m1w2-box-space", diff, trap="count both sides of padding, border and margin",
             hint="Horizontal space = content + 2 × (padding + border + margin).", expl=f"{w_} + 2×({pad} + {bor} + {mar}) = {total} px.")
    return nat(m, f"```css\n.tile {{ box-sizing: content-box; width: {w_}px; padding: {pad}px; border: {bor}px solid; margin: {mar}px; }}\n```\n\n"
                  f"How much horizontal space (in px) does one `.tile` take up including its margins?", total)


BLOCK_INLINE = [("`<div>`", True), ("`<p>`", True), ("`<h2>`", True), ("`<ul>`", True), ("`<span>`", False), ("`<a>`", False), ("`<strong>`", False), ("`<img>`", False)]


def block_msq(rng, diff):
    chosen = rng.sample(BLOCK_INLINE, 4)
    if all(b for _, b in chosen) or not any(b for _, b in chosen):
        return block_msq(rng, diff)
    m = meta(W, "html-structure", "block vs inline elements", "m1w2-block", diff, source=KNOW, hint="Block elements start on a new line and take the full width by default.",
             expl="Block by default: " + ", ".join(t for t, b in chosen if b) + ".")
    return msq(m, "Select all elements that are **block-level** by default.", chosen, rng)


def count_elements(rng, diff):
    i = rng.randrange(len(PAGES))
    soup = BeautifulSoup(PAGES[i], "html.parser")
    tag = rng.choice(sorted({t.name for t in soup.find_all(True)} - {"div", "section", "form"}))
    n = len(soup.find_all(tag))
    m = meta(W, "html-structure", "reading HTML structure", "m1w2-count-elements", diff, hint="Count opening tags of that name.", expl=f"There are {n} `<{tag}>` elements.")
    return nat(m, f"```html\n{PAGES[i]}\n```\n\nHow many `<{tag}>` elements are in this markup?", n)


THEORY = [
    ("An `id` value should be unique within a page, while a class can be shared by many elements.", True, "That is how HTML defines them."),
    ("Inline styles (the `style` attribute) are overridden by any rule in an external stylesheet.", False, "Inline styles win over stylesheet rules unless `!important` is used."),
    ("When two rules have equal specificity, the one that appears later wins.", True, "Source order breaks ties."),
    ("`margin` adds space inside the border, between the border and the content.", False, "That is padding; margin is outside the border."),
    ("The `alt` attribute of `<img>` gives text for screen readers and when the image fails to load.", True, "It is an accessibility requirement."),
    ("HTML is a programming language with loops and variables.", False, "HTML is a markup language."),
    ("The universal selector `*` has specificity (0, 0, 0).", True, "It adds nothing."),
    ("A `<span>` element starts on a new line by default.", False, "It is inline."),
]


def comp_group(rng):
    i = 0
    html = PAGES[i]
    s1, s2, s3 = "li.veg", "div > p", "#main .title"
    n1, n2 = count_matches(html, s1), count_matches(html, s2)
    pm = meta(W, "css-selectors", "styling one page", "m1w2-comp-css", "medium", hint="Match selectors against the markup.", expl="Matches computed with a CSS selector engine.")
    shared = f"```html\n{html}\n```"
    c1 = nat(meta(W, "css-selectors", "matching selectors", "m1w2-comp-css-a", "easy", trap="an element can carry several classes",
                  hint="Elements with class veg.", expl=f"`{s1}` matches {n1}."), f"How many elements does `{s1}` match?", n1)
    c2 = nat(meta(W, "css-selectors", "matching selectors", "m1w2-comp-css-b", "medium", trap="`>` means direct child only",
                  hint="Paragraphs that are direct children of the div.", expl=f"`{s2}` matches {n2}."), f"How many elements does `{s2}` match?", n2)
    c3 = mcq(meta(W, "css-selectors", "specificity", "m1w2-comp-css-c", "medium", methods=["specificity-count"], hint="Compare (ids, classes, elements).",
                  expl=f"`{s3}` = {specificity(s3)} beats `h1.title` = {specificity('h1.title')}."),
             "Rules `h1.title { color: red }` and `#main .title { color: blue }` both match the heading. What colour is it?", "Blue", ["Red", "Black (the default)", "Purple (the colours mix)"], rng)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [
        selector_count(rng, "easy"), selector_count(rng, "medium"), selector_count(rng, "hard"), selector_count(rng, "medium"),
        spec_winner(rng, "medium"), spec_winner(rng, "hard"), spec_value(rng, "medium"),
        box(rng, "easy", "content-box"), box(rng, "medium", "border-box"), box_space(rng, "medium"),
        block_msq(rng, "easy"), count_elements(rng, "easy"),
        wk.theory_pq(rng, "easy", THEORY, "html-structure", "HTML and CSS facts", "m1w2-theory-pq"),
        wk.theory_pq(rng, "medium", THEORY, "css-selectors", "HTML and CSS facts", "m1w2-theory-pq"),
    ]
    items += comp_group(rng)
    return items
