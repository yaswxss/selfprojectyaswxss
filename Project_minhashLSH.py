import random

class MinHash:
    def __init__(self, num_perm=64, seed=42):
        self.num_perm = num_perm
        rng = random.Random(seed)
        self.max_hash = (1 << 61) - 1
        self.a = [rng.randint(1, self.max_hash - 1) for _ in range(num_perm)]
        self.b = [rng.randint(0, self.max_hash - 1) for _ in range(num_perm)]

    def _hash(self, x):
        return hash(x) % self.max_hash

    def signature(self, items):
        h = [self._hash(x) for x in items]
        if not h:
            return tuple([self.max_hash] * self.num_perm)
        sig = []
        for i in range(self.num_perm):
            sig.append(min((self.a[i] * hv + self.b[i]) % self.max_hash for hv in h))
        return tuple(sig)

class LSH:
    def __init__(self, num_perm=64, bands=16, rows=None):
        self.num_perm = num_perm
        self.bands = bands
        self.rows = rows or (num_perm // bands)
        self.buckets = {}  # (band_idx, band_hash) -> [ids]

    def _band_keys(self, sig):
        keys = []
        for b in range(self.bands):
            chunk = sig[b * self.rows:(b + 1) * self.rows]
            keys.append((b, hash(chunk)))
        return keys

    def add(self, item_id, sig):
        for key in self._band_keys(sig):
            self.buckets.setdefault(key, []).append(item_id)

    def candidates(self, sig):
        cand = set()
        for key in self._band_keys(sig):
            for other in self.buckets.get(key, []):
                cand.add(other)
        return cand

    @staticmethod
    def jaccard(sig1, sig2):
        if len(sig1) != len(sig2):
            return 0.0
        same = sum(1 for x, y in zip(sig1, sig2) if x == y)
        return same / len(sig1)