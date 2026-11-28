# HW2：RGB / YUV 色差次取樣

Windows 本機 Python CLI 專案。依 `HW2_YUV_subsampling.ppt` 的完整正逆矩陣，以及 `Raw_Data_Format.pdf` 的 Sequential RAW／數值輸出格式實作。NumPy 自行計算轉換、取樣、插值及量化；Pillow 僅做一般圖檔 I/O、輸入裁切縮放與自製測試圖；Matplotlib 負責繪圖。

**第一次從 GitHub 下載，請先看 [使用須知（Windows CMD）](USAGE.md)**，包含安裝、放圖位置、執行、輸出位置及常見問題。老師的兩份 RAW 不包含在 GitHub；可先跑內附 PNG 確認環境正常。

## 安裝與快速執行（CMD）

先準備 Python 3.12 與 Git，或改用 GitHub Download ZIP 解壓後進入專案根目錄。安裝細節見使用須知。本次驗證環境為 Windows、Python 3.12.2。

```bat
git clone https://github.com/JayTangu/YUV.git
cd YUV
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py single --input data/extra/color_pattern.png --factor 2 --out outputs/single/color_pattern
start "" "outputs\single\color_pattern\overview.png"
```

使用 Download ZIP 時略過 `git clone`，用 `cd /d "解壓後的實際路徑"` 進入含 `main.py` 的資料夾。一般自己的圖放在 `data/extra/`，老師 RAW 放在 `data/required/`；`--out` 決定輸出位置，程式會自動建立資料夾。

不必啟用虛擬環境；以下既有 PowerShell 範例的 `.\.venv\Scripts\python.exe` 也可在 CMD 使用。要使用本次實際驗證的完整套件版本，請使用 Python 3.12，並將安裝參數改為 `-r requirements-lock.txt`。

若終端機中文顯示異常，可在 PowerShell 執行 `$env:PYTHONIOENCODING='utf-8'`，並使用支援 UTF-8 的終端機。所有 JSON、CSV 與文件都使用 UTF-8。繪圖使用 Agg，不需要桌面 GUI；快取存於 `.mplconfig/`。

## 輸入資料與 RAW 格式

本機驗收時已取得指定 `lena.raw`、`baboon.raw`，並保留原件與 `data/required/` 逐位元副本；沒有以合成圖或其他照片替代。**GitHub 不包含這兩份 RAW，下載專案後請自行取得並放入 `data/required/`。** 各檔 786432 bytes，512×512、無 header、unsigned 8-bit。

`Raw_Data_Format.pdf` 第 2 頁指定 **Sequential RGB**：先依 raster scan 存完整 R，再完整 G、最後完整 B；程式名稱是 **`rgb-planar`**。兩份 RAW 以此方式讀入後，均與作業 PPT 第 4 頁內嵌 PNG 逐像素一致。大小正確本身不足以判定排列。

| 檔案 | SHA-256（原件及副本一致） |
|---|---|
| lena.raw | `0d150995af5775e702006449c7ca56ea03bd615fc5e51097cde355a6cb095127` |
| baboon.raw | `8a7587978504bdbe7bedca36cde4356587d2a9250be49f05649c785652892b59` |

其餘支援格式：`rgb-interleaved` 是 RGBRGB…；`bgr-interleaved` 是 BGRBGR…。額外 RAW 必須明確指定，不會靠猜測自動判定；缺檔或長度不符會拒絕讀取，不補零、不截斷。

額外兩張影像：

| image_id | 內容與來源 |
|---|---|
| natural | [NASA Earth Observatory Blue Marble 2002](https://science.nasa.gov/resource/blue-marble-2002/)，天然地表、海洋與雲層的自然色衛星合成影像，並非單次曝光照片。原始下載檔保留為 `data/extra/nasa_blue_marble_original.jpg`（1024²），中心等比例裁切、LANCZOS 縮成 `natural.png`（512²）。依 [NASA 教育／資訊用途指引](https://www.nasa.gov/nasa-brand-center/images-and-media/) 記錄來源；不表示 NASA 審核本實驗。 |
| color_pattern | `tools/prepare_extra.py` 自製，包含 1/2/4/8 px 近似等亮度紅綠條紋、漸層與彩色文字；允許本作業及教學使用。 |

老師圖檔限課堂使用，未宣稱取得再散布權。來源、授權、處理方式見 `data/manifest.json`。一般 PNG/JPEG 先套用 EXIF 方向、轉 RGB、等比例中心裁切再縮到 512²，後續每組都使用同一張前處理後原圖。

額外圖已包含在專案；如需從保留的 NASA 原件重建兩張額外圖：

```powershell
.\.venv\Scripts\python.exe tools/prepare_extra.py
```

若 NASA 原件遺失，可從 manifest 的 `download_url` 下載，或提供有來源及授權的自然影像並更新 manifest；程式不會自動製造替代照片。新增輸入時，manifest `images` 各項填入 `id`、`path`、`width`、`height`、`raw_layout`、`source`、`license`；path **相對於 manifest 所在目錄**。正式 batch 固定 512²。提供 `sha256` 時會核對雜湊。

## 操作各組實驗

查看說明：

```powershell
.\.venv\Scripts\python.exe main.py --help
.\.venv\Scripts\python.exe main.py single --help
.\.venv\Scripts\python.exe main.py batch --help
```

單張基本組，U/V 512² → 256² → 512²：

```powershell
.\.venv\Scripts\python.exe main.py single --input data/required/lena.raw --raw-layout rgb-planar --factor 2 --out outputs/single/lena
```

各組共用原圖、矩陣與 Y；每組均從原始 RGB 重新計算，不串接上一組重建影像。CLI 省略 `--bits` 才是完全不量化；`--bits 8` 仍會進行 256 級量化。

| 組別 | 參數／操作 | 觀察目的 |
|---|---|---|
| 控制組 | `--factor 1`，省略 bits | 單獨確認正逆轉換誤差 |
| 基本組 | `--factor 2 --down average --up nearest` | 老師指定 UV 降至 256² |
| A | factor 1、2、4、8、16，無量化 | UV 空間取樣密度降低 |
| B | factor 2，無量化對照及 bits 8、6、4、2 | UV 數值精度降低 |
| C | factor 2、8，各比較 nearest、bilinear | 放大方式對結果的影響 |
| D（選做） | factor 2、8，average 對照 point | 區塊平均與直接抽點的 aliasing |

單張延伸實驗範例：

```powershell
# A：強次取樣
.\.venv\Scripts\python.exe main.py single --input data/required/baboon.raw --raw-layout rgb-planar --factor 16 --out outputs/single/baboon_factor16
# B：固定 factor=2，四級 UV 量化
.\.venv\Scripts\python.exe main.py single --input data/extra/color_pattern.png --factor 2 --bits 2 --out outputs/single/pattern_bits2
# C：區塊中心對齊的雙線性插值
.\.venv\Scripts\python.exe main.py single --input data/required/lena.raw --raw-layout rgb-planar --factor 8 --up bilinear --out outputs/single/lena_bilinear8
# D：不先平均，直接抽每塊左上角
.\.venv\Scripts\python.exe main.py single --input data/extra/color_pattern.png --factor 8 --down point --out outputs/single/pattern_point8
```

批次完成基本、控制、A/B/C 與圖表：

```powershell
.\.venv\Scripts\python.exe main.py batch --manifest data/manifest.json --suite all --roi 192 192 128 128 --out outputs
.\.venv\Scripts\python.exe tools/verify_outputs.py --out outputs
.\.venv\Scripts\python.exe tools/export_tables.py --out outputs --report report/results.md
```

`basic` 共四張×1 組＝4 次實驗；`all` 共四張×13 組＝52 次，包含 C 的 nearest 對照，便於直接查找。`all-with-point` 再加選做 D，四張×17 組＝68 次。D 未列入本次必要驗收範圍，但可用此指令重現。

`--roi X Y W H` 可指定共同觀察區，以前處理後原圖左上為 (0,0)。本次所有組在執行前固定為 (192,192,128,128)，未看完結果再挑區域；ROI 會寫入 metadata 並輸出 `roi.png`。不提供 ROI 則不輸出該比較圖。

批次會先檢查所有 manifest 輸入；有缺檔、錯誤排列或雜湊錯誤時，列出全部輸入錯誤，仍可處理有效項目，最後 exit code=1，`batch_status.json` 記錄不完整。重新執行覆寫同組檔案與本次 CSV，不刪除輸入。CSV 只包含本次所選 suite；之前其他 suite 的實驗資料夾可能仍存在，應以 CSV 與 batch_status 為準。

## 每次輸出內容

| 檔案 | 基本組尺寸／格式 |
|---|---|
| `01_original.png` | 512×512 RGB |
| `02_R.png`、`03_G.png`、`04_B.png` | 512×512 灰階 |
| `05_Y.png`、`06_U.png`、`07_V.png` | 512×512 灰階，固定值域 0..255 |
| `08_U_sub.png`、`09_V_sub.png` | **256×256** 灰階，不先放大儲存 |
| `10_reconstructed.png` | 512×512 RGB |
| `overview.png` | 另計的 2×5 十圖總覽，標示參數與實際尺寸 |
| `U_up.png`、`V_up.png` | 512×512 放大色差 |
| `diff.png` | 平均三通道絕對誤差，512²、固定 0..255；沒有放大誤差值 |
| `comparison.png`、`roi.png` | 原圖／重建／差異並排；ROI 圖依參數選用 |
| `R.raw`、`G.raw`、`B.raw`、`Y.raw` | 單通道 unsigned 8-bit、無 header、各 262144 bytes |
| `reconstructed.raw` | **Sequential RGB**、786432 bytes |
| `U.txt`、`V.txt` | 原始 float 色差，raster scan、每行一值、三位小數，各 262144 行 |
| `U_sub.txt`、`V_sub.txt` | 實際送入放大的小色差，每行一值、三位小數；基本組各 65536 行 |
| `metadata.json` | 來源、雜湊、尺寸、排列、參數、ROI、指標、版本、台北時區執行時間 |

延伸組的小圖尺寸隨 factor 改變；量化組 `08/09` 與 `U_sub/V_sub.txt` 是量化後結果，另存 `U_sub_unquantized.png`、`V_sub_unquantized.png`。浮點文字與灰階 RAW 僅供輸出，不回讀作為 pipeline 運算資料。PDF 提到的 I/Q 屬其他色彩空間，本作業不額外實作。

基本輸出在 `outputs/basic/{image_id}/`；控制組在 `baseline/`；A/B/C 分別在 `sampling/{id}/{factor}/`、`quantization/{id}/{bits}/`、`interpolation/{id}/{factor}/{method}/`。曲線與組間比較在 `outputs/comparisons/`，數據為 `outputs/metrics.csv`。完整 52 組包含多份全尺寸文字與 RAW，執行時間與磁碟用量高於僅輸出 PNG。

## 核心公式與數值約定

```text
Y =  0.299 R + 0.587 G + 0.114 B
U = -0.169 R - 0.331 G + 0.500 B + 128
V =  0.500 R - 0.419 G - 0.081 B + 128

u = U_up - 128; v = V_up - 128
R' = Y - 0.00093 u + 1.401687 v
G' = Y - 0.3437  u - 0.71417  v
B' = Y + 1.77216 u + 0.00099  v
```

所有中間計算為 float64；正轉換後 Y/U/V 依講義 clip 到 0..255，最後 RGB 採 `rint → clip → uint8`。不混用 OpenCV、limited-range 係數或 YCrCb 通道順序。

平均取樣將不重疊 k×k 色差區塊取平均；nearest 將小圖複製為 k×k 區塊。bilinear 用來源座標 `(d+0.5)/k-0.5`，邊緣 clamp，再對四點加權。Y 完整旁通，不做取樣或量化。量化順序為 UV 取樣 → 均勻量化 → 放大，步長 `255/(2**bits-1)`；128 在低 bits 下可能不在量化格點，因此中性色也可能偏色。

MSE、MAE 與 PSNR 以原始 uint8 RGB 和最終 uint8 重建 RGB 計算；PSNR=`10 log10(255²/MSE)`。完全相同時 CSV 為 `inf`，JSON 為 `null` 並帶 `perfect_match=true`。UV MAE 比較原始與放大後的同尺寸 float 通道。

`sample_count = H*W + 2*(H//k)*(W//k)`，基本組樣本比例 50%。`estimated_bits = 8*H*W + 2*b*(H//k)*(W//k)`，無量化時以 b=8 理論估算。這些是**理論樣本量／理想位元打包量**，本程式沒有編碼與 bit packing，不能稱作實測 PNG 或記憶體壓縮率。

## 程式架構、測試與報告

根目錄 `YUV` 即實作計畫所示的專案根目錄，未再多包一層同名資料夾。

```text
main.py → experiments.py → image_io.py → pipeline.py
                                         ├─ color.py
                                         ├─ sampling.py
                                         ├─ quantization.py
                                         └─ metrics.py
         experiments.py → visualize.py → PNG / RAW / TXT / CSV / JSON
```

核心函式不讀檔、不繪圖、不修改輸入。`src/` 分層；`tests/` 驗證公式、RAW 排列、插值座標、量化級數、指標、Y 不變、輸出完整性、重跑及缺檔處理。`tools/verify_outputs.py` 對本次 CSV 每組重算，再檢查十圖每一像素、RAW、全部文字值、尺寸、雜湊與指標，也解碼所有輸出 PNG。

本次最終測試為 **43 項全過**；52 次實驗的 520 張指定 PNG 與 RAW／數值文字內容核對通過，共解碼驗證 899 張輸出 PNG（含總覽、比較、來源核對圖）。實際驗收結果見 `outputs/verification.json`；由 CSV 自動產生的實測表格見 `report/results.md`；實作進度、現象與限制見 `report/experiment_notes.md`；書面報告章節見 `report/report_outline.md`。最終繳交仍須依課堂要求整理為 Word 或 PDF，個人心得請自行依操作經驗填寫。

Demo 建議依序開啟 Lena 基本十圖、Baboon factor 2/8/16 比較、高色差圖無量化與 2-bit 比較、factor=2/8 的 nearest/bilinear 對照，再查看 CSV 與 RAW／文字匯出。CLI 可直接現場執行，沒有 GUI、伺服器或資料庫。

## 追加的結果測試報告（含實驗 D）

後續依書面報告需求，在獨立的 `report_results/` 重新執行基本、控制及 A/B/C/D 共 68 次，保留原 `outputs/` 與核心演算法。包含四張影像各組完整十圖、MSE/PSNR 與理論樣本量曲線，以及圖八至圖二十六的精選比較圖。

- [參、結果測試（精簡版，建議用於正文）](report_results/REPORT_RESULTS_SHORT.md)：保留四張基本十圖與 A～D 重點，減為 8 張圖、2 個數據表。
- [參、結果測試（完整版）](report_results/REPORT_RESULTS.md)：完整數據與討論，供查證或作為附錄。
- [Demo 摘要](report_results/EXPERIMENT_SUMMARY.md)、[圖片索引](report_results/FIGURE_INDEX.md)、[測試紀錄](report_results/TEST_LOG.md)、[心得草稿](report_results/REFLECTION_DRAFT.md)。
- [完整使用與重現說明](report_results/README.md)，新一輪驗收結果見 `report_results/verification.json` 與 `report_results/report_audit.json`。

上文 52 次、899 張 PNG 為初次 A/B/C 實作驗收紀錄；追加 D 的本輪資料請以 `report_results/` 為準。

## GitHub 收錄範圍

`.gitignore` 保留程式、測試、安裝清單、manifest、一般輸入 PNG/JPEG、報告 Markdown、CSV 與精選報告圖；忽略虛擬環境、快取、`outputs/`、完整逐組實驗輸出、RAW、課程原始講義及 IrfanView 安裝程式。精選圖片約 27 MiB，報告在 GitHub 上仍能顯示嵌入圖片；忽略規則不會刪除本機檔案。

從 GitHub 下載後，請將老師提供的 `lena.raw`、`baboon.raw` 放回 `data/required/`，再依前述指令執行。需要查閱原始講義時，另在本機放回 `HW2_YUV_subsampling.ppt` 與 `Raw_Data_Format.pdf`。完整實驗圖、執行紀錄及圖片索引中的來源連結，須執行 `report_results/README.md` 的重現步驟後才會存在；報告正文引用的精選圖已納入 Git 收錄範圍。
