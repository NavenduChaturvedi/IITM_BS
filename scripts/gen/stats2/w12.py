"""Stats 2 Week 12: Advanced hypothesis testing (taxonomy week title; derived).

Sub-topics: one- and two-sample t-tests | chi-square goodness-of-fit and test for a variance | F-test for two
variances | likelihood ratio tests.
Statistics are computed from the stated summaries/data; critical values come from scipy.stats and are printed in the
stems, so decisions depend only on the computed statistic.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction as Fr

from scipy.stats import chi2, f as fdist, t as tdist

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.stats2._util import KNOW, Week, dec, ftex, meta

W = 12
wk = Week(W)


def t_one(rng, diff, ask):
    mu0 = rng.choice([50, 100, 20, 70])
    n = rng.choice([9, 16, 25])
    s = rng.choice([4, 6, 10, 12])
    xbar = round(mu0 + rng.choice([-2.6, -1.4, -0.8, 1.1, 1.9, 2.7]) * s / math.sqrt(n), 2)
    tval = (xbar - mu0) / (s / math.sqrt(n))
    if ask == "stat":
        m = meta(W, "t-and-two-sample-tests", "one-sample t statistic", "s2w12-t-stat", diff, trap="use the sample s with √n", hint="$t = (\\bar x - \\mu_0)/(s/\\sqrt n)$.",
                 expl=f"$t = ({xbar} - {mu0})/({s}/\\sqrt{{{n}}}) = {tval:.4f}$.")
        return nat(m, f"A sample of size {n} from a normal population has $\\bar x = {xbar}$ and $s = {s}$. Find the t statistic for $H_0: \\mu = {mu0}$. (Decimal, 4 places.)",
                   round(tval, 4), tolerance=0.005)
    crit = round(float(tdist.ppf(0.975, n - 1)), 3)
    rej = abs(tval) > crit
    m = meta(W, "t-and-two-sample-tests", "t-test decision", "s2w12-t-decision", diff, trap="degrees of freedom are n − 1",
             hint=f"Two-sided at 5%: reject if $|t| > t_{{0.025, {n - 1}}}$.", expl=f"$t = {tval:.3f}$ vs critical {crit}: {'reject' if rej else 'do not reject'} $H_0$.")
    return mcq_fixed(m, f"$n = {n}$, $\\bar x = {xbar}$, $s = {s}$, normal population. Test $H_0: \\mu = {mu0}$ vs $H_1: \\mu \\ne {mu0}$ at the 5% level "
                        f"($t_{{0.025, {n - 1}}} = {crit}$). What is the decision?", ["Reject $H_0$", "Do not reject $H_0$"], "Reject $H_0$" if rej else "Do not reject $H_0$")


def t_two(rng, diff):
    n1, n2 = rng.choice([(8, 10), (10, 12), (12, 12)])
    x1, x2 = rng.choice([(24.5, 21.0), (50.2, 47.8), (12.4, 14.1)])
    s1, s2 = rng.choice([(3, 4), (2.5, 3), (5, 4)])
    sp2 = ((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / (n1 + n2 - 2)
    tval = (x1 - x2) / math.sqrt(sp2 * (1 / n1 + 1 / n2))
    ask = rng.choice(["sp2", "t"])
    val = sp2 if ask == "sp2" else tval
    m = meta(W, "t-and-two-sample-tests", "pooled two-sample t-test", f"s2w12-two-sample-{ask}", diff, trap="pool with weights n − 1",
             hint="$s_p^2 = \\frac{(n_1 - 1)s_1^2 + (n_2 - 1)s_2^2}{n_1 + n_2 - 2}$, $t = \\frac{\\bar x_1 - \\bar x_2}{s_p\\sqrt{1/n_1 + 1/n_2}}$.",
             expl=f"$s_p^2 = {sp2:.4f}$, $t = {tval:.4f}$.")
    what = "the pooled variance $s_p^2$" if ask == "sp2" else "the pooled two-sample t statistic"
    return nat(m, f"Two independent normal samples (equal population variances): $n_1 = {n1}$, $\\bar x_1 = {x1}$, $s_1 = {s1}$; $n_2 = {n2}$, $\\bar x_2 = {x2}$, $s_2 = {s2}$. "
                  f"Find {what}. (Decimal, 4 places.)", round(val, 4), tolerance=0.005)


def gof(rng, diff):
    probs = rng.choice([[Fr(1, 4)] * 4, [Fr(1, 2), Fr(1, 4), Fr(1, 4)], [Fr(1, 6)] * 6, [Fr(9, 16), Fr(3, 16), Fr(3, 16), Fr(1, 16)]])
    n = rng.choice([80, 96, 120, 160])
    exp = [float(p * n) for p in probs]
    obs = [max(1, round(e + rng.choice([-6, -3, 0, 2, 5]))) for e in exp]
    obs[-1] += n - sum(obs)
    stat = sum((o - e) ** 2 / e for o, e in zip(obs, exp))
    ask = rng.choice(["stat", "df"])
    if ask == "df":
        m = meta(W, "chi-square-and-f-tests", "chi-square goodness of fit", "s2w12-gof-df", diff, trap="df = number of categories − 1 (no parameters estimated here)",
                 hint="Categories minus 1, minus estimated parameters.", expl=f"{len(probs)} − 1 = {len(probs) - 1}.")
        return nat(m, f"A goodness-of-fit test compares observed counts in {len(probs)} categories with fully specified probabilities {', '.join(f'${ftex(p)}$' for p in probs)}. "
                      f"How many degrees of freedom does the chi-square statistic have?", len(probs) - 1)
    m = meta(W, "chi-square-and-f-tests", "chi-square goodness of fit", "s2w12-gof-stat", diff, trap="expected counts are n × p, and divide each squared gap by the EXPECTED count",
             hint="$\\chi^2 = \\sum (O - E)^2 / E$.", expl=f"Expected {', '.join(f'{e:g}' for e in exp)}; $\\chi^2 = {stat:.4f}$.")
    return nat(m, f"Observed counts {', '.join(map(str, obs))} (n = {n}) are tested against probabilities {', '.join(f'${ftex(p)}$' for p in probs)}. Find the chi-square statistic. (Decimal, 4 places.)",
               round(stat, 4), tolerance=0.005)


def var_test(rng, diff):
    n = rng.choice([10, 15, 21])
    s2 = rng.choice([12.5, 18.0, 30.0, 9.0])
    sig0 = rng.choice([10, 16, 20])
    stat = (n - 1) * s2 / sig0
    m = meta(W, "chi-square-and-f-tests", "chi-square test for a variance", "s2w12-var-test", diff, trap="multiply by n − 1 and divide by σ₀² (a variance, not an SD)",
             hint="$\\chi^2 = (n - 1)s^2/\\sigma_0^2$ with $n - 1$ df.", expl=f"$({n} - 1)({s2})/{sig0} = {stat:.4f}$.")
    return nat(m, f"A normal sample of size {n} has sample variance $s^2 = {s2}$. Find the test statistic for $H_0: \\sigma^2 = {sig0}$. (Decimal, 4 places.)", round(stat, 4), tolerance=0.005)


def f_test(rng, diff):
    n1, n2 = rng.choice([(11, 16), (9, 13), (21, 11)])
    s1, s2 = rng.choice([(25.0, 12.5), (18.0, 9.0), (40.0, 16.0), (14.0, 10.0)])
    ask = rng.choice(["stat", "df"])
    if ask == "stat":
        val = s1 / s2
        m = meta(W, "chi-square-and-f-tests", "F-test for two variances", "s2w12-f-stat", diff, trap="the F statistic is a ratio of VARIANCES",
                 hint="$F = s_1^2 / s_2^2$.", expl=f"$F = {s1}/{s2} = {val:.4f}$.")
        return nat(m, f"Independent normal samples: $n_1 = {n1}$, $s_1^2 = {s1}$; $n_2 = {n2}$, $s_2^2 = {s2}$. Find $F = s_1^2/s_2^2$. (Decimal, 4 places.)", round(val, 4), tolerance=0.001)
    good = f"$({n1 - 1}, {n2 - 1})$"
    m = meta(W, "chi-square-and-f-tests", "F-test for two variances", "s2w12-f-df", diff, trap="numerator df first, each n − 1", hint="$F_{n_1 - 1, n_2 - 1}$.",
             expl=f"Each sample variance has $n - 1$ degrees of freedom and the numerator's come first: $({n1} - 1, {n2} - 1) = ({n1 - 1}, {n2 - 1})$.")
    return mcq(m, f"For independent normal samples of sizes $n_1 = {n1}$ and $n_2 = {n2}$, $s_1^2/s_2^2$ under $H_0: \\sigma_1^2 = \\sigma_2^2$ follows an F distribution with which (numerator, denominator) degrees of freedom?",
               good, [f"$({n1}, {n2})$", f"$({n2 - 1}, {n1 - 1})$", f"$({n1 - 1}, {n1 + n2 - 2})$"], rng)


def lrt(rng, diff):
    kind = rng.choice(["bern", "pois"])
    if kind == "bern":
        p0, p1 = rng.choice([(Fr(1, 2), Fr(3, 4)), (Fr(1, 2), Fr(1, 4)), (Fr(1, 3), Fr(2, 3))])
        n = rng.choice([4, 5, 6])
        s = rng.randint(1, n - 1)
        val = (p0 ** s * (1 - p0) ** (n - s)) / (p1 ** s * (1 - p1) ** (n - s))
        q = f"$n = {n}$ Bernoulli trials give $s = {s}$ successes. For $H_0: p = {ftex(p0)}$ vs $H_1: p = {ftex(p1)}$, find the likelihood ratio $\\Lambda = L({ftex(p0)})/L({ftex(p1)})$."
        expl = f"$\\Lambda = \\frac{{({ftex(p0)})^{{{s}}}({ftex(1 - p0)})^{{{n - s}}}}}{{({ftex(p1)})^{{{s}}}({ftex(1 - p1)})^{{{n - s}}}}} = {ftex(val)} \\approx {float(val):.4f}$."
        v = float(val)
    else:
        l0, l1 = rng.choice([(1, 2), (2, 3), (3, 1)])
        data = [rng.randint(0, 5) for _ in range(3)]
        S = sum(data)
        v = math.exp(-3 * l0) * l0 ** S / (math.exp(-3 * l1) * l1 ** S)
        q = f"Poisson counts {', '.join(map(str, data))}. For $H_0: \\lambda = {l0}$ vs $H_1: \\lambda = {l1}$, find the likelihood ratio $\\Lambda = L({l0})/L({l1})$."
        expl = f"$\\Lambda = e^{{-3({l0} - {l1})}} ({l0}/{l1})^{{{S}}} \\approx {v:.4f}$."
    m = meta(W, "likelihood-ratio-test", "likelihood ratio", "s2w12-lrt", diff, trap="the factorials / constants cancel in the ratio",
             hint="Write both likelihoods for the same data and divide; common factors cancel.", expl=expl)
    return nat(m, f"{q} (Decimal, 4 places.)", round(v, 4), tolerance=max(0.001, round(abs(v) * 0.001, 4)))


THEORY = [
    ("The t distribution is used instead of the normal when σ is unknown and estimated by s.", True, "The extra uncertainty gives heavier tails."),
    ("A chi-square goodness-of-fit statistic can be negative.", False, "It is a sum of non-negative terms."),
    ("In a chi-square GoF test, estimating one parameter from the data reduces the degrees of freedom by one.", True, "df = categories − 1 − estimated parameters."),
    ("The F distribution is symmetric about 1.", False, "It is right-skewed."),
    ("The pooled two-sample t-test assumes the two population variances are equal.", True, "That is why the variances are pooled."),
    ("By the Neyman-Pearson lemma, the likelihood ratio test is most powerful for simple vs simple hypotheses.", True, "At a given significance level."),
]


def comp_group(rng):
    obs = [rng.randint(12, 28) for _ in range(6)]
    n = sum(obs)
    e = n / 6
    stat = sum((o - e) ** 2 / e for o in obs)
    crit = round(float(chi2.ppf(0.95, 5)), 3)
    pm = meta(W, "chi-square-and-f-tests", "testing a die", "s2w12-comp-gof", "medium", hint="Expected = n/6 per face.", expl="Computed from the counts; critical value from scipy.")
    shared = f"A die is rolled {n} times; faces 1-6 appear {', '.join(map(str, obs))} times. Test whether the die is fair at the 5% level ($\\chi^2_{{0.05, 5}} = {crit}$)."
    c1 = nat(meta(W, "chi-square-and-f-tests", "chi-square goodness of fit", "s2w12-comp-gof-a", "easy", hint="n/6.", expl=f"Expected count $= {n}/6 = {e:.4f}$."),
             "What is the expected count per face? (Decimal, 4 places.)", round(e, 4), tolerance=0.001)
    c2 = nat(meta(W, "chi-square-and-f-tests", "chi-square goodness of fit", "s2w12-comp-gof-b", "medium", hint="$\\sum (O - E)^2/E$.", expl=f"$\\chi^2 = {stat:.4f}$."),
             "Find the chi-square statistic. (Decimal, 4 places.)", round(stat, 4), tolerance=0.005)
    rel = ">" if stat > crit else "\\le"
    c3 = mcq_fixed(meta(W, "chi-square-and-f-tests", "test decision", "s2w12-comp-gof-c", "easy", hint=f"Compare with {crit}.",
                        expl=f"Expected count $= {n}/6 = {e:.4f}$ per face; $\\chi^2 = \\sum (O - E)^2/E = {stat:.3f}$ with $6 - 1 = 5$ df; ${stat:.3f} {rel} {crit}$, so "
                            + ("reject fairness." if stat > crit else "do not reject fairness.")),
                   "What is the decision?", ["Reject fairness", "Do not reject fairness"], "Reject fairness" if stat > crit else "Do not reject fairness")
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [
        t_one(rng, "easy", "stat"), t_one(rng, "medium", "decision"), t_two(rng, "medium"), t_two(rng, "hard"), gof(rng, "medium"), gof(rng, "easy"),
        var_test(rng, "medium"), f_test(rng, "easy"), f_test(rng, "medium"), lrt(rng, "hard"), lrt(rng, "hard"),
        wk.theory_pq(rng, "easy", THEORY, "t-and-two-sample-tests", "testing facts", "s2w12-theory-pq"),
        wk.theory_pq(rng, "medium", THEORY, "chi-square-and-f-tests", "testing facts", "s2w12-theory-pq"),
    ]
    items += comp_group(rng)
    return items
