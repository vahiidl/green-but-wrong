"""Run one small scope counterexample in its repaired environment."""
import sys
from pathlib import Path

import numpy as np

for line in Path(sys.argv[1]).read_text().splitlines():
    if line.startswith("setup: "):
        exec(line[7:])
    if line.startswith("name: "):
        name = line.split()[1]

if name == "astropy-linear-clip":
    p, m, b = np.float16(.75), np.float64(65504), -49120.
    pair = LinearStretch(slope=m, intercept=b)([p], clip=True)[0], min(1, max(0, p*m+b))
elif name == "astropy-polar-angle":
    r = np.float32(1)*u.m
    point = Cylinder(r, 0*u.rad, r)
    pair = point.represent_as(Sphere).represent_as(Cylinder).rho.to_value(u.m), 1
elif name == "pandas-quantile-bins":
    edges = np.arange(3) + (2**53-1)
    pair = np.count_nonzero(pd.qcut(edges, 2, labels=False) == 0), 2
elif name == "scipy-tukey-support":
    a, b = np.float32(3), np.float32(5)
    pair = tukeylambda.support(a, scale=b)[1], b/a
elif name == "scipy-yule-weights":
    w = np.array([1, 1, 1, 3], dtype=np.float32)
    pair = distance(w*.1), distance(w)
elif name == "sklearn-grid-score":
    y = [3037000500, 0]
    fit = search().fit(np.arange(4).reshape(-1, 1), [0, 0]+y, sample_weight=np.ones(4, dtype=int))
    pair = -fit.best_score_, np.average(np.square(y), weights=[1, 1])
elif name == "sklearn-median-error":
    y = np.arange(6, dtype=np.float32)
    z = np.zeros_like(y)
    pair = error(z, y, sample_weight=[3355445]*6), error(z, y)
elif name == "sklearn-ridge-scale":
    x = np.array([[0], [1]], dtype=np.float32)
    y = np.array([0, .1], dtype=np.float32)
    pair = predict(y+1.), predict(y)+1.
else:
    raise ValueError("No counterexample for this case")
print(name, *map(float, pair))
