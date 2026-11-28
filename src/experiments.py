"""CLI 與演算法之間的實驗編排、來源紀錄與檔案輸出。"""
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import csv
import hashlib
import json
import math
import re

import numpy as np
from PIL import Image, ImageOps

from .image_io import (load_image, save_image, save_gray_raw, save_rgb_raw,
                       save_channel_text)
from .pipeline import run_pipeline
from .visualize import (experiment_images, save_overview, save_difference_comparison,
                        save_curves, save_suite_comparison)

VERSION = '1.0.0'
CSV_FIELDS = ['image_id', 'experiment', 'factor', 'uv_h', 'uv_w', 'down_method',
              'up_method', 'bits', 'mse', 'psnr_db', 'mae', 'uv_mae_u', 'uv_mae_v',
              'sample_count', 'sample_ratio', 'estimated_bits']


def safe_json(value):
    if isinstance(value, dict):
        return {k: safe_json(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [safe_json(v) for v in value]
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def write_json(path, value):
    Path(path).write_text(json.dumps(safe_json(value), indent=2, ensure_ascii=False,
                                    allow_nan=False)+'\n', encoding='utf-8')


def validate_roi(roi, width, height):
    if roi is None:
        return
    if len(roi) != 4 or any(not isinstance(v, int) for v in roi):
        raise ValueError('ROI 必須是四個整數 x y width height')
    x, y, w, h = roi
    if min(x, y) < 0 or min(w, h) <= 0 or x+w > width or y+h > height:
        raise ValueError('ROI 超出影像範圍或尺寸無效')


def source_metadata(path, *, width=512, height=512, raw_layout=None, **details):
    path = Path(path)
    info = dict(details, path=str(path.resolve()), width=width, height=height,
                raw_layout=raw_layout, sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    if path.suffix.lower() != '.raw':
        with Image.open(path) as im:
            oriented = ImageOps.exif_transpose(im)
            info.update(original_size=list(im.size), oriented_size=list(oriented.size),
                        preprocessing=f'EXIF transpose; RGB; center crop to {width}:{height}; LANCZOS resize to {width}x{height}')
    else:
        info['preprocessing'] = 'binary unsigned 8-bit; no header; raster scan; no resize'
    return info


def save_experiment(result, output_dir, *, source=None, roi=None):
    output_dir = Path(output_dir)
    h, w = result.y.shape
    validate_roi(roi, w, h)
    # 輸出路徑不可包含原圖，避免指定 --out 時意外覆蓋輸入。
    if source and source.get('path'):
        original_path = Path(source['path']).resolve()
        if original_path == output_dir.resolve() or output_dir.resolve() in original_path.parents:
            raise ValueError('輸出資料夾不得包含輸入影像；請另指定 --out')
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, arr in experiment_images(result):
        save_image(output_dir/name, arr)
    save_image(output_dir/'U_up.png', result.u_up)
    save_image(output_dir/'V_up.png', result.v_up)
    for name, c in [('R', result.r), ('G', result.g), ('B', result.b), ('Y', result.y)]:
        save_gray_raw(output_dir/f'{name}.raw', c)
    save_rgb_raw(output_dir/'reconstructed.raw', result.reconstructed)
    for name, c in [('U', result.u), ('V', result.v),
                    ('U_sub', result.u_small if result.u_quantized is None else result.u_quantized),
                    ('V_sub', result.v_small if result.v_quantized is None else result.v_quantized)]:
        save_channel_text(output_dir/f'{name}.txt', c)
    if result.u_quantized is not None:
        save_image(output_dir/'U_sub_unquantized.png', result.u_small)
        save_image(output_dir/'V_sub_unquantized.png', result.v_small)
    else:
        # 同一資料夾重跑無量化時，移除本程式上次產生的量化專屬檔案。
        for name in ['U_sub_unquantized.png', 'V_sub_unquantized.png']:
            (output_dir/name).unlink(missing_ok=True)
    if roi is None:
        (output_dir/'roi.png').unlink(missing_ok=True)
    save_overview(result, output_dir/'overview.png')
    error = save_difference_comparison(result, output_dir, roi)
    save_image(output_dir/'diff.png', error)
    write_json(output_dir/'metadata.json', dict(
        source=source or {}, shape=list(result.original.shape), params=result.params,
        metrics=result.metrics, roi=roi, version=VERSION,
        executed_at=datetime.now(ZoneInfo('Asia/Taipei')).isoformat(),
        numeric_exports={'gray_raw': 'uint8 raster scan, H*W bytes',
                         'reconstructed.raw': 'rgb-planar uint8, 3*H*W bytes',
                         'text': 'raster scan; one float per line; three decimal places'},
        storage_note='sample_ratio and estimated_bits are theoretical; no actual bit packing'))


def suite_configs(suite):
    yield 'basic', None, dict(factor=2)
    if suite == 'basic':
        return
    yield 'baseline', None, dict(factor=1)
    for factor in (4, 8, 16):
        yield 'sampling', str(factor), dict(factor=factor)
    for bits in (8, 6, 4, 2):
        yield 'quantization', str(bits), dict(factor=2, bits=bits)
    for factor in (2, 8):
        for method in ('nearest', 'bilinear'):
            yield 'interpolation', f'{factor}/{method}', dict(factor=factor, up_method=method)
    if suite == 'all-with-point':
        for factor in (2, 8):
            for method in ('average', 'point'):
                yield 'point', f'{factor}/{method}', dict(factor=factor, down_method=method)


def load_manifest(manifest_path):
    manifest_path = Path(manifest_path).resolve()
    document = json.loads(manifest_path.read_text(encoding='utf-8'))
    if not isinstance(document, dict):
        raise ValueError('manifest 最外層必須是 JSON 物件')
    entries = document.get('images')
    if not isinstance(entries, list) or not entries:
        raise ValueError('manifest 必須包含非空 images 清單')
    valid, errors, seen = [], [], set()
    for index, entry in enumerate(entries):
        name = entry.get('id', f'entry_{index}') if isinstance(entry, dict) else f'entry_{index}'
        try:
            if not isinstance(entry, dict) or not re.fullmatch(r'[A-Za-z0-9_-]+', name):
                raise ValueError('id 僅允許英數字、底線、連字號')
            if name in seen:
                raise ValueError('重複 image id')
            seen.add(name)
            if entry.get('width') != 512 or entry.get('height') != 512:
                raise ValueError('正式批次實驗必須為 512x512')
            if not entry.get('source') or not entry.get('license'):
                raise ValueError('必須記錄 source 與 license')
            if entry.get('required') and entry.get('raw_layout') != 'rgb-planar':
                raise ValueError('老師指定 RAW 必須使用 PDF 規定的 rgb-planar')
            path = (manifest_path.parent/entry['path']).resolve()
            rgb = load_image(path, width=entry['width'], height=entry['height'],
                             raw_layout=entry.get('raw_layout'))
            info = source_metadata(path, **{k: v for k, v in entry.items() if k != 'path'})
            if entry.get('sha256') and entry['sha256'].lower() != info['sha256']:
                raise ValueError('SHA-256 不符，輸入可能已變更')
            valid.append((name, rgb, info))
        except (ValueError, OSError, KeyError, TypeError) as exc:
            errors.append(f'{name}: {exc}')
    return valid, errors


def run_batch(manifest_path, output_dir, *, suite='basic', roi=None):
    if suite not in ('basic', 'all', 'all-with-point'):
        raise ValueError('不支援的 suite')
    validate_roi(roi, 512, 512)
    valid, errors = load_manifest(manifest_path)
    output_dir = Path(output_dir)
    # 批次輸出也不得包住 manifest 或任一輸入資料。
    for protected in [Path(manifest_path).resolve()]+[Path(info['path']) for _, _, info in valid]:
        if output_dir.resolve() == protected or output_dir.resolve() in protected.parents:
            raise ValueError('輸出資料夾不得包含 manifest 或輸入資料')
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir/'verification.json').unlink(missing_ok=True)
    for error in errors:
        print(f'[輸入錯誤] {error}', flush=True)
    rows = []
    for image_id, rgb, info in valid:
        for experiment, variant, params in suite_configs(suite):
            dest = output_dir/experiment/image_id
            if variant:
                dest = dest/variant
            result = run_pipeline(rgb, **params)
            save_experiment(result, dest, source=info, roi=roi)
            rows.append(dict(image_id=image_id, experiment=experiment,
                             **result.params, **{k: v for k, v in result.metrics.items() if k != 'perfect_match'}))
            print(f"{image_id}: {experiment}/{variant or '-'} PSNR={result.metrics['psnr_db']:.3f} dB", flush=True)
        # 一次僅保留一組結果，避免保存整批 float64 影像佔用記憶體。
    with (output_dir/'metrics.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader(); writer.writerows(rows)
    comparison_dir = output_dir/'comparisons'
    comparison_dir.mkdir(exist_ok=True)
    # 清掉本工具上次產生的比較圖，CSV 僅代表這次選定 suite。
    for path in comparison_dir.glob('*.png'):
        if re.fullmatch(r'[A-Za-z0-9_-]+_(sampling|quantization|sampling_compare|quantization_compare|interpolation_2|interpolation_8)\.png', path.name):
            path.unlink()
    save_curves(output_dir/'metrics.csv', comparison_dir)
    if suite != 'basic':
        for image_id, _, _ in valid:
            save_suite_comparison(output_dir, image_id,
                [('Original-size UV', f'baseline/{image_id}'), ('factor=2', f'basic/{image_id}')]+
                [(f'factor={k}', f'sampling/{image_id}/{k}') for k in (4, 8, 16)], 'sampling_compare')
            save_suite_comparison(output_dir, image_id,
                [('No quantization', f'basic/{image_id}')]+
                [(f'{b} bits', f'quantization/{image_id}/{b}') for b in (8, 6, 4, 2)], 'quantization_compare')
            for factor in (2, 8):
                save_suite_comparison(output_dir, image_id,
                    [(m, f'interpolation/{image_id}/{factor}/{m}') for m in ('nearest', 'bilinear')],
                    f'interpolation_{factor}')
    write_json(output_dir/'batch_status.json', dict(suite=suite, complete=not errors,
        valid_images=[n for n, _, _ in valid], input_errors=errors, experiment_count=len(rows),
        formal_dataset_complete=not errors and {'lena', 'baboon'}.issubset({n for n, _, _ in valid})
        and len(valid) >= 4,
        note='metrics.csv covers this invocation only; other suite folders from earlier runs may remain'))
    return 1 if errors else 0
