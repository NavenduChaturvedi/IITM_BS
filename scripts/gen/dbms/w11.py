"""DBMS Week 11: Backup and recovery (official title).

Derived sub-topics: failure classification | log records and write-ahead logging | undo / redo after a crash,
checkpoints | value of a data item after recovery | immediate vs deferred modification | backup strategies.
Log answers are computed by simulating the recovery rules stated in the stem on a generated log.
"""
from __future__ import annotations

import random

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.dbms._util import PQ_OPTIONS, meta, truth_label

W = 11
KNOW = "independent_solve_match"
_USED: list = []
RULES = ("Recovery rules: after the crash, **undo** every transaction that has a `start` record but no `commit` record; "
         "**redo** every committed transaction whose `commit` record comes after the last `checkpoint` record; "
         "a committed transaction whose `commit` is before the last checkpoint needs nothing.")


def gen_log(rng, n_txn=4, items="ABC", checkpoint=True):
    """A log as a list of records; values are integers. Returns (log, initial values)."""
    init = {x: rng.choice(range(10, 100, 10)) for x in items}
    cur = dict(init)
    active, idle, log = [], [], []  # idle: finished its writes but never committed (still active for recovery)
    todo = list(range(1, n_txn + 1))
    writes = {t: rng.randint(1, 2) for t in todo}
    cp_at = rng.randint(3, 6) if checkpoint else None
    while todo or active:
        if cp_at is not None and len(log) >= cp_at:
            log.append(("checkpoint", tuple(sorted(active + idle))))  # every started, uncommitted transaction
            cp_at = None
            continue
        choices = []
        if todo:
            choices.append("start")
        if active:
            choices += ["write", "write", "end"]
        c = rng.choice(choices)
        if c == "start":
            t = todo.pop(0)
            active.append(t)
            log.append(("start", t))
        elif c == "write":
            t = rng.choice(active)
            if writes[t] == 0:
                continue
            x = rng.choice(items)
            new = cur[x] + rng.choice([-20, -10, 10, 20, 30])
            if new <= 0:  # keep values positive, like balances or stock counts
                new = cur[x] + 10
            log.append(("update", t, x, cur[x], new))
            cur[x] = new
            writes[t] -= 1
        else:
            t = rng.choice(active)
            if writes[t] > 0:
                continue
            active.remove(t)
            if rng.random() < 0.65:
                log.append(("commit", t))
            else:
                idle.append(t)
            # a transaction without a commit record is treated as still running at the crash
    if cp_at is not None:
        log.insert(min(cp_at, len(log)), ("checkpoint", ()))
    return log, init


def log_md(log) -> str:
    out = []
    for r in log:
        if r[0] == "start":
            out.append(f"<T{r[1]} start>")
        elif r[0] == "update":
            out.append(f"<T{r[1]}, {r[2]}, {r[3]}, {r[4]}>")
        elif r[0] == "commit":
            out.append(f"<T{r[1]} commit>")
        else:
            out.append("<checkpoint {" + ", ".join(f"T{t}" for t in r[1]) + "}>")
    return "```\n" + "\n".join(out) + "\n<-- crash\n```"


def classify(log):
    started = [r[1] for r in log if r[0] == "start"]
    commit_pos = {r[1]: i for i, r in enumerate(log) if r[0] == "commit"}
    cps = [i for i, r in enumerate(log) if r[0] == "checkpoint"]
    last_cp = cps[-1] if cps else -1
    undo = [t for t in started if t not in commit_pos]
    redo = [t for t in started if t in commit_pos and commit_pos[t] > last_cp]
    return undo, redo


def value_after(log, init, x):
    """Repeat history (redo every update), then undo incomplete transactions in reverse order."""
    val = dict(init)
    for r in log:
        if r[0] == "update":
            val[r[2]] = r[4]
    undo, _ = classify(log)
    for r in reversed(log):
        if r[0] == "update" and r[1] in undo:
            val[r[2]] = r[3]
    return val[x]


def value_trace(log, init, x) -> str:
    ups = [r for r in log if r[0] == "update" and r[2] == x]
    undo, _ = classify(log)
    after_redo = ups[-1][4] if ups else init[x]
    undone = [r for r in ups if r[1] in undo]
    if not undone:
        return f"Redo leaves {x} = {after_redo}; no uncommitted transaction wrote {x}, so {x} = {after_redo}."
    first = undone[0]
    return (f"Redo leaves {x} = {after_redo}. Undo walks back over the updates of " + ", ".join(sorted({f'T{r[1]}' for r in undone}))
            + f"; the earliest of them restores its old value {first[3]}, so {x} = {value_after(log, init, x)}.")


def ok_log(log):
    undo, redo = classify(log)
    return undo and redo and any(r[0] == "checkpoint" and r[1] for r in log)


def get_log(rng):
    for _ in range(500):
        log, init = gen_log(rng)
        if ok_log(log):
            return log, init
    raise RuntimeError("no log")


def undo_msq(rng, diff, which):
    log, init = get_log(rng)
    undo, redo = classify(log)
    target = undo if which == "undo" else redo
    txns = sorted({r[1] for r in log if r[0] == "start"})
    m = meta(W, "log-based-recovery", f"{which} list after a crash", f"dw11-{which}-list", diff,
             trap="a transaction active at the checkpoint that later commits must be redone" if which == "redo" else "a transaction with no commit is undone even if it started before the checkpoint",
             hint="Scan the log for start, commit and checkpoint records and apply the stated rules.",
             expl=f"Undo: {', '.join(f'T{t}' for t in undo) or 'none'}; redo: {', '.join(f'T{t}' for t in redo) or 'none'}.")
    return msq(m, f"{RULES}\n\n{log_md(log)}\n\nSelect all transactions that must be **{which}ne**.",
               [(f"$T_{t}$", t in target) for t in txns], rng)


def value_q(rng, diff):
    log, init = get_log(rng)
    xs = sorted({r[2] for r in log if r[0] == "update"})
    undo, _ = classify(log)
    touched = [x for x in xs if any(r[0] == "update" and r[2] == x and r[1] in undo for r in log)] or xs
    x = rng.choice(touched)
    v = value_after(log, init, x)
    m = meta(W, "log-based-recovery", "value after recovery", "dw11-value-after", diff, trap="undo restores the OLD value of the earliest update by an uncommitted transaction",
             hint="Redo all updates in log order, then undo the uncommitted transactions backwards (restore old values).",
             expl=value_trace(log, init, x))
    return nat(m, f"Each update record is `<T, item, old value, new value>`. Recovery repeats history (redoes every logged update in order) and then undoes, "
                  f"in reverse log order, every transaction without a `commit` record.\n\n{log_md(log)}\n\nWhat is the value of {x} after recovery?", v)


def backup(rng, diff):
    kind = rng.choice(["incremental", "differential"])
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    k = rng.randint(2, 6)
    fail = days[k - 1]
    n = 1 + k if kind == "incremental" else 2
    m = meta(W, "backup-strategies", "restoring from backups", "dw11-backup", diff, trap="incrementals chain from the previous backup; a differential covers everything since the full",
             hint="Incremental: changes since the last backup of any kind. Differential: changes since the last full backup.",
             expl=f"Full backup + {'every incremental from Monday to ' + fail + f' ({k})' if kind == 'incremental' else 'the latest differential (' + fail + ')'} = {n} backup sets.")
    return nat(m, f"A full backup is taken every Sunday night and an {kind} backup every other night. The disk fails on the day after the {fail} night backup. "
                  f"How many backup sets must be restored (the full one included) to get back to the {fail} night state?", n)


def earliest_line(rng, diff):
    log, init = get_log(rng)
    undo, _ = classify(log)
    cp = max(i for i, r in enumerate(log) if r[0] == "checkpoint")
    starts = [i for i, r in enumerate(log) if r[0] == "start" and r[1] in undo]
    line = min([cp] + starts) + 1
    m = meta(W, "log-based-recovery", "how far back recovery reads", "dw11-earliest-line", diff, trap="an uncommitted transaction that started before the checkpoint forces reading further back",
             hint="Recovery reads from the last checkpoint, or from the start record of the oldest transaction to undo if that is earlier.",
             expl=f"Checkpoint at line {cp + 1}; oldest undo start at line {min(starts) + 1 if starts else '-'}; so line {line}.")
    return nat(m, f"{RULES}\n\n{log_md(log)}\n\nNumbering log lines from 1, what is the earliest line that recovery must read "
                  f"(the last checkpoint, or the `start` record of the oldest transaction to be undone, whichever is earlier)?", line)


FAILS = [
    ("A transaction divides by zero while computing a discount and cannot continue.", "Transaction failure"),
    ("A power cut stops the server; memory contents are lost but the disks are intact.", "System crash"),
    ("A disk head crash destroys the blocks holding part of the database.", "Disk failure"),
    ("The system rolls back a transaction chosen as a deadlock victim.", "Transaction failure"),
    ("The operating system hangs and the machine has to be rebooted.", "System crash"),
]


def failure(rng, diff):
    case, ans = draw(rng, FAILS)
    m = meta(W, "failure-classification", "failure classification", "dw11-failure", diff, source=KNOW, hint="What is lost: one transaction's work, main memory, or disk contents?",
             expl=f"{ans}.")
    return mcq_fixed(m, f"Classify this failure.\n\n> {case}", ["Transaction failure", "System crash", "Disk failure"], ans)


def draw(rng, seq):
    c = rng.choice([x for x in seq if x not in _USED] or list(seq))
    _USED.append(c)
    return c


THEORY = [
    ("Under write-ahead logging, a log record must reach stable storage before the data block it describes is written.", True, "That is the WAL rule."),
    ("With deferred database modification, recovery never needs an undo operation.", True, "Nothing reaches the database before commit."),
    ("With immediate database modification, recovery may need both undo and redo.", True, "Uncommitted changes may be on disk and committed ones may not."),
    ("A checkpoint lets recovery ignore every log record written before it.", False, "Transactions active at the checkpoint may need earlier records for undo."),
    ("Stable storage is simulated by keeping copies on several non-volatile devices with independent failure modes.", True, "Replication makes loss very unlikely."),
    ("A system crash destroys the contents of the database disks.", False, "A crash loses main memory; disk failure loses disk contents."),
    ("Undo of a transaction processes its log records in forward (log) order.", False, "Undo scans backwards so the earliest old value wins."),
    ("An incremental backup copies all data changed since the last full backup.", False, "That is a differential backup; incremental is since the last backup of any kind."),
]


def theory_pq(rng, diff):
    free = [s for s in THEORY if s not in _USED]
    combos = [(a, b) for a in (True, False) for b in (True, False)
              if sum(s[1] == a for s in free) >= 1 and sum(s[1] == b for s in free) >= (2 if a == b else 1)]
    want = rng.choice(combos)
    p = rng.choice([s for s in free if s[1] == want[0]])
    q = rng.choice([s for s in free if s[1] == want[1] and s is not p])
    _USED.extend([p, q])
    tp = lambda st: "backup-strategies" if "backup" in st[0] else "failure-classification" if "crash" in st[0] or "Stable storage" in st[0] else "log-based-recovery"
    m = meta(W, list(dict.fromkeys([tp(p), tp(q)])), "recovery facts", "dw11-theory-pq", diff, source=KNOW, hint="One counterexample makes a statement false.",
             expl=f"P is {'true' if p[1] else 'false'}: {p[2]} Q is {'true' if q[1] else 'false'}: {q[2]}")
    return mcq_fixed(m, f"- P: {p[0]}\n- Q: {q[0]}\n\nWhich option is correct?", PQ_OPTIONS, truth_label(p[1], q[1]))


def comp_group(rng):
    log, init = get_log(rng)
    undo, redo = classify(log)
    xs = sorted({r[2] for r in log if r[0] == "update"})
    x = rng.choice(xs)
    v = value_after(log, init, x)
    pm = meta(W, "log-based-recovery", "recovering from one log", "dw11-comp-log", "medium", hint="Classify transactions first.", expl="Computed from the log.")
    shared = RULES + " For the value question, recovery repeats history (redoes every logged update) and then undoes the uncommitted transactions in reverse log order.\n\n" + log_md(log)
    c1 = nat(meta(W, "log-based-recovery", "undo list after a crash", "dw11-comp-log-a", "easy", hint="start but no commit.", expl=f"Undo: {', '.join(f'T{t}' for t in undo)}."),
             "How many transactions must be undone?", len(undo))
    c2 = nat(meta(W, "log-based-recovery", "redo list after a crash", "dw11-comp-log-b", "medium", trap="only commits after the last checkpoint count",
                  hint="commit after the last checkpoint.", expl=f"Redo: {', '.join(f'T{t}' for t in redo)}."), "How many transactions must be redone?", len(redo))
    c3 = nat(meta(W, "log-based-recovery", "value after recovery", "dw11-comp-log-c", "hard", hint="Redo all, then undo backwards.", expl=value_trace(log, init, x)),
             f"What is the value of {x} after recovery?", v)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    _USED.clear()
    items = [
        undo_msq(rng, "medium", "undo"), undo_msq(rng, "hard", "redo"), value_q(rng, "hard"), value_q(rng, "medium"),
        backup(rng, "easy"), backup(rng, "medium"), backup(rng, "hard"), failure(rng, "easy"), failure(rng, "easy"),
        earliest_line(rng, "medium"), earliest_line(rng, "hard"),
        theory_pq(rng, "medium"), theory_pq(rng, "easy"), theory_pq(rng, "hard"),
    ]
    items += comp_group(rng)
    return items
