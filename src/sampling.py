"""區塊平均與自行實作的 nearest / bilinear。"""
import numpy as np


def validate_channel(channel, factor):
    if not isinstance(factor, int) or isinstance(factor, bool) or factor < 1:
        raise ValueError('factor 必須是正整數')
    c = np.asarray(channel, dtype=np.float64)
    if c.ndim != 2 or c.size == 0 or not np.isfinite(c).all():
        raise ValueError('色差必須是非空有限二維陣列')
    return c


def downsample(channel, factor, method='average'):
    c = validate_channel(channel, factor)
    h, w = c.shape
    if h % factor or w % factor:
        raise ValueError('影像寬高必須可被 factor 整除')
    if method == 'average':
        return c.reshape(h//factor, factor, w//factor, factor).mean(axis=(1, 3))
    if method == 'point':
        return c[::factor, ::factor].copy()
    raise ValueError('down method 必須是 average 或 point')


def upsample(channel, factor, method='nearest'):
    c = validate_channel(channel, factor)
    if method == 'nearest':
        return c.repeat(factor, axis=0).repeat(factor, axis=1)
    if method != 'bilinear':
        raise ValueError('up method 必須是 nearest 或 bilinear')
    h, w = c.shape
    # 以區塊中心對齊，先截到合法座標，再取相鄰四點。
    sy = np.clip((np.arange(h*factor)+0.5)/factor-0.5, 0, h-1)
    sx = np.clip((np.arange(w*factor)+0.5)/factor-0.5, 0, w-1)
    y0, x0 = np.floor(sy).astype(int), np.floor(sx).astype(int)
    y1, x1 = np.minimum(y0+1, h-1), np.minimum(x0+1, w-1)
    wy, wx = (sy-y0)[:, None], (sx-x0)[None, :]
    top = c[y0[:, None], x0]*(1-wx) + c[y0[:, None], x1]*wx
    bottom = c[y1[:, None], x0]*(1-wx) + c[y1[:, None], x1]*wx
    return top*(1-wy) + bottom*wy
