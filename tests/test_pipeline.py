import numpy as np
import pytest
from src.color import rgb_to_yuv
from src.pipeline import run_pipeline


@pytest.mark.parametrize('bits', [None, 8, 6, 4, 2])
@pytest.mark.parametrize('up_method', ['nearest', 'bilinear'])
def test_y_shapes_and_immutable(bits, up_method):
    rgb = np.random.default_rng(1).integers(0, 256, (32, 32, 3), dtype=np.uint8)
    before = rgb.copy()
    result = run_pipeline(rgb, factor=2, bits=bits, up_method=up_method)
    np.testing.assert_array_equal(rgb, before)
    np.testing.assert_array_equal(result.y, rgb_to_yuv(rgb)[0])
    assert result.u_small.shape == result.v_small.shape == (16, 16)
    assert result.u_up.shape == result.v_up.shape == result.y.shape == (32, 32)
    assert result.reconstructed.shape == rgb.shape and result.reconstructed.dtype == np.uint8


def test_full_basic_shape():
    r = run_pipeline(np.zeros((512, 512, 3), dtype=np.uint8))
    assert r.u_small.shape == (256, 256) and r.u_up.shape == (512, 512)
    assert r.metrics['sample_ratio'] == 0.5
