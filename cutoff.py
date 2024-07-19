from itertools import groupby
from math import isfinite, inf


def choose(rows, *, miss, alarm):
    data = sorted(rows, reverse=True)
    if not data or any(not isfinite(x) or y not in (0, 1) for x, y in data):
        raise ValueError("need finite scores with binary outcomes")
    if any(type(v) is not int or v < 0 for v in (miss, alarm)):
        raise ValueError("use nonnegative integer costs")
    cost = sum(y for x, y in data) * miss
    best = inf, cost
    for score, block in groupby(data, key=lambda r: r[0]):
        cost += sum(-miss if y else alarm for _, y in block)
        if cost < best[1]:
            best = score, cost
    return best
