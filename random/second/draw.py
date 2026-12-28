"""Use the repaired interpreter. Pass a trusted case path, seconds and minimum count.

Draws outside the corrected scopes are skipped. The first version, which found eight scopes too wide, is in the history.
"""
import math
import random
import sys
import time
from pathlib import Path
import numpy as np

rng = np.random.default_rng(8149)
random.seed(8149)
pick = random.choice
integer = random.randint
uniform = random.uniform
case = Path(sys.argv[1]).read_text().splitlines()
for line in case:
    if line.startswith("setup: "):
        exec(line[7:])
    if line.startswith("name: "):
        name = line.split()[1]
    if line.startswith("rtol: "):
        tol = float(line.split()[1])


def power(k):
    return 10.**pick([-k, k, uniform(-k, k)])


def draw():
    if name == 'xarray-weighted-mean':
        kind = pick(['int8', 'uint8', 'int16', 'uint16', 'int64'])
        top = min(2**52, np.iinfo(kind).max)
        n = integer(2, 20)
        w = rng.integers(0, top+1, n)
        w[0] = top
        a = rng.normal(size=n)*power(300)
        if integer(0, 1):
            a[0] = -np.dot(a[1:], w[1:].astype(float))/top
        if integer(0, 1):
            kind = pick(['int8', 'uint8', 'int16'])
            w = rng.integers(1, 120, n)
            a = rng.integers(1, 120, n, dtype=np.int8)
        if not np.abs(a.astype(float))@w.astype(float) <= 1e308:
            return
        return mean(a, w, kind), mean(a, w, 'float64')
    if name == 'pandas-rolling-variance':
        n = integer(2, 15)
        a = rng.normal(size=n)
        if integer(0, 1):
            a[1:-1] = a[0]
        a = a/a.std(ddof=1)
        a += pick([0, 9.99e5, -9.99e5, uniform(-1e5, 1e5)])
        scale = power(140)
        b = a[:-1].mean()+pick([-1, 1])*np.linalg.norm(
            a[:-1]-a[:-1].mean())*math.sqrt(n/(n-1)/2.22e-13)*uniform(.96, 1.002)
        if n == 2 or integer(1, 8) == 1:
            b = power(147)/scale
        return (pd.Series(np.r_[b*scale, a*scale]).rolling(n).var().iloc[-1],
                pd.Series(a*scale).rolling(n).var().iloc[-1])
    if name == 'sklearn-bayesian-ridge':
        n = integer(2, 10)
        w = rng.integers(1, pick([4, 30, 500 if integer(0, 30) else 10000]), n)
        a, y = [((rng.normal(size=n)+pick([0, 10, 100]))*power(46))
                for _ in range(2)]
        if any(np.max(abs(z)) > 1000*np.sqrt(np.average(
                (z-np.average(z, weights=w))**2, weights=w)) for z in [a, y]):
            return
        if abs(np.corrcoef(a, y)[0, 1]) < .01:
            return
        v = np.cov(a, y, fweights=w)
        if abs(v[0, 1]) < .01*np.sqrt(v[0, 0]*v[1, 1]):
            return
        if integer(0, 3) == 0:
            a = (a/np.max(abs(a))).astype(np.float32).astype(float)
            y = (y/np.max(abs(y))).astype(np.float32).astype(float)
        a = a[:, None]
        one = BayesianRidge().fit(a, y, sample_weight=w)
        two = BayesianRidge().fit(a.repeat(w, 0), y.repeat(w))
        if one.n_iter_ != two.n_iter_:
            return
        return one.coef_[0], two.coef_[0]
    if name == 'sklearn-median-error':
        n = integer(1, 120)
        w = pick([1, 3, 2**53//n])
        y = rng.random(n)*power(307)
        if integer(0, 1):
            y = rng.integers(0, 1 << 60, n)
        if integer(0, 4) == 0:
            y = rng.normal(size=n).astype(np.float32)
            if n*w > 2**24:
                return
            return error(np.zeros_like(y), y, sample_weight=[w]*n), error(np.zeros_like(y), y)
        return error(np.zeros(n), y, sample_weight=[w]*n), error(np.zeros(n), y)
    if name == 'astropy-linear-clip':
        dtype = np.float64
        p = dtype(random.random())
        m = float(dtype(pick([random.random(), np.finfo(dtype).max, 3.])))
        b = float(dtype(pick([-.5, -float(p)*m, random.random()])))
        return LinearStretch(slope=np.float64(m), intercept=b)([p], clip=True)[0], min(1., max(0., p*np.float64(m)+b))
    if name == 'astropy-masked-limit':
        a = rng.normal(size=integer(1, 100))*power(300)
        b = pick([math.nan, math.inf, 1e308])
        return interval.get_limits(np.ma.array(np.r_[a, b], mask=[False]*len(a)+[True]))[1], interval.get_limits(a)[1]
    if name == 'astropy-polar-angle':
        r = power(300)
        z = min(1e300, r*1e8, pick([power(300), 1e300]))
        if integer(0, 4) == 0:
            r = float(np.float32(power(25)))
            z = float(np.float32(r*uniform(.01, 9.99e7)))
        return Cylinder(r*u.m, 0*u.rad, z*u.m).represent_as(Sphere).represent_as(Cylinder).rho.to_value(u.m), r
    if name == 'astropy-refraction-units':
        a = power(300)*pick([-1, 1])
        xp = uniform(-1, 1)*u.rad
        return refraction(xp.to(pick([u.mas, u.deg, u.hourangle, u.arcmin])), a), refraction(xp, a)
    if name == 'dask-cumulative-product':
        n = integer(2, 90)
        a = rng.uniform(.9, 2, n)
        a[-1] = pick([2.5, 1e17, 1.9])
        got = da.cumprod(da.from_array(a, chunks=integer(1, n)), dtype=np.int64).compute(scheduler='synchronous')
        return int(got.tolist() == np.cumprod(a, dtype=np.int64).tolist()), 1
    if name == 'dask-lookup-partitions':
        n = integer(2, 20)
        ids = rng.permutation(n)
        p = pd.Series(rng.integers(10, 1000, n), index=ids)
        order = rng.choice(ids, integer(1, 40))
        return partition(pd.Series(order), 2).map(partition(p, integer(1, n)), meta=('price', 'int64')).compute(scheduler='synchronous').sum(), p.loc[order].sum()
    if name == 'numpy-repeated-axis':
        a = rng.normal(size=(integer(1, 20), integer(1, 20)))*power(196)
        s = (integer(1, 24), integer(1, 24), integer(1, 24))
        b = np.fft.fftn(a, s=s, axes=(0, 0, 1))[0, 0].real
        if abs(b) >= .1*abs(a).sum():
            return np.fft.rfftn(a, s=s, axes=(0, 0, 1))[0, 0].real, b
    if name == 'numpy-zero-weight':
        n = integer(1, 100)
        a = rng.normal(size=n)*power(300)
        w = rng.integers(0, 3, n)
        w[:integer(0, n-1)] = 0
        w[-1] = integer(1, 1000)
        return np.quantile(a, 0, weights=w, method='inverted_cdf'), np.repeat(a, w).min()
    if name == 'pandas-duration-median':
        n = integer(1, 30)
        a = [2*integer(-2**52, 2**52) for _ in range(n)]
        if n%2:
            a[0] = pick([2**53-1, -2**53+1, 0])
        b = pd.to_timedelta(a+[None]*integer(0, 10), unit='s')
        return pd.Series(b).groupby(lambda row: 0).median().iloc[0].total_seconds(), statistics.median(a)
    if name == 'pandas-quantile-bins':
        n = integer(2, 120)
        a = np.arange(n+1)*pick([.1, 1., power(300)])
        if integer(0, 9)==0:
            a = np.arange(n+1)*pick([1, 2])+2**53-integer(0, 2*n)
            if len(set(a.astype(float))) <= n:
                return
        return np.count_nonzero(pd.qcut(a, n, labels=False) == 0), 2
    if name == 'pandas-rolling-sem':
        n = integer(2, 100)
        a = rng.normal(size=n)
        a = (a/a.std(ddof=1)+pick([0, 94, -94]))*power(97)
        if max(abs(a)) > 100*a.std(ddof=1):
            return
        if integer(0, 4) == 0:
            a = (a/max(abs(a))).astype(np.float32)
        return pd.Series(a).rolling(n).sem().iloc[-1], statistics.stdev(a)/math.sqrt(n)
    if name == 'scipy-integer-minimum':
        b = integer(-2**62, 2**62)
        a = rng.integers(-2**62, 2**62, integer(1, 100))
        return int(tmin(a+b))-b, int(tmin(a))
    if name == 'scipy-noncentral-t':
        df = pick([.1, 1e12, 10**uniform(-1, 12)])
        delta = pick([-10000, 10000, uniform(-10000, 10000), power(4)])
        p = pick([1e-9, 1-1e-9, 10**uniform(-9, -1), random.random()])
        q = nctdtr(df, delta, nct.ppf(p, df, delta))
        if abs(q-p) > tol*p and not bad:
            print(df, delta, p, q, flush=True)
        return q, p
    if name == 'scipy-tukey-support':
        a, b = power(150), power(150)
        if integer(0, 4) == 0:
            a, b = float(np.float32(power(15))), float(np.float32(power(15)))
        return tukeylambda.support(a, scale=b)[1], b/a
    if name == 'scipy-yule-weights':
        n = integer(4, 200)
        a, b = np.r_[np.arange(4), rng.integers(0, 4, n-4)]//2, np.arange(n)%2
        k = uniform(-290, 290)
        w = 10.**rng.uniform(max(-150, -150-k), min(150, 150-k), n)
        if integer(0, 4) == 0:
            k = uniform(-5, 5)
            w = rng.uniform(.01, 5, n).astype(np.float32).astype(float)
        def yule(weights):
            return cdist([a], [b], metric="yule", w=weights)[0, 0]
        if yule(w) < 1e-290:
            return
        return yule(w*10**k), yule(w)
    if name == 'sklearn-grid-score':
        y = rng.integers(-2**40, 2**40, 2)
        w = rng.integers(1, 1000, 2)
        if integer(0, 1):
            y = y.astype(float)
        else:
            y = np.clip(y, -3037000499, 3037000499)//pick([1, 1000])
        return -search().fit(np.arange(4).reshape(-1, 1), np.r_[0, 0, y], sample_weight=np.r_[1, 1, w]).best_score_, np.average(np.square(y), weights=w)
    if name == 'sklearn-ridge-scale':
        n = integer(2, 12)
        a = rng.normal(size=(n, integer(1, n-1)))
        a += pick([0, 1e3, 1e5])
        penalty = max(1e-6, ((a-a.mean(0))**2).sum()/999)
        y = rng.normal(size=n)*power(6)
        shift = power(6)
        if integer(0, 4) == 0:
            a = rng.normal(size=(n, 1)).astype(np.float32).astype(float)
            penalty = 1.
            y = rng.normal(size=n).astype(np.float32).astype(float)
            shift = 1.
        if not all(1e-6 <= abs(v) <= 1e6 for v in [*a.flat, *y, shift, penalty]):
            return
        def leave(z):
            return RidgeCV(alphas=[penalty], scoring='neg_mean_squared_error', store_cv_results=True).fit(a, z).cv_results_[0, 0]
        b = leave(y)+shift
        if abs(b) >= .1*max(max(abs(y)), shift):
            return leave(y+shift), b
    if name == 'statsmodels-equivalence':
        c = [integer(0, 100), integer(1, 99)]
        m = random.random()
        t = test(c, m)
        return t.pvalue, larger(t)
    if name == 'statsmodels-fdr-order':
        p = rng.choice([0., .05, .01, 1., random.random()], integer(1, 100))
        got = adjusted(p)
        return int(len(got) == len(p) and list(got) == list(adjusted(p[::-1])[::-1])), 1


end = time.monotonic()+float(sys.argv[2])
count = bad = errors = both = extra = 0
worst = -1
while count < int(sys.argv[3]) or time.monotonic() < end:
    try:
        pair = draw()
    except Exception as exc:
        if not errors:
            print(name, type(exc).__name__, str(exc)[:120])
        errors += 1
        if errors > 100+count:
            raise
        continue
    if pair is None:
        continue
    a, b = pair if name == 'scipy-integer-minimum' else map(float, pair)
    if not (math.isfinite(a) and math.isfinite(b)):
        if a == b or (math.isnan(a) and math.isnan(b)):
            both += 1
        else:
            extra += 1
        continue
    count += 1
    gap = abs(a-b)
    rel = gap/abs(b) if b else math.inf if gap else 0.
    score = rel if tol else gap
    if score > worst:
        worst, seen = score, (a, b)
    bad += gap > tol*abs(b)
print(name, count, bad, errors, both, extra, worst, seen, flush=True)
sys.exit(int(bad + errors + extra != 0))
