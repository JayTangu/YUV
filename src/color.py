"""完全照錄老師投影片的矩陣，不套用套件色彩轉換。"""
import numpy as np

from .image_io import as_uint8


def validate_rgb(rgb):
    if not isinstance(rgb, np.ndarray) or rgb.dtype != np.uint8:
        raise ValueError('RGB 必須是 uint8 ndarray')
    if rgb.ndim != 3 or rgb.shape[2] != 3 or min(rgb.shape[:2]) == 0:
        raise ValueError('RGB 必須是非空的 (H,W,3) 陣列')


def rgb_to_yuv(rgb):
    validate_rgb(rgb)
    r, g, b = rgb.astype(np.float64).transpose(2, 0, 1)
    y = 0.299*r + 0.587*g + 0.114*b
    u = -0.169*r - 0.331*g + 0.500*b + 128
    v = 0.500*r - 0.419*g - 0.081*b + 128
    # 飽和原色的色差可到 255.5，依講義限制在 0..255。
    return tuple(np.clip(c, 0, 255) for c in (y, u, v))


def yuv_to_rgb(y, u, v):
    channels = [np.asarray(c, dtype=np.float64) for c in (y, u, v)]
    if any(c.ndim != 2 or c.size == 0 or not np.isfinite(c).all() for c in channels):
        raise ValueError('Y/U/V 必須是非空有限二維陣列')
    y, u, v = channels
    if y.shape != u.shape or y.shape != v.shape:
        raise ValueError('Y/U/V 尺寸必須相同')
    u = u - 128
    v = v - 128
    r = y - 0.00093*u + 1.401687*v
    g = y - 0.3437*u - 0.71417*v
    b = y + 1.77216*u + 0.00099*v
    return as_uint8(np.stack((r, g, b), axis=-1))
