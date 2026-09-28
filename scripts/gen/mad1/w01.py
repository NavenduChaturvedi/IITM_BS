"""MAD I Week 1: Basic terminologies of the Web (official title).

Derived sub-topics: client-server model, URLs, DNS, ports | HTTP requests/responses, methods, status codes, headers |
simple response-time arithmetic (latency, bandwidth, request counts).
URL parts are computed with urllib.parse; times are computed from the stated numbers; status-code and method
facts are fixed tables (answer_source independent_solve_match, confirmed by the blind pass).
"""
from __future__ import annotations

import random
from urllib.parse import parse_qs, urlsplit

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.mad1._util import KNOW, Week, meta

W = 1
wk = Week(W)

URLS = [
    "https://shop.example.in:8443/cart/items?id=42&qty=3#summary",
    "http://api.example.org/v2/users/17/orders?status=paid&page=2&sort=date",
    "https://learn.example.edu/courses/mad1/week-1/notes.html",
    "http://localhost:5000/search?q=flask+routing&lang=en",
    "https://docs.example.com:443/guide/intro?ref=home",
]
DEFAULT_PORT = {"http": 80, "https": 443}


def url_part(rng, diff, ask):
    u = wk.draw(rng, URLS)
    parts = urlsplit(u)
    if ask == "port":
        val = parts.port or DEFAULT_PORT[parts.scheme]
        m = meta(W, "web-client-server", "URLs and ports", "m1w1-url-port", diff, trap="no port in the URL means the scheme's default port",
                 hint="An explicit :port wins; otherwise http uses 80 and https 443.", expl=f"The request goes to port {val}.")
        return nat(m, f"To which TCP port does a browser connect for this URL?\n\n`{u}`", val)
    if ask == "params":
        val = len(parse_qs(parts.query))
        if val == 0:
            return url_part(rng, diff, ask)
        m = meta(W, "web-client-server", "URL structure", "m1w1-url-params", diff, trap="the fragment after # is not part of the query string",
                 hint="The query string sits between ? and #; parameters are separated by &.", expl=f"Query string `{parts.query}` has {val} parameter(s).")
        return nat(m, f"How many query parameters does this URL carry?\n\n`{u}`", val)
    if ask == "path-segments":
        segs = [s for s in parts.path.split("/") if s]
        m = meta(W, "web-client-server", "URL structure", "m1w1-url-path", diff, hint="The path starts after the host (and port) and ends at ? or #.",
                 expl=f"Path `{parts.path}` has {len(segs)} segments.")
        return nat(m, f"How many non-empty path segments (parts separated by `/`) does the path of this URL have?\n\n`{u}`", len(segs))
    host = parts.hostname
    m = meta(W, "web-client-server", "URL structure", "m1w1-url-host", diff, source="computed", hint="The host sits between :// and the next : or /.",
             expl=f"The host name is `{host}`; DNS resolves it to an IP address.")
    return mcq(m, f"Which part of this URL does DNS resolve to an IP address?\n\n`{u}`", f"`{host}`",
               [f"`{parts.scheme}`", f"`{parts.path}`", f"`{parts.netloc}{parts.path}`"], rng)


STATUS = [
    ("The requested page does not exist on the server.", "404 Not Found"),
    ("A new user record was created by a POST request.", "201 Created"),
    ("The client must log in before it can access this resource.", "401 Unauthorized"),
    ("The logged-in user is not allowed to view this admin page.", "403 Forbidden"),
    ("The server code raised an unhandled exception.", "500 Internal Server Error"),
    ("The page has moved permanently to a new URL.", "301 Moved Permanently"),
    ("The request succeeded and the page is in the body.", "200 OK"),
    ("The request body is malformed JSON.", "400 Bad Request"),
]
ALL_CODES = [c for _, c in STATUS]


def status_code(rng, diff):
    case, ans = wk.draw(rng, STATUS)
    m = meta(W, "http-basics", "HTTP status codes", "m1w1-status", diff, source=KNOW, trap="401 = not authenticated; 403 = authenticated but not allowed" if ans[:3] in ("401", "403") else None,
             hint="2xx success, 3xx redirection, 4xx client error, 5xx server error.", expl=f"{ans}.")
    return mcq(m, f"Which HTTP status code fits best?\n\n> {case}", ans, rng.sample([c for c in ALL_CODES if c != ans], 3), rng)


def status_class(rng, diff):
    code = rng.choice([200, 201, 204, 301, 302, 304, 400, 401, 403, 404, 405, 409, 500, 502, 503])
    ans = {2: "Success", 3: "Redirection", 4: "Client error", 5: "Server error"}[code // 100]
    m = meta(W, "http-basics", "HTTP status classes", "m1w1-status-class", diff, source="computed", hint="The first digit gives the class.", expl=f"{code} is a {code // 100}xx code: {ans}.")
    return mcq_fixed(m, f"Which class does HTTP status code **{code}** belong to?", ["Informational", "Success", "Redirection", "Client error", "Server error"], ans)


METHODS = [("GET", True, True), ("PUT", False, True), ("DELETE", False, True), ("POST", False, False), ("PATCH", False, False), ("HEAD", True, True)]


def methods_msq(rng, diff, prop):
    chosen = rng.sample(METHODS, 4)
    idx = 1 if prop == "safe" else 2
    if all(c[idx] for c in chosen) or not any(c[idx] for c in chosen):
        return methods_msq(rng, diff, prop)
    m = meta(W, "http-basics", "HTTP methods", f"m1w1-{prop}-methods", diff, source=KNOW,
             trap="PUT and DELETE are idempotent but not safe" if prop == "idempotent" else "HEAD is safe like GET",
             hint="Safe: does not change server state. Idempotent: repeating it has the same effect as doing it once.",
             expl=f"{prop.capitalize()}: " + ", ".join(c[0] for c in chosen if c[idx]) + ".")
    return msq(m, f"Select all HTTP methods that are **{prop}** (as defined by the HTTP specification).", [(f"`{c[0]}`", c[idx]) for c in chosen], rng)


def response_time(rng, diff):
    rtt = rng.choice([20, 40, 50, 80, 100])  # ms
    size_kb = rng.choice([100, 250, 500, 1000])
    bw = rng.choice([1, 2, 4, 8, 10])  # Mbit/s
    handshakes = rng.choice([1, 2])
    xfer = size_kb * 8 / 1000 / bw * 1000  # ms; 1 KB = 1000 bytes, 1 Mbit = 10^6 bits
    total = handshakes * rtt + rtt + xfer
    m = meta(W, "web-performance-basics", "response time", "m1w1-response-time", diff, trap="bandwidth is in bits per second; sizes are in bytes",
             hint="Total = setup round trips + one round trip for request/first byte + size / bandwidth.",
             expl=f"{handshakes}×{rtt} + {rtt} + {size_kb}×8/{bw} Mbit/s = {handshakes * rtt} + {rtt} + {xfer:g} = {total:g} ms.")
    return nat(m, f"A page of {size_kb} KB (1 KB = 1000 bytes) is fetched over a link with round-trip time {rtt} ms and bandwidth {bw} Mbit/s (1 Mbit = $10^6$ bits). "
                  f"Connection setup takes {handshakes} round trip{'s' if handshakes > 1 else ''}, then one more round trip for the request and the first byte of the response, then the rest is limited by bandwidth "
                  f"(count the full page size). What is the total time in ms?", round(total, 3), tolerance=0.5)


def requests_per_sec(rng, diff):
    workers = rng.choice([2, 4, 8, 16])
    ms = rng.choice([20, 25, 40, 50, 100])
    val = workers * 1000 // ms
    m = meta(W, "web-performance-basics", "server throughput", "m1w1-throughput", diff, hint="Each worker handles 1000/t requests per second.",
             expl=f"{workers} × 1000/{ms} = {val} requests per second.")
    return nat(m, f"A server has {workers} worker processes; each handles one request at a time and every request takes {ms} ms of processing. "
                  f"Ignoring all other delays, what is the maximum number of requests per second it can serve?", val)


THEORY = [
    ("HTTP is a stateless protocol: each request is independent of earlier ones.", True, "State is added on top with cookies or sessions."),
    ("DNS translates domain names into IP addresses.", True, "That is its job."),
    ("A GET request normally carries form data in the request body.", False, "GET puts parameters in the URL query string."),
    ("The fragment part of a URL (after #) is sent to the server with the request.", False, "The browser keeps the fragment; it is not sent."),
    ("A web server can serve many clients by handling their requests concurrently.", True, "Servers use processes, threads or async I/O."),
    ("HTTPS uses TCP port 80 by default.", False, "HTTPS defaults to 443; HTTP uses 80."),
    ("The `Content-Type` response header tells the client how to interpret the body.", True, "For example text/html or application/json."),
    ("In the client-server model the server starts the conversation by contacting the browser.", False, "The client sends the request first."),
]


def comp_group(rng):
    u = wk.draw(rng, [x for x in URLS if urlsplit(x).query])
    parts = urlsplit(u)
    port = parts.port or DEFAULT_PORT[parts.scheme]
    segs = [s for s in parts.path.split("/") if s]
    pm = meta(W, "web-client-server", "anatomy of a request", "m1w1-comp-url", "medium", hint="Split the URL into scheme, host, port, path, query, fragment.",
              expl="Computed with a URL parser.")
    shared = f"A browser opens this URL with a GET request:\n\n`{u}`"
    nq = len(parse_qs(parts.query))
    c1 = nat(meta(W, "web-client-server", "URL structure", "m1w1-comp-url-a", "easy", hint="Between ? and #, separated by &.", expl=f"`{parts.query}`: {nq}."),
             "How many query parameters are sent?", nq)
    c2 = nat(meta(W, "web-client-server", "URLs and ports", "m1w1-comp-url-b", "easy", trap=None if parts.port else "default port when none is written", hint="Explicit port or scheme default.",
                  expl=f"Port {port}."), "Which TCP port is used?", port)
    c3 = mcq(meta(W, "http-basics", "HTTP requests", "m1w1-comp-url-c", "medium", source=KNOW, hint="What does the first line of an HTTP request contain?",
                  expl=f"The request line is `GET {parts.path}{'?' + parts.query if parts.query else ''} HTTP/1.1`; the host goes in the Host header and the fragment is not sent."),
             "Which is the request line the browser sends?", f"`GET {parts.path}{'?' + parts.query if parts.query else ''} HTTP/1.1`",
             [f"`GET {u} HTTP/1.1`", f"`GET {parts.hostname}{parts.path} HTTP/1.1`", f"`POST {parts.path} HTTP/1.1`"], rng)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [
        url_part(rng, "easy", "host"), url_part(rng, "medium", "port"), url_part(rng, "medium", "params"), url_part(rng, "hard", "path-segments"), status_code(rng, "easy"), status_code(rng, "medium"), status_code(rng, "hard"),
        status_class(rng, "easy"), methods_msq(rng, "medium", "idempotent"), methods_msq(rng, "hard", "safe"),
        response_time(rng, "hard"), response_time(rng, "medium"), requests_per_sec(rng, "medium"),
        wk.theory_pq(rng, "easy", THEORY, "http-basics", "web and HTTP facts", "m1w1-theory-pq"),
        wk.theory_pq(rng, "medium", THEORY, "http-basics", "web and HTTP facts", "m1w1-theory-pq"),
    ]
    items += comp_group(rng)
    return items
