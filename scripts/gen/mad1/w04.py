"""MAD I Week 4: Models: introduction to databases (official title).

Derived sub-topics: relational storage for apps (SQLite, tables, keys, constraints) | ORM models with Flask-SQLAlchemy
(columns, sessions, add/commit/rollback, queries, filters, ordering, relationships) | SQL from an application.
Every snippet shown in a stem is executed verbatim with Flask-SQLAlchemy on an in-memory SQLite database; the answer
is what it prints.
"""
from __future__ import annotations

import contextlib
import io
import random

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.mad1._util import KNOW, Week, meta

W = 4
wk = Week(W)

MODELS = '''class Author(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    books = db.relationship("Book", backref="author")

class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(80), nullable=False)
    year = db.Column(db.Integer)
    price = db.Column(db.Integer)
    author_id = db.Column(db.Integer, db.ForeignKey("author.id"))'''

TITLES = ["Blue Umbrella", "Rusty", "Malgudi Days", "Swami", "Guide", "Notes"]


def make_data(rng) -> str:
    """Random but realistic rows: every item gets its own data (one NULL year, one NULL price, one book without author)."""
    years = rng.sample(range(1930, 2011), 6)
    prices = rng.sample(range(100, 401, 10), 6)
    who = [rng.choice(["a1", "a2", "a3"]) for _ in range(5)] + ["None"]
    ny, np_ = rng.randrange(6), rng.randrange(6)
    rows = []
    for i, t in enumerate(TITLES):
        y = "None" if i == ny else years[i]
        pr = "None" if i == np_ else prices[i]
        rows.append(f'    Book(title="{t}", year={y}, price={pr}, author={who[i]})')
    return ('a1, a2, a3 = Author(name="Ruskin"), Author(name="Narayan"), Author(name="Desai")\n'
            "db.session.add_all([a1, a2, a3,\n" + ",\n".join(rows) + "])\ndb.session.commit()")

PREAMBLE = "An app sets up `db = SQLAlchemy(app)` on an in-memory SQLite database, defines these models and runs the setup code inside an app context."


def run(snippet: str, data: str) -> str:
    """Execute MODELS + DATA + snippet with Flask-SQLAlchemy in a fresh app; return printed output."""
    from flask import Flask
    from flask_sqlalchemy import SQLAlchemy
    import sqlalchemy
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite://"
    db = SQLAlchemy(app)
    g = {"db": db, "sqlalchemy": sqlalchemy}
    buf = io.StringIO()
    with app.app_context():
        exec(MODELS, g)
        db.create_all()
        exec(data, g)
        with contextlib.redirect_stdout(buf):
            exec(snippet, g)
    return buf.getvalue().strip()


def code(t: str) -> str:
    return f"```python\n{t}\n```"


def setup_md(data: str) -> str:
    return f"{PREAMBLE}\n\n{code(MODELS)}\n\n{code(data)}"


QUERIES = [  # (snippet, sub-topic, trap, snippet printing the rows behind the answer)
    ("print(Book.query.filter(Book.year < 1960).count())", "filter with a comparison", "rows with a NULL year never satisfy `<`",
     "print(', '.join(b.title for b in Book.query.filter(Book.year < 1960)))"),
    ("print(Book.query.filter_by(author_id=2).count())", "filter_by on a column", None, "print(', '.join(b.title for b in Book.query.filter_by(author_id=2)))"),
    ("print(len(Author.query.filter_by(name='Ruskin').first().books))", "relationship list", None,
     "print(', '.join(b.title for b in Author.query.filter_by(name='Ruskin').first().books))"),
    ("print(Book.query.order_by(Book.price.desc()).filter(Book.price != None).first().title)", "order_by and first", "filter out NULL prices before ordering",
     "print(', '.join(f'{b.title} ({b.price})' for b in Book.query.filter(Book.price != None).order_by(Book.price.desc())))"),
    ("print(Book.query.filter(Book.author == None).count())", "books without an author", None, "print(', '.join(b.title for b in Book.query.filter(Book.author == None)))"),
    ("print(sum(b.price for b in Book.query.filter(Book.price > 200).all()))", "filter then aggregate in Python", "the NULL price is not > 200",
     "print(' + '.join(str(b.price) for b in Book.query.filter(Book.price > 200)))"),
    ("print(Author.query.join(Book).filter(Book.year > 1950).distinct().count())", "join with distinct", "each author counted once; a book without an author drops out of the inner join",
     "print(', '.join(a.name for a in Author.query.join(Book).filter(Book.year > 1950).distinct()))"),
    ("print(Book.query.get(3).author.name)", "get by primary key and backref", "ids follow insertion order", "print(Book.query.get(3).title)"),
    ("print(Book.query.filter(Book.title.like('%u%')).count())", "LIKE patterns", "SQLite LIKE is case-insensitive for ASCII",
     "print(', '.join(b.title for b in Book.query.filter(Book.title.like('%u%'))))"),
]


def orm_query(rng, diff):
    snip, sub, trap, why = wk.draw(rng, QUERIES)
    data = make_data(rng)
    try:
        out = run(snip, data)
        rows = run(why, data) or "none"
    except AttributeError:  # e.g. .first() found nothing on this data: draw new data
        return orm_query(rng, diff)
    detail = f"Rows involved on this data: {rows}. The code prints {out}."
    try:
        val = int(out)
        m = meta(W, "orm-sqlalchemy", sub, "m1w4-orm-query", diff, trap=trap, hint="Translate the ORM call into its SQL meaning and apply it to the rows inserted above.",
                 expl=detail)
        return nat(m, f"{setup_md(data)}\n\nWhat does this print?\n\n{code(snip)}", val)
    except ValueError:
        titles = ["Blue Umbrella", "Rusty", "Malgudi Days", "Swami", "Guide", "Notes", "Ruskin", "Narayan", "Desai"]
        m = meta(W, "orm-sqlalchemy", sub, "m1w4-orm-query", diff, trap=trap, hint="Translate the ORM call into its SQL meaning and apply it to the rows inserted above.",
                 expl=detail)
        return mcq(m, f"{setup_md(data)}\n\nWhat does this print?\n\n{code(snip)}", out, rng.sample([t for t in titles if t != out], 3), rng)


SESSIONS = [
    ('db.session.add(Book(title="Draft", year=2026))\ndb.session.rollback()\nprint(Book.query.count())', "rollback discards uncommitted adds"),
    ('db.session.add(Book(title="Draft", year=2026))\ndb.session.commit()\ndb.session.delete(Book.query.filter_by(title="Rusty").first())\nprint(Book.query.count())',
     "autoflush: the query sees the pending delete"),
    ('b = Book.query.filter_by(title="Guide").first()\nb.price = 400\ndb.session.rollback()\nprint(Book.query.filter_by(title="Guide").first().price)', "rollback restores the committed value"),
    ('try:\n    db.session.add(Author(name="Ruskin"))\n    db.session.commit()\nexcept sqlalchemy.exc.IntegrityError:\n    db.session.rollback()\nprint(Author.query.count())',
     "the unique constraint rejects the duplicate name"),
]


def session_q(rng, diff):
    snip, trap = wk.draw(rng, SESSIONS)
    data = make_data(rng)
    out = run(snip, data)
    m = meta(W, "orm-sqlalchemy", "sessions: add, commit, rollback", "m1w4-session", diff, trap=trap,
             hint="Changes are pending until commit; rollback discards pending changes; queries autoflush pending changes first.", expl=f"Running the code prints {out}.")
    return nat(m, f"{setup_md(data)}\n\nWhat does this print?\n\n{code(snip)}", int(out))


SQL_ORM = [
    ("SELECT * FROM book WHERE year > 1950 ORDER BY year", "Book.query.filter(Book.year > 1950).order_by(Book.year).all()",
     ["Book.query.filter_by(year > 1950).order_by(Book.year).all()", "Book.query.order_by(Book.year).first()", "Book.query.filter(Book.year > 1950).all().order_by(Book.year)"]),
    ("SELECT COUNT(*) FROM author", "Author.query.count()", ["len(Author)", "Author.query.all().count()", "Author.count()"]),
    ("SELECT * FROM book WHERE id = 3", "Book.query.get(3)", ["Book.query.filter(3)", "Book.get(id=3)", "Book.query.filter_by(3).all()"]),
    ("DELETE FROM book WHERE title = 'Notes'", "db.session.delete(Book.query.filter_by(title='Notes').first()); db.session.commit()",
     ["Book.query.delete('Notes')", "db.session.delete(Book, title='Notes')", "db.session.remove(Book.query.filter_by(title='Notes'))"]),
]


def sql_orm(rng, diff):
    sql, good, wrong = wk.draw(rng, SQL_ORM)
    m = meta(W, "sql-from-app", "SQL and ORM equivalents", "m1w4-sql-orm", diff, source=KNOW, trap="filter_by takes keyword arguments; filter takes expressions",
             hint="`filter(Model.col op value)`, `filter_by(col=value)`, then `.all()`, `.first()` or `.count()`.", expl=f"`{good}`.")
    return mcq(m, f"Which Flask-SQLAlchemy code does the same as this SQL (for the models above)?\n\n```sql\n{sql}\n```\n\n{code(MODELS)}", f"`{good}`", [f"`{w}`" for w in wrong], rng)


CONSTRAINTS = [
    ('Author(name="Ruskin")', False, "name must be unique"),
    ('Author(name=None)', False, "name is NOT NULL"),
    ('Author(name="Bond")', True, None),
    ('Book(title="Tiny", year=2001)', True, None),
    ('Book(title=None, year=2001)', False, "title is NOT NULL"),
    ('Book(title="Orphan", author_id=None)', True, None),
]


def constraints_msq(rng, diff):
    chosen = rng.sample(CONSTRAINTS, 4)
    data = make_data(rng)
    oks = []
    for obj, _, _ in chosen:
        oks.append(run(f"try:\n    db.session.add({obj})\n    db.session.commit()\n    print('ok')\nexcept sqlalchemy.exc.IntegrityError:\n    db.session.rollback()\n    print('fail')", data) == "ok")
    if all(oks) or not any(oks):
        return constraints_msq(rng, diff)
    fails = [(o, why) for (o, _, why), ok in zip(chosen, oks) if not ok]
    m = meta(W, "sqlite-basics", "constraints", "m1w4-constraints", diff, trap="a NULL foreign key is allowed", hint="Check unique and nullable=False on each column.",
             expl="Commit succeeds for: " + ", ".join(f"`{o}`" for (o, _, _), ok in zip(chosen, oks) if ok) + ". Raises IntegrityError: "
                  + "; ".join(f"`{o}` ({why})" for o, why in fails) + ".")
    return msq(m, f"{setup_md(data)}\n\nEach object below is added on its own and committed (starting from the data above). Select all for which the commit **succeeds**.",
               [(f"`{o}`", ok) for (o, _, _), ok in zip(chosen, oks)], rng)


THEORY = [
    ("SQLite stores a whole database in a single file and needs no separate server process.", True, "It is an embedded database."),
    ("In Flask-SQLAlchemy, `db.session.add(obj)` immediately makes the change permanent.", False, "It is pending until `db.session.commit()`."),
    ("A `db.relationship` with a `backref` lets you navigate the link from both classes.", True, "For example `author.books` and `book.author`."),
    ("An ORM lets you write queries as method calls on model classes instead of SQL strings.", True, "The ORM generates the SQL."),
    ("A column declared with `unique=True` may contain the same value in two rows if they were added in one commit.", False, "The unique constraint is checked for every row."),
    ("`Model.query.first()` raises an error when no row matches.", False, "It returns None."),
    ("Declaring `db.ForeignKey('author.id')` creates a column that refers to the `id` column of the `author` table.", True, "Table names default to the lower-case class name."),
    ("`db.create_all()` drops existing tables and recreates them.", False, "It only creates tables that do not exist yet."),
]


def comp_group(rng):
    s1 = "print(Book.query.filter(Book.price >= 250).count())"
    s2 = "print(len(Author.query.filter_by(name='Narayan').first().books))"
    s3 = "print(Author.query.filter(~Author.books.any()).count())"
    data = make_data(rng)
    o1, o2, o3 = (int(run(s, data)) for s in (s1, s2, s3))
    pm = meta(W, "orm-sqlalchemy", "querying one database", "m1w4-comp-orm", "medium", hint="Work from the inserted rows.", expl="Computed by running the code.")
    c1 = nat(meta(W, "orm-sqlalchemy", "filter with a comparison", "m1w4-comp-orm-a", "easy", trap="the NULL price does not satisfy >=", hint="Compare each price.",
                  expl=f"{o1} books have price >= 250."), f"What does this print?\n\n{code(s1)}", o1)
    c2 = nat(meta(W, "orm-sqlalchemy", "relationship list", "m1w4-comp-orm-b", "easy", hint="Books whose author is Narayan.", expl=f"Narayan has {o2} books."),
             f"What does this print?\n\n{code(s2)}", o2)
    c3 = nat(meta(W, "orm-sqlalchemy", "relationship queries", "m1w4-comp-orm-c", "hard", trap="`~` negates: authors with NO books", hint="`any()` is true if at least one related row exists.",
                  expl=f"{o3} author(s) have no books."), f"What does this print?\n\n{code(s3)}", o3)
    return comprehension(pm, setup_md(data), [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [
        orm_query(rng, "easy"), orm_query(rng, "medium"), orm_query(rng, "medium"), orm_query(rng, "hard"), orm_query(rng, "hard"),
        session_q(rng, "medium"), session_q(rng, "hard"), sql_orm(rng, "easy"), sql_orm(rng, "medium"), constraints_msq(rng, "medium"),
        wk.theory_pq(rng, "easy", THEORY, "orm-sqlalchemy", "ORM and SQLite facts", "m1w4-theory-pq"),
        wk.theory_pq(rng, "medium", THEORY, "sqlite-basics", "ORM and SQLite facts", "m1w4-theory-pq"),
    ]
    items += comp_group(rng)
    return items
