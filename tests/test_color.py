import numpy as np
import pytest
from src.color import rgb_to_yuv, yuv_to_rgb


@pytest.mark.parametrize('gray', [0, 64, 128, 255])
def test_gray(gray):
    y, u, v = rgb_to_yuv(np.full((3, 4, 3), gray, dtype=np.uint8))
    np.testing.assert_allclose(y, gray, atol=1e-12)
    np.testing.assert_allclose(u, 128, atol=1e-12)
    np.testing.assert_allclose(v, 128, atol=1e-12)


def test_primary_and_inverse():
    y, u, v = rgb_to_yuv(np.array([[[255, 0, 0]]], dtype=np.uint8))
    np.testing.assert_allclose([y.item(), u.item(), v.item()], [76.245, 84.905, 255])
    # 手算非零 U/V，防止省略逆矩陣的小係數。
    result = yuv_to_rgb(np.array([[100.]]), np.array([[148.]]), np.array([[158.]]))
    np.testing.assert_array_equal(result, [[[142, 72, 135]]])


def test_round_trip():
    rgb = np.random.default_rng(42).integers(0, 256, (64, 64, 3), dtype=np.uint8)
    restored = yuv_to_rgb(*rgb_to_yuv(rgb))
    assert np.abs(rgb.astype(float)-restored).max() <= 2
