from scipy.special import comb


def test_result():
    population = -1
    result = float(comb(population, 0, repetition=True))
    expected = 0.0
    assert result == expected
