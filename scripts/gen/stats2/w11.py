"""Stats 2 Week 11: Hypothesis testing, z-test (taxonomy week title; derived).

Sub-topics: null/alternative hypotheses, test statistics and decisions | one- and two-sided z-tests for a mean
(sigma known) and a proportion | p-values | type I / II errors and power.
Statistics, critical values, p-values and power are computed with scipy.stats.norm; stems state the critical z used.
"""
from __future__ import annotations

import math
import random

from scipy.stats import norm

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.stats2._util import KNOW, Week, meta

W = 11
wk = Week(W)
CRIT = {(0.05, "two"): 1.96, (0.05, "one"): 1.645, (0.01, "two"): 2.576, (0.01, "one"): 2.326, (0.10, "two"): 1.645, (0.10, "one"): 1.282}


def setup(rng):
    mu0, sigma = rng.choice([(50, 8), (100, 15), (20, 4), (70, 10)])
    n = rng.choice([16, 25, 36, 64])
    shift = rng.choice([-2.8, -2.1, -1.2, -0.6, 0.7, 1.4, 2.2, 2.9])
    xbar = round(mu0 + shift * sigma / math.sqrt(n), 2)
    return mu0, sigma, n, xbar


def z_stat(rng, diff):
    mu0, sigma, n, xbar = setup(rng)
    z = (xbar - mu0) / (sigma / math.sqrt(n))
    m = meta(W, "hypothesis-testing", "z statistic", "s2w11-z-stat", diff, trap="divide by σ/√n, not σ", hint="$z = (\\bar x - \\mu_0)/(\\sigma/\\sqrt{n})$.",
             expl=f"$z = ({xbar} - {mu0})/({sigma}/\\sqrt{{{n}}}) = {z:.4f}$.")
    return nat(m, f"Testing $H_0: \\mu = {mu0}$ with a sample of size {n} from a normal population with $\\sigma = {sigma}$, the sample mean is {xbar}. Find the test statistic $z$. (Decimal, 4 places.)",
               round(z, 4), tolerance=0.005)


def decision(rng, diff, want: bool):
    """Seen pattern: hypothesis-test decision from given statistics. `want` fixes the outcome so keys are balanced."""
    for _ in range(500):
        mu0, sigma, n, xbar = setup(rng)
        alpha = rng.choice([0.05, 0.01, 0.10])
        alt = rng.choice([">", "<", "\\ne"])
        z = (xbar - mu0) / (sigma / math.sqrt(n))
        side = "two" if alt == "\\ne" else "one"
        c = CRIT[(alpha, side)]
        reject = (abs(z) > c) if alt == "\\ne" else (z > c if alt == ">" else z < -c)
        if reject == want:
            break
    good = "Reject $H_0$" if reject else "Do not reject $H_0$"
    m = meta(W, "hypothesis-testing", "test decision", "s2w11-test-decision", diff, trap="a one-sided test only rejects in the direction of $H_1$",
             hint="Compute z, compare with the critical value on the side(s) given by $H_1$.",
             expl=f"$z = {z:.3f}$; critical value {'±' if side == 'two' else ('+' if alt == '>' else '−')}{c}; {good.lower().replace('$h_0$', '$H_0$')}.")
    return mcq_fixed(m, f"$H_0: \\mu = {mu0}$ vs $H_1: \\mu {alt} {mu0}$, σ = {sigma} known, n = {n}, $\\bar x = {xbar}$, significance level {alpha} (critical value "
                        f"{c}{' for each tail' if side == 'two' else ''}). What is the decision?", ["Reject $H_0$", "Do not reject $H_0$"], good)


def p_value(rng, diff):
    mu0, sigma, n, xbar = setup(rng)
    alt = rng.choice([">", "<", "\\ne"])
    z = (xbar - mu0) / (sigma / math.sqrt(n))
    p = 2 * (1 - norm.cdf(abs(z))) if alt == "\\ne" else (1 - norm.cdf(z) if alt == ">" else norm.cdf(z))
    wrong_side = (alt == ">" and z < 0) or (alt == "<" and z > 0)
    m = meta(W, "hypothesis-testing", "p-value", "s2w11-p-value", diff,
             trap="a two-sided p-value doubles the one tail" if alt == "\\ne" else "a one-sided p-value uses only the tail in the direction of $H_1$",
             hint="p-value = probability, under $H_0$, of a statistic at least as extreme as observed (in the direction(s) of $H_1$).",
             expl=f"$z = {z:.4f}$, p-value $= {p:.4f}$." + (" The sample mean lies on the $H_0$ side, so the p-value is large." if wrong_side else ""))
    return nat(m, f"$H_0: \\mu = {mu0}$ vs $H_1: \\mu {alt} {mu0}$, σ = {sigma} known, n = {n}, $\\bar x = {xbar}$. Find the p-value. (Decimal, 4 places.)", round(float(p), 4), tolerance=0.002)


def prop_test(rng, diff):
    p0 = rng.choice([0.5, 0.4, 0.3, 0.6])
    n = rng.choice([100, 200, 400])
    x = int(round(n * (p0 + rng.choice([-0.08, -0.05, 0.04, 0.06, 0.09]))))
    ph = x / n
    z = (ph - p0) / math.sqrt(p0 * (1 - p0) / n)
    m = meta(W, "hypothesis-testing", "z-test for a proportion", "s2w11-prop-z", diff, trap="use p₀ (not p̂) in the standard error under H₀",
             hint="$z = (\\hat p - p_0)/\\sqrt{p_0(1 - p_0)/n}$.", expl=f"$\\hat p = {ph}$, $z = {z:.4f}$.")
    return nat(m, f"Testing $H_0: p = {p0}$, a sample of {n} gives {x} successes. Find the z statistic. (Decimal, 4 places.)", round(z, 4), tolerance=0.005)


def power_q(rng, diff):
    mu0, sigma = rng.choice([(50, 8), (100, 15), (20, 4)])
    n = rng.choice([16, 25, 36])
    mu1 = mu0 + rng.choice([1, 1.5, 2]) * sigma / math.sqrt(n) * rng.choice([1, 1.5])
    mu1 = round(mu1, 2)
    alpha = 0.05
    c = 1.645
    cut = mu0 + c * sigma / math.sqrt(n)
    power = 1 - norm.cdf((cut - mu1) / (sigma / math.sqrt(n)))
    ask = rng.choice(["power", "beta"])
    val = power if ask == "power" else 1 - power
    m = meta(W, "hypothesis-testing", "power and type II error", f"s2w11-{ask}", diff, trap="type II error = 1 − power, computed under the ALTERNATIVE mean",
             hint="Reject when $\\bar x > \\mu_0 + 1.645\\sigma/\\sqrt{n}$; power = P(reject) when the true mean is $\\mu_1$.",
             expl=f"Cut-off $= {cut:.4f}$; power $= {power:.4f}$; type II error $= {1 - power:.4f}$.")
    what = "the power of the test" if ask == "power" else "the probability of a type II error"
    return nat(m, f"$H_0: \\mu = {mu0}$ vs $H_1: \\mu > {mu0}$ at level 0.05 (critical value 1.645), σ = {sigma}, n = {n}. If the true mean is {mu1}, find {what}. (Decimal, 4 places.)",
               round(float(val), 4), tolerance=0.003)


ERRORS = [
    ("Rejecting $H_0$ when $H_0$ is true", "Type I error"),
    ("Not rejecting $H_0$ when $H_1$ is true", "Type II error"),
    ("Rejecting $H_0$ when $H_1$ is true", "Correct decision"),
    ("Not rejecting $H_0$ when $H_0$ is true", "Correct decision"),
]


def error_type(rng, diff):
    case, ans = wk.draw(rng, ERRORS)
    m = meta(W, "hypothesis-testing", "type I and type II errors", "s2w11-error-type", diff, source=KNOW, hint="Type I: false rejection. Type II: false acceptance.", expl=f"{ans}.")
    return mcq_fixed(m, f"What is this outcome called?\n\n> {case}", ["Type I error", "Type II error", "Correct decision"], ans)


THEORY = [
    ("The significance level α is the probability of a type I error.", True, "By definition, under $H_0$."),
    ("A small p-value is evidence against $H_0$.", True, "Reject when p-value ≤ α."),
    ("Failing to reject $H_0$ proves that $H_0$ is true.", False, "It only means the data are not strong evidence against it."),
    ("Decreasing α (with n fixed) increases the power of the test.", False, "A smaller α makes rejection harder, lowering power."),
    ("Increasing the sample size (with α fixed) increases power against a fixed alternative.", True, "The standard error shrinks."),
    ("The p-value is the probability that $H_0$ is true.", False, "It is a probability computed assuming $H_0$ is true."),
]


def comp_group(rng):
    mu0, sigma, n, xbar = setup(rng)
    z = (xbar - mu0) / (sigma / math.sqrt(n))
    p = 2 * (1 - norm.cdf(abs(z)))
    rej = abs(z) > 1.96
    pm = meta(W, "hypothesis-testing", "one two-sided test", "s2w11-comp-test", "medium", hint="z, then p-value, then decision.", expl="Computed with scipy.stats.norm.")
    shared = f"$H_0: \\mu = {mu0}$ vs $H_1: \\mu \\ne {mu0}$, σ = {sigma} known, n = {n}, $\\bar x = {xbar}$, level 0.05."
    c1 = nat(meta(W, "hypothesis-testing", "z statistic", "s2w11-comp-test-a", "easy", hint="$(\\bar x - \\mu_0)/(\\sigma/\\sqrt n)$.", expl=f"$z = {z:.4f}$."),
             "Find $z$. (Decimal, 4 places.)", round(z, 4), tolerance=0.005)
    c2 = nat(meta(W, "hypothesis-testing", "p-value", "s2w11-comp-test-b", "medium", trap="two-sided: double the tail", hint="$2(1 - F_Z(|z|))$.", expl=f"p-value $= {p:.4f}$."),
             "Find the p-value. (Decimal, 4 places.)", round(float(p), 4), tolerance=0.002)
    c3 = mcq_fixed(meta(W, "hypothesis-testing", "test decision", "s2w11-comp-test-c", "easy", hint="Compare the p-value with 0.05.", expl=f"p-value {p:.4f} {'≤' if rej else '>'} 0.05."),
                   "What is the decision at level 0.05?", ["Reject $H_0$", "Do not reject $H_0$"], "Reject $H_0$" if rej else "Do not reject $H_0$")
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [
        z_stat(rng, "easy"), decision(rng, "medium", True), decision(rng, "hard", False), decision(rng, "medium", rng.random() < 0.5), p_value(rng, "medium"), p_value(rng, "hard"),
        prop_test(rng, "medium"), power_q(rng, "hard"), power_q(rng, "medium"), error_type(rng, "easy"), prop_test(rng, "hard"),
        wk.theory_pq(rng, "easy", THEORY, "hypothesis-testing", "testing facts", "s2w11-theory-pq"),
        wk.theory_pq(rng, "medium", THEORY, "hypothesis-testing", "testing facts", "s2w11-theory-pq"),
    ]
    items += comp_group(rng)
    return items
