import pandas as pd
from pvlib.solarposition import sun_rise_set_transit_spa


def test_existing():
    args = dict(start="2019-01-01", freq="h", periods=24, tz="US/Eastern")
    ns = sun_rise_set_transit_spa(pd.date_range(unit="ns", **args), 40, -80)
    us = sun_rise_set_transit_spa(pd.date_range(unit="us", **args), 40, -80)
    pd.testing.assert_frame_equal(ns, us, check_index_type=False)
