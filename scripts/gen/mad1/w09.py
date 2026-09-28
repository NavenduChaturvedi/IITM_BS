"""MAD I Week 9: Application security (official title).

Derived sub-topics: authentication vs authorization, password hashing | web attacks (XSS, CSRF, SQL injection) and
defences | HTTPS / TLS basics | brute-force arithmetic.
XSS items render the template with Jinja2 (autoescape on, as Flask does); SQL injection items run the query on
sqlite; hashing items call Werkzeug's generate_password_hash / check_password_hash; search-space sizes are computed.
"""
from __future__ import annotations

import random
import sqlite3

from jinja2 import Environment
from werkzeug.security import check_password_hash, generate_password_hash

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.mad1._util import KNOW, Week, meta

W = 9
wk = Week(W)
ENV = Environment(autoescape=True)
PAYLOAD = "<script>steal(document.cookie)</script>"

TEMPLATES = [
    ("<p>{{ comment }}</p>", False), ("<p>{{ comment|safe }}</p>", True), ("<p>{{ comment|e }}</p>", False), ("<p>{% autoescape false %}{{ comment }}{% endautoescape %}</p>", True),
    ("<p>{{ comment|upper }}</p>", False), ("<p>{{ comment|striptags }}</p>", False),
]


def xss_msq(rng, diff):
    chosen = rng.sample(TEMPLATES, 4)
    flags = ["<script>" in ENV.from_string(t).render(comment=PAYLOAD).lower() for t, _ in chosen]
    if all(flags) or not any(flags):
        return xss_msq(rng, diff)
    m = meta(W, "web-attacks", "cross-site scripting", "m1w9-xss", diff, trap="`|safe` and `autoescape false` switch off Flask's protection",
             hint="With autoescape on, `<` becomes `&lt;` unless the value is marked safe or escaping is turned off.",
             expl="Vulnerable (the script tag reaches the page): " + ", ".join(f"`{t}`" for (t, _), f in zip(chosen, flags) if f) + ".")
    return msq(m, f"A Flask app renders user comments with autoescape on (the default for .html templates). A user submits `{PAYLOAD}`. "
                  f"Select all template lines that would put an executable `<script>` element into the page.", [(f"`{t}`", f) for (t, _), f in zip(chosen, flags)], rng)


USERS = "CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, pwd_hash TEXT, role TEXT);\nINSERT INTO users VALUES (1,'asha','h1','admin'),(2,'bilal','h2','user'),(3,'dev','h3','user');"
INJ = [("' OR '1'='1", "all rows"), ("dev' --", "dev only"), ("x' OR role='admin' --", "admins"), ("nobody", "no rows"), ("' OR name LIKE '%a%' --", "names with a")]


def sqli(rng, diff):
    u, _ = wk.draw(rng, INJ)
    q = f"SELECT * FROM users WHERE name = '{u}'"
    con = sqlite3.connect(":memory:")
    con.executescript(USERS)
    n = len(con.execute(q).fetchall())
    con.close()
    m = meta(W, "web-attacks", "SQL injection", "m1w9-sqli", diff, trap="`--` comments out the rest of the query" if "--" in u else "AND/OR inside the input changes the WHERE clause" if "OR" in u else None, hint="Paste the input into the string and read the resulting SQL.",
             expl=f"The query becomes `{q}` and returns {n} row(s).")
    return nat(m, f"`users` has rows (1, asha, …, admin), (2, bilal, …, user), (3, dev, …, user).\n\n```python\nq = \"SELECT * FROM users WHERE name = '\" + name + \"'\"\nrows = db.execute(q).fetchall()\n```\n\n"
                  f"How many rows are returned when `name = {u!r}`?", n)


def hashing(rng, diff):
    pw = rng.choice(["mad1-rocks", "Tr0ub4dor", "correct horse"])
    h1, h2 = generate_password_hash(pw), generate_password_hash(pw)
    facts = [
        (f"`generate_password_hash({pw!r})` returns the same string every time it is called.", h1 == h2),
        (f"`check_password_hash(generate_password_hash({pw!r}), {pw!r})` returns True.", check_password_hash(h1, pw)),
        (f"`check_password_hash(generate_password_hash({pw!r}), {pw.upper()!r})` returns True.", check_password_hash(h1, pw.upper())),
        ("The stored hash contains the method, a random salt and the derived key.", h1.count("$") == 2),
    ]
    m = meta(W, "authn-authz", "password hashing", "m1w9-hashing", diff, trap="a random salt makes two hashes of the same password differ",
             hint="Werkzeug hashes are salted: store the hash, verify with check_password_hash.", expl="Checked by calling Werkzeug: " + "; ".join(f"{'true' if v else 'false'}" for _, v in facts) + ".")
    return msq(m, "Using Werkzeug (`from werkzeug.security import generate_password_hash, check_password_hash`), select all **true** statements.", facts, rng)


def brute(rng, diff):
    kind = rng.choice(["pin", "lower", "alnum"])
    L = {"pin": rng.choice([4, 6]), "lower": rng.choice([3, 4]), "alnum": 3}[kind]
    A = {"pin": 10, "lower": 26, "alnum": 62}[kind]
    rate = rng.choice([10, 100, 1000])
    total = A ** L
    secs = total / rate
    ask = rng.choice(["count", "time"])
    what = {"pin": f"a {L}-digit PIN", "lower": f"a {L}-letter password of lowercase letters a-z", "alnum": f"a {L}-character password of letters (both cases) and digits"}[kind]
    if ask == "count":
        m = meta(W, "authn-authz", "brute-force search space", "m1w9-brute-count", diff, trap="characters can repeat: alphabet size to the power length",
                 hint="Number of possibilities = alphabet size ^ length.", expl=f"{A}^{L} = {total:,}.")
        return nat(m, f"How many different values can {what} take?", total)
    m = meta(W, "authn-authz", "brute-force search space", "m1w9-brute-time", diff, trap="worst case tries every value",
             hint="Worst-case time = number of possibilities / guesses per second.", expl=f"{A}^{L} = {total:,} guesses / {rate} per second = {secs:g} s.")
    return nat(m, f"An attacker can try {rate} guesses per second against {what}, with no lockout. In the worst case, how many seconds to try every value?", secs, tolerance=0.5)


AUTH = [
    ("Checking that the password typed for 'asha' matches the stored hash", "Authentication"),
    ("Allowing only users with role 'admin' to open /admin", "Authorization"),
    ("Verifying a one-time code sent to the user's phone at login", "Authentication"),
    ("Letting a user edit only their own posts", "Authorization"),
]


def auth_mcq(rng, diff):
    case, ans = wk.draw(rng, AUTH)
    m = meta(W, "authn-authz", "authentication vs authorization", "m1w9-authn-authz", diff, source=KNOW, hint="Authentication: who are you? Authorization: what may you do?", expl=f"{ans}.")
    return mcq_fixed(m, f"Is this authentication or authorization?\n\n> {case}", ["Authentication", "Authorization"], ans)


DEFENCE = [
    ("Cross-site scripting (XSS)", "Escaping user data when rendering HTML"),
    ("SQL injection", "Parameterised queries (placeholders) instead of string building"),
    ("Cross-site request forgery (CSRF)", "A secret per-session token in every state-changing form"),
    ("Password database leak", "Storing salted slow hashes instead of plain passwords"),
    ("Eavesdropping on the network", "Serving the site only over HTTPS"),
]


def defence(rng, diff):
    attack, good = wk.draw(rng, DEFENCE)
    m = meta(W, "web-attacks", "matching attacks to defences", "m1w9-defence", diff, source=KNOW, hint="What does each attack exploit?", expl=f"{good}.")
    return mcq(m, f"Which defence addresses **{attack}**?", good, [g for a, g in DEFENCE if a != attack][:3], rng)


THEORY = [
    ("HTTPS encrypts the data exchanged between the browser and the server.", True, "TLS provides confidentiality and integrity."),
    ("Hashing a password with plain unsalted MD5 is good practice.", False, "Use a salted, slow hash (for example Werkzeug's PBKDF2 or scrypt)."),
    ("A CSRF attack makes the victim's browser send a request that carries the victim's cookies.", True, "That is why a separate token is needed."),
    ("Client-side JavaScript validation is enough to stop malicious input.", False, "Attackers can bypass the browser; validate on the server."),
    ("Parameterised queries prevent SQL injection through the bound values.", True, "Values are never parsed as SQL."),
    ("Setting the HttpOnly flag on the session cookie stops JavaScript from reading it.", True, "It limits damage from XSS."),
    ("Authorization is checked before authentication.", False, "You must know who the user is before deciding what they may do."),
    ("HTTPS on its own prevents XSS.", False, "XSS is an output-escaping problem, not a transport one."),
]


def comp_group(rng):
    src = '''@app.route("/search")
def search():
    term = request.args.get("q", "")
    rows = db.execute("SELECT title FROM posts WHERE title LIKE '%" + term + "%'").fetchall()
    return render_template_string("<h1>Results for {{ term|safe }}</h1>...", term=term)'''
    pm = meta(W, "web-attacks", "auditing one view", "m1w9-comp-sec", "medium", hint="Look at every place user input is used.", expl="Both the SQL and the template use raw input.")
    c1 = mcq_fixed(meta(W, "web-attacks", "SQL injection", "m1w9-comp-sec-a", "medium", source=KNOW, hint="Is the input concatenated into SQL?", expl="Yes: `term` is pasted into the SQL string."),
                   "Is the view open to SQL injection?", ["Yes", "No"], "Yes")
    c2 = mcq_fixed(meta(W, "web-attacks", "cross-site scripting", "m1w9-comp-sec-b", "medium", trap="`|safe` disables escaping", hint="Is `term` escaped in the heading?",
                        expl="Yes: `|safe` outputs `term` unescaped, so `?q=<script>...</script>` runs in the page."),
                   "Is the view open to reflected XSS?", ["Yes", "No"], "Yes")
    c3 = mcq(meta(W, "web-attacks", "fixing vulnerabilities", "m1w9-comp-sec-c", "hard", source=KNOW, hint="Fix both uses of input.",
                  expl="Bind the value as a parameter and drop `|safe` so Jinja escapes it."),
             "Which change fixes both problems?",
             "Use `db.execute(\"SELECT title FROM posts WHERE title LIKE ?\", ('%' + term + '%',))` and render `{{ term }}` without `|safe`",
             ["Strip spaces from `term` before using it", "Switch the site to HTTPS", "Change `request.args` to `request.form`"], rng)
    return comprehension(pm, f"```python\n{src}\n```", [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [
        xss_msq(rng, "medium"), brute(rng, "hard"), sqli(rng, "medium"), sqli(rng, "hard"), hashing(rng, "medium"), brute(rng, "easy"), brute(rng, "medium"),
        auth_mcq(rng, "easy"), auth_mcq(rng, "easy"), defence(rng, "easy"), defence(rng, "medium"),
        wk.theory_pq(rng, "easy", THEORY, "web-attacks", "security facts", "m1w9-theory-pq"),
        wk.theory_pq(rng, "medium", THEORY, "authn-authz", "security facts", "m1w9-theory-pq"),
    ]
    items += comp_group(rng)
    return items
