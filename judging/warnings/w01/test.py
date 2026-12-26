from sklearn.preprocessing import KBinsDiscretizer


def test_result():
    values = [[0], [0], [0], [0], [1]]
    bins = KBinsDiscretizer(
        n_bins=2, encode="ordinal", strategy="quantile", quantile_method="linear"
    )
    result = bins.fit_transform(values)[-1, 0].item()
    expected = 1.0
    assert result == expected
