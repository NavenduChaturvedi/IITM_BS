"""MAD I Week 12: Application deployment (official title).

Derived sub-topics: deployment basics (WSGI servers, workers, environment configuration) | scaling (load balancing,
caching, CDNs) | cloud / PaaS concepts; availability.
Capacity, load-balancer assignment, availability and CDN numbers are computed from the stated parameters
(round robin and least-connections are simulated); configuration and platform facts are fixed tables.
"""
from __future__ import annotations

import random

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.mad1._util import KNOW, Week, meta

W = 12
wk = Week(W)


def capacity(rng, diff):
    servers = rng.choice([2, 3, 4])
    workers = rng.choice([2, 4, 8])
    ms = rng.choice([50, 100, 200, 250])
    val = servers * workers * 1000 // ms
    m = meta(W, "scaling-caching", "capacity planning", "m1w12-capacity", diff, trap="multiply servers × workers, then requests per worker per second",
             hint="Each worker serves 1000 / t requests per second; add up all workers on all servers.", expl=f"{servers} × {workers} × 1000/{ms} = {val} requests/s.")
    return nat(m, f"An app runs behind a load balancer on {servers} servers, each with a gunicorn process of {workers} synchronous workers. Every request takes {ms} ms of work. "
                  f"Ignoring all overheads, what is the maximum number of requests per second?", val)


def workers_needed(rng, diff):
    rps = rng.choice([120, 200, 300, 450])
    ms = rng.choice([40, 50, 80, 100])
    per = 1000 / ms
    import math
    val = math.ceil(rps / per)
    m = meta(W, "deployment-basics", "sizing workers", "m1w12-workers", diff, trap="round UP: a partial worker is a whole worker",
             hint="Workers = ceil(required rate / rate per worker).", expl=f"Each worker handles {per:g} req/s; ceil({rps}/{per:g}) = {val}.")
    return nat(m, f"Each request takes {ms} ms and a synchronous worker handles one request at a time. How many workers are needed to serve {rps} requests per second?", val)


def round_robin(rng, diff):
    n = rng.choice([3, 4])
    k = rng.randint(7, 20)
    start = rng.randint(1, n)
    server = (start - 1 + (k - 1)) % n + 1
    m = meta(W, "scaling-caching", "load balancing", "m1w12-round-robin", diff, trap="count from the server that takes request 1",
             hint="Round robin hands requests to servers 1, 2, …, n, then starts again.", expl=f"Request {k} goes to server {server}.")
    return nat(m, f"A round-robin load balancer has servers numbered 1 to {n}. Request 1 goes to server {start}, and each later request goes to the next server in order (wrapping around). "
                  f"Which server gets request {k}?", server)


def least_conn(rng, diff):
    n = 3
    dur = [rng.choice([1, 2, 3, 4]) for _ in range(7)]
    active = [[] for _ in range(n)]
    order = []
    for t, d in enumerate(dur):  # request t arrives at time t and lasts d time units
        for s in range(n):
            active[s] = [e for e in active[s] if e > t]
        s = min(range(n), key=lambda i: (len(active[i]), i))
        active[s].append(t + d)
        order.append(s + 1)
    k = rng.randint(4, 7)
    rows = ", ".join(f"R{i + 1} at t={i} lasting {d}" for i, d in enumerate(dur))
    m = meta(W, "scaling-caching", "load balancing", "m1w12-least-conn", diff, trap="a request finishing at time t is gone before a request arriving at t is placed",
             hint="Before each arrival, drop finished requests; send the new one to the server with the fewest active requests (lowest number on a tie).",
             expl="Assignments: " + ", ".join(f"R{i + 1}→S{s}" for i, s in enumerate(order)) + f"; R{k} goes to server {order[k - 1]}.")
    return nat(m, f"A least-connections load balancer has servers S1, S2, S3 and sends each new request to the server with the fewest requests in progress (ties go to the lowest number). "
                  f"Requests: {rows}. A request that ends at time t is finished before a request arriving at time t is placed. Which server number gets R{k}?", order[k - 1])


def downtime(rng, diff):
    sla = rng.choice([99.0, 99.5, 99.9, 99.95, 99.99])
    period = rng.choice([("a 30-day month", 30 * 24 * 60), ("a 365-day year", 365 * 24 * 60)])
    val = round(period[1] * (100 - sla) / 100, 2)
    m = meta(W, "cloud-platforms", "availability", "m1w12-downtime", diff, hint="Allowed downtime = (1 - availability) × period.", expl=f"{100 - sla:g}% of {period[1]:,} minutes = {val:g} minutes.")
    return nat(m, f"A hosting plan promises {sla}% availability. How many minutes of downtime does that allow in {period[0]}? (two decimals)", val, tolerance=0.05)


def cdn(rng, diff):
    views = rng.choice([10000, 50000, 100000])
    size = rng.choice([2, 4, 5])  # MB of static files per view
    hit = rng.choice([0.8, 0.9, 0.95])
    val = round(views * size * (1 - hit), 2)
    m = meta(W, "scaling-caching", "CDNs", "m1w12-cdn", diff, trap="only CDN misses reach the origin", hint="Origin traffic = total static traffic × miss ratio.",
             expl=f"{views:,} × {size} MB × {1 - hit:.2f} = {val:g} MB.")
    return nat(m, f"A site gets {views:,} page views a day; each view needs {size} MB of static files. A CDN serves them with a {int(hit * 100)}% hit ratio. "
                  f"How many MB a day are still served by the origin server?", val, tolerance=0.5)


CONFIG = [
    ("the database password", "An environment variable (or secret store) read at start-up"),
    ("`DEBUG = True` on the production server", "Never: debug mode must be off in production"),
    ("the Flask `SECRET_KEY`", "An environment variable (or secret store) read at start-up"),
]


def config_mcq(rng, diff):
    what, ans = wk.draw(rng, CONFIG)
    opts = ["An environment variable (or secret store) read at start-up", "Hard-coded in app.py and committed to Git", "Never: debug mode must be off in production", "In a comment in the HTML template"]
    m = meta(W, "deployment-basics", "configuration", "m1w12-config", diff, source=KNOW, trap="secrets must not be committed to the repository",
             hint="Keep configuration and secrets out of the code.", expl=f"{ans}.")
    return mcq_fixed(m, f"Where should {what} go when deploying?", opts, ans)


WSGI = [  # (what is done, correct effect, sub-topic, hint)
    ("running `gunicorn -w 4 app:app`", "It starts gunicorn with 4 worker processes serving the object `app` from `app.py`", "WSGI servers",
     "In gunicorn, `-w` sets the number of workers and `module:variable` names the WSGI app."),
    ("serving production traffic with `flask run`", "It uses Flask's development server, which is not meant for production traffic", "WSGI servers",
     "`flask run` starts the built-in development server."),
    ("setting the environment variable `FLASK_DEBUG=0`", "It turns off debug mode when the app is started with `flask run`", "configuration",
     "FLASK_DEBUG controls Flask's debug mode."),
]
WSGI_EXTRA = "It uploads the app's static files to a CDN"


def wsgi_mcq(rng, diff):
    what, ans, sub, hint = wk.draw(rng, WSGI)
    m = meta(W, "deployment-basics", sub, "m1w12-wsgi", diff, source=KNOW, hint=hint, expl=f"{ans}.")
    return mcq(m, f"What is the effect of {what}?", ans, [a for _, a, _, _ in WSGI if a != ans] + [WSGI_EXTRA], rng)


THEORY = [
    ("A WSGI server such as gunicorn sits between the web server/load balancer and the Flask app.", True, "Flask apps are WSGI callables."),
    ("Horizontal scaling means adding more servers; vertical scaling means a bigger server.", True, "That is the usual distinction."),
    ("Flask's built-in development server is recommended for production.", False, "Use a production WSGI server."),
    ("With several app servers behind a load balancer, server-side sessions kept in one server's memory work for every request.", False, "Other servers do not see that memory; use shared storage or signed cookies."),
    ("A CDN stores copies of static files close to users.", True, "That cuts latency and origin load."),
    ("A PaaS such as Render or Heroku runs your app without you managing the servers' operating system.", True, "The platform manages it."),
    ("Environment variables are a good place for secrets such as API keys.", True, "They keep secrets out of code."),
    ("Adding more workers always increases throughput without limit.", False, "CPU, memory and the database eventually limit it."),
]


def comp_group(rng):
    servers, workers, ms = 3, 4, 125
    cap = servers * workers * 1000 // ms
    load = rng.choice([60, 80, 100])
    pm = meta(W, "scaling-caching", "planning one deployment", "m1w12-comp-deploy", "medium", hint="Work out capacity first.", expl="Computed from the stated numbers.")
    shared = f"A Flask app runs on {servers} servers behind a round-robin load balancer; each server runs gunicorn with {workers} synchronous workers; every request takes {ms} ms."
    c1 = nat(meta(W, "scaling-caching", "capacity planning", "m1w12-comp-deploy-a", "easy", hint="servers × workers × 1000/ms.", expl=f"{cap} requests/s."),
             "What is the maximum throughput in requests per second?", cap)
    util = round(100 * load / cap, 2)
    c2 = nat(meta(W, "scaling-caching", "capacity planning", "m1w12-comp-deploy-b", "medium", hint="load / capacity × 100.", expl=f"{load}/{cap} = {util}%."),
             f"At a steady load of {load} requests/s, what percentage of capacity is used? (two decimals)", util, tolerance=0.01)
    c3 = mcq(meta(W, "deployment-basics", "sessions when scaling", "m1w12-comp-deploy-c", "medium", source=KNOW, trap="round robin sends a user's requests to different servers",
                  hint="Where does each request land?", expl="A user's requests land on different servers, so per-server memory sessions break; use signed cookies or a shared store."),
             "The app keeps logged-in users in a Python dict inside each server process. What goes wrong?",
             "Users appear logged out when a request lands on a different server or worker",
             ["Nothing: round robin always sends a user to the same server", "The load balancer rejects requests with cookies", "gunicorn refuses to start more than one worker"], rng)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [
        capacity(rng, "easy"), workers_needed(rng, "medium"), round_robin(rng, "easy"), least_conn(rng, "hard"), downtime(rng, "medium"), cdn(rng, "medium"),
        config_mcq(rng, "easy"), config_mcq(rng, "medium"), wsgi_mcq(rng, "easy"), wsgi_mcq(rng, "medium"),
        wk.theory_pq(rng, "easy", THEORY, "deployment-basics", "deployment facts", "m1w12-theory-pq"),
        wk.theory_pq(rng, "medium", THEORY, "scaling-caching", "deployment facts", "m1w12-theory-pq"),
    ]
    items += comp_group(rng)
    return items
