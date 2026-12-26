from hypothesis import given, strategies as st
from compare import close
import numpy as np
image = np.ones((2, 2))


@given(st.sampled_from([2, 3, 4]), st.sampled_from([2, 3, 4]))
def test_rule(n, length):
    actual = np.fft.rfftn(image, s=(n, length, 2), axes=(0, 0, 1))[0, 0].real
    assert close(actual, np.fft.fftn(image, s=(n, length, 2), axes=(0, 0, 1))[0, 0].real, 1e-12)
