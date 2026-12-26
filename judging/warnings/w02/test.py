from astropy.coordinates import get_body_barycentric_posvel
from astropy.time import Time
import pytest


def test_result():
    date = Time("2079-02-19")
    neptune = get_body_barycentric_posvel("neptune", date)[1]
    sun = get_body_barycentric_posvel("sun", date)[1]
    result = (neptune - sun).norm().value.item()
    expected = 0.0031388186801313786
    assert result == pytest.approx(expected)
