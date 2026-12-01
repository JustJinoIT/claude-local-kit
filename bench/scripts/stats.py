#!/usr/bin/env python3
"""통계 도우미: Wilson 95% 신뢰구간, McNemar 정확 검정(양측), Wilcoxon 부호순위 검정(정확 순열, 양측)."""
import math, itertools
def wilson(k, n, z=1.96):
    if n == 0: return (0, 0)
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)
def mcnemar(b, c):
    """b: A만 맞음, c: B만 맞음. 정확 이항 양측 p."""
    n = b + c
    if n == 0: return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)
def wilcoxon(diffs):
    d = [x for x in diffs if x != 0]; n = len(d)
    if n == 0: return 1.0
    order = sorted(range(n), key=lambda i: abs(d[i])); ranks = [0.0] * n; i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(d[order[j + 1]]) == abs(d[order[i]]): j += 1
        for k in range(i, j + 1): ranks[order[k]] = (i + j) / 2 + 1
        i = j + 1
    w = sum(r for r, x in zip(ranks, d) if x > 0); tot = sum(ranks); mean = tot / 2
    if n <= 20:
        cnt = sum(1 for s in itertools.product((0, 1), repeat=n) if abs(sum(r for r, b in zip(ranks, s) if b) - mean) >= abs(w - mean) - 1e-9)
        return cnt / 2 ** n
    var = n * (n + 1) * (2 * n + 1) / 24; z = (abs(w - mean) - 0.5) / math.sqrt(var)
    return math.erfc(z / math.sqrt(2))
