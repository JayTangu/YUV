import numpy as np


def calculate_metrics(original, reconstructed):
    a = np.asarray(original, dtype=np.float64)
    b = np.asarray(reconstructed, dtype=np.float64)
    if a.shape != b.shape or a.size == 0 or not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError('指標輸入必須尺寸相同、非空且為有限值')
    error = a-b
    mse = float(np.mean(error**2))
    return {'mse': mse, 'mae': float(np.mean(np.abs(error))),
            'psnr_db': float('inf') if mse == 0 else float(10*np.log10(255**2/mse)),
            'perfect_match': mse == 0}


def theoretical_storage(height, width, factor, bits=None):
    uv = (height//factor)*(width//factor)
    samples = height*width + 2*uv
    return {'sample_count': samples, 'sample_ratio': samples/(3*height*width),
            'estimated_bits': 8*height*width + 2*(8 if bits is None else bits)*uv}
