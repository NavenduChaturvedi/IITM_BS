"""Stats 2 Week 10: Bayesian estimation (taxonomy week title; derived).

Sub-topics: prior, likelihood and posterior | conjugate pairs (Beta-Bernoulli/Binomial, Gamma-Poisson,
Normal-Normal with known variance) | posterior mean and mode | discrete priors.
Posterior parameters and means are computed exactly with fractions from the conjugate update rules.
"""
from __future__ import annotations

import random
from fractions import Fraction as Fr

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.stats2._util import KNOW, Week, dec, ftex, meta

W = 10
wk = Week(W)


def beta_bern(rng, diff):
    a, b = rng.choice([(1, 1), (2, 2), (2, 3), (3, 1), (4, 6)])
    n = rng.choice([10, 12, 20])
    s = rng.randint(2, n - 2)
    ask = rng.choice(["mean", "mode"])
    A, B = a + s, b + n - s
    val = Fr(A, A + B) if ask == "mean" else Fr(A - 1, A + B - 2)
    m = meta(W, "bayesian-estimation", "Beta-Binomial posterior", f"s2w10-posterior-{ask}" if ask == "mean" else "s2w10-posterior-mode", diff,
             trap="add successes to α and FAILURES to β",
             hint="Beta(α, β) prior with s successes in n trials gives a Beta(α + s, β + n − s) posterior; mean $\\frac{\\alpha'}{\\alpha' + \\beta'}$, mode $\\frac{\\alpha' - 1}{\\alpha' + \\beta' - 2}$.",
             expl=f"Posterior Beta$({A}, {B})$; {ask} $= {ftex(val)} \\approx {dec(val)}$.")
    return nat(m, f"The prior for $p$ is Beta$({a}, {b})$. In {n} independent Bernoulli($p$) trials there are {s} successes. Find the posterior {ask} of $p$. (Decimal, 4 places.)",
               dec(val), tolerance=0.001)


def gamma_pois(rng, diff):
    a, b = rng.choice([(2, 1), (3, 2), (1, 1), (4, 2)])  # shape a, rate b
    data = [rng.randint(0, 6) for _ in range(rng.choice([4, 5, 6]))]
    A, B = a + sum(data), b + len(data)
    val = Fr(A, B)
    m = meta(W, "bayesian-estimation", "Gamma-Poisson posterior", "s2w10-posterior-mean-pois", diff, trap="the rate parameter grows by n, the shape by the total count",
             hint="Gamma(shape α, rate β) prior with Poisson counts gives Gamma(α + Σx, β + n); posterior mean α'/β'.",
             expl=f"Posterior Gamma$({A}, {B})$; mean $= {ftex(val)} \\approx {dec(val)}$.")
    return nat(m, f"The prior for $\\lambda$ is Gamma with shape {a} and rate {b} (mean ${ftex(Fr(a, b))}$). Observed Poisson($\\lambda$) counts: {', '.join(map(str, data))}. "
                  f"Find the posterior mean of $\\lambda$. (Decimal, 4 places.)", dec(val), tolerance=0.001)


def normal_normal(rng, diff):
    mu0, tau2 = rng.choice([(0, 1), (10, 4), (50, 25), (5, 1)])
    sigma2 = rng.choice([1, 4, 9, 16])
    n = rng.choice([4, 9, 16])
    xbar = mu0 + rng.choice([-3, -2, 2, 3, 5])
    prec = Fr(1, tau2) + Fr(n, sigma2)
    mean = (Fr(mu0, tau2) + Fr(n, sigma2) * xbar) / prec
    ask = rng.choice(["mean", "var"])
    val = mean if ask == "mean" else 1 / prec
    m = meta(W, "bayesian-estimation", "Normal-Normal posterior", f"s2w10-normal-{ask}", diff, trap="weights are precisions (1/variance), and the data precision is n/σ²",
             hint="Posterior precision $= 1/\\tau^2 + n/\\sigma^2$; posterior mean $= (\\mu_0/\\tau^2 + n\\bar x/\\sigma^2)$ / precision.",
             expl=f"Precision $= {ftex(prec)}$; posterior mean $= {ftex(mean)}$, variance $= {ftex(1 / prec)}$.")
    return nat(m, f"$X_1, …, X_{{{n}}}$ are i.i.d. $N(\\mu, {sigma2})$ with prior $\\mu \\sim N({mu0}, {tau2})$. The sample mean is ${xbar}$. Find the posterior "
                  f"{'mean' if ask == 'mean' else 'variance'} of $\\mu$. (Decimal, 4 places.)", dec(val), tolerance=0.001)


def discrete_prior(rng, diff):
    ps = rng.choice([[Fr(1, 4), Fr(1, 2), Fr(3, 4)], [Fr(1, 3), Fr(2, 3)], [Fr(1, 5), Fr(1, 2), Fr(4, 5)]])
    prior = [Fr(1, len(ps))] * len(ps) if rng.random() < 0.5 else ([Fr(1, 4), Fr(1, 2), Fr(1, 4)][:len(ps)] if len(ps) == 3 else [Fr(1, 3), Fr(2, 3)])
    heads, n = rng.choice([(2, 3), (3, 4), (1, 3), (4, 5)])
    lik = [p ** heads * (1 - p) ** (n - heads) for p in ps]
    post = [a * b for a, b in zip(prior, lik)]
    z = sum(post)
    post = [q / z for q in post]
    k = rng.randrange(len(ps))
    m = meta(W, "bayesian-estimation", "discrete prior", "s2w10-discrete", diff, trap="normalise by the total over ALL candidate values",
             hint="Posterior ∝ prior × likelihood; divide by the sum over the candidates.",
             expl="Posterior: " + ", ".join(f"$P(p = {ftex(p)}) = {ftex(q)}$" for p, q in zip(ps, post)) + ".")
    prior_txt = ", ".join(f"$P(p = {ftex(p)}) = {ftex(a)}$" for p, a in zip(ps, prior))
    return nat(m, f"A coin's heads probability $p$ has prior {prior_txt}. In {n} tosses there are {heads} heads. Find the posterior probability that $p = {ftex(ps[k])}$. (Decimal, 4 places.)",
               dec(post[k]), tolerance=0.001)


def shrink(rng, diff):
    a = rng.choice([2, 5, 10])
    m = meta(W, "bayesian-estimation", "prior vs data", "s2w10-shrink", diff, source=KNOW, hint="The posterior mean is a weighted average of the prior mean and the MLE.",
             expl="With more data the likelihood dominates and the posterior mean moves towards the sample proportion.")
    return mcq(m, f"With a Beta$({a}, {a})$ prior (prior mean 1/2), 70% of trials are successes. As the number of trials grows (keeping 70% successes), the posterior mean of $p$…",
               "moves from near 1/2 towards 0.7", ["stays at 1/2", "moves towards 1", "moves below 1/2"], rng)


THEORY = [
    ("The Beta distribution is a conjugate prior for the Bernoulli/Binomial likelihood.", True, "The posterior is again Beta."),
    ("In Bayesian estimation the parameter is treated as a random variable.", True, "It has a prior distribution."),
    ("With a uniform Beta(1, 1) prior, the posterior mode equals the MLE $s/n$.", True, "Mode of Beta(1 + s, 1 + n − s) is s/n."),
    ("The posterior mean always equals the MLE.", False, "It is pulled towards the prior mean."),
    ("A more concentrated prior has less influence on the posterior than a flat prior.", False, "A concentrated prior has more influence."),
    ("Posterior ∝ likelihood × prior.", True, "Bayes' theorem up to normalisation."),
]


def comp_group(rng):
    a, b = rng.choice([(2, 2), (1, 3), (3, 3)])
    n, s = rng.choice([(10, 7), (12, 4), (20, 11)])
    A, B = a + s, b + n - s
    pm = meta(W, "bayesian-estimation", "one Beta-Binomial update", "s2w10-comp-beta", "medium", hint="Update α and β.", expl="Computed exactly with fractions.")
    shared = f"The prior for $p$ is Beta$({a}, {b})$. In {n} Bernoulli($p$) trials there are {s} successes."
    c1 = nat(meta(W, "bayesian-estimation", "Beta-Binomial posterior", "s2w10-comp-beta-a", "easy", hint="α + s.", expl=f"α' = {A}."), "What is the first parameter α' of the posterior Beta?", A)
    c2 = nat(meta(W, "bayesian-estimation", "Beta-Binomial posterior", "s2w10-comp-beta-b", "medium", hint="α'/(α' + β').", expl=f"${A}/{A + B} = {ftex(Fr(A, A + B))}$."),
             "Find the posterior mean of $p$. (Decimal, 4 places.)", dec(Fr(A, A + B)), tolerance=0.001)
    c3 = nat(meta(W, "bayesian-estimation", "prior vs data", "s2w10-comp-beta-c", "medium", trap="compare with the MLE s/n", hint="Posterior mean minus s/n.",
                  expl=f"${ftex(Fr(A, A + B))} - {ftex(Fr(s, n))} = {ftex(Fr(A, A + B) - Fr(s, n))}$."),
             "By how much does the posterior mean exceed the MLE $s/n$? (Negative if it is smaller; decimal, 4 places.)", dec(Fr(A, A + B) - Fr(s, n)), tolerance=0.001)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [
        beta_bern(rng, "easy"), beta_bern(rng, "medium"), beta_bern(rng, "hard"), gamma_pois(rng, "medium"), gamma_pois(rng, "hard"),
        normal_normal(rng, "medium"), normal_normal(rng, "hard"), discrete_prior(rng, "medium"), discrete_prior(rng, "hard"), shrink(rng, "easy"),
        wk.theory_pq(rng, "easy", THEORY, "bayesian-estimation", "Bayesian facts", "s2w10-theory-pq"),
        wk.theory_pq(rng, "medium", THEORY, "bayesian-estimation", "Bayesian facts", "s2w10-theory-pq"),
    ]
    items += comp_group(rng)
    return items
