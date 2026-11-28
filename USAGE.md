# 使用須知：Windows CMD

這份說明適合第一次從 GitHub 下載本專案的使用者。依序完成「安裝 → 下載 → 放圖 → 執行 → 看結果」即可。所有指令均在 Windows 的 **命令提示字元（CMD）** 執行，請逐行貼上，不要連同程式碼區塊的框線一起複製。

## 1. 先安裝什麼？

| 工具 | 用途 | 是否必要 |
|---|---|---|
| Python 3.12 | 執行專案、建立虛擬環境及安裝套件 | 必要；本專案在 Python 3.12.2 驗證 |
| Git for Windows | 使用 `git clone` 下載專案 | 選用；用 GitHub 的 Download ZIP 就不用安裝 Git |
| VS Code | 編輯程式、manifest 或閱讀文件 | 選用 |

Python 請依 [Python 3.12 官方 Windows 安裝說明](https://docs.python.org/3.12/using/windows.html) 安裝，並勾選將 Python 加入 PATH 的選項。Git 可由 [Git 官方 Windows 安裝頁](https://git-scm.com/install/windows) 取得。安裝完成後，重新開啟 CMD，再檢查：

```bat
python --version
git --version
```

`python --version` 應顯示 Python 3.12.x。使用 Download ZIP 的人可以略過 `git --version`。不需要額外安裝 NumPy 等套件的獨立安裝程式，下一步會用 pip 一次安裝，也不需要伺服器或資料庫。

## 2. 下載專案並安裝套件

先在 CMD 切到想存放專案的位置，再執行：

```bat
git clone https://github.com/JayTangu/YUV.git
cd YUV
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

若使用 GitHub 頁面的 **Code → Download ZIP**，請先解壓縮，再用 CMD 切到解壓後的資料夾；此時略過 `git clone` 與 `cd YUV`，從建立 `.venv` 開始。切換資料夾的寫法如下，請換成實際路徑：

```bat
cd /d "C:\你的存放位置\YUV-main"
```

看到 `main.py`、`requirements.txt`、`data` 的那一層就是專案根目錄。**本文後續指令都要在這一層執行。** 可用 `dir` 確認。

`requirements.txt` 會安裝 NumPy、Pillow、Matplotlib、pytest，分別用於陣列運算、圖片讀寫、繪圖與測試。初次下載專案及套件需要網路；圖片與套件備妥後，實驗可離線執行。

後續使用 `.venv\Scripts\python.exe`，不必另外啟用虛擬環境。每次重新開 CMD，只要切回專案根目錄即可，不用重裝套件。若要完全採用本專案保存的套件版本，可在 Python 3.12 環境將安裝參數改成 `-r requirements-lock.txt`。

## 3. 第一次使用：先跑內附圖片

GitHub 內已有 `data/extra/color_pattern.png`，可以先用它確認安裝成功，**不需要先取得老師的 RAW**：

```bat
.venv\Scripts\python.exe main.py single --input data/extra/color_pattern.png --factor 2 --out outputs/single/color_pattern
```

完成後，CMD 會顯示輸出位置、MSE 與 PSNR。先開啟十圖總覽：

```bat
start "" "outputs\single\color_pattern\overview.png"
```

或者開啟整個輸出資料夾：

```bat
start "" "outputs\single\color_pattern"
```

## 4. 自己的圖檔要放哪裡？

建議依下列位置放置；資料夾本身不會自動觸發處理，仍需指定 `--input`，批次處理則需填 manifest。

```text
YUV/
├── main.py
├── requirements.txt
├── data/
│   ├── required/
│   │   ├── lena.raw            老師指定資料，使用者自行提供
│   │   └── baboon.raw
│   ├── extra/
│   │   ├── natural.png         專案內附影像
│   │   ├── color_pattern.png   專案內附影像
│   │   └── my_photo.jpg        例如：自己準備的照片
│   └── manifest.json           既有四張圖的批次清單
└── outputs/                    執行後自動建立
```

**一般 PNG/JPG/JPEG：** 放在 `data/extra/`，再執行：

```bat
.venv\Scripts\python.exe main.py single --input data/extra/my_photo.jpg --out outputs/single/my_photo
```

程式會把一般圖片轉為 RGB，依比例中心裁切後縮放至 512 × 512；原始檔不會被修改。如果圖片邊緣有重要內容，請先自行準備適合的正方形圖片。路徑或檔名含空白時，請加雙引號，例如 `--input "data/extra/my photo.jpg"`。

**老師指定 RAW：** `lena.raw`、`baboon.raw` 沒有上傳至 GitHub，須自行取得原件並放入 `data/required/`。指定資料為 512 × 512、8-bit Sequential RGB、無 header，每個檔案應為 786432 bytes。讀取時指定 `rgb-planar`：

```bat
.venv\Scripts\python.exe main.py single --input data/required/lena.raw --raw-layout rgb-planar --out outputs/single/lena
```

一般使用者不必把圖轉成 RAW；用 PNG/JPEG 即可。其他來源的 RAW 須先確認排列，支援 `rgb-planar`、`rgb-interleaved`、`bgr-interleaved`，不能只看副檔名猜測。本 CLI 的 RAW 輸入固定 512²，不會自動推測尺寸或補齊資料。

## 5. 結果會存在哪裡？

輸出位置由 **`--out` 指定**，相對於目前 CMD 所在位置；照本文操作就是相對專案根目錄。程式會自動建立資料夾，請把輸出放在獨立的 `outputs/` 子資料夾，不要指定成包含原圖的資料夾。

例如 `--out outputs/single/my_photo` 會產生：

| 想看什麼 | 檔案位置 |
|---|---|
| 全部十張圖的總覽 | `outputs/single/my_photo/overview.png` |
| 原圖 | `outputs/single/my_photo/01_original.png` |
| 還原後的彩色圖 | `outputs/single/my_photo/10_reconstructed.png` |
| 原圖、重建、差異並排 | `outputs/single/my_photo/comparison.png` |
| 差異灰階圖 | `outputs/single/my_photo/diff.png` |
| R/G/B/Y/U/V 分量 | 同資料夾中的 `02_R.png` 至 `07_V.png` |
| 實際縮小的 U′、V′ | `08_U_sub.png`、`09_V_sub.png`，factor=2 時為 256² |
| 參數、來源及 MSE/PSNR | `metadata.json` |

另外也會輸出 UV 放大圖、灰階 RAW、Sequential RGB RAW 與色差數值文字。R/G/B/Y/U/V 等單通道圖使用灰階顯示，原圖與重建圖才是彩色。

**單張模式**的指標存於該組 `metadata.json`；**批次模式**才會另產生整批的 `metrics.csv`。同一個 `--out` 重跑會覆寫同名結果，若要保留比較，請給每組不同名稱。`outputs/` 已被 `.gitignore` 排除，結果留在本機，不會因一般 `git add` 被加入 Git。

## 6. 如何切換實驗？

以自己的照片為例，請先確認 `data/extra/my_photo.jpg` 存在：

```bat
REM 基本組：UV 256x256，不額外量化
.venv\Scripts\python.exe main.py single --input data/extra/my_photo.jpg --factor 2 --out outputs/single/my_photo_basic

REM A：降低 UV 解析度至 64x64
.venv\Scripts\python.exe main.py single --input data/extra/my_photo.jpg --factor 8 --out outputs/single/my_photo_factor8

REM B：固定 UV 256x256，量化為 4 bits
.venv\Scripts\python.exe main.py single --input data/extra/my_photo.jpg --factor 2 --bits 4 --out outputs/single/my_photo_bits4

REM C：改用 Bilinear 放大
.venv\Scripts\python.exe main.py single --input data/extra/my_photo.jpg --factor 2 --up bilinear --out outputs/single/my_photo_bilinear

REM D：改用左上角直接取樣
.venv\Scripts\python.exe main.py single --input data/extra/my_photo.jpg --factor 2 --down point --out outputs/single/my_photo_point
```

| 參數 | 可填值 | 預設 |
|---|---|---|
| `--factor` | 1、2、4、8、16 | 2；1 為未次取樣控制 |
| `--bits` | 2、4、6、8 | 省略才是不量化；8-bit 仍有量化 |
| `--down` | `average`、`point` | `average` |
| `--up` | `nearest`、`bilinear` | `nearest` |
| `--roi X Y W H` | 例如 `--roi 192 192 128 128` | 省略不產生局部比較圖 |

## 7. 一次跑多張圖

### 使用原本四張圖

先備妥兩份老師 RAW，並保留內附的兩張 PNG，再選一個指令執行：

```bat
REM 基本組：四張圖各一組
.venv\Scripts\python.exe main.py batch --manifest data/manifest.json --suite basic --out outputs/basic_run

REM 基本、控制及 A/B/C：共 52 次
.venv\Scripts\python.exe main.py batch --manifest data/manifest.json --suite all --out outputs/all_run

REM 基本、控制及 A/B/C/D：共 68 次
.venv\Scripts\python.exe main.py batch --manifest data/manifest.json --suite all-with-point --out outputs/all_with_point_run
```

例如最後一個指令的主要輸出為：

```text
outputs/all_with_point_run/
├── basic/{image_id}/                    基本十圖
├── baseline/{image_id}/                 未次取樣控制
├── sampling/{image_id}/{factor}/        A
├── quantization/{image_id}/{bits}/      B
├── interpolation/{image_id}/{factor}/{method}/  C
├── point/{image_id}/{factor}/{method}/  D
├── comparisons/                        曲線與部分綜合比較
├── metrics.csv                         本次所有實驗指標
└── batch_status.json                   完成狀態、輸入錯誤及組數
```

完整批次會儲存大量 PNG/RAW/文字，需預留數百 MB 以上空間。缺少 RAW 或其他清單輸入時，程式會列出錯誤，可繼續處理有效圖片，但結束碼為 1，不能視為完整四圖實驗。

### 批次處理自己的圖片

批次不會自動掃描 `data/extra/`，必須將要處理的檔案列入 manifest。可另建 `data/manifest_user.json`，避免改到原本正式四圖清單。以下以 `data/extra/my_photo.jpg` 為例，請把 source、license 換成真實來源及使用依據：

```json
{
  "images": [
    {
      "id": "my_photo",
      "path": "extra/my_photo.jpg",
      "width": 512,
      "height": 512,
      "raw_layout": null,
      "required": false,
      "source": "請填寫圖片來源",
      "license": "請填寫授權或使用依據"
    }
  ]
}
```

`path` 相對於 **manifest 所在目錄**；JSON 路徑使用 `/`。`id` 只使用英數字、底線或連字號，每張圖的 id 必須不同。要增加更多圖片，就在 images 陣列加入其他項目。

```bat
.venv\Scripts\python.exe main.py batch --manifest data/manifest_user.json --suite all-with-point --out outputs/my_batch
```

## 8. 測試、驗證及報告入口

程式測試：

```bat
.venv\Scripts\python.exe -m pytest -q
```

驗證剛才的批次輸出，例如：

```bat
.venv\Scripts\python.exe tools/verify_outputs.py --out outputs/all_with_point_run
```

此驗證工具讀取批次的 `metrics.csv` 和 `batch_status.json`，不能直接指向單張輸出資料夾。

想先看已完成的報告，可直接閱讀 [結果測試精簡版](report_results/REPORT_RESULTS_SHORT.md)。完整報告資料的重新產生方式見 [report_results/README.md](report_results/README.md)；一般單張或 batch 操作不會自動重新撰寫這些報告。

## 9. 常見問題

| 狀況 | 處理方式 |
|---|---|
| `python` 找不到，或開啟 Microsoft Store | 確認已安裝 Python 並加入 PATH，再重新開 CMD。若有安裝 Python Launcher，可用 `py -3.12 -m venv .venv` 建立環境。 |
| `git` 找不到 | 安裝 Git 並重新開 CMD，或改用 Download ZIP。 |
| 找不到 `main.py`／`requirements.txt` | 用 `cd /d "實際專案路徑"` 回到專案根目錄，再執行 `dir` 確認。 |
| 找不到 `.venv\Scripts\python.exe` | 在專案根目錄先執行 `python -m venv .venv`。 |
| `No module named numpy/PIL/matplotlib/pytest` | 執行 `.venv\Scripts\python.exe -m pip install -r requirements.txt`，並用同一個 `.venv` 執行程式。 |
| 圖檔不存在 | 確認 `--input` 的路徑及副檔名；檔名含空白時加雙引號。 |
| RAW 缺檔、長度或雜湊錯誤 | 請取得正確原檔放入 `data/required/`，不要用重新命名的 JPG 或其他 RAW 替代。未取得時仍可用內附 PNG 跑 single。 |
| 找不到 `metrics.csv` | 單張結果請看 `metadata.json`；CSV 由 batch 產生。 |
| CMD 中文顯示異常 | 可先執行下方 UTF-8 設定，再重跑指令。 |

```bat
chcp 65001
set PYTHONIOENCODING=utf-8
```

更多參數可查看：

```bat
.venv\Scripts\python.exe main.py --help
.venv\Scripts\python.exe main.py single --help
.venv\Scripts\python.exe main.py batch --help
```
