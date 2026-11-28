"""從 CSV 產生報告表格，禁止手填實驗數據。"""
import argparse
import csv
from pathlib import Path


def export_tables(output_dir, report_path):
    rows = list(csv.DictReader((Path(output_dir)/'metrics.csv').open(encoding='utf-8', newline='')))
    lines = ['# 實際執行結果', '', '本檔由 `tools/export_tables.py` 讀取 `outputs/metrics.csv` 產生。', '',
             'PSNR 單位為 dB；inf 表示該組最終 uint8 RGB 與原圖完全相同，不能推論所有影像皆如此。', '']
    for image_id in dict.fromkeys(r['image_id'] for r in rows):
        lines += [f'## {image_id}', '',
                  '| 組別 | factor | UV 尺寸 | bits | down | up | MSE | PSNR | MAE | 樣本比例 |',
                  '|---|---:|---|---|---|---|---:|---:|---:|---:|']
        for r in rows:
            if r['image_id'] != image_id:
                continue
            lines.append(f"| {r['experiment']} | {r['factor']} | {r['uv_w']}×{r['uv_h']} | {r['bits'] or 'None'} | "
                         f"{r['down_method']} | {r['up_method']} | {float(r['mse']):.6f} | "
                         f"{float(r['psnr_db']):.3f} | {float(r['mae']):.6f} | {float(r['sample_ratio']):.6%} |")
        lines.append('')
    lines += ['樣本比例與 estimated_bits 均為理論量，未執行位元打包，不代表實際 PNG 檔案壓縮率。', '']
    report_path = Path(report_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text('\n'.join(lines), encoding='utf-8')
    print(f'已由 {len(rows)} 筆 CSV 紀錄產生 {report_path}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', default='outputs')
    parser.add_argument('--report', default='report/results.md')
    args = parser.parse_args()
    export_tables(args.out, args.report)
