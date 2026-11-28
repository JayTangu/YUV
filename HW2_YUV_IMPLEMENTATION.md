# HW2 — YUV Chroma Subsampling 實作規格（Codex 開發指南）

## 0. 開發指令與需求優先順序

閱讀本文件後，先檢查現有專案與輸入資料，再依第 9 節分階段實作。不要自行擴大範圍或覆蓋使用者原始圖檔。先完成基本要求，再完成延伸實驗。程式應容易閱讀、可重現、可在 Demo 時操作。所有實驗數據必須由實際執行產生，不得捏造。若缺少老師指定 RAW，明確列出缺檔，仍可用合成影像測試程式，但不能宣稱正式實驗完成。

- **老師硬性要求**：以 `HW2_YUV_subsampling.ppt` 第 1–4 頁為準。
- **RAW 格式補充**：另完整依據 `Raw_Data_Format.pdf`（2 頁）。指定檔使用 Sequential RGB（本程式名稱 `rgb-planar`），binary、unsigned 8-bit、raster scan（由左至右、由上至下）。R/G/B/Y 另存單通道 binary RAW；U/V 存每行一值、三位小數的文字檔。本作業不涉及 PDF 所提 I/Q，不另擴充 YIQ。
- **本規格建議**：Python、CLI、可選 GUI、平均取樣、插值方法、量化位元與評估指標，是本文件設計的實作選擇，不是老師指定。
- 老師未指定語言、OS、前後端、GUI 或函式庫限制。預設 Windows 11 + VS Code + Python 3.11/3.12，亦可於 Linux 執行。若已有專案語言，先保留既有架構並依相同演算法實作。

## 1. 作業需求與評分

| 項目 | 比例 | 驗收內容 |
|---|---:|---|
| 基本要求 | 60% | 512×512 RGB→YUV；U,V 降至 256×256；放大回 512×512；還原 RGB；觀察差異；指定 RAW 兩張與額外至少兩張；每項基本實驗 10 張圖 |
| 提高完成度 | 20% | 降低 UV 取樣品質、減少 UV 量化級數或自訂實驗 |
| 書面報告 | 20% | 作業題目、實作方法、工作進度、結果測試、參考資料、心得報告 |

個人獨立完成；講義載明 12/21 (Mon.) 課堂 Q3 檢討後 Demo，無正式口頭報告；E-learning 上傳 Word 或 PDF。未明示程式碼繳交格式，請另依課堂公告確認。不得將本 MD 當成最終書面報告。

## 2. 軟體架構與技術選型

採本機單程序、分層設計，不需要網路、伺服器、資料庫、GPU 或訓練模型。

- Python + NumPy：矩陣計算與陣列處理。
- Pillow：讀寫 PNG/JPEG、輸入尺寸調整。
- Matplotlib：產生 10 圖總覽、比較圖、折線圖。
- argparse：CLI 參數；pytest：測試。可選 Tkinter GUI，必須重用相同 pipeline，GUI 不得包含另一套演算法。
- 核心 RGB/YUV 轉換、次取樣、量化、最近鄰與雙線性插值自行以 NumPy 實作，不直接呼叫整套色彩轉換或次取樣 API；此為便於 Demo 解釋的設計選擇。

```text
CLI / optional GUI
       ↓
Experiment runner → Image I/O → RGB array
       ↓
RGB to YUV → UV downsampling → optional UV quantization
       ↓                         (Y bypasses all operations)
UV upsampling → YUV to RGB
       ↓
Metrics + visualization → PNG / CSV / JSON
```

## 3. 目錄及檔案責任

```text
HW2_YUV/
├── README.md                 # 安裝、操作、RAW 格式、Demo
├── HW2_YUV_IMPLEMENTATION.md  # 本規格
├── requirements.txt           # numpy, Pillow, matplotlib, pytest
├── main.py                    # CLI 入口
├── .gitignore                 # .venv, __pycache__, 暫存檔
├── data/
│   ├── required/
│   │   ├── lena.raw           # 老師提供，不可自行替換
│   │   └── baboon.raw
│   ├── extra/
│   │   ├── natural.png        # 自備自然場景
│   │   └── color_pattern.png  # 自製高色差圖案
│   └── manifest.json          # path, width, height, raw_layout, source
├── src/
│   ├── __init__.py
│   ├── image_io.py            # RAW/PNG/JPEG 讀取、檢查、PNG 儲存
│   ├── color.py               # RGB↔YUV
│   ├── sampling.py            # downsample / upsample
│   ├── quantization.py        # UV 均勻量化
│   ├── metrics.py             # MSE, PSNR, MAE, UV sample ratio
│   ├── visualize.py           # 十圖、差異圖、比較圖、曲線
│   ├── pipeline.py            # 單次實驗，純處理邏輯
│   └── experiments.py         # 批次實驗及輸出
├── tests/
│   ├── test_io.py
│   ├── test_color.py
│   ├── test_sampling.py
│   ├── test_quantization.py
│   ├── test_metrics.py
│   └── test_pipeline.py
├── outputs/
│   ├── basic/{image_id}/
│   ├── baseline/{image_id}/
│   ├── sampling/{image_id}/{factor}/
│   ├── quantization/{image_id}/{bits}/
│   ├── interpolation/{image_id}/{method}/
│   ├── metrics.csv
│   └── comparisons/
└── report/
    ├── report_outline.md
    └── experiment_notes.md
```

模組不依賴 GUI；核心函式不讀檔、不繪圖、不修改輸入陣列。路徑以 pathlib 處理，不硬編碼 Windows 使用者目錄。使用 `if __name__ == '__main__':` 作為入口。

## 4. 輸入格式與資料契約

### 4.1 RAW

依 `Raw_Data_Format.pdf`：8-bit RGB、無 header，512×512×3 = 786432 bytes；本作業指定 Sequential，即 `rgb-planar`。RAW 不帶尺寸或 channel 排列資訊；檔案大小正確也不能證明 layout 正確。支援：

- `rgb-interleaved`: R0 G0 B0 R1 G1 B1...，reshape(H,W,3)。
- `rgb-planar`: 全部 R、全部 G、全部 B，reshape(3,H,W).transpose(1,2,0)。
- 若老師資料確認 BGR，另支援 `bgr-interleaved` 並交換 channel。
- `manifest.json` 逐檔指定 layout；兩份老師檔案固定 `rgb-planar`，依 PDF 並以候選預覽核對。使用者額外 RAW 仍須明確指定排列，不自動猜測。
- 檔案長度不符、缺檔、無效尺寸時報出清楚錯誤，不得補零或截斷。

額外兩圖：自然場景（漸層、細節）與高色差圖案（彩色文字、1/2/4/8 像素條紋）；可自行製作後者。可用近似等亮度的紅綠條紋（如 RGB(255,0,0) 與 RGB(0,130,0)），凸顯色差而非亮度損失。普通圖若非 512×512，先以等比例中心裁切再 resize，記錄操作；將處理後圖作為所有實驗共同原圖。不改原始檔。記錄影像來源與授權。

### 4.2 資料型態

RGB input/output: uint8 (H,W,3)，RGB 順序。Y/U/V: float64 (H,W)，值域 0..255；避免 uint8 負數溢位及加總溢位。基本實驗固定 H=W=512。所有計算以 float64，只有輸出 PNG/最終 RGB 才 round + clip + uint8；轉換後 U/V 可能達 255.5，依講義值域 clip 到 255，Y 同樣限制值域。不要逐圖 min-max normalize UV，會破壞不同實驗的可比性；顯示時使用固定 0..255 灰階。

## 5. 核心演算法（依 HW2 第 3 頁原公式）

### 5.1 RGB → YUV

```text
Y =  0.299 R + 0.587 G + 0.114 B
U = -0.169 R - 0.331 G + 0.500 B + 128
V =  0.500 R - 0.419 G - 0.081 B + 128
```

注意這是老師稱為 YUV 的帶 128 偏移的數位色差定義（類似 full-range YCbCr），不能混用其他 YUV 係數、limited-range BT.601 或 OpenCV 的 YCrCb 順序。Y 是亮度訊號，U/V 是色差。黑、白、灰的 U/V 均約 128。

### 5.2 UV 次取樣（基本：4:2:0 等效取樣密度）

Y 不變。U,V 各自從 512×512 降成 256×256。預設每個不重疊 2×2 block 取平均：

```text
U_small[i,j] = (U[2i,2j] + U[2i+1,2j] + U[2i,2j+1] + U[2i+1,2j+1])/4
V_small 同理
```

一般化 factor k：`channel.reshape(H//k,k,W//k,k).mean(axis=(1,3))`。要求尺寸可整除；否則報錯。factor=1 表示不次取樣。另支援 `point`（每塊左上角直接取值）供選做比較；不是基本預設。平均有簡單低通效果，可減輕 aliasing；本作業不要求實作特定影片編碼標準的 chroma siting。

### 5.3 UV 放大

預設 nearest：每個小圖像素複製為 k×k block，`np.repeat` 兩軸；k=2 得 512×512。另實作 bilinear：以 block 中心對齊，來源座標 `s=(d+0.5)/k-0.5`，clamp 到合法索引後，取相鄰四點以距離加權。factor=1 原樣返回。U/V 一致使用同一方法。切勿放大 Y 或對 RGB 全圖縮小再放大。

### 5.4 YUV → RGB（講義完整逆矩陣）

```text
u = U_up - 128
v = V_up - 128
R' = Y - 0.00093*u + 1.401687*v
G' = Y - 0.3437*u  - 0.71417*v
B' = Y + 1.77216*u + 0.00099*v
```

保留講義小係數，不改成網路常見簡化版。合併 R'G'B'，`np.clip(np.rint(rgb),0,255).astype(np.uint8)`。不得期待無次取樣時完全 bit-exact（矩陣係數近似及 clip/round 會有誤差）。

### 5.5 量化（延伸實驗）

只處理 U_small/V_small，先取樣再量化、再放大。b bits，L=2**b，step=255/(L-1)。`q = round(clip(c,0,255)/step)*step`，輸出仍為 float，b=8 是 256 級量化；`bits=None` 才是完全不量化的控制組。量化為等間距含兩端點；128 不一定是低位元量化格點，可能導致中性色偏，報告應說明。不可將每個 U/V 數值直接轉成 0..L-1 而不還原。

## 6. 函式介面

```python
load_image(path, *, width=512, height=512, raw_layout=None) -> ndarray
save_image(path, image) -> None
rgb_to_yuv(rgb) -> tuple[ndarray, ndarray, ndarray]
yuv_to_rgb(y, u, v) -> ndarray
downsample(channel, factor, method='average') -> ndarray
upsample(channel, factor, method='nearest') -> ndarray
quantize(channel, bits) -> ndarray
calculate_metrics(original, reconstructed) -> dict
run_pipeline(rgb, *, factor=2, down_method='average', up_method='nearest', bits=None) -> ExperimentResult
save_experiment(result, output_dir) -> None
```

`ExperimentResult` dataclass 包含 original, r,g,b, y,u,v, u_small,v_small, u_quantized,v_quantized（若有）, u_up,v_up, reconstructed, params, metrics。`run_pipeline` 驗證參數與 shape；所有實驗從同一原圖重新計算，不能使用上一個實驗的重建圖當輸入。

## 7. 實驗設計（控制變因）

每張指定及額外影像都跑基本組與下列 A/B/C 延伸實驗；D 選做。不同實驗應保持原圖、公式及其他參數一致，只改欲觀察變因。

| 組別 | factor | UV 解析度 | UV 量化 | 放大方式 | 目的 |
|---|---:|---|---|---|---|
| 控制 | 1 | 512×512 | 無 | nearest | 確認色彩轉換本身誤差 |
| 基本 | 2 | 256×256 | 無 | nearest | 完成老師要求 |
| A | 4,8,16 | 128²,64²,32² | 無 | nearest | 觀察色彩空間解析度降低 |
| B | 2 | 256² | 8,6,4,2 bits（256,64,16,4 級） | nearest | 觀察色差數值精度降低 |
| C | 2,8 | 256²,64² | 無 | nearest vs bilinear | 比較放大方式（對應 A/基本控制） |
| D 選做 | 2,8 | 256²,64² | 無 | nearest | average vs point；觀察 aliasing |

A 的曲線包含 factor=1,2,4,8,16；B 的曲線包含不量化基準；C 在相同 factor 下比較。B 固定 factor=2，不混入不同尺寸造成的影響。可選擇只用兩張代表圖跑 D，並明示範圍。

預期觀察（假設，須用實際結果確認）：
- 自然場景或 Lena 平滑區域可能差異較小；Baboon 細紋及高色差條紋可能更易失真。
- 次取樣越強，可能出現色彩滲漏、色彩邊界模糊或色塊；Y 未變不等於輸出 RGB 的重新計算亮度必然完全相同（clip/round）。
- 量化級數降低可能造成色階斷裂、色偏，不一定與解析度下降的現象相同。
- Bilinear 可能減少塊狀邊界，但可能使色差邊界更平滑；不能事先保證 PSNR 較高。

## 8. 輸出及評估

### 8.1 每次實驗的 10 張圖

每個基本實驗輸出以下獨立 PNG，並做一張 2×5 總覽（總覽不算在十張內）：

| 檔名 | 尺寸 | 顯示方式 |
|---|---|---|
| 01_original.png | 512×512 | RGB |
| 02_R.png | 512×512 | 單通道灰階 |
| 03_G.png | 512×512 | 單通道灰階 |
| 04_B.png | 512×512 | 單通道灰階 |
| 05_Y.png | 512×512 | 灰階 |
| 06_U.png | 512×512 | 灰階 |
| 07_V.png | 512×512 | 灰階 |
| 08_U_sub.png | 256×256 | 灰階，實際小尺寸 |
| 09_V_sub.png | 256×256 | 灰階，實際小尺寸 |
| 10_reconstructed.png | 512×512 | RGB |

U′/V′ 以次取樣後的小尺寸保存；額外輸出 `U_up.png`, `V_up.png`，避免混淆。量化實驗的 U_sub/V_sub 顯示實際送入放大的量化結果，另存未量化小圖。延伸組也使用相同十圖邏輯，標題標明實際尺寸及參數。圖上固定灰階範圍、顯示標籤，不使用 JPEG 儲存結果。Matplotlib 使用 Agg，儲存後關閉 figure，無 GUI 也可跑批次。

### 8.1.1 RAW 與數值輸出（補入 Raw_Data_Format）

每次實驗另存 `R.raw`、`G.raw`、`B.raw`、`Y.raw`（H×W bytes，無 header、raster scan、round/clip 成 uint8）；`reconstructed.raw` 以 Sequential RGB 存取（3×H×W bytes）。`U.txt`、`V.txt` 保存原始浮點色差，`U_sub.txt`、`V_sub.txt` 保存實際送入放大的小圖，每行一值、固定三位小數。文字與 RAW 僅為輸出，不回讀作為運算輸入，避免三位小數或 8-bit 捨入影響實驗。

### 8.2 差異與客觀指標（額外設計）

- `diff.png`: 每像素三通道絕對誤差取平均的灰階圖；固定 0..255 色階；另可提供固定放大倍率的差異圖並標明倍率。
- 原圖/還原/差異並排；相同 ROI 的放大比較，座標由使用者選定並記錄，不針對結果任意挑選。
- MSE = mean((original.astype(float64)-reconstructed.astype(float64))²)，全部 RGB 分量。
- PSNR = 10 log10(255²/MSE)，MSE=0 時為 infinity；JSON 中用 null 並加 `perfect_match=true`，CSV 可寫 inf。
- MAE = mean(abs(original-reconstructed))，先轉 float64。
- 可加 UV MAE（原始 UV 與放大後 UV 比），不能拿不同尺寸直接相減。
- 所有比較用原圖 uint8 與最終重建 uint8，不用顯示用正規化圖。

### 8.3 理論樣本量（不是實際壓縮檔案大小）

512×512 = 262144 pixels。RGB 8-bit 三通道共 786432 bytes。基本 UV 每個 65536 samples，總樣本 393216，若每樣本 8-bit 則理論 393216 bytes，為 RGB 的 50%，省 50%。

| factor | 每個 UV 尺寸 | YUV 總樣本數 | 相對原 RGB 樣本數 |
|---:|---|---:|---:|
| 1 | 512×512 | 786432 | 100% |
| 2 | 256×256 | 393216 | 50% |
| 4 | 128×128 | 294912 | 37.5% |
| 8 | 64×64 | 270336 | 34.375% |
| 16 | 32×32 | 264192 | 33.59375% |

一般公式：`samples = H*W + 2*(H//k)*(W//k)`。若以 Y 8-bit、UV b-bit 理想位元打包，`bits = 8*H*W + 2*b*(H//k)*(W//k)`。本程式用 float64 計算、PNG 儲存，沒有實際 bit packing/編碼，不得將上述理論比例稱為實測檔案壓縮率。

### 8.4 結果紀錄

每次輸出 `metadata.json`（來源、尺寸、layout、factor、down/up 方法、bits、metrics、ROI、程式版本或執行時間），以及整批 `metrics.csv`。CSV 欄位：image_id, experiment, factor, uv_h, uv_w, down_method, up_method, bits, mse, psnr_db, mae, uv_mae_u, uv_mae_v, sample_count, sample_ratio, estimated_bits。重跑同一組應覆寫該組輸出而非混入舊數據；不刪除輸入資料。曲線與報告表格從 CSV 實際讀取生成。

## 9. 實作流程與命令

1. 完整閱讀 PPT 與 Raw_Data_Format.pdf，修訂本計畫；建立目錄、requirements、README、manifest；保留根目錄原件並複製指定 RAW 到 data/required，以 SHA-256 驗證副本，依 PDF 使用 planar 並產生候選預覽。額外影像記錄來源及授權，缺檔明列，不代換老師資料。
2. 實作 I/O 與 RGB↔YUV，先跑常數色及 factor=1 round-trip 測試。
3. 實作平均次取樣、nearest 放大、pipeline，確認 shape 與 Y 不變。
4. 實作 10 圖、總覽、差異、metrics，以及 PDF 指定 RAW/三位小數文字輸出；先跑單張，再跑四張基本組，逐一驗證輸出尺寸及數值內容。
5. 實作 UV quantization、bilinear；依 A/B/C 批次跑並匯出曲線、比較圖。
6. 執行測試、檢查輸出、填寫真實進度及觀察；若缺原始檔，在 README 註記未完成的正式實驗。
7. 若需要 GUI，再做最小本機 Tkinter 介面：選檔、RAW layout、factor、bits、down/up 方法、執行、顯示十圖與指標、開啟輸出資料夾。GUI 非必要，不能拖延基本功能。

Windows PowerShell 建議命令（CLI 規格，Codex 需實作，不代表已存在）：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
python main.py single --input data/required/lena.raw --raw-layout rgb-planar --factor 2 --out outputs/basic/lena
python main.py batch --manifest data/manifest.json --suite basic --out outputs
python main.py batch --manifest data/manifest.json --suite all --out outputs
```

`single` 支援 `--factor {1,2,4,8,16}`, `--bits {2,4,6,8}`（省略即不量化）, `--down {average,point}`, `--up {nearest,bilinear}`。`batch` suite basic / all；讀取 manifest，列出所有缺失或無效輸入，回傳非零 exit code；可先執行有效資料但應明示不完整。`--help` 必須有清楚範例。若 PowerShell 不允許啟用 venv，可直接使用 `.\.venv\Scripts\python.exe`。

## 10. 測試與驗收條件

| 測試 | 預期 |
|---|---|
| 黑/白/灰 | U,V 約128；Y 分別接近0/255/灰階值 |
| 紅色 (255,0,0) | Y=76.245，U=84.905，V=255（clip 前255.5） |
| 2×2 [[10,20],[30,40]] | 平均取樣=25；nearest 放大為四個25 |
| 固定通道 | 任意 factor 與插值均保持常數 |
| 兩塊不同顏色 | nearest 為階梯，bilinear 在交界產生中間值 |
| factor=1、bits=None | 無取樣/量化；round-trip 每分量誤差容許最多 2（講義係數近似） |
| factor=2 | Y 512²、UV small 256²、UV up 512²、RGB 512×512×3 |
| Y 保持 | pipeline 中 Y 不經任何取樣/量化，與 RGB→YUV 時完全一致 |
| b=2 | 量化輸出最多 4 種值且在 0..255 |
| identical metrics | MSE=MAE=0，PSNR=inf |
| RAW 測試 | 以合成小圖驗證 planar/interleaved；錯誤長度、缺檔須明確拒絕 |
| 完整輸出 | 四張圖各十張獨立 PNG + overview；UV 小圖實際尺寸正確 |

最終驗收 checklist：
- [x] 指定 lena.raw / baboon.raw 真實資料已取得且 layout 確認（PDF Sequential；兩份 RAW 均與 PPT 內嵌 PNG 逐像素一致）。
- [x] 至少兩張額外影像來源記錄完成（NASA 自然色衛星合成影像、自製條紋圖）。
- [x] 四張基本圖各 10 張，另有 UV 放大圖、差異圖及 PDF 要求之 RAW/文字。
- [x] A/B/C 組參數可重現，52 次實驗之 CSV/JSON/比較圖均由實際執行生成。
- [x] 測試與完整輸出驗證通過；色差低位元量化偏色與條紋失真已於 report/experiment_notes.md 說明。
- [x] README 可讓助教重新執行；Demo 流程與報告資料準備好。最終 Word/PDF 與個人心得由使用者整理。

## 11. Demo 與報告安排

Demo 建議：先以 Lena 跑基本組，說明十圖與 Y 不變；再換 Baboon 或高色差圖，展示 factor=2→8→16；接著固定 factor=2 切換 8/4/2 bits；最後對照 nearest/bilinear、PSNR 與差異圖。先準備已生成結果，以防現場操作失誤。

報告章節：1. 作業題目與目的；2. 實作方法（RGB/YUV 矩陣、取樣、插值、量化、架構）；3. 工作進度（實際日期/工作/問題/解法）；4. 結果測試（四張基本十圖、A/B/C 參數表、曲線、ROI、現象及限制）；5. 參考資料；6. 個人心得。不要以預期現象假裝實際結果；心得由使用者依操作經驗撰寫。

## 12. 講義關聯與範圍界線

- HW2_YUV_subsampling.ppt：第 1 頁驗收和繳交；第 2 頁評分及要求；第 3 頁正逆矩陣（本文件已照錄）；第 4 頁 Lena/Baboon 原圖預覽。優先遵循。
- Raw_Data_Format.pdf：第 1 頁 RAW 無 header、raster scan；第 2 頁 Interlace/Sequential 定義、作業指定 512×512 Sequential RGB、binary unsigned bytes，以及 R/G/B/Y 灰階 RAW、U/V 三位小數逐行文字輸出。與本作業無關的 I/Q 不實作。
- Unit4_Gon_345.ppt：空間域影像差值、平均遮罩與低通平滑概念，可支持差異分析與 block average 的說明。直方圖等化、DFT/DCT 等非本作業必要功能。
- Unit5_Gon_6.ppt：Color Image Processing，RGB↔YUV 用於影像壓縮編碼；RGB 分量與色彩空間分離概念。本作業不需實作 HSI、CMY、直方圖等化或 segmentation。
- Unit6_seam_carving.pdf：第 5–6 頁 scaling/cropping、第 11–12 頁梯度能量與第 19 頁 seam calculation。可作為縮放與細節概念參考，但 seam carving 會改變內容幾何位置，不能替代規則 UV 次取樣；不需實作 seam carving。

以上選定的實驗與評估方法為開發建議；不得將其列為老師硬性規定。2026-11-28 已確認根目錄實際存在 lena.raw、baboon.raw，均為 786432 bytes；依 PDF 使用 rgb-planar，候選預覽符合 Lena/Baboon 內容。實作與執行進度另記 report/experiment_notes.md；不得僅憑計畫宣稱驗收通過。
