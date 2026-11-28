"""僅負責呈現；所有灰階固定 0..255，不逐圖正規化。"""
from pathlib import Path
import csv
import os

# 將繪圖快取放在可寫的專案目錄，支援受限的 Windows 環境。
os.environ.setdefault('MPLCONFIGDIR', str(Path(__file__).resolve().parents[1]/'.mplconfig'))

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image


def experiment_images(result):
    u_sub = result.u_small if result.u_quantized is None else result.u_quantized
    v_sub = result.v_small if result.v_quantized is None else result.v_quantized
    return [('01_original.png', result.original), ('02_R.png', result.r),
            ('03_G.png', result.g), ('04_B.png', result.b), ('05_Y.png', result.y),
            ('06_U.png', result.u), ('07_V.png', result.v), ('08_U_sub.png', u_sub),
            ('09_V_sub.png', v_sub), ('10_reconstructed.png', result.reconstructed)]


def show(ax, array, title):
    if array.ndim == 2:
        ax.imshow(array, cmap='gray', vmin=0, vmax=255, interpolation='nearest')
    else:
        ax.imshow(array, interpolation='nearest')
    ax.set_title(title, fontsize=10)
    ax.axis('off')


def finish(fig, path):
    if fig.get_layout_engine() is None:
        fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def save_overview(result, path):
    fig, axes = plt.subplots(2, 5, figsize=(15, 7.5), layout='constrained')
    p = result.params
    fig.suptitle(f"factor={p['factor']} down={p['down_method']} up={p['up_method']} bits={p['bits']}")
    for ax, (name, array) in zip(axes.flat, experiment_images(result)):
        show(ax, array, f'{name[3:-4]} ({array.shape[1]}x{array.shape[0]})')
    finish(fig, path)


def save_difference_comparison(result, output_dir, roi=None):
    error = np.abs(result.original.astype(float)-result.reconstructed).mean(axis=2)
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    for ax, arr, title in zip(axes, [result.original, result.reconstructed, error],
                               ['Original', 'Reconstructed', 'Mean absolute RGB error (0..255)']):
        show(ax, arr, title)
    finish(fig, Path(output_dir)/'comparison.png')
    if roi is not None:
        x, y, w, h = roi
        fig, axes = plt.subplots(1, 3, figsize=(12, 4))
        for ax, arr, title in zip(axes, [result.original, result.reconstructed, error],
                                   ['Original ROI', 'Reconstructed ROI', 'Error ROI (0..255)']):
            show(ax, arr[y:y+h, x:x+w], title)
        fig.suptitle(f'Fixed ROI x={x}, y={y}, width={w}, height={h}')
        finish(fig, Path(output_dir)/'roi.png')
    return error


def save_curves(csv_path, output_dir):
    """曲線資料一律從實際 CSV 讀回，不使用預設理論結果。"""
    with open(csv_path, encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for image_id in sorted({r['image_id'] for r in rows}):
        records = [r for r in rows if r['image_id'] == image_id]
        sampling = [r for r in records if r['experiment'] in ('baseline', 'basic', 'sampling')]
        quantization = [r for r in records if r['experiment'] == 'quantization']
        basic = next((r for r in records if r['experiment'] == 'basic'), None)
        if len(sampling) > 1:
            sampling.sort(key=lambda r: int(r['factor']))
            fig, ax = plt.subplots(figsize=(6, 4))
            ax.plot([int(r['factor']) for r in sampling], [float(r['psnr_db']) for r in sampling], 'o-')
            for r in sampling:
                if np.isinf(float(r['psnr_db'])):
                    # inf 不能當作有限高度繪圖；直接標出，避免控制點默默消失。
                    ax.annotate(f"factor={r['factor']}: inf (perfect)",
                                xy=(int(r['factor']), 1), xycoords=('data', 'axes fraction'),
                                xytext=(4, -14), textcoords='offset points', fontsize=9)
            ax.set(xlabel='UV downsampling factor', ylabel='PSNR (dB)', title=image_id)
            ax.set_xticks([int(r['factor']) for r in sampling]); ax.grid(alpha=0.3)
            finish(fig, output_dir/f'{image_id}_sampling.png')
        if quantization and basic:
            quantization.sort(key=lambda r: int(r['bits']), reverse=True)
            fig, ax = plt.subplots(figsize=(6, 4))
            data = [basic]+quantization
            ax.plot(['None']+[r['bits'] for r in quantization], [float(r['psnr_db']) for r in data], 'o-')
            ax.set(xlabel='UV bits (factor=2)', ylabel='PSNR (dB)', title=image_id)
            ax.grid(alpha=0.3)
            finish(fig, output_dir/f'{image_id}_quantization.png')


def save_suite_comparison(output_dir, image_id, variants, name):
    """從已保存的真實重建 PNG 讀回做比較。"""
    root = Path(output_dir)
    fig, axes = plt.subplots(1, len(variants), figsize=(3*len(variants), 3.6), squeeze=False)
    for ax, (label, relative_path) in zip(axes.flat, variants):
        with Image.open(root/relative_path/'10_reconstructed.png') as im:
            show(ax, np.array(im), label)
    fig.suptitle(image_id)
    finish(fig, root/'comparisons'/f'{image_id}_{name}.png')
