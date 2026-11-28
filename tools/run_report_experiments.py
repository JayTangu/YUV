"""依報告需求順序呼叫既有 pipeline；不更動核心演算法或先前 outputs。"""
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import csv
import hashlib
import json
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.experiments import CSV_FIELDS, load_manifest, save_experiment, write_json
from src.image_io import save_image
from src.pipeline import run_pipeline

OUT = ROOT/'report_results'
# 先依原圖內容訂定，之後所有方法使用相同位置與 128² 大小。
ROIS = {name: [192, 192, 128, 128] for name in ('lena', 'baboon', 'natural')}
ROIS['color_pattern'] = [192, 32, 128, 128]  # 同時涵蓋 1px 與 2px 紅綠條紋


def fingerprint():
    paths = list((ROOT/'src').glob('*.py')) + [ROOT/'main.py', ROOT/'data/manifest.json']
    paths += list((ROOT/'data/required').glob('*.raw'))
    paths += list((ROOT/'data/extra').glob('*'))
    paths += [ROOT/'outputs/metrics.csv', ROOT/'outputs/batch_status.json',
              ROOT/'outputs/verification.json']
    return {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in paths if p.is_file()}


def stages():
    # 重複對照保留獨立實驗紀錄，以檢驗跨組條件一致。
    yield '基本實作', [('basic', None, dict(factor=2))]
    yield '未次取樣控制組', [('baseline', None, dict(factor=1))]
    yield 'A 降低解析度', [('sampling', str(k), dict(factor=k)) for k in (4, 8, 16)]
    yield 'B 降低量化級數', [('quantization', str(b), dict(factor=2, bits=b)) for b in (8, 6, 4, 2)]
    yield 'C 比較放大方式', [('interpolation', f'{k}/{m}', dict(factor=k, up_method=m))
                            for k in (2, 8) for m in ('nearest', 'bilinear')]
    yield 'D 比較取樣方式', [('point', f'{k}/{m}', dict(factor=k, down_method=m))
                            for k in (2, 8) for m in ('average', 'point')]


def main():
    OUT.mkdir(exist_ok=True)
    logs = OUT/'logs'
    logs.mkdir(exist_ok=True)
    started = datetime.now(ZoneInfo('Asia/Taipei')).isoformat()
    before = fingerprint()
    write_json(logs/'fingerprints_before.json', before)
    valid, errors = load_manifest(ROOT/'data/manifest.json')
    if errors or {n for n, _, _ in valid} != set(ROIS):
        raise ValueError(f'四張既有輸入驗證失敗：{errors}')
    datasets = []
    for name, rgb, info in valid:
        datasets.append(dict(id=name, shape=list(rgb.shape), dtype=str(rgb.dtype),
                             min=int(rgb.min()), max=int(rgb.max()), source=info, roi=ROIS[name]))
    write_json(logs/'datasets.json', datasets)
    rows, checks = [], []
    with (logs/'execution.txt').open('w', encoding='utf-8') as log:
        def record(message):
            print(message, flush=True)
            log.write(message+'\n'); log.flush()
        for stage, configs in stages():
            record(f'=== {stage} ===')
            start = time.perf_counter()
            for name, rgb, source in valid:
                for group, variant, params in configs:
                    result = run_pipeline(rgb, **params)
                    # 額外用原始 RGB 的獨立亮度式驗證 Y，避免只比較管線自身。
                    r, g, b = rgb.astype(np.float64).transpose(2, 0, 1)
                    expected_y = np.clip(.299*r+.587*g+.114*b, 0, 255)
                    assert np.array_equal(result.y, expected_y), f'{name}: Y 被修改'
                    assert result.u_small.shape == (512//params['factor'],)*2
                    assert result.reconstructed.shape == (512, 512, 3)
                    error = rgb.astype(np.float64)-result.reconstructed.astype(np.float64)
                    mse = float(np.mean(error**2))
                    psnr = float('inf') if mse == 0 else float(10*np.log10(255**2/mse))
                    assert mse == result.metrics['mse'] and psnr == result.metrics['psnr_db']
                    path = OUT/group/name
                    if variant:
                        path /= variant
                    save_experiment(result, path, source=source, roi=ROIS[name])
                    # 保留使用者指定的三通道絕對差，以及明示 x8 的輔助灰階差異。
                    save_image(path/'diff_rgb.png', np.abs(error))
                    save_image(path/'diff_x8.png', np.clip(np.abs(error).mean(axis=2)*8, 0, 255))
                    rows.append(dict(image_id=name, experiment=group, **result.params,
                                     **{k: v for k, v in result.metrics.items() if k != 'perfect_match'}))
                    checks.append(dict(path=path.relative_to(OUT).as_posix(), y_unchanged=True,
                                       mse=mse, psnr_db=psnr,
                                       baseline_max_abs_error=int(np.abs(error).max()) if group == 'baseline' else None))
                    record(f'{name}: {group}/{variant or "-"}, MSE={mse:.9f}, PSNR={psnr:.9f}, Y unchanged=True')
            record(f'{stage} 完成，耗時 {time.perf_counter()-start:.2f} 秒')
    with (OUT/'metrics.csv').open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader(); writer.writerows(rows)
    after = fingerprint()
    assert before == after, '核心程式、輸入資料或既有輸出索引有變更'
    write_json(logs/'fingerprints_after.json', after)
    write_json(logs/'runtime_checks.json', checks)
    write_json(OUT/'batch_status.json', dict(suite='report-basic-A-B-C-D', complete=True,
        formal_dataset_complete=True, valid_images=[n for n, _, _ in valid], input_errors=[],
        experiment_count=len(rows), started_at=started,
        finished_at=datetime.now(ZoneInfo('Asia/Taipei')).isoformat(),
        rois=ROIS, unchanged_core_inputs_and_previous_indexes=before == after))
    print(f'完成 {len(rows)} 組實驗；既有核心、資料與 outputs 索引雜湊均未變更。')


if __name__ == '__main__':
    main()
