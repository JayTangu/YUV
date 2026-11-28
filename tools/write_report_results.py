"""取得真實結果並檢視圖像後，將討論與 CSV 表格組成書面報告。"""
from pathlib import Path
import csv
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.build_report_assets import OUT, NAMES, IDS


def read_table(name):
    return list(csv.DictReader((OUT/f'tables/{name}.csv').open(encoding='utf-8', newline='')))


def table(headers, data):
    return '\n'.join(['| '+' | '.join(headers)+' |', '| '+' | '.join(['---']*len(headers))+' |']+
                     ['| '+' | '.join(map(str, row))+' |' for row in data])+'\n'


def cn(n):
    digits = '零一二三四五六七八九'
    if n < 10: return digits[n]
    return (digits[n//10] if n >= 20 else '')+'十'+(digits[n%10] if n%10 else '')


def quality(row):
    psnr = float(row['psnr_db'])
    return [f"{float(row['mse']):.6f}", '∞' if psnr == float('inf') else f'{psnr:.4f}']


def main():
    status = json.loads((OUT/'batch_status.json').read_text(encoding='utf-8'))
    verification = json.loads((OUT/'verification.json').read_text(encoding='utf-8'))
    assert status['complete'] and verification['passed'] and verification['experiments_verified'] == 68
    basic = read_table('basic_results'); control = read_table('control_results')
    a = read_table('experiment_A'); b = read_table('experiment_B')
    c = read_table('experiment_C'); d = read_table('experiment_D')
    figures = json.loads((OUT/'figures.json').read_text(encoding='utf-8'))
    def figure(number):
        f = next(f for f in figures if f['number'] == number)
        label = f"圖{cn(number)}、{f['title']}"
        return f"![{label}]({f['path']})\n\n{label}。{f['params']}\n"

    basic_table = table(['測試影像', 'UV 解析度', 'MSE', 'PSNR (dB)', '理論樣本量比例'],
        [[NAMES[r['image_id']], '256 × 256', *quality(r), f"{float(r['sample_ratio']):.2%}"] for r in basic])
    control_table = table(['測試影像', 'UV 解析度', 'MSE', 'PSNR (dB)'],
        [[NAMES[r['image_id']], '512 × 512', *quality(r)] for r in control])
    a.sort(key=lambda r: (IDS.index(r['image_id']), int(r['factor'])))
    a_table = table(['測試影像', '區塊大小', 'UV 解析度', '樣本量比例', 'MSE', 'PSNR (dB)'],
        [[NAMES[r['image_id']], f"{r['factor']} × {r['factor']}", f"{r['uv_w']} × {r['uv_h']}",
          f"{float(r['sample_ratio']):.4%}", *quality(r)] for r in a])
    b.sort(key=lambda r: (IDS.index(r['image_id']), -int(r['bits']) if r['bits'] else -100))
    b_table = table(['測試影像', '量化位元數', '量化級數', 'UV 解析度', 'MSE', 'PSNR (dB)'],
        [[NAMES[r['image_id']], r['bits'] or '不額外量化', str(2**int(r['bits'])) if r['bits'] else '—（float64）',
          '256 × 256', *quality(r)] for r in b])
    storage_table = table(['UV 位元數', '量化級數', '總理論位元數 (bits)', '理想打包量 (bytes)', '相對原 RGB 位元量'],
        [[r['bits'], r['levels'], f"{int(r['total_bits']):,}", f"{int(r['ideal_bytes']):,}",
          f"{float(r['ratio_to_rgb']):.4%}"] for r in read_table('quantization_storage')])
    def method_table(rows, key):
        labels = {'nearest': 'Nearest Neighbor', 'bilinear': 'Bilinear Interpolation',
                  'average': 'Block Average', 'point': 'Point Sampling（左上角）'}
        return table(['測試影像', 'UV 解析度', '放大方式' if key == 'up_method' else '次取樣方式', 'MSE', 'PSNR (dB)'],
            [[NAMES[r['image_id']], f"{r['uv_w']} × {r['uv_h']}", labels[r[key]], *quality(r)] for r in rows])
    c_primary = method_table([r for r in c if r['factor'] == '2'], 'up_method')
    c_extra = method_table([r for r in c if r['factor'] == '8'], 'up_method')
    d_primary = method_table([r for r in d if r['factor'] == '2'], 'down_method')
    d_extra = method_table([r for r in d if r['factor'] == '8'], 'down_method')

    sections = ["""# 參、結果測試

本章使用既有四張影像：Lena（`lena.raw`）、Baboon（`baboon.raw`）、自然色地球（`natural.png`）及高色差圖案（`color_pattern.png`）。自然色地球為專案既有 NASA 衛星合成影像，高色差圖案為既有自製條紋、漸層及文字圖，未替換測試資料。共同輸入均為 512 × 512，所有組別各自由同一原始 RGB 重新執行；Y 保持不變，其他參數除指定變因外一致。

本次依序完成基本組、未次取樣控制組及 A～D，共 68 次實際執行。基本與延伸實驗皆保留完整十張 PNG、RAW、數值文字及 metadata；本章選用圖八至圖二十六呈現代表結果。完整來源及驗證紀錄見 [TEST_LOG.md](TEST_LOG.md)，精選圖路徑見 [FIGURE_INDEX.md](FIGURE_INDEX.md)。

表格 MSE 顯示至小數六位、PSNR 至小數四位，內文通常取三位；完整精度保存於 [all_metrics.csv](tables/all_metrics.csv)。∞ 表示 MSE=0。灰階分量固定 0～255，不進行個別 Min-Max Normalization。`diff_rgb.png` 為三通道絕對差；`diff.png` 為其通道平均灰階圖，均未增強。綜合比較圖另採固定 **×8 後 clip 至 0～255** 的灰階差異，圖上已標示；MSE/PSNR 均由未增強的原始與實際儲存 RGB 計算。

局部比較固定裁取 128 × 128，再以 nearest 顯示放大 4 倍。Lena、Baboon、自然色地球均採 ROI=(192,192,128,128)，分別涵蓋臉部、紅藍鼻部邊界及陸海區域；高色差圖採 ROI=(192,32,128,128)，涵蓋 1/2 像素條紋。座標在本輪執行前訂定，同張影像的所有組別共用，沒有依方法變動位置或倍率。

## 1. 基本實作結果

### 測試條件與數據

採 2 × 2 Block Average，U/V 由 512 × 512 降至 256 × 256，再以 Nearest Neighbor 放大回原尺寸，不額外量化。Y 維持 512 × 512。每張基本組的 U′/V′ PNG 皆經實際檢查為 **256 × 256**；十圖總覽僅為排版顯示，未取代小尺寸原始輸出。

表 1、四張影像基本組結果（[CSV](tables/basic_results.csv)）。
""", basic_table,
"""
另以 factor=1、不量化進行正逆轉換控制，排除次取樣影響。

表 2、未次取樣控制組（[CSV](tables/control_results.csv)）。
""", control_table,
"""
控制組的 Lena、Baboon 與自然色地球最終 uint8 RGB 完全一致；高色差圖案 MSE=0.102740，最大單分量誤差為 1，屬飽和色差 clip 與近似矩陣的合理誤差，未發現通道順序錯誤。

### 四張影像的基本十圖

以下四張總覽完整包含原圖、R/G/B、Y/U/V、U′/V′ 及重建 RGB，沒有省略老師要求的任何分量。
"""]
    sections += [figure(n) for n in range(8, 13)]
    sections += ["""### 結果與討論

R/G/B 灰階亮暗分別反映各原色分量大小；以地球圖為例，B 圖的海洋比 R/G 圖明亮。Y 保留雲層、輪廓與紋理，U/V 則以中灰附近的變化呈現色差；平均後 U′/V′ 的細部變化減少。自然色地球、Lena、Baboon 的 PSNR 依序為 47.690、46.628、42.462 dB，全圖尺度下仍接近原圖，但 Baboon 紅藍鼻部交界與細毛附近的局部差異較易辨識。高色差圖只有 17.818 dB，1 像素紅綠條紋已變成棕色區域，不能視為保有原來色彩細節。以本次主觀檢視而言，50% 理論樣本量對前三張仍有可接受的整體外觀，對密集彩色條紋則不足；此判斷與內容有關，並非所有圖片皆可一概套用。

## 2. 實驗 A：降低取樣解析度

### 實驗結果與數據

維持 Block Average、Nearest Neighbor、無額外量化及 Y 512²，只改平均區塊為 1²、2²、4²、8²、16²。factor=1 使用控制組，factor=2 共用基本組。下表樣本量為 Y 與兩個小色差通道的總樣本數相對於原 RGB，不是實測檔案壓縮率。

表 3、實驗 A 四圖完整結果（[CSV](tables/experiment_A.csv)）。
""", a_table]
    sections += [figure(n) for n in range(13, 17)]
    sections += ["""### 結果與討論

四張影像皆隨 UV 解析度降低而 MSE 上升、PSNR 下降，未出現反向改善。Baboon 在 UV 128² 已可辨識鼻部邊界的色差粗化，64²、32² 的眼周與紅藍交界則出現明顯色塊；高色差圖更早在 256² 便失去 1 像素條紋，128²、64² 進一步失去 2、4 像素條紋。因此不存在適用所有影像的單一失真起點。輪廓與明暗細節大致仍在，與 Y 未經取樣的檢查結果一致，但不代表最終 RGB 重算的亮度完全無誤。以 64² 再降至 32² 為例，樣本比例僅由 34.375% 降至 33.59375%，只少原 RGB 的 0.78125 個百分點，Baboon 卻再損失 3.377 dB；本次結果顯示，追求接近僅保留 Y 的資料量下限，額外節省有限而色彩損失仍持續增加。

## 3. 實驗 B：降低量化級數

### 實驗結果與數據

固定 UV=256²、2 × 2 Block Average、Nearest Neighbor，只改 UV 均勻量化為 8/6/4/2 bits，另保留不額外量化的 float64 控制組。Y 不量化。8 bits 仍將浮點色差對齊 256 級，不能等同完全不量化。

表 4、實驗 B 品質結果（[CSV](tables/experiment_B.csv)）。
""", b_table,
"""
表 5、UV 量化級數與理論資料量（Y 假設 8 bits，UV 各 256²；[CSV](tables/quantization_storage.csv)）。
""", storage_table,
"""
原始 RGB 的理論位元數為 6,291,456 bits（786,432 bytes）。不量化控制保留浮點值，未為其指定實際可無損儲存的 8-bit 打包量；程式 metadata 的 estimated_bits 對無量化組僅以每樣本 8 bits 作參考估算。本專案沒有 bit packing，因此表 5 不能用來宣稱實際 PNG、TXT 或記憶體占用已達到該比例。
"""]
    sections += [figure(n) for n in range(17, 20)]
    sections += ["""### 結果與討論

8-bit 相對不量化只增加少量誤差，全圖視覺差異不明顯；6-bit 仍較接近原圖，4-bit 則在自然色地球的海陸與雲層過渡出現可見色階，2-bit 產生大面積綠、棕及紫色偏移。自然色地球 PSNR 從不量化的 47.690 降至 4-bit 的 29.852、2-bit 的 14.992 dB，說明平滑色彩過渡也會受數值精度限制。低位元偏色的可能機制可由量化格點解釋：中性 UV=128 在 2-bit 會變成 170，兩個色差分量均可能偏離中性。高色差圖在 8/6/4-bit 的 PSNR 變化較小，但基本組已先失去細條紋，不能據此認定量化沒有影響。與 A 的空間色塊相比，B 更突出的現象是色階斷裂與整體色偏，兩者不宜合併成同一種失真。

## 4. 實驗 C：比較放大方式

### 主要結果：UV 256 × 256

固定 Block Average、無量化、Y 不變，僅比較 Nearest Neighbor 與區塊中心對齊的 Bilinear Interpolation。

表 6、實驗 C 主要結果（完整 [CSV](tables/experiment_C.csv)）。
""", c_primary, figure(20), figure(21),
"""### 補充結果：UV 64 × 64

下表僅在相同 64² UV 解析度下比較兩種放大方式，與 256² 主要組分開呈現。

表 7、實驗 C 低解析度補充結果。
""", c_extra, figure(22),
"""### 結果與討論

UV 256² 時，Bilinear 使 Lena、Baboon、自然色地球 PSNR 分別提高至 50.037、47.082、50.061 dB。Baboon 鼻部 ROI 可見 Nearest 的色差階梯較明顯，Bilinear 的過渡較平順，與這三張影像 MSE 降低的方向一致。高色差圖卻由 Nearest 的 17.818 降至 16.218 dB；ROI 中原本仍可辨識的 2 像素紅綠條紋，在 Bilinear 下變暗、變淡，顯示相鄰色差混合也會造成額外模糊。UV 64² 時仍是前三張改善、高色差圖下降，結果方向相同。故較平滑不等於較忠實，尤其對規律且銳利的彩色邊界，Bilinear 無法補回取樣已移除的資訊，還可能改變尚存的色彩對比；本次沒有足夠證據宣稱某一方法對所有內容都最好。

## 5. 實驗 D：比較取樣方式

### 主要結果：UV 256 × 256

固定 Nearest Neighbor、無量化、Y 不變，僅比較 Block Average 與 Point Sampling。經核對，現有 Point Sampling 為每個區塊的**左上角**像素，沒有另加抗混疊濾波。

表 8、實驗 D 主要結果（完整 [CSV](tables/experiment_D.csv)）。
""", d_primary, figure(23), figure(24),
"""### 補充結果：UV 64 × 64

表 9、實驗 D 低解析度補充結果；兩種方法均在 UV 64²、Nearest 下比較。
""", d_extra, figure(25), figure(26),
"""### 結果與討論

Block Average 在四張影像、兩個 UV 解析度下皆有較低 MSE。256² 時，Lena、Baboon、自然色地球使用 Point 的 PSNR 分別降為 43.355、39.522、44.976 dB；高色差圖則由平均取樣的 17.818 降至 14.833 dB。實際檢視 1 像素條紋可見，Point 因左上角抽點相位固定而主要留下紅色，綠色條紋消失，構成高頻色差被錯誤表示為低頻色塊的明確混疊例子；平均取樣呈棕色混合區，雖減少此紅色偏置，仍無法保存原條紋。自然內容較低解析度時可見 Point 的局部色塊與邊界誤差增加，但未觀察到明確週期性莫爾紋，因此不將其一概稱為混疊。直接抽點有時讓個別顏色顯得鮮明，卻不代表保留更多正確資訊；本次整體客觀品質仍以區塊平均較佳。

## 整體實驗總結

本次四圖顯示，保留 Y 並降低 UV 資料量可維持大部分幾何輪廓，但能否保留色彩細節取決於影像內容。基本 256² UV 對三張自然內容的外觀影響較小，對高頻紅綠條紋則已明顯失真。降低 UV 解析度主要減少空間色差細節，降低量化級數主要造成色階與色偏；Bilinear 可平滑部分自然影像的色差階梯，對規律條紋卻可能降低準確度。Block Average 在本次所有 D 組都比固定左上角抽點有較佳 MSE/PSNR，但仍無法突破取樣密度不足的限制。選擇處理方式時，應同時看固定倍率局部圖、未增強指標與理論資料量，不能只憑單一 PSNR 或「看起來較銳利」判斷優劣。
"""]
    (OUT/'REPORT_RESULTS.md').write_text('\n\n'.join(sections), encoding='utf-8')

    index = ['# 結果測試圖片索引', '', '正式圖片接續既有圖一至圖七，依 REPORT_RESULTS.md 出現順序從圖八開始。以下路徑皆相對於 report_results/；精選檔為來源 PNG 的副本。', '']
    for f in figures:
        label = f"圖{cn(f['number'])}、{f['title']}"
        index += [f'## {label}', '', f"- 圖片路徑：[精選 PNG]({f['path']})", f"- 完整來源：[來源 PNG]({f['source']})",
                  f"- 建議插入位置：「參、結果測試」之「{f['section']}」，依主報告順序置於條件／數據表後、討論前。",
                  f"- 圖說與實際參數：{f['params']}", '']
    (OUT/'FIGURE_INDEX.md').write_text('\n'.join(index), encoding='utf-8')

    summary = f"""# 實驗結果快速摘要

## 基本組

四張 512² 輸入，UV 256²，Block Average + Nearest，不量化；理論樣本比 50%。

{basic_table}

前三張整體外觀接近原圖；高色差圖已失去 1px 紅綠條紋。不取樣控制中前三張完全相同，高色差圖最大單分量誤差 1。

## A：空間解析度

四圖 PSNR 均隨 UV 縮小而下降。Baboon 從 256² 的 42.462 降至 32² 的 27.535 dB；高色差圖由 17.818 降至 11.803 dB。64²→32² 僅少原 RGB 樣本量 0.78125 個百分點，仍需承擔額外色彩失真。

## B：量化精度

8-bit 仍有額外捨入；6-bit 較接近原圖，4-bit 可見色階，2-bit 明顯偏色。自然色地球在 2-bit 為 14.992 dB；中性 UV=128 量化至 170 可解釋部分整體偏色。理論打包量與實際檔案大小分開說明。

## C：放大方式

Bilinear 在 256² 時讓 Lena/Baboon/自然色地球達 50.037/47.082/50.061 dB；高色差圖反由 Nearest 的 17.818 降至 16.218 dB。平滑效果與忠實程度需分別判斷。

## D：取樣方式

四圖在 UV 256²、64² 均以 Block Average 有較低 MSE。1px 條紋的 Point Sampling 主要只留下紅色；Block Average 混成棕色，降低抽點相位偏置但仍丟失條紋。

## Demo 建議精選

- [圖八：Lena 基本十圖](selected_figures/fig_08.png)：說明灰階分量與彩色重建。
- [圖十五：Baboon 解析度比較](selected_figures/fig_15.png)：觀察 UV 64²／32² 的色差方塊。
- [圖十九：自然色地球量化 ROI](selected_figures/fig_19.png)：比較 8/6/4/2-bit 的色階與偏色。
- [圖二十一：插值 ROI](selected_figures/fig_21.png)：對照自然邊界與紅綠條紋的不同結果。
- [圖二十四：取樣 ROI](selected_figures/fig_24.png)：用高色差圖上半部說明抽點相位造成的混疊。

結論：減少顏色資料的效果取決於內容；本次前三張較適合基本次取樣，高頻條紋敏感。樣本密度、量化精度、放大及取樣方式各造成不同影響，不能用單一「越平滑越好」概括。
"""
    (OUT/'EXPERIMENT_SUMMARY.md').write_text(summary, encoding='utf-8')

    reflection = '透過本次實驗，可以看出 RGB 與 YUV 雖描述同一張影像，卻適合從不同角度分析資料。保留 Y 並減少 UV 樣本，能維持多數輪廓，但密集紅綠條紋仍會失去色彩細節。量化實驗也顯示，減少位元數不只使色階變粗，還可能讓中性色產生偏移。比較不同方法後，雙線性插值在自然影像較平順，對規律條紋卻未必準確；區塊平均也比直接抽點穩定。這些結果讓我理解，資料量與品質的取捨必須考慮影像內容，並搭配局部觀察和客觀指標判斷，不能只選擇看起來最清楚的方法。'
    (OUT/'REFLECTION_DRAFT.md').write_text('# 心得草稿（請自行修改）\n\n以下約 200 字，依本次結果整理，未虛構個人遭遇；請依自己的理解修改後使用。\n\n'+reflection+'\n', encoding='utf-8')
    print('已產生主報告、圖片索引、Demo 摘要及心得草稿。')


if __name__ == '__main__':
    main()
