from hypothesis import given, strategies as st
from compare import close
from astropy.visualization import LinearStretch


@given(
    st.sampled_from([0.5, 1, 2]),
    st.sampled_from([-0.25, 0, 0.25]),
    st.sampled_from([0.0, 0.5, 1.0]),
)
def test_rule(slope, offset, pixel):
    actual = LinearStretch(slope=slope, intercept=offset)([pixel], clip=True)[0]
    assert close(actual, min(1, max(0, pixel*slope + offset)))
