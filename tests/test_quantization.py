import numpy as np
import pytest
from src.quantization import quantize


def test_levels_and_neutral_bias():
    c = np.linspace(0, 255, 1024).reshape(32, 32)
    np.testing.assert_allclose(np.unique(quantize(c, 2)), [0, 85, 170, 255])
    assert quantize(np.array([[128.]]), 2).item() == 170
    np.testing.assert_array_equal(quantize(c, None), c)
    assert quantize(np.array([[-10., 300.]]), 2).tolist() == [[0, 255]]
    for b in [0, 9, 2.5, True]:
        with pytest.raises(ValueError):
            quantize(c, b)
