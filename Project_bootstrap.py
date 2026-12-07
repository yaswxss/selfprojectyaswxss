import random


def bootstrap_stat(data, stat_fn, n_boot=1000, alpha=0.05, seed=42):
    rng = random.Random(seed)
    n = len(data)
    if n == 0:
        return None, None, None
    point = stat_fn(data)
    samples = []
    for _ in range(n_boot):
        sample = [data[rng.randrange(n)] for _ in range(n)]
        samples.append(stat_fn(sample))
    samples.sort()
    lo = samples[int((alpha / 2) * n_boot)]
    hi = samples[int((1 - alpha / 2) * n_boot) - 1]
    return point, lo, hi

def bootstrap_mean(data, n_boot=1000, alpha=0.05, seed=42):
    return bootstrap_stat(
        data, lambda xs: sum(xs) / len(xs), n_boot=n_boot, alpha=alpha, seed=seed
    )

def bootstrap_sum(data, n_boot=1000, alpha=0.05, seed=42):
    return bootstrap_stat(
        data, lambda xs: sum(xs), n_boot=n_boot, alpha=alpha, seed=seed
    )