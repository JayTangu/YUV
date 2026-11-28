"""讀取此次實驗 CSV 與無損 PNG，整理報告圖表；不參與影像核心運算。"""
from pathlib import Path
import csv
import json
import shutil
import sys

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.visualize import plt
from src.experiments import write_json
from tools.run_report_experiments import ROIS

OUT = ROOT/'report_results'
NAMES = {'lena': 'Lena', 'baboon': 'Baboon', 'natural': '自然色地球', 'color_pattern': '高色差圖案'}
IDS = list(NAMES)


def run_path(row):
    path = OUT/row['experiment']/row['image_id']
    group = row['experiment']
    if group == 'sampling': path /= row['factor']
    if group == 'quantization': path /= row['bits']
    if group == 'interpolation': path = path/row['factor']/row['up_method']
    if group == 'point': path = path/row['factor']/row['down_method']
    return path


def read_image(path):
    with Image.open(path) as image:
        return np.array(image)


def write_csv(path, records, fields=None):
    records = list(records)
    with Path(path).open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields or list(records[0]))
        writer.writeheader(); writer.writerows(records)


def subset(rows, group, name):
    return [r for r in rows if r['experiment'] == group and r['image_id'] == name]


def plot_grid(path, rows, title, roi=None):
    """每格 (影像路徑, 標籤)；同張 ROI 一律裁成 128²，再 nearest 放大 4 倍。"""
    h, w = len(rows), len(rows[0])
    fig, axes = plt.subplots(h, w, figsize=(3.1*w, 3.4*h), squeeze=False, layout='constrained')
    for row, axs in zip(rows, axes):
        for (file, label), ax in zip(row, axs):
            arr = read_image(file)
            if roi:
                x, y, cw, ch = roi
                arr = arr[y:y+ch, x:x+cw]
                # 只放大展示用裁片，不影響原始 PNG 或指標。
                arr = np.array(Image.fromarray(arr).resize((cw*4, ch*4), Image.Resampling.NEAREST))
            ax.imshow(arr, **({'cmap': 'gray', 'vmin': 0, 'vmax': 255} if arr.ndim == 2 else {}),
                      interpolation='nearest')
            ax.set_title(label, fontsize=11); ax.axis('off')
    fig.suptitle(title, fontsize=13)
    fig.savefig(path, dpi=150)
    plt.close(fig)


def curves(groups, path, *, x_labels, xlabel, ratio=False):
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), layout='constrained')
    markers = ['o', 's', '^', 'D']
    for name, marker in zip(IDS, markers):
        data = groups[name]
        x = [float(r['sample_ratio'])*100 for r in data] if ratio else list(range(len(data)))
        for ax, key in zip(axes, ['mse', 'psnr_db']):
            ys = np.array([float(r[key]) for r in data])
            ax.plot(x, np.where(np.isfinite(ys), ys, np.nan), marker=marker, label=NAMES[name])
        if np.isinf(float(data[0]['psnr_db'])):
            # inf 不轉成有限值；文字列出對照結果。
            axes[1].text(.02, .97-.055*IDS.index(name), f'{NAMES[name]}：未取樣控制 PSNR=∞',
                         transform=axes[1].transAxes, va='top', fontsize=9)
    for ax, ylabel in zip(axes, ['MSE（RGB 三通道）', 'PSNR（dB）']):
        ax.set_xlabel(xlabel); ax.set_ylabel(ylabel); ax.grid(alpha=.25)
        if not ratio:
            ax.set_xticks(range(len(x_labels)), x_labels)
        ax.legend(loc='best', fontsize=9)
    axes[0].set_yscale('symlog', linthresh=.1)  # 保留 MSE=0，同時呈現不同量級
    from matplotlib.ticker import FuncFormatter
    axes[0].yaxis.set_major_formatter(FuncFormatter(lambda value, pos: f'{value:g}'))
    axes[0].set_ylim(bottom=0)
    axes[0].set_title('MSE：symlog 軸，含零值（線性區 ±0.1）')
    axes[1].set_title('PSNR：無限大控制值另列文字')
    fig.savefig(path, dpi=180, bbox_inches='tight', pad_inches=.15); plt.close(fig)


def configure_fonts():
    font = Path('C:/Windows/Fonts/msjh.ttc')
    if font.is_file():
        from matplotlib import font_manager
        font_manager.fontManager.addfont(str(font))
        plt.rcParams['font.family'] = font_manager.FontProperties(fname=str(font)).get_name()
    plt.rcParams['mathtext.fontset'] = 'dejavusans'
    plt.rcParams['axes.unicode_minus'] = False


def refresh_curves():
    configure_fonts()
    data = json.loads((OUT/'charts/plot_data.json').read_text(encoding='utf-8'))
    curves(data['A'], OUT/'charts/A_quality.png', x_labels=['1', '2', '4', '8', '16'], xlabel='平均區塊邊長 k')
    curves(data['A'], OUT/'charts/A_storage_quality.png', x_labels=[], xlabel='相對原 RGB 理論樣本量（%）', ratio=True)
    curves(data['B'], OUT/'charts/B_quality.png', x_labels=['不量化', '8', '6', '4', '2'], xlabel='UV 量化位元數（固定 256²）')
    for number, name in [(13, 'A_quality'), (14, 'A_storage_quality'), (17, 'B_quality')]:
        shutil.copy2(OUT/f'charts/{name}.png', OUT/f'selected_figures/fig_{number:02d}.png')
    print('已由原始曲線資料重繪三張曲線與精選副本。')


def main():
    configure_fonts()
    for folder in ['charts', 'tables', 'comparisons', 'selected_figures']:
        (OUT/folder).mkdir(exist_ok=True)
    rows = list(csv.DictReader((OUT/'metrics.csv').open(encoding='utf-8', newline='')))
    assert len(rows) == 68
    write_csv(OUT/'tables/all_metrics.csv', rows)
    selected = {
        'basic_results': [r for r in rows if r['experiment'] == 'basic'],
        'control_results': [r for r in rows if r['experiment'] == 'baseline'],
        'experiment_A': [r for r in rows if r['experiment'] in ('baseline', 'basic', 'sampling')],
        'experiment_B': [r for r in rows if r['experiment'] in ('basic', 'quantization')],
        'experiment_C': [r for r in rows if r['experiment'] == 'interpolation'],
        'experiment_D': [r for r in rows if r['experiment'] == 'point']}
    for key, records in selected.items():
        write_csv(OUT/f'tables/{key}.csv', records)
    theoretical = []
    for b in (8, 6, 4, 2):
        total = 512*512*8+2*256*256*b
        theoretical.append(dict(bits=b, levels=2**b, total_bits=total,
                                ideal_bytes=total//8, ratio_to_rgb=total/(512*512*3*8)))
    write_csv(OUT/'tables/quantization_storage.csv', theoretical)

    a_groups, b_groups = {}, {}
    for name in IDS:
        a = [r for r in selected['experiment_A'] if r['image_id'] == name]
        a.sort(key=lambda r: int(r['factor'])); a_groups[name] = a
        b = [r for r in selected['experiment_B'] if r['image_id'] == name]
        b.sort(key=lambda r: -int(r['bits']) if r['bits'] else -100); b_groups[name] = b
        original = OUT/'basic'/name/'01_original.png'
        # 所有影像各有完整綜合比較，不只保留精選範例。
        panels = [(original, '原始 RGB')]+[(run_path(r)/'10_reconstructed.png', f"UV {r['uv_w']}² / k={r['factor']}") for r in a]
        plot_grid(OUT/f'comparisons/{name}_A.png', [panels[:3], panels[3:]], f'{NAMES[name]}：實驗 A，無量化、Nearest')
        bpanels = [(original, '原始 RGB')]+[(run_path(r)/'10_reconstructed.png', '不量化' if not r['bits'] else f"{r['bits']} bits") for r in b]
        plot_grid(OUT/f'comparisons/{name}_B.png', [bpanels[:3], bpanels[3:]], f'{NAMES[name]}：實驗 B，UV 256²、Nearest')
        plot_grid(OUT/f'comparisons/{name}_B_ROI.png', [bpanels[:3], bpanels[3:]],
                  f'{NAMES[name]}：實驗 B，ROI={ROIS[name]}，nearest 顯示放大 4 倍', ROIS[name])
        # A 逐解析度的 U′、V′ 與灰階差異，原始 PNG 保持實際矩陣尺寸。
        plot_grid(OUT/f'comparisons/{name}_A_UV.png',
                  [[(run_path(r)/fn, f"{label} / {r['uv_w']}²") for r in a]
                   for fn, label in [('08_U_sub.png', 'U′'), ('09_V_sub.png', 'V′'), ('diff_x8.png', '差異×8')]],
                  f'{NAMES[name]}：實驗 A 色差與差異，灰階固定 0–255')
        plot_grid(OUT/f'comparisons/{name}_B_UV.png',
                  [[(run_path(r)/fn, f"{label} / "+(f"{r['bits']} bits" if r['bits'] else '不量化')) for r in b]
                   for fn, label in [('08_U_sub.png', 'U′'), ('09_V_sub.png', 'V′'), ('diff_x8.png', '差異×8')]],
                  f'{NAMES[name]}：實驗 B 色差與差異，灰階固定 0–255')

    curves(a_groups, OUT/'charts/A_quality.png', x_labels=['1', '2', '4', '8', '16'], xlabel='平均區塊邊長 k')
    curves(a_groups, OUT/'charts/A_storage_quality.png', x_labels=[], xlabel='相對原 RGB 理論樣本量（%）', ratio=True)
    curves(b_groups, OUT/'charts/B_quality.png', x_labels=['不量化', '8', '6', '4', '2'], xlabel='UV 量化位元數（固定 256²）')

    basics = []
    for name in IDS:
        p = OUT/'basic'/name
        basics.append([(p/'01_original.png', f'{NAMES[name]} 原圖'), (p/'10_reconstructed.png', '重建 RGB'),
                       (p/'diff_x8.png', '平均絕對差異 ×8')])
    plot_grid(OUT/'comparisons/basic_all.png', basics, '基本組：UV 256²、Block Average、Nearest、無量化；差異固定 ×8')

    # C / D 各解析度分開比較；各方法的 ROI、面板大小、顯示倍率一致。
    for k in (2, 8):
        for group, label, methods, column in [('interpolation', 'C', ('nearest', 'bilinear'), 'up_method'),
                                               ('point', 'D', ('average', 'point'), 'down_method')]:
            full, cropped = [], []
            for name in IDS:
                records = [r for r in subset(rows, group, name) if int(r['factor']) == k]
                records.sort(key=lambda r: methods.index(r[column]))
                original = OUT/'basic'/name/'01_original.png'
                panels = [(original, f'{NAMES[name]} 原圖')]+[(run_path(r)/'10_reconstructed.png', r[column]) for r in records]
                panels += [(run_path(r)/'diff_x8.png', f"{r[column]} 差異×8") for r in records]
                full.append(panels)
                # 先在個別影像生成固定倍率 ROI，再以同尺寸 PNG 組合。
                roi_file = OUT/f'comparisons/{name}_{label}_{k}_ROI.png'
                plot_grid(roi_file, [panels[:3]], f'{NAMES[name]}：{label}，UV {512//k}²，ROI={ROIS[name]}，顯示放大 4 倍', ROIS[name])
                for method in methods:
                    row = next(r for r in records if r[column] == method)
                    x, y, w, h = ROIS[name]
                    arr = read_image(run_path(row)/'10_reconstructed.png')[y:y+h, x:x+w]
                    Image.fromarray(arr).resize((w*4, h*4), Image.Resampling.NEAREST).save(OUT/f'comparisons/{name}_{label}_{k}_{method}_crop.png')
                x, y, w, h = ROIS[name]
                original_crop = OUT/f'comparisons/{name}_original_crop.png'
                Image.fromarray(read_image(original)[y:y+h, x:x+w]).resize((w*4, h*4), Image.Resampling.NEAREST).save(original_crop)
                cropped.append([(original_crop, f'{NAMES[name]} ROI {x},{y}')]+
                               [(OUT/f'comparisons/{name}_{label}_{k}_{m}_crop.png', m) for m in methods])
            plot_grid(OUT/f'comparisons/{label}_{k}_all.png', full, f'實驗 {label}：UV {512//k}×{512//k}，兩方法同條件比較；差異固定 ×8')
            plot_grid(OUT/f'comparisons/{label}_{k}_ROI_all.png', cropped, f'實驗 {label}：UV {512//k}²，同位置 128² ROI，nearest 顯示放大 4 倍')
    name = 'color_pattern'
    uv_panels = []
    for channel, original_name in [('U', '06_U.png'), ('V', '07_V.png')]:
        uv_panels.append([(OUT/'basic'/name/original_name, f'原始 {channel} 512²')]+
            [(OUT/'point'/name/'2'/m/f'0{8 if channel == "U" else 9}_{channel}_sub.png', f'{m} {channel}′ 256²') for m in ('average', 'point')])
    plot_grid(OUT/'comparisons/D_pattern_UV.png', uv_panels, '高色差圖案：直接取樣 vs 區塊平均，固定灰階 0–255')

    # 圖八起編號：只複製代表圖，不移動或刪除來源。
    choices = []
    for name in IDS:
        choices.append((f'{NAMES[name]}基本實作十圖', f'basic/{name}/overview.png', '1. 基本實作結果',
                        f'{name}；k=2，UV=256²，average/nearest，bits=None；灰階固定 0–255。'))
    choices += [
        ('四張影像基本組重建及差異比較', 'comparisons/basic_all.png', '1. 基本實作結果', '四圖；k=2；average/nearest；無量化；灰階差異固定×8。'),
        ('實驗 A：MSE 與 PSNR 曲線', 'charts/A_quality.png', '2. 實驗 A：降低取樣解析度', '四圖；k=1/2/4/8/16；average/nearest；無量化；MSE symlog 軸。'),
        ('實驗 A：理論樣本量與品質', 'charts/A_storage_quality.png', '2. 實驗 A：降低取樣解析度', '四圖；與前圖相同；橫軸為理論樣本量百分比，非實際檔案大小。'),
        ('實驗 A：Baboon 解析度比較', 'comparisons/baboon_A.png', '2. 實驗 A：降低取樣解析度', 'Baboon 原圖及 k=1/2/4/8/16；average/nearest；無量化。'),
        ('實驗 A：高色差圖案解析度比較', 'comparisons/color_pattern_A.png', '2. 實驗 A：降低取樣解析度', '高色差圖案原圖及 k=1/2/4/8/16；average/nearest；無量化。'),
        ('實驗 B：量化位元數與品質', 'charts/B_quality.png', '3. 實驗 B：降低量化級數', '四圖；k=2；average/nearest；bits=None/8/6/4/2；MSE symlog 軸。'),
        ('實驗 B：自然色地球量化比較', 'comparisons/natural_B.png', '3. 實驗 B：降低量化級數', 'natural 原圖及不量化/8/6/4/2 bits；UV=256²；average/nearest。'),
        ('實驗 B：自然色地球局部比較', 'comparisons/natural_B_ROI.png', '3. 實驗 B：降低量化級數', '前圖相同參數；ROI=(192,192,128,128)，nearest 顯示放大4倍。'),
        ('實驗 C：UV 256² 放大方式比較', 'comparisons/C_2_all.png', '4. 實驗 C：比較放大方式', '四圖；k=2；average；nearest/bilinear；無量化；差異×8。'),
        ('實驗 C：UV 256² 局部比較', 'comparisons/C_2_ROI_all.png', '4. 實驗 C：比較放大方式', '同前圖；各圖固定128² ROI，nearest 顯示放大4倍；座標見共同條件。'),
        ('實驗 C：UV 64² 放大方式比較', 'comparisons/C_8_all.png', '4. 實驗 C：比較放大方式', '四圖；k=8；average；nearest/bilinear；無量化；差異×8。'),
        ('實驗 D：UV 256² 取樣方式比較', 'comparisons/D_2_all.png', '5. 實驗 D：比較取樣方式', '四圖；k=2；average/point（左上角）；nearest；無量化；差異×8。'),
        ('實驗 D：UV 256² 局部比較', 'comparisons/D_2_ROI_all.png', '5. 實驗 D：比較取樣方式', '同前圖；各圖固定128² ROI，nearest 顯示放大4倍；座標見共同條件。'),
        ('實驗 D：UV 64² 取樣方式比較', 'comparisons/D_8_all.png', '5. 實驗 D：比較取樣方式', '四圖；k=8；average/point（左上角）；nearest；無量化；差異×8。'),
        ('實驗 D：高色差圖案 UV 分量', 'comparisons/D_pattern_UV.png', '5. 實驗 D：比較取樣方式', 'color_pattern；原始UV 512²、average/point之UV 256²；固定0–255灰階。')]
    figures = []
    for number, (title, source, section, params) in enumerate(choices, start=8):
        destination = f'selected_figures/fig_{number:02d}.png'
        shutil.copy2(OUT/source, OUT/destination)
        figures.append(dict(number=number, title=title, path=destination, source=source,
                            section=section, params=params))
    write_json(OUT/'figures.json', figures)
    write_json(OUT/'charts/plot_data.json', dict(A=a_groups, B=b_groups))
    print(f'完成 CSV 分表、曲線、完整比較圖及 {len(figures)} 張精選圖，圖八至圖{figures[-1]["number"]}。')


if __name__ == '__main__':
    if sys.argv[1:] == ['--charts-only']:
        refresh_curves()
    else:
        main()
