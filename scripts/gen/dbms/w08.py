"""DBMS Week 8: Storage management (official title).

Derived sub-topics: storage hierarchy | magnetic disk access time | RAID levels (capacity, fault tolerance, MTTF) |
file organization (fixed-length records, blocking factor, blocks needed, search cost on heap / sorted files).
All numeric answers are computed from the stated formulas and parameters.
"""
from __future__ import annotations

import math
import random

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat, pick
from scripts.gen.dbms._util import PQ_OPTIONS, meta, truth_label

W = 8
KNOW = "independent_solve_match"
_USED: list = []


def raid_capacity(rng, diff):
    level = rng.choice(["0", "1", "5", "6", "10"])
    n = rng.choice([4, 6, 8]) if level in ("1", "10") else rng.choice([4, 5, 6, 8])
    size = rng.choice([2, 4, 8, 12])
    usable = {"0": n * size, "1": n * size // 2, "10": n * size // 2, "5": (n - 1) * size, "6": (n - 2) * size}[level]
    why = {"0": "striping only, no redundancy", "1": "every block is mirrored", "10": "mirrored pairs, then striped",
           "5": "one disk's worth of distributed parity", "6": "two disks' worth of parity"}[level]
    m = meta(W, "raid", "RAID capacity", "dw8-raid-capacity", diff, trap="RAID 5 loses one disk of capacity, RAID 6 two, mirroring half",
             hint="Subtract the redundancy: none (0), half (1, 10), one disk (5), two disks (6).", expl=f"RAID {level}: {why}, so {usable} TB usable.")
    q = f"A RAID {level} array uses {n} identical disks of {size} TB each" + (" (RAID 1 here means the disks are used as mirrored pairs)" if level == "1" else "") + ". What is the usable capacity in TB?"
    return nat(m, q, usable)


def raid_tolerance(rng, diff):
    level, ans = rng.choice([("RAID 0", "0"), ("RAID 5", "1"), ("RAID 6", "2"), ("RAID 1 with 2 disks", "1")])
    m = meta(W, "raid", "RAID fault tolerance", "dw8-raid-tolerance", diff, source=KNOW, trap="RAID 0 has no redundancy at all",
             hint="How much redundant information is there?", expl=f"{level} survives any {ans} disk failure(s) without losing data.")
    return mcq_fixed(m, f"What is the largest number $k$ such that {level} is guaranteed to survive the failure of **any** $k$ disks without losing data?", ["0", "1", "2", "3"], ans)


def raid_choice(rng, diff):
    case, ans = draw(rng, [
        ("a write-heavy log that must survive one disk failure with the fastest small writes", "RAID 1"),
        ("a large read-mostly archive where capacity matters and one disk failure must be survived", "RAID 5"),
        ("scratch space for temporary results where speed matters and data loss is acceptable", "RAID 0"),
        ("a large array that must survive two simultaneous disk failures", "RAID 6"),
    ])
    m = meta(W, "raid", "choosing a RAID level", "dw8-raid-choice", diff, source=KNOW, hint="Weigh redundancy, capacity and small-write cost.",
             expl=f"{ans} fits: " + {"RAID 1": "mirroring gives cheap small writes and survives one failure.", "RAID 5": "parity costs one disk of capacity and survives one failure.",
                                     "RAID 0": "striping is fastest but has no redundancy.", "RAID 6": "double parity survives two failures."}[ans])
    return mcq_fixed(m, f"Which RAID level is the best fit for {case}?", ["RAID 0", "RAID 1", "RAID 5", "RAID 6"], ans)


def draw(rng, seq):
    c = rng.choice([x for x in seq if x not in _USED] or list(seq))
    _USED.append(c)
    return c


def mttf(rng, diff):
    single = rng.choice([100000, 200000, 500000, 1000000])
    n = rng.choice([50, 100, 200, 250, 500])
    val = single / n
    m = meta(W, "raid", "mean time to failure", "dw8-mttf", diff, trap="more disks means failures happen sooner, not later",
             hint="With n independent disks, the expected time until SOME disk fails is MTTF / n.", expl=f"{single:,} / {n} = {val:g} hours.")
    return nat(m, f"Each disk has a mean time to failure of {single:,} hours. For an array of {n} such disks, what is the mean time (in hours) until some disk fails?", val, tolerance=0.5)


def access_time(rng, diff):
    rpm = rng.choice([5400, 7200, 10000, 15000])
    seek = rng.choice([4, 5, 6, 8, 9])
    rate = rng.choice([100, 150, 200])  # MB/s
    blk = rng.choice([4, 8, 16])  # KB
    rot = 0.5 * 60000 / rpm  # ms, average = half a rotation
    xfer = blk / 1024 / rate * 1000  # ms
    total = seek + rot + xfer
    m = meta(W, "storage-hierarchy", "disk access time", "dw8-access-time", diff, trap="average rotational latency is HALF a rotation",
             hint="Access time = average seek + average rotational latency (half a rotation) + transfer time.",
             expl=f"{seek} + {rot:.3f} + {xfer:.4f} = {total:.3f} ms.")
    return nat(m, f"A disk spins at {rpm} rpm, has an average seek time of {seek} ms and transfers {rate} MB/s (1 MB = 1024 KB). "
                  f"What is the average time in ms to read one {blk} KB block? (Answer to two decimal places.)", round(total, 4), tolerance=0.02)


def blocking(rng, diff, ask):
    B = rng.choice([1024, 2048, 4096, 8192])
    r = rng.choice([100, 120, 150, 180, 200, 250, 300])
    N = rng.choice([10000, 25000, 50000, 120000])
    bf = B // r
    blocks = math.ceil(N / bf)
    if ask == "bf":
        m = meta(W, "file-organization", "blocking factor", "dw8-blocking-factor", diff, trap="records do not span blocks, so round DOWN",
                 hint="Blocking factor = floor(block size / record size).", expl=f"floor({B}/{r}) = {bf}.")
        return nat(m, f"A file has fixed-length records of {r} bytes stored in {B}-byte blocks; records do not span blocks. How many records fit in one block?", bf)
    if ask == "blocks":
        m = meta(W, "file-organization", "blocks needed", "dw8-blocks", diff, trap="round the blocking factor down and the block count up",
                 hint="blocks = ceil(N / floor(B / r)).", expl=f"Blocking factor {bf}; ceil({N}/{bf}) = {blocks} blocks.")
        return nat(m, f"A file has {N:,} fixed-length records of {r} bytes, stored in {B}-byte blocks (records do not span blocks). How many blocks does the file occupy?", blocks)
    # search cost
    if blocks & (blocks - 1) == 0:  # ceil(log2 b) and floor(log2 b) + 1 differ only for powers of two: avoid them
        return blocking(rng, diff, ask)
    sorted_ = rng.choice([True, False])
    val = math.ceil(math.log2(blocks)) if sorted_ else blocks
    m = meta(W, "file-organization", "search cost on files", "dw8-search-cost", diff,
             trap="binary search works on blocks of a SORTED file only" if sorted_ else "a failed search on a heap file reads every block",
             hint="Heap file, unsuccessful search: read all blocks. Sorted file, binary search on the key: about ceil(log2 b) block reads.",
             expl=f"The file has {blocks} blocks; " + (f"ceil(log2 {blocks}) = {val}." if sorted_ else f"all {blocks} must be read."))
    ask_txt = ("The file is sorted on the key. In the worst case, how many block reads does a binary search over the blocks need to find a given key?" if sorted_ else
               "The file is an unordered heap file. How many block reads does a search for a key value that is **not** in the file need?")
    return nat(m, f"A file has {N:,} records of {r} bytes in {B}-byte blocks (records do not span blocks). {ask_txt}", val)


def volatile_msq(rng, diff):
    items = [("Main memory (DRAM)", True), ("CPU cache", True), ("Flash (SSD)", False), ("Magnetic disk", False), ("Magnetic tape", False), ("CPU registers", True)]
    chosen = rng.sample(items, 4)
    if all(v for _, v in chosen) or not any(v for _, v in chosen):
        return volatile_msq(rng, diff)
    m = meta(W, "storage-hierarchy", "volatile vs non-volatile storage", "dw8-volatile", diff, source=KNOW, hint="Volatile storage loses its contents on power failure.",
             expl="Volatile: " + ", ".join(t for t, v in chosen if v) + ".")
    return msq(m, "Select all **volatile** storage media.", chosen, rng)


THEORY = [
    ("Magnetic tape supports fast random access.", False, "Tape is sequential-access."),
    ("Flash memory must be erased in blocks before a page can be rewritten.", True, "Erase happens per erase block."),
    ("RAID 0 improves reliability by storing each block on two disks.", False, "RAID 0 only stripes; RAID 1 mirrors."),
    ("In RAID 5, parity blocks are spread over all the disks.", True, "That removes the parity-disk bottleneck of RAID 4."),
    ("A slotted-page structure lets records move within a block without changing their external pointers.", True, "Pointers go to the slot entry, not the record."),
    ("In a sequential file, inserting a record never needs an overflow block.", False, "Inserts that do not fit go to overflow blocks until reorganization."),
    ("The buffer manager keeps copies of disk blocks in main memory.", True, "That is its job."),
    ("The LRU replacement policy is always the best choice for database buffers.", False, "Nested-loop joins can do better with MRU."),
]


def theory_pq(rng, diff):
    free = [s for s in THEORY if s not in _USED]
    combos = [(a, b) for a in (True, False) for b in (True, False)
              if sum(s[1] == a for s in free) >= 1 and sum(s[1] == b for s in free) >= (2 if a == b else 1)]
    want = rng.choice(combos)
    p = rng.choice([s for s in free if s[1] == want[0]])
    q = rng.choice([s for s in free if s[1] == want[1] and s is not p])
    _USED.extend([p, q])
    m = meta(W, "storage-hierarchy", "storage facts", "dw8-theory-pq", diff, source=KNOW, hint="One counterexample makes a statement false.",
             expl=f"P is {'true' if p[1] else 'false'}: {p[2]} Q is {'true' if q[1] else 'false'}: {q[2]}")
    return mcq_fixed(m, f"- P: {p[0]}\n- Q: {q[0]}\n\nWhich option is correct?", PQ_OPTIONS, truth_label(p[1], q[1]))


def comp_group(rng):
    fields = [("roll", 8), ("name", 40), ("programme", 12), ("email", 50), ("phone", 10), ("city", 20)]
    k = rng.choice([4, 5, 6])
    fs = fields[:k]
    r = sum(s for _, s in fs)
    B = rng.choice([2048, 4096])
    N = rng.choice([20000, 30000, 45000])
    bf = B // r
    blocks = math.ceil(N / bf)
    wasted = B - bf * r
    pm = meta(W, "file-organization", "fixed-length records", "dw8-comp-file", "medium", hint="Record size is the sum of field sizes.", expl="Computed from the stated sizes.")
    shared = (f"A `student` file stores {N:,} fixed-length records with fields "
              + ", ".join(f"{n} ({s} bytes)" for n, s in fs) + f". Blocks are {B} bytes and records do not span blocks; there is no block header.")
    c1 = nat(meta(W, "file-organization", "blocking factor", "dw8-comp-file-a", "easy", hint="floor(B / r).",
                  expl=f"Record size r = " + " + ".join(str(sz) for _, sz in fs) + f" = {r} bytes; floor({B}/{r}) = {bf} records per block."),
             "How many records fit in one block?", bf)
    c2 = nat(meta(W, "file-organization", "blocks needed", "dw8-comp-file-b", "medium", trap="round up the number of blocks" if N % bf else None, hint="ceil(N / bf).",
                  expl=f"{bf} records per block (r = {r} bytes), so ceil({N}/{bf}) = {blocks} blocks."), "How many blocks does the file need?", blocks)
    c3 = nat(meta(W, "file-organization", "unused space per block", "dw8-comp-file-c", "medium", hint="B - bf × r.", expl=f"{B} - {bf} × {r} = {wasted} bytes."),
             "How many bytes are left unused in each full block?", wasted)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    _USED.clear()
    items = [
        raid_capacity(rng, "easy"), raid_capacity(rng, "medium"), raid_tolerance(rng, "easy"), raid_choice(rng, "medium"), raid_choice(rng, "hard"),
        mttf(rng, "medium"), access_time(rng, "hard"), access_time(rng, "medium"),
        blocking(rng, "easy", "bf"), blocking(rng, "medium", "blocks"), blocking(rng, "hard", "search"), blocking(rng, "medium", "search"),
        volatile_msq(rng, "easy"), theory_pq(rng, "medium"), theory_pq(rng, "easy"),
    ]
    items += comp_group(rng)
    return items
