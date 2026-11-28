from dataclasses import dataclass

import numpy as np

from .color import rgb_to_yuv, yuv_to_rgb
from .sampling import downsample, upsample
from .quantization import quantize
from .metrics import calculate_metrics, theoretical_storage


@dataclass
class ExperimentResult:
    original: np.ndarray
    r: np.ndarray
    g: np.ndarray
    b: np.ndarray
    y: np.ndarray
    u: np.ndarray
    v: np.ndarray
    u_small: np.ndarray
    v_small: np.ndarray
    u_quantized: np.ndarray | None
    v_quantized: np.ndarray | None
    u_up: np.ndarray
    v_up: np.ndarray
    reconstructed: np.ndarray
    params: dict
    metrics: dict


def run_pipeline(rgb, *, factor=2, down_method='average', up_method='nearest', bits=None):
    y, u, v = rgb_to_yuv(rgb)
    u_small = downsample(u, factor, down_method)
    v_small = downsample(v, factor, down_method)
    uq, vq = quantize(u_small, bits), quantize(v_small, bits)
    u_up, v_up = upsample(uq, factor, up_method), upsample(vq, factor, up_method)
    # Y 直接旁通，絕不取樣或量化。
    reconstructed = yuv_to_rgb(y, u_up, v_up)
    metrics = calculate_metrics(rgb, reconstructed)
    metrics.update(uv_mae_u=float(np.mean(np.abs(u-u_up))),
                   uv_mae_v=float(np.mean(np.abs(v-v_up))))
    metrics.update(theoretical_storage(*y.shape, factor, bits))
    params = dict(factor=factor, down_method=down_method, up_method=up_method, bits=bits,
                  uv_h=u_small.shape[0], uv_w=u_small.shape[1])
    original = rgb.copy()
    return ExperimentResult(
        original=original, r=original[:, :, 0].copy(),
        g=original[:, :, 1].copy(), b=original[:, :, 2].copy(),
        y=y, u=u, v=v, u_small=u_small, v_small=v_small,
        u_quantized=uq if bits is not None else None,
        v_quantized=vq if bits is not None else None,
        u_up=u_up, v_up=v_up, reconstructed=reconstructed, params=params, metrics=metrics)
