"""等間距量化，保留 0 與 255 端點。"""
import numpy as np


def quantize(channel, bits):
    c = np.asarray(channel, dtype=np.float64)
    if c.ndim != 2 or c.size == 0 or not np.isfinite(c).all():
        raise ValueError('量化輸入必須是非空有限二維陣列')
    if bits is None:
        return c.copy()
    if not isinstance(bits, int) or isinstance(bits, bool) or not 1 <= bits <= 8:
        raise ValueError('bits 必須是 1..8 的整數或 None')
    step = 255 / (2**bits - 1)
    return np.rint(np.clip(c, 0, 255)/step)*step
