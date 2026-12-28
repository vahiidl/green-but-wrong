import numpy as np
from scipy.special import nctdtr


def test_existing():
    values = [nctdtr(0.98, 0.38, t) for t in (0.0015, 0.15, 1.5, 15)]
    expected = [0.3524153312279712, 0.39749697267251416, 0.7168629634895805, 0.9656246449259646]
    np.testing.assert_allclose(values, expected, rtol=1e-6, atol=0)
