"""MAD I Week 5: Controllers: business logic (official title).

Derived sub-topics: Flask routing (rules, converters, methods) | request data (args, form) and responses (status codes,
redirects, url_for) | business rules and validation in view functions.
Every answer comes from running the app shown with Flask's test client (Flask 3.x / Werkzeug 3.x behaviour).
"""
from __future__ import annotations

import random

from flask import Flask

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.mad1._util import KNOW, Week, meta

W = 5
wk = Week(W)

HEADER = """from flask import Flask, request, redirect, url_for

app = Flask(__name__)"""
BLOCKS = {
    "home": '''@app.route("/")
def home():
    return "home"''',
    "item": '''@app.route("/items/<int:item_id>")
def item(item_id):
    return f"item {item_id}"''',
    "item_by_name": '''@app.route("/items/<name>")
def item_by_name(name):
    return f"name {name}"''',
    "profile": '''@app.route("/user/<username>", methods=["GET", "POST"])
def profile(username):
    if request.method == "POST":
        return "updated", 201
    return f"hello {username}"''',
    "search": '''@app.route("/search")
def search():
    q = request.args.get("q", "none")
    page = request.args.get("page", 1, type=int)
    return f"{q}:{page}"''',
    "login": '''@app.route("/login", methods=["POST"])
def login():
    if request.form.get("pwd") == "secret":
        return redirect(url_for("profile", username=request.form["user"]))
    return "bad login", 401''',
    "about": '''@app.route("/about/")
def about():
    return "about"''',
}
NEEDS = {"login": ["profile"], "item": ["item_by_name"], "item_by_name": ["item"]}  # views a block depends on or interacts with
APP = HEADER + "\n\n" + "\n\n".join(BLOCKS.values())


def app_src(keys) -> str:
    order = [k for k in BLOCKS if k in set(keys)]
    return HEADER + "\n\n" + "\n\n".join(BLOCKS[k] for k in order)


def small_app(rng, target: str) -> str:
    keys = {target, *NEEDS.get(target, [])}
    while len(keys) < 3:
        keys.add(rng.choice(list(BLOCKS)))
    return app_src(keys)


def build_app(src: str = None) -> Flask:
    g: dict = {"__name__": "mad1_w05_app"}
    exec(src or APP, g)
    app = g["app"]
    app.config["TESTING"] = True
    return app


def hit(method: str, path: str, data=None, src: str = None):
    app = build_app(src)
    with app.test_client() as c:
        r = c.open(path, method=method, data=data)
        return r.status_code, r.get_data(as_text=True), r.headers.get("Location")


def code(t: str, lang: str = "python") -> str:
    return f"```{lang}\n{t}\n```"


REQS = [  # (method, path, form data, view whose rule is involved)
    ("GET", "/items/42", None, "item"), ("GET", "/items/pen", None, "item"), ("GET", "/items/4.5", None, "item"), ("POST", "/items/42", None, "item"),
    ("GET", "/user/asha", None, "profile"), ("POST", "/user/asha", None, "profile"), ("GET", "/search?q=flask&page=3", None, "search"), ("GET", "/search?page=two", None, "search"),
    ("GET", "/search", None, "search"), ("GET", "/login", None, "login"), ("POST", "/login", {"user": "dev", "pwd": "secret"}, "login"),
    ("POST", "/login", {"user": "dev", "pwd": "x"}, "login"), ("GET", "/about", None, "about"), ("GET", "/about/", None, "about"), ("GET", "/users/asha", None, "profile"),
]


WHY = {
    ("GET", "/items/42"): "The `int` converter accepts 42, so `item` handles it.",
    ("GET", "/items/pen"): "`pen` is not an integer, so the `int` rule does not match and `/items/<name>` handles it.",
    ("GET", "/items/4.5"): "`4.5` is not an integer, so the `int` rule does not match and `/items/<name>` handles it.",
    ("POST", "/items/42"): "The URL matches, but these rules allow only GET, so the method is not allowed.",
    ("GET", "/login"): "`/login` exists but accepts only POST.",
    ("GET", "/about"): "The rule is `/about/` (trailing slash), so Werkzeug redirects `/about` there with 308.",
    ("GET", "/users/asha"): "No rule starts with `/users/` (the profile rule is `/user/<username>`).",
    ("POST", "/login"): "With the right password the view redirects (302) to the profile URL; otherwise it returns 401.",
    ("POST", "/user/asha"): "The profile view returns `('updated', 201)` for POST.",
}


def req_md(method, path, data):
    return f"`{method} {path}`" + (f" with form data `{data}`" if data else "")


def status_q(rng, diff):
    method, path, data, view = wk.draw(rng, REQS)
    src = small_app(rng, view)
    st, body, loc = hit(method, path, data, src)
    trap = {405: "the URL exists but not for this method: 405, not 404", 404: "no rule matches this URL", 308: "a rule ending in / redirects the URL without the slash",
            302: "redirect() answers 302 by default", 201: "the view returns an explicit status", 401: "the view returns an explicit status"}.get(st)
    m = meta(W, "flask-routing", "routing and status codes", "m1w5-status", diff, methods=["route-matching"], trap=trap,
             hint="Find the rule that matches the path (converters must accept the value), then check the method, then what the view returns.",
             expl=f"The app answers {st}" + (f" with body `{body}`." if st < 300 else f" (Location: `{loc}`)." if loc else ".") + " " + WHY.get((method, path.split("?")[0]), ""))
    return nat(m, f"{code(src)}\n\nWhat HTTP status code does the app return for {req_md(method, path, data)}?", st)


def body_q(rng, diff):
    method, path, data, view = wk.draw(rng, [r for r in REQS if hit(*r[:3])[0] == 200])
    src = small_app(rng, view)
    st, body, _ = hit(method, path, data, src)
    others = {"item 42", "name 42", "name pen", "item pen", "hello asha", "flask:3", "flask:1", "none:1", "two:1", "none:two", "home", "about", "hello username"}
    wrong = rng.sample(sorted(others - {body}), 3)
    trap = ("the int converter only accepts digits, so the next rule matches" if "item_by_name" in body or body.startswith("name") else
            "type=int falls back to the default when conversion fails" if path.startswith("/search?page=two") else "missing query parameters use the default" if path == "/search" else None)
    m = meta(W, "request-response", "request data and responses", "m1w5-body", diff, methods=["route-matching"], trap=trap,
             hint="Match the rule, then evaluate the view with the URL variables and query arguments.", expl=f"The response body is `{body}`. " + WHY.get((method, path.split("?")[0]),
                 "`request.args.get` returns the default when a parameter is missing, and `type=int` also falls back to the default when conversion fails." if path.startswith("/search") else ""))
    return mcq(m, f"{code(src)}\n\nWhat is the response body for {req_md(method, path, data)}?", f"`{body}`", [f"`{w}`" for w in wrong], rng)


def url_for_q(rng, diff):
    cases = [("url_for('profile', username='asha')", ), ("url_for('item', item_id=7)", ), ("url_for('search', q='mad', page=2)", ),
             ("url_for('profile', username='dev', tab='posts')", ), ("url_for('about')", )]
    expr = wk.draw(rng, cases)[0]
    app = build_app()
    with app.test_request_context():
        from flask import url_for  # noqa: F401  (used by eval)
        val = eval(expr, {"url_for": url_for})
    wrong_pool = ["/user?username=asha", "/profile/asha", "/items/item_id=7", "/items?item_id=7", "/search/mad/2", "/search?page=2&q=mad", "/user/dev/posts",
                  "/user/dev#tab=posts", "/about", "/about/", "/user/asha", "/items/7", "/search?q=mad&page=2", "/user/dev?tab=posts"]
    wrong = rng.sample([w for w in wrong_pool if w != val], 3)
    m = meta(W, "request-response", "url_for", "m1w5-url-for", diff, trap="arguments that are not URL variables become query-string parameters",
             hint="url_for builds the URL of the named view: URL variables fill the rule, extra arguments go to the query string.", expl=f"`{expr}` returns `{val}`.")
    return mcq(m, f"{code(APP)}\n\nInside a request, what does `{expr}` return?", f"`{val}`", [f"`{w}`" for w in wrong], rng)


def methods_msq(rng, diff):
    opts = [("GET /user/asha", "GET", "/user/asha"), ("POST /user/asha", "POST", "/user/asha"), ("GET /login", "GET", "/login"), ("POST /login", "POST", "/login"),
            ("DELETE /user/asha", "DELETE", "/user/asha"), ("POST /search", "POST", "/search"), ("GET /search", "GET", "/search")]
    chosen = rng.sample(opts, 4)
    flags = [hit(mth, pth, {"user": "u", "pwd": "p"} if mth == "POST" else None)[0] != 405 for _, mth, pth in chosen]
    if all(flags) or not any(flags):
        return methods_msq(rng, diff)
    m = meta(W, "flask-routing", "allowed methods", "m1w5-methods", diff, methods=["route-matching"], trap="a route without `methods=` accepts only GET (and HEAD, OPTIONS)",
             hint="Check each rule's `methods` list; the default is GET only.", expl="Allowed (not 405): " + ", ".join(t for (t, _, _), f in zip(chosen, flags) if f) + ".")
    return msq(m, f"{code(APP)}\n\nSelect all requests that are **not** answered with 405 Method Not Allowed.", [(f"`{t}`", f) for (t, _, _), f in zip(chosen, flags)], rng)


MVC5 = [
    ("Checking that a submitted age is between 18 and 60 before saving it", "Controller"),
    ("Deciding to redirect to the dashboard after a successful login", "Controller"),
    ("Choosing the colour of the error message", "View"),
    ("The table that stores user accounts", "Model"),
]

THEORY = [
    ("A Flask view function may return a (body, status) tuple to set the status code.", True, "For example `return 'created', 201`."),
    ("`request.args` holds the form fields of a POST request.", False, "`request.args` is the query string; form fields are in `request.form`."),
    ("`redirect()` makes the browser send a new request to another URL.", True, "The response carries a Location header."),
    ("With the `<int:id>` converter, the view receives `id` as a string.", False, "The converter turns it into an int."),
    ("`url_for` builds URLs from view function names, so templates do not hard-code paths.", True, "Changing a rule does not break links."),
    ("Business rules such as 'stock cannot go below zero' belong in the controller or model, not in the template.", True, "Templates only present data."),
    ("`request.form.get('x')` raises an error when field x is missing.", False, "`.get` returns None; `request.form['x']` raises."),
]


def comp_group(rng):
    reqs = [("GET", "/search?q=jinja", None), ("POST", "/login", {"user": "asha", "pwd": "secret"}), ("GET", "/items/0", None)]
    (s1, b1, _), (s2, b2, l2), (s3, b3, _) = (hit(*r) for r in reqs)
    pm = meta(W, "flask-routing", "tracing requests through one app", "m1w5-comp-flask", "medium", methods=["route-matching"], hint="Match, check method, run the view.",
              expl="Computed with Flask's test client.")
    c1 = mcq(meta(W, "request-response", "query arguments", "m1w5-comp-flask-a", "easy", trap="page is missing, so the default 1 is used", hint="Missing arguments take the default.",
                  expl=f"Body `{b1}`."), f"What is the body of the response to `{reqs[0][0]} {reqs[0][1]}`?", f"`{b1}`", ["`jinja:None`", "`jinja:`", "`none:1`"], rng)
    c2 = mcq(meta(W, "request-response", "redirects", "m1w5-comp-flask-b", "medium", trap="url_for builds the path from the profile rule", hint="Correct password: redirect to the profile URL.",
                  expl=f"Status {s2}, Location `{l2}`."), "What does the app answer to `POST /login` with form data `{'user': 'asha', 'pwd': 'secret'}`?",
             f"Status {s2} redirecting to `{l2}`", ["Status 200 with body `hello asha`", "Status 401 with body `bad login`", "Status 302 redirecting to `/profile/asha`"], rng)
    c3 = mcq(meta(W, "flask-routing", "converters", "m1w5-comp-flask-c", "medium", trap="0 is a valid int", hint="Does 0 satisfy the int converter?", expl=f"Body `{b3}`."),
             "What is the body of the response to `GET /items/0`?", f"`{b3}`", ["`name 0`", "`item None`", "404 Not Found page"], rng)
    return comprehension(pm, code(APP), [c1, c2, c3])


def mvc5(rng, diff):
    case, ans = wk.draw(rng, MVC5)
    m = meta(W, "business-logic", "where business rules live", "m1w5-mvc", diff, source=KNOW, hint="Model = data; View = presentation; Controller = request handling and rules.", expl=f"{ans}.")
    return mcq_fixed(m, f"In an MVC web app, where does this belong?\n\n> {case}", ["Model", "View", "Controller"], ans)


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [
        status_q(rng, "easy"), status_q(rng, "medium"), status_q(rng, "hard"), status_q(rng, "medium"),
        body_q(rng, "medium"), body_q(rng, "hard"), url_for_q(rng, "medium"), url_for_q(rng, "easy"), methods_msq(rng, "medium"), mvc5(rng, "easy"),
        wk.theory_pq(rng, "easy", THEORY, "request-response", "Flask controller facts", "m1w5-theory-pq"),
        wk.theory_pq(rng, "medium", THEORY, "flask-routing", "Flask controller facts", "m1w5-theory-pq"),
    ]
    items += comp_group(rng)
    return items
