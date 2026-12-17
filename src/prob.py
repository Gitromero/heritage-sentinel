#
# prob.py - generic probability helpers. no heritage vocabulary allowed here.
#
from collections import Counter


# P(value) with add-alpha (Laplace) smoothing. returns {value: prob}.
# every value in `domain` gets nonzero probability, even if it was never observed
def fit_categorical(observations, domain, alpha=1.0):
    counts = Counter(observations)
    total = len(observations) + alpha * len(domain)
    return {v: (counts[v] + alpha) / total for v in domain}


# P(child | parent) from (parent, child) pairs. returns {parent: {child: prob}}
def fit_conditional(pairs, parent_domain, child_domain, alpha=1.0):
    by_parent = {p: [] for p in parent_domain}
    for parent, child in pairs:
        by_parent[parent].append(child)
    return {p: fit_categorical(by_parent[p], child_domain, alpha) for p in parent_domain}


# Pearson chi-square statistic comparing observed counts to expected probabilities.
# a category missing from observed_counts counts as 0
def chi_square(observed_counts, expected_probs):
    n = sum(observed_counts.values())
    stat = 0.0
    for k, p in expected_probs.items():
        expected = n * p
        observed = observed_counts.get(k, 0)
        stat += (observed - expected) ** 2 / expected
    return stat


# nearest-rank style: the value at index floor(q * n) of the sorted list
def percentile(values, q):
    ordered = sorted(values)
    return ordered[min(int(q * len(ordered)), len(ordered) - 1)]
