"""MAD I Week 7: Backend systems (official title).

Derived sub-topics: sessions and cookies (Flask session, cookie attributes) | caching (hit ratio, TTL, effective
access time) | background tasks and message queues (throughput, queue drain time) | storage choices.
Session/cookie items run a Flask app with the test client; cache/queue items are computed from the stated numbers
(an LRU cache is simulated).
"""
from __future__ import annotations

import math
import random
from collections import OrderedDict

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.mad1._util import KNOW, Week, meta

W = 7
wk = Week(W)

SESSION_APP = '''from flask import Flask, session

app = Flask(__name__)
app.secret_key = "dev-key"

@app.route("/visit")
def visit():
    session["n"] = session.get("n", 0) + 1
    return str(session["n"])

@app.route("/reset")
def reset():
    session.pop("n", None)
    return "reset"'''


def run_session(paths, clients):
    """paths: list of (client_index, path). Returns body of the last response."""
    g: dict = {"__name__": "mad1_w07_app"}
    exec(SESSION_APP, g)
    app = g["app"]
    cs = [app.test_client() for _ in range(clients)]
    body = None
    for ci, p in paths:
        body = cs[ci].get(p).get_data(as_text=True)
    return body


def code(t: str, lang: str = "python") -> str:
    return f"```{lang}\n{t}\n```"


def session_q(rng, diff):
    for _ in range(50):
        two = rng.random() < 0.5
        steps = [(rng.randrange(2) if two else 0, rng.choice(["/visit", "/visit", "/visit", "/reset"])) for _ in range(rng.randint(4, 6))]
        steps.append((steps[-1][0] if not two else rng.randrange(2), "/visit"))
        out = run_session(steps, 2 if two else 1)
        if out and out.isdigit():
            break
    lines = "\n".join(f"{i + 1}. Browser {'AB'[c]}: `GET {p}`" for i, (c, p) in enumerate(steps))
    m = meta(W, "sessions-cookies", "Flask sessions", "m1w7-session", diff, trap="each browser has its own session cookie" if two else "/reset removes the key, so the count restarts",
             hint="The session is stored per browser (in a signed cookie); follow each browser separately.", expl=f"The last response body is {out}.")
    who = "two browsers A and B (separate cookie jars)" if two else "one browser"
    return nat(m, f"{code(SESSION_APP)}\n\nRequests from {who}, in order:\n\n{lines}\n\nWhat is the body of the last response?", int(out))


def lru(rng, diff):
    cap = rng.choice([2, 3])
    seq = [rng.choice("ABCDE"[: cap + 2]) for _ in range(rng.randint(8, 10))]
    cache: OrderedDict = OrderedDict()
    hits, trace = 0, []
    for k in seq:
        if k in cache:
            hits += 1
            cache.move_to_end(k)
            trace.append(f"{k} hit")
        else:
            if len(cache) >= cap:
                cache.popitem(last=False)
            cache[k] = True
            trace.append(f"{k} miss")
    m = meta(W, "backend-storage", "caching", "m1w7-lru", diff, trap="a hit also refreshes the item's recency",
             hint="On a miss, insert and evict the least recently used key if full; on a hit, mark the key as most recently used.",
             expl=f"Trace: {', '.join(trace)}; {hits} hits out of {len(seq)} requests.")
    return nat(m, f"A server caches database results in an LRU cache that holds {cap} keys and starts empty. Requests arrive for keys: {', '.join(seq)}. How many are cache **hits**?", hits)


def eff_time(rng, diff):
    h = rng.choice([0.6, 0.75, 0.8, 0.9, 0.95])
    tc = rng.choice([1, 2, 5])
    td = rng.choice([20, 40, 50, 100])
    val = h * tc + (1 - h) * (tc + td)
    m = meta(W, "backend-storage", "caching", "m1w7-eff-time", diff, trap="a miss pays for the cache lookup AND the database",
             hint="Average = hit ratio × cache time + miss ratio × (cache time + database time).", expl=f"{h}×{tc} + {1 - h:.2f}×({tc}+{td}) = {val:g} ms.")
    return nat(m, f"A cache lookup takes {tc} ms. On a miss the app then queries the database, which takes {td} ms more. The hit ratio is {int(h * 100)}%. "
                  f"What is the average time per request in ms?", round(val, 4), tolerance=0.05)


def queue_q(rng, diff):
    jobs = rng.choice([120, 240, 300, 600])
    workers = rng.choice([2, 3, 4, 6])
    secs = rng.choice([2, 3, 5])
    rounds = math.ceil(jobs / workers)
    val = rounds * secs
    m = meta(W, "async-tasks", "background task queues", "m1w7-queue", diff, trap="workers run in parallel, so divide the jobs among them (round up)",
             hint="Each worker takes one job at a time.", expl=f"ceil({jobs}/{workers}) = {rounds} rounds × {secs} s = {val} s.")
    return nat(m, f"A web app puts {jobs} report-generation jobs on a task queue. {workers} worker processes each take one job at a time, and every job takes {secs} s. "
                  f"How many seconds until all jobs are done (ignore queue overhead)?", val)


COOKIE = [
    ("HttpOnly", "JavaScript in the page cannot read the cookie"),
    ("Secure", "the browser sends the cookie only over HTTPS"),
    ("Expires / Max-Age", "the cookie survives after the browser is closed until that time"),
    ("SameSite=Strict", "the cookie is not sent on requests started by other sites"),
]


def cookie_mcq(rng, diff):
    attr, what = wk.draw(rng, COOKIE)
    m = meta(W, "sessions-cookies", "cookie attributes", "m1w7-cookie", diff, source=KNOW, hint="Each attribute restricts how or when the browser uses the cookie.", expl=f"{attr}: {what}.")
    return mcq(m, f"Which cookie attribute makes sure that **{what}**?", attr, [a for a, _ in COOKIE if a != attr], rng)


CHOICES = [
    ("Storing each user's shopping cart for the length of a visit, small and short-lived", "Server-side session or signed cookie"),
    ("Sending 5,000 welcome emails after a sign-up campaign without blocking web requests", "Background task queue"),
    ("Keeping orders, payments and their relationships with strong consistency", "Relational database"),
    ("Serving the same expensive dashboard numbers to thousands of users each minute", "Cache with a short TTL"),
]
CH_OPTS = ["Server-side session or signed cookie", "Background task queue", "Relational database", "Cache with a short TTL"]


def choice_q(rng, diff):
    case, ans = wk.draw(rng, CHOICES)
    m = meta(W, "backend-storage", "choosing backend components", "m1w7-choice", diff, source=KNOW, hint="Match lifetime, consistency and latency needs to the tool.", expl=f"{ans}.")
    return mcq_fixed(m, f"Which backend component fits best?\n\n> {case}", CH_OPTS, ans)


THEORY = [
    ("HTTP is stateless, so login state is usually kept with a session identified by a cookie.", True, "The cookie links requests to the session."),
    ("Flask's default `session` is stored in a cookie signed with the app's secret key, so the client can read it but cannot change it undetected.", True, "It is signed, not encrypted."),
    ("A cache can always be used without any risk of serving stale data.", False, "Cached values can be out of date until they expire or are invalidated."),
    ("Long-running jobs should run inside the request handler so the user gets the result immediately.", False, "They block workers and time out; use a task queue."),
    ("A message queue lets producers and consumers work at different speeds.", True, "It buffers messages."),
    ("Cookies set by one website are sent by the browser to every other website too.", False, "Cookies are scoped to their domain."),
    ("Redis is an in-memory key-value store often used for caching and as a message broker.", True, "Both are common uses."),
    ("Changing Flask's `secret_key` keeps all existing sessions valid.", False, "Old cookies no longer verify, so sessions are lost."),
]


def comp_group(rng):
    cap = 3
    seq = list("ABCADBEAB")
    cache: OrderedDict = OrderedDict()
    hits, evicted = 0, []
    for k in seq:
        if k in cache:
            hits += 1
            cache.move_to_end(k)
        else:
            if len(cache) >= cap:
                evicted.append(cache.popitem(last=False)[0])
            cache[k] = True
    tc, td = 2, 40
    avg = (hits * tc + (len(seq) - hits) * (tc + td)) / len(seq)
    pm = meta(W, "backend-storage", "caching one workload", "m1w7-comp-cache", "medium", hint="Simulate the cache once.", expl="Computed by simulating the LRU cache.")
    shared = f"An LRU cache holding {cap} keys (initially empty) sits in front of a database. Keys requested in order: {', '.join(seq)}. A cache lookup costs {tc} ms; a miss costs {td} ms more for the database."
    c1 = nat(meta(W, "backend-storage", "caching", "m1w7-comp-cache-a", "easy", hint="Track the three most recently used keys.", expl=f"{hits} hits."), "How many hits?", hits)
    c2 = mcq(meta(W, "backend-storage", "caching", "m1w7-comp-cache-b", "medium", trap="a hit refreshes recency", hint="The least recently used key is evicted.",
                  expl=f"The first key evicted is {evicted[0]}."), "Which key is evicted first?", evicted[0], [k for k in "ABCDE" if k != evicted[0]][:3], rng)
    c3 = nat(meta(W, "backend-storage", "caching", "m1w7-comp-cache-c", "medium", hint="Total time / number of requests.", expl=f"{avg:g} ms on average."),
             "What is the average time per request in ms (two decimals)?", round(avg, 4), tolerance=0.01)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [
        session_q(rng, "medium"), session_q(rng, "hard"), lru(rng, "medium"), lru(rng, "hard"), eff_time(rng, "medium"), queue_q(rng, "easy"), queue_q(rng, "medium"),
        cookie_mcq(rng, "easy"), cookie_mcq(rng, "medium"), choice_q(rng, "easy"), choice_q(rng, "medium"),
        wk.theory_pq(rng, "easy", THEORY, "sessions-cookies", "backend facts", "m1w7-theory-pq"),
        wk.theory_pq(rng, "medium", THEORY, "backend-storage", "backend facts", "m1w7-theory-pq"),
    ]
    items += comp_group(rng)
    return items
