"""由儲存後的 RGB PNG 獨立重算指標並檢查報告一致性。"""
from pathlib import Path
import csv
import hashlib
import json
import re
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.build_report_assets import OUT, IDS, NAMES, run_path, read_image, write_csv
from tools.run_report_experiments import fingerprint
from src.experiments import write_json


def main():
    # 先放失敗狀態，讓文件能連到本次驗收；全部檢查通過後才寫 passed=True。
    write_json(OUT/'report_audit.json', dict(passed=False, status='running'))
    rows = list(csv.DictReader((OUT/'metrics.csv').open(encoding='utf-8', newline='')))
    records, stripes = [], []
    originals = {n: read_image(OUT/'basic'/n/'01_original.png') for n in IDS}
    before = json.loads((OUT/'logs/fingerprints_before.json').read_text(encoding='utf-8'))
    assert fingerprint() == before
    for row in rows:
        path = run_path(row)
        original = read_image(path/'01_original.png')
        reconstructed = read_image(path/'10_reconstructed.png')
        np.testing.assert_array_equal(original, originals[row['image_id']])
        assert original.shape == reconstructed.shape == (512, 512, 3)
        assert original.dtype == reconstructed.dtype == np.uint8
        error = original.astype(np.float64)-reconstructed.astype(np.float64)
        mse = np.mean(error**2)
        psnr = np.inf if mse == 0 else 10*np.log10(255**2/mse)
        assert mse == float(row['mse'])
        assert np.isclose(psnr, float(row['psnr_db']), rtol=1e-12)
        np.testing.assert_array_equal(read_image(path/'diff_rgb.png'), np.abs(error).astype(np.uint8))
        np.testing.assert_array_equal(read_image(path/'diff_x8.png'),
            np.clip(np.rint(np.abs(error).mean(axis=2)*8), 0, 255).astype(np.uint8))
        r, g, b = original.astype(float).transpose(2, 0, 1)
        y = np.clip(np.rint(.299*r+.587*g+.114*b), 0, 255).astype(np.uint8)
        np.testing.assert_array_equal(np.fromfile(path/'Y.raw', np.uint8).reshape(512, 512), y)
        # 此檢查另補足管線執行時已確認的 float64 Y 完全不變。
        for c, index in [('R', 0), ('G', 1), ('B', 2)]:
            np.testing.assert_array_equal(read_image(path/f'0{index+2}_{c}.png'), original[:, :, index])
        k = int(row['factor'])
        for fname in ['08_U_sub.png', '09_V_sub.png']:
            assert read_image(path/fname).shape == (512//k, 512//k)
        if row['experiment'] == 'baseline':
            assert np.abs(error).max() <= 2
        # C nearest / D average 與對應基本或 A 組應逐像素相同。
        if ((row['experiment'] == 'interpolation' and row['up_method'] == 'nearest') or
            (row['experiment'] == 'point' and row['down_method'] == 'average')):
            reference = OUT/'basic'/row['image_id'] if k == 2 else OUT/'sampling'/row['image_id']/str(k)
            np.testing.assert_array_equal(reconstructed, read_image(reference/'10_reconstructed.png'))
        records.append(dict(path=path.relative_to(OUT).as_posix(), rgb_shape='512x512x3',
            uv_shape=f'{512//k}x{512//k}', y_raw_matches=True, png_mse=float(mse), png_psnr_db=float(psnr),
            csv_metrics_match=True, diff_rgb_correct=True, diff_x8_correct=True))
    for k in [2, 8]:
        for method in ['average', 'point']:
            image = read_image(OUT/f'point/color_pattern/{k}/{method}/10_reconstructed.png')
            for width, y in zip([1, 2, 4, 8], [40, 120, 200, 280]):
                values = np.unique(image[y, 64:448], axis=0)
                stripes.append(dict(factor=k, down_method=method, stripe_width=width,
                    row_y=y, x_range='64:448 (right exclusive)', unique_rgb=json.dumps(values.tolist())))
    write_csv(OUT/'tables/output_audit.csv', records)
    write_csv(OUT/'tables/stripe_diagnostics.csv', stripes)
    # 報告內每一數據表直接逐列比對對應 CSV，保留精確浮點值於 CSV。
    report = (OUT/'REPORT_RESULTS.md').read_text(encoding='utf-8')
    assert list(csv.DictReader((OUT/'tables/all_metrics.csv').open(encoding='utf-8', newline=''))) == rows
    for filename in ['basic_results', 'control_results', 'experiment_A', 'experiment_B', 'experiment_C', 'experiment_D']:
        table_rows = list(csv.DictReader((OUT/f'tables/{filename}.csv').open(encoding='utf-8', newline='')))
        for row in table_rows:
            assert row in rows, f'{filename} 分表與完整 CSV 不一致'
            psnr = '∞' if np.isinf(float(row['psnr_db'])) else f"{float(row['psnr_db']):.4f}"
            matching = [line for line in report.splitlines()
                        if f"{float(row['mse']):.6f} | {psnr}" in line
                        and f"| {NAMES[row['image_id']]} |" in line
                        and f"{row['uv_w']} × {row['uv_h']}" in line]
            assert matching, (filename, row)
            if filename == 'experiment_A':
                assert any(f"{row['factor']} × {row['factor']}" in line and
                           f"{float(row['sample_ratio']):.4%}" in line for line in matching)
            if filename == 'experiment_B':
                bits = row['bits'] or '不額外量化'
                levels = str(2**int(row['bits'])) if row['bits'] else '—（float64）'
                assert any(f'| {bits} | {levels} |' in line for line in matching)
            if filename in ['experiment_C', 'experiment_D']:
                labels = dict(nearest='Nearest Neighbor', bilinear='Bilinear Interpolation',
                              average='Block Average', point='Point Sampling（左上角）')
                key = 'up_method' if filename == 'experiment_C' else 'down_method'
                assert any(labels[row[key]] in line for line in matching)
    for row in csv.DictReader((OUT/'tables/quantization_storage.csv').open(encoding='utf-8', newline='')):
        total = 512*512*8+2*256*256*int(row['bits'])
        assert int(row['total_bits']) == total
        assert int(row['ideal_bytes']) == total//8
        assert int(row['levels']) == 2**int(row['bits'])
        assert any(f"{total:,}" in line and f"{total//8:,}" in line and
                   f"{float(row['ratio_to_rgb']):.4%}" in line for line in report.splitlines())
    figures = json.loads((OUT/'figures.json').read_text(encoding='utf-8'))
    figures_in_report = re.findall(r'!\[([^\]]+)\]\(([^)]+)\)', report)
    assert len(figures_in_report) == len(figures) == 19
    for figure, (_, path) in zip(figures, figures_in_report):
        assert path == figure['path']
        assert (OUT/path).is_file()
        assert hashlib.sha256((OUT/path).read_bytes()).digest() == hashlib.sha256((OUT/figure['source']).read_bytes()).digest()
    all_links = 0
    for md in OUT.glob('*.md'):
        text = md.read_text(encoding='utf-8')
        for dest in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)', text):
            if dest.startswith(('https://', 'http://', '#')):
                continue
            assert (md.parent/dest).resolve().is_file(), (md.name, dest)
            all_links += 1
    plot_data = json.loads((OUT/'charts/plot_data.json').read_text(encoding='utf-8'))
    for group in plot_data.values():
        for name, data in group.items():
            for row in data:
                assert row in rows, '曲線資料與完整 CSV 不一致'
    pngs = list(OUT.rglob('*.png'))
    from PIL import Image
    for path in pngs:
        with Image.open(path) as image:
            image.verify()
    summary = dict(passed=True, saved_png_metrics_verified=len(records),
        unchanged_y_all_runs=True, unchanged_core_inputs_and_old_indexes=True,
        independent_rgb_difference_checks=len(records), cross_group_controls_equal=True,
        report_figures_verified=len(figures), markdown_local_links_verified=all_links,
        report_numeric_tables_match_csv=True, chart_data_match_csv=True)
    summary['all_final_pngs_decoded'] = len(pngs)
    write_json(OUT/'report_audit.json', summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
