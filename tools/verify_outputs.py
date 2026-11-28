"""以 metadata 與來源重算，檢查 CSV、全部影像、RAW 與文字檔內容。"""
import argparse
import csv
import json
from pathlib import Path
import re
import sys

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.experiments import write_json
from src.image_io import load_image, as_uint8
from src.pipeline import run_pipeline
from src.visualize import experiment_images


def verify(output_dir):
    output_dir = Path(output_dir)
    rows = list(csv.DictReader((output_dir/'metrics.csv').open(encoding='utf-8', newline='')))
    status = json.loads((output_dir/'batch_status.json').read_text(encoding='utf-8'))
    assert status['complete'], '批次輸入不完整'
    assert len(rows) == status['experiment_count'] > 0
    tested = 0
    numbered_pngs = 0
    for row in rows:
        image_id, group = row['image_id'], row['experiment']
        path = output_dir/group/image_id
        if group == 'sampling':
            path /= row['factor']
        elif group == 'quantization':
            path /= row['bits']
        elif group == 'interpolation':
            path = path/row['factor']/row['up_method']
        elif group == 'point':
            path = path/row['factor']/row['down_method']
        meta = json.loads((path/'metadata.json').read_text(encoding='utf-8'))
        source, params = meta['source'], meta['params']
        for key in ['factor', 'uv_h', 'uv_w']:
            assert int(row[key]) == params[key]
        for key in ['down_method', 'up_method']:
            assert row[key] == params[key]
        assert (int(row['bits']) if row['bits'] else None) == params['bits']
        rgb = load_image(source['path'], width=source['width'], height=source['height'],
                         raw_layout=source['raw_layout'])
        import hashlib
        assert hashlib.sha256(Path(source['path']).read_bytes()).hexdigest() == source['sha256']
        result = run_pipeline(rgb, **{k: params[k] for k in ['factor', 'bits', 'down_method', 'up_method']})
        assert meta['shape'] == [512, 512, 3]
        assert params['uv_h'] == params['uv_w'] == 512//params['factor']
        assert len(list(path.glob('[0-9][0-9]_*.png'))) == 10
        for name, expected in experiment_images(result):
            with Image.open(path/name) as im:
                assert im.size == (expected.shape[1], expected.shape[0]), str(path/name)
                assert im.mode == ('RGB' if expected.ndim == 3 else 'L')
                np.testing.assert_array_equal(np.array(im), as_uint8(expected))
            numbered_pngs += 1
        for name, channel in [('R', result.r), ('G', result.g), ('B', result.b), ('Y', result.y)]:
            raw = np.fromfile(path/f'{name}.raw', dtype=np.uint8)
            assert raw.size == 512**2
            np.testing.assert_array_equal(raw.reshape(512, 512), as_uint8(channel))
        np.testing.assert_array_equal(load_image(path/'reconstructed.raw', raw_layout='rgb-planar'),
                                      result.reconstructed)
        for name, expected in [('U', result.u), ('V', result.v),
                               ('U_sub', result.u_small if result.u_quantized is None else result.u_quantized),
                               ('V_sub', result.v_small if result.v_quantized is None else result.v_quantized)]:
            text = (path/f'{name}.txt').read_text(encoding='utf-8')
            lines = text.splitlines()
            assert len(lines) == expected.size
            assert all(re.fullmatch(r'-?\d+\.\d{3}', line) for line in lines)
            values = np.fromstring(text, sep=' ')
            np.testing.assert_allclose(values, expected.ravel(), atol=0.000501, rtol=0)
        for name, expected in [('U_up.png', result.u_up), ('V_up.png', result.v_up),
                              ('diff.png', np.abs(rgb.astype(float)-result.reconstructed).mean(axis=2))]:
            with Image.open(path/name) as im:
                np.testing.assert_array_equal(np.array(im), as_uint8(expected))
        for metric, value in result.metrics.items():
            if metric == 'perfect_match':
                assert meta['metrics'][metric] == value
            else:
                assert np.isclose(float(row[metric]), value, rtol=1e-12, atol=1e-12)
                assert meta['metrics'][metric] == (None if np.isinf(value) else value)
        assert (path/'overview.png').is_file() and (path/'comparison.png').is_file()
        if meta['roi']:
            assert (path/'roi.png').is_file()
        tested += 1
        print(f'PASS {path}', flush=True)
    # 包含總覽、ROI、曲線、比較圖，全部解碼檢查 PNG 完整性。
    pngs = list(output_dir.rglob('*.png'))
    for path in pngs:
        with Image.open(path) as image:
            image.verify()
    summary = dict(passed=True, experiments_verified=tested, numbered_pngs_verified=numbered_pngs,
                   all_pngs_decoded=len(pngs), checks=['source hashes', 'dimensions', 'PNG pixel values',
                   'gray RAW bytes', 'Sequential RGB round-trip', 'all UV text values and three decimals',
                   'metadata and CSV metrics', 'ROI/overview existence'])
    write_json(output_dir/'verification.json', summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', default=str(ROOT/'outputs'))
    args = parser.parse_args()
    verify(args.out)
