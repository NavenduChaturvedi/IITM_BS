"""Exam relevance of stats-2 archetypes (used to keep the best 15 per week).

3 = pattern SEEN in IITM Stats 2 papers (docs/QUESTION_STYLES.md, "[seen: Quiz 2 mock, End Term samples]"):
    standardize to Z; MGF of a sum of iid discrete RVs; mean/variance of linear combinations; covariance of affine
    transforms of a Poisson; conditional probability from a continuous joint; marginal density for a uniform region;
    mixture marginal; CLT model choice and tail thresholds; variance of a difference of sample means then Chebyshev;
    normalizing constant then probability; confidence interval bounds and width vs n; MLE (Bernoulli/Poisson); MoM;
    posterior mean; hypothesis-test decision from given statistics.
2 = core item of the week (default); 1 = warm-up / peripheral.
Suffix names are the archetype id without the "s2wN-" prefix; comprehension children inherit from their group.
"""
SEEN = {
    # W3
    "lin-comb-mean", "lin-comb-var", "cov-affine", "chebyshev",
    # W4-W5
    "normalize-const", "cond-prob-joint", "marginal-uniform-region", "mixture-marginal", "standardize", "clt-model", "clt-threshold",
    # W8
    "mgf-sum", "sample-mean-diff-var",
    # W9-W12
    "ci-bounds", "ci-width", "ci-width-scale", "mle-bernoulli", "mle-poisson", "mle-poisson-p0", "mom", "posterior-mean", "posterior-mean-pois", "posterior-mode", "normal-mean", "comp-beta", "test-decision", "comp-pois",
}
PERIPHERAL = {"theory-pq"}


def weight(archetype: str) -> int:
    suffix = archetype.split("-", 1)[1]
    base = suffix
    for tail in ("-a", "-b", "-c", "-d"):
        if suffix.endswith(tail) and suffix[:-2].startswith("comp-"):
            base = suffix[:-2]
    if base.startswith("rev-"):  # week 6 revision items weigh like their originals
        base = base[4:]
    if base in SEEN:
        return 3
    if base in PERIPHERAL:
        return 1
    return 2
