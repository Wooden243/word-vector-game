import math
from itertools import combinations

MAX_AREA = 3 * math.sqrt(3) / 4

def dot(a, b):
    return math.fsum(x * y for x, y in zip(a, b, strict=True))

def normalize(v):
    length = math.hypot(*v)
    if not math.isfinite(length) or length == 0:
        raise ValueError("ベクトルに有限の方向がありません。")
    return [x / length for x in v]

def difference(a, b):
    return [x - y for x, y in zip(a, b, strict=True)]

def triangle(vectors):
    a, b, c = points = [normalize(v) for v in vectors]
    u, v = difference(b, a), difference(c, a)
    area = 0.5 * math.sqrt(max(0, dot(u,u)*dot(v,v) - dot(u,v)**2))
    pairs = []
    for x, y in combinations(points, 2):
        cosine = max(-1, min(1, dot(x,y)))
        pairs.append([cosine, math.degrees(math.acos(cosine))])
    # Modified Gram-Schmidt keeps A on +X and handles dependent inputs.
    basis = []
    for point in points:
        residual = point[:]
        for axis in basis:
            projection = dot(residual, axis)
            residual = [x - projection*y for x,y in zip(residual, axis)]
        if math.hypot(*residual) > 1e-12:
            basis.append(normalize(residual))
    coords = [[dot(p,axis) for axis in basis] + [0]*(3-len(basis)) for p in points]
    volume = abs(coords[0][0] * coords[1][1] * coords[2][2]) / 6 if len(basis) == 3 else 0.0
    return dict(area=area, volume=volume, score=volume, pairs=pairs, coords=coords)
