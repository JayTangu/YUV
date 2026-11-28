import numpy as np
from src.metrics import calculate_metrics, theoretical_storage


def test_metrics():
    a = np.zeros((2, 2, 3), dtype=np.uint8)
    m = calculate_metrics(a, a)
    assert m['mse'] == m['mae'] == 0 and m['psnr_db'] == float('inf')
    m = calculate_metrics(a, np.full_like(a, 10))
    assert m['mse'] == 100 and m['mae'] == 10
    assert abs(m['psnr_db'] - 28.1308036087) < 1e-8
    assert theoretical_storage(512, 512, 2) == dict(sample_count=393216,
                                                    sample_ratio=0.5, estimated_bits=3145728)
