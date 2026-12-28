"""One ordinary input per environment pair. Run only through more/verify."""
import math


def p03():
    from sklearn.linear_model import BayesianRidge
    m = BayesianRidge().fit([[0], [1], [2]], [1, 2, 3])
    assert abs(m.predict([[1]])[0] - 2) < 1e-6


def p04():
    from sklearn.metrics import median_absolute_error
    assert median_absolute_error([1, 2, 3], [2, 2, 5]) == 1


def p08():
    from astropy import units as u
    from astropy.coordinates import CylindricalRepresentation, PhysicsSphericalRepresentation
    p = CylindricalRepresentation(3*u.m, 0*u.rad, 4*u.m)
    assert p.represent_as(PhysicsSphericalRepresentation).r.to_value(u.m) == 5


def p09():
    from astropy import units as u
    from erfa.ufunc import apio
    a = 0*u.rad
    assert apio(a, a, a, a, 0*u.m, a, a, 0.001*u.rad, a)["refa"].value == 0.001


def p17():
    import dask.array as da
    assert da.cumprod(da.from_array([2, 3], chunks=1), axis=0).compute().tolist() == [2, 6]


def p18():
    import dask.dataframe as dd
    import pandas as pd
    a = dd.from_pandas(pd.Series([1, 0]), npartitions=1)
    assert a.map({0: 2, 1: 5}, meta=("cost", "int64")).compute().tolist() == [5, 2]


def p27():
    from MDAnalysis.units import convert
    assert math.isclose(convert(2, "A/ps", "m/s"), 200)


def p29():
    import numpy as np
    assert np.fft.rfftn(np.ones((2, 2)))[0, 0] == 4


def p32():
    import pandas as pd
    assert pd.qcut([0, 1, 2, 3], 2, labels=False).tolist() == [0, 0, 1, 1]


def p33():
    import pandas as pd
    assert pd.Series([2, 2]).rolling(2).sem().iloc[-1] == 0


def p35():
    from pvlib.solarposition import sun_rise_set_transit_spa
    import pandas as pd
    t = pd.date_range("2019-01-01", periods=1, tz="-05:00")
    assert sun_rise_set_transit_spa(t, 40, -80).sunrise.iloc[0].date() == t[0].date()


def p40():
    from rdkit import Chem
    from rdkit.Chem.GraphDescriptors import AvgIpc
    assert math.isclose(AvgIpc(Chem.MolFromSmiles("CC")), 1)


def p41():
    import scanpy as sc
    a = sc.datasets.blobs(n_variables=4, n_centers=3, n_observations=200)
    sc.tl.rank_genes_groups(a, "blobs", method="logreg")
    assert a.uns["rank_genes_groups"]["names"].dtype.names == ("0", "1", "2")


def p42():
    from scipy.stats import tmin
    assert tmin([3, 5, 2]) == 2


def p43():
    from scipy.special import nctdtr
    assert nctdtr(10, 0, 0) == 0.5


def p44():
    from scipy.stats import tukeylambda
    assert tukeylambda.support(0) == (-math.inf, math.inf)


def p45():
    from scipy.spatial.distance import cdist
    assert cdist([[0, 0, 1, 1]], [[0, 1, 1, 0]], metric="yule")[0, 0] == 1


def p46():
    import numpy as np
    from sklearn.dummy import DummyRegressor
    from sklearn.model_selection import GridSearchCV
    m = GridSearchCV(DummyRegressor(), {}, cv=2, scoring="neg_mean_squared_error")
    assert m.fit(np.arange(4)[:, None], [1, 1, 1, 1]).best_score_ == 0


def p48():
    from statsmodels.stats.proportion import tost_proportions_2indep
    r = tost_proportions_2indep(50, 100, 50, 100, -0.2, 0.2, method="wald")
    assert math.isclose(r.pvalue, math.erfc(2)/2)


def p49():
    from statsmodels.stats.multitest import fdrcorrection_twostage
    assert fdrcorrection_twostage([0.1, 0.5])[0].sum() == 0
