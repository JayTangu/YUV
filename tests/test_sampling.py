import numpy as np
import pytest
from src.sampling import downsample, upsample


def test_block():
    a = np.array([[10, 20], [30, 40]], dtype=np.uint8)
    np.testing.assert_array_equal(downsample(a, 2), [[25]])
    np.testing.assert_array_equal(upsample(np.array([[25]]), 2), np.full((2, 2), 25))


@pytest.mark.parametrize('factor', [1, 2, 4, 8, 16])
@pytest.mark.parametrize('method', ['nearest', 'bilinear'])
def test_constant(factor, method):
    a = np.full((16, 32), 128.)
    np.testing.assert_allclose(upsample(downsample(a, factor), factor, method), a)


def test_bilinear_center_alignment():
    a = np.array([[0., 100.], [200., 240.]])
    expected = [[0, 25, 75, 100], [50, 71.25, 113.75, 135],
                [150, 163.75, 191.25, 205], [200, 210, 230, 240]]
    np.testing.assert_allclose(upsample(a, 2, 'bilinear'), expected)
    np.testing.assert_array_equal(upsample(a, 1, 'bilinear'), a)


def test_point_and_validation():
    a = np.arange(16).reshape(4, 4)
    np.testing.assert_array_equal(downsample(a, 2, 'point'), [[0, 2], [8, 10]])
    for factor in [0, -1, 1.5, True, 3]:
        with pytest.raises(ValueError):
            downsample(a, factor)
