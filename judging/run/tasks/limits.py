from astropy.visualization import MinMaxInterval


def test_existing():
    assert MinMaxInterval().get_limits([-20., 0., 10., 60.]) == (-20., 60.)
