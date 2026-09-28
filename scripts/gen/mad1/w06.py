"""MAD I Week 6: APIs and REST APIs (official title).

Derived sub-topics: REST principles (resources, statelessness, uniform interface) | HTTP methods and status codes for
CRUD; idempotence | JSON request/response bodies.
Sequence items run the requests against the small JSON API shown, with Flask's test client; status-code and
method-choice items are fixed tables (independent_solve_match).
"""
from __future__ import annotations

import json
import random

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.mad1._util import KNOW, Week, meta

W = 6
wk = Week(W)

API = '''from flask import Flask, request, jsonify

app = Flask(__name__)
books = {1: {"title": "Guide", "qty": 2}}
next_id = 2

@app.route("/books", methods=["GET"])
def list_books():
    return jsonify(books)

@app.route("/books", methods=["POST"])
def create_book():
    global next_id
    data = request.get_json()
    if not data or "title" not in data:
        return jsonify(error="title required"), 400
    books[next_id] = {"title": data["title"], "qty": data.get("qty", 0)}
    next_id += 1
    return jsonify(id=next_id - 1), 201

@app.route("/books/<int:bid>", methods=["PUT"])
def replace_book(bid):
    if bid not in books:
        return jsonify(error="not found"), 404
    data = request.get_json()
    books[bid] = {"title": data["title"], "qty": data.get("qty", 0)}
    return jsonify(books[bid]), 200

@app.route("/books/<int:bid>", methods=["DELETE"])
def delete_book(bid):
    if bid not in books:
        return jsonify(error="not found"), 404
    del books[bid]
    return "", 204'''


def run_seq(seq):
    """Run a list of (method, path, json) on a fresh copy of the API; return [(status, json or None)], final books."""
    g: dict = {"__name__": "mad1_w06_api"}
    exec(API, g)
    app = g["app"]
    out = []
    with app.test_client() as c:
        for method, path, body in seq:
            r = c.open(path, method=method, json=body)
            out.append((r.status_code, r.get_json(silent=True)))
    return out, g["books"]


def code(t: str, lang: str = "python") -> str:
    return f"```{lang}\n{t}\n```"


def seq_md(seq) -> str:
    return "\n".join(f"{i + 1}. `{m} {p}`" + (f" with JSON `{json.dumps(b)}`" if b is not None else "") for i, (m, p, b) in enumerate(seq))


def rand_seq(rng, n):
    seq = []
    for _ in range(n):
        k = rng.choice(["post", "post", "put", "delete", "delete", "post-bad"])
        bid = rng.randint(1, 4)
        if k == "post":
            seq.append(("POST", "/books", {"title": rng.choice(["Swami", "Rusty", "Notes", "Atlas"]), "qty": rng.randint(1, 5)}))
        elif k == "post-bad":
            seq.append(("POST", "/books", {"qty": 3}))
        elif k == "put":
            seq.append(("PUT", f"/books/{bid}", {"title": "New", "qty": rng.randint(1, 5)}))
        else:
            seq.append(("DELETE", f"/books/{bid}", None))
    return seq


def final_count(rng, diff):
    for _ in range(100):
        seq = rand_seq(rng, rng.choice([4, 5]))
        res, books = run_seq(seq)
        codes = {s for s, _ in res}
        if len(codes) >= 3:
            break
    m = meta(W, "rest-methods-status", "state after a sequence of API calls", "m1w6-seq-count", diff, trap="failed requests (400, 404) change nothing",
             hint="Apply the requests in order; track which ids exist.", expl=f"Status codes {[s for s, _ in res]}; {len(books)} book(s) remain: ids {sorted(books)}.")
    return nat(m, f"{code(API)}\n\nStarting from a fresh server, these requests are sent in order:\n\n{seq_md(seq)}\n\nHow many books does `GET /books` list afterwards?", len(books))


def last_status(rng, diff):
    for _ in range(100):
        seq = rand_seq(rng, rng.choice([3, 4]))
        res, _ = run_seq(seq)
        if res[-1][0] != 201:
            break
    st = res[-1][0]
    m = meta(W, "rest-methods-status", "status codes in a sequence", "m1w6-seq-status", diff, trap="ids are never reused after a delete; a deleted id gives 404",
             hint="Track which ids exist after each request.", expl=f"Status codes in order: {[s for s, _ in res]}; the last is {st}.")
    return nat(m, f"{code(API)}\n\nStarting from a fresh server:\n\n{seq_md(seq)}\n\nWhat status code does the **last** request get?", st)


def repeat_q(rng, diff):
    kind = rng.choice(["POST", "PUT", "DELETE"])
    req = {"POST": ("POST", "/books", {"title": "Atlas", "qty": 1}), "PUT": ("PUT", "/books/1", {"title": "Guide", "qty": 9}), "DELETE": ("DELETE", "/books/1", None)}[kind]
    n = rng.choice([2, 3])
    res, books = run_seq([req] * n)
    ask = rng.choice(["count", "codes"])
    if ask == "count":
        val = len(books)
        m = meta(W, "rest-methods-status", "idempotence in practice", "m1w6-repeat", diff, trap="POST is not idempotent; PUT and DELETE are",
                 hint="Does repeating the request change the state again?", expl=f"After {n} identical {kind} requests, {val} book(s) exist (codes {[s for s, _ in res]}).")
        return nat(m, f"{code(API)}\n\nOn a fresh server, the request {req_md(req)} is sent {n} times. How many books exist afterwards?", val)
    codes = [s for s, _ in res]
    cands = [[a] + [b] * (n - 1) for a in (200, 201, 204) for b in (200, 201, 204, 404)]
    wrong = rng.sample([str(c) for c in cands if c != codes], 3)
    m = meta(W, "rest-methods-status", "idempotence in practice", "m1w6-repeat-codes", diff, trap="idempotent means same STATE, not necessarily the same status code",
             hint="Run the requests one after another against the code.", expl=f"Status codes: {codes}.")
    return mcq(m, f"{code(API)}\n\nOn a fresh server, the request {req_md(req)} is sent {n} times. Which status codes are returned, in order?", str(codes), wrong, rng)


def req_md(req):
    m, p, b = req
    return f"`{m} {p}`" + (f" with JSON `{json.dumps(b)}`" if b is not None else "")


STATUS = [  # (situation, code, why, trap)
    ("A POST to /books created a new book.", "201 Created", "a new resource was created", "201 is more precise than 200 for a creation"),
    ("A DELETE succeeded and there is nothing to send back.", "204 No Content", "success with an empty body", "204 is more precise than 200 when there is no body"),
    ("A GET asks for /books/99, which does not exist.", "404 Not Found", "the resource does not exist", "not 400: the request itself is well-formed"),
    ("A POST body is missing the required title field.", "400 Bad Request", "the client sent invalid data", None),
    ("A client sends PATCH to a URL that only supports GET and POST.", "405 Method Not Allowed", "the URL exists but not for this method", "405, not 404: the resource exists"),
    ("A POST tries to create a user whose email is already registered.", "409 Conflict", "the request conflicts with the current state", None),
    ("The request has no valid token for a protected endpoint.", "401 Unauthorized", "the client is not authenticated", "401 = not authenticated; 403 = authenticated but not allowed"),
]
CODES = [s[1] for s in STATUS] + ["200 OK", "500 Internal Server Error"]


def rest_status(rng, diff):
    case, ans, why, trap = wk.draw(rng, STATUS)
    m = meta(W, "rest-methods-status", "choosing status codes", "m1w6-rest-status", diff, source=KNOW, methods=["status-code-choice"],
             trap=trap, hint="2xx success, 4xx client error; pick the most specific code.", expl=f"{ans}: {why}.")
    return mcq(m, f"Which status code should a REST API return?\n\n> {case}", ans, rng.sample([c for c in CODES if c != ans], 3), rng)


ROUTES = [
    ("Get the list of all orders", "`GET /orders`"),
    ("Create a new order", "`POST /orders`"),
    ("Replace order 7 completely with new data", "`PUT /orders/7`"),
    ("Change only the status field of order 7", "`PATCH /orders/7`"),
    ("Remove order 7", "`DELETE /orders/7`"),
    ("Get order 7", "`GET /orders/7`"),
]
ALL_ROUTES = [r for _, r in ROUTES] + ["`POST /orders/7/delete`", "`GET /getOrders`", "`POST /orders/7`"]


def rest_method(rng, diff):
    case, ans = wk.draw(rng, ROUTES)
    m = meta(W, "rest-principles", "resource URLs and methods", "m1w6-rest-method", diff, source=KNOW, trap="REST URLs name resources; the method says what to do",
             hint="Collection URL for list/create, item URL for read/replace/update/delete.", expl=f"{ans}.")
    return mcq(m, f"Which request is the RESTful way to do this?\n\n> {case}", ans, rng.sample([r for r in ALL_ROUTES if r != ans], 3), rng)


def json_q(rng, diff):
    doc = {"order": 17, "items": [{"sku": "P1", "qty": rng.randint(1, 4)}, {"sku": "P2", "qty": rng.randint(1, 4)}, {"sku": "P3", "qty": rng.randint(1, 4)}],
           "paid": rng.choice([True, False]), "notes": None}
    expr = rng.choice(['data["items"][1]["qty"]', 'len(data["items"])', 'sum(i["qty"] for i in data["items"])', 'data["items"][-1]["qty"] * 10'])
    val = eval(expr, {"data": doc})
    m = meta(W, "json-apis", "reading JSON", "m1w6-json", diff, trap="list indices start at 0", hint="`request.get_json()` gives dicts and lists.", expl=f"`{expr}` = {val}.")
    return nat(m, f"A client POSTs this JSON body:\n\n```json\n{json.dumps(doc, indent=2)}\n```\n\nIn the view, `data = request.get_json()`. What is `{expr}`?", val)


THEORY = [
    ("In REST, each request carries all the information the server needs; the server keeps no client session state between requests.", True, "That is statelessness."),
    ("PUT is idempotent: sending the same PUT twice leaves the resource in the same state as sending it once.", True, "PUT replaces the resource with the same data."),
    ("POST is idempotent.", False, "Each POST can create a new resource."),
    ("A REST API must return HTML.", False, "Any representation works; JSON is common."),
    ("`jsonify(...)` sets the Content-Type header to application/json.", True, "That is its purpose."),
    ("Using verbs in URLs, such as `/deleteBook?id=3`, is the recommended REST style.", False, "URLs name resources; the HTTP method is the verb."),
    ("A 204 No Content response has no body.", True, "By definition."),
    ("GET requests should change server data.", False, "GET is safe: it must not change state."),
]


def comp_group(rng):
    seq = [("POST", "/books", {"title": "Swami", "qty": 3}), ("POST", "/books", {"qty": 1}), ("DELETE", "/books/1", None),
           ("PUT", "/books/1", {"title": "Guide", "qty": 5}), ("POST", "/books", {"title": "Atlas"})]
    res, books = run_seq(seq)
    codes = [s for s, _ in res]
    pm = meta(W, "rest-methods-status", "tracing an API session", "m1w6-comp-rest", "medium", hint="Track the books dict after every request.", expl="Computed with Flask's test client.")
    shared = f"{code(API)}\n\nStarting from a fresh server, these requests are sent in order:\n\n{seq_md(seq)}"
    c1 = nat(meta(W, "rest-methods-status", "status codes in a sequence", "m1w6-comp-rest-a", "easy", trap="the body has no title", hint="Look at the validation check.",
                  expl=f"Request 2 has no title, so `create_book` returns 400 before touching `books` or `next_id`."), "What status code does request 2 get?", codes[1])
    c2 = nat(meta(W, "rest-methods-status", "status codes in a sequence", "m1w6-comp-rest-b", "medium", trap="book 1 was deleted by request 3, and PUT here does not create",
                  hint="Does book 1 exist when request 4 arrives?", expl=f"Request 3 deleted book 1, and `replace_book` answers 404 for a missing id, so request 4 gets {codes[3]}."), "What status code does request 4 get?", codes[3])
    new_id = res[4][1]["id"]
    c3 = nat(meta(W, "rest-methods-status", "ids after deletes", "m1w6-comp-rest-c", "hard", trap="a failed POST does not use up an id; next_id only grows on success",
                  hint="next_id starts at 2 and grows only when a book is created.", expl=f"Only request 1 created a book (id 2), so next_id is 3 and request 5 returns id {new_id}."), "Which `id` does request 5 return?", new_id)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [
        final_count(rng, "medium"), final_count(rng, "hard"), last_status(rng, "medium"), last_status(rng, "hard"), repeat_q(rng, "medium"), repeat_q(rng, "hard"),
        rest_status(rng, "easy"), rest_status(rng, "medium"), rest_method(rng, "easy"), rest_method(rng, "medium"), json_q(rng, "easy"),
        wk.theory_pq(rng, "easy", THEORY, "rest-principles", "REST facts", "m1w6-theory-pq"),
        wk.theory_pq(rng, "medium", THEORY, "rest-methods-status", "REST facts", "m1w6-theory-pq"),
    ]
    items += comp_group(rng)
    return items
