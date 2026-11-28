# 實驗與測試紀錄

本紀錄對應本輪 `report_results/`，先前 `outputs/` 與 `report/` 保留。執行日期為 2026-11-28（Asia/Taipei）；各組精確時間見 metadata，整輪起迄見 [batch_status.json](batch_status.json)。環境為 Windows PowerShell、Python 3.12.2，套件使用專案既有 `.venv`，版本見 [requirements-lock.txt](../requirements-lock.txt)。

## 1. 閱讀與條件核對

已閱讀 README、完整 HW2_YUV_IMPLEMENTATION、main.py、src 全部模組、tools 原有三個工具、tests 七個測試檔、manifest、原有 metrics/metadata、驗收結果與 report 文件。既有算法支援本次全部條件，沒有重構或修改核心。新建工具限實驗編排、驗收、圖表及報告。

| 檢查項目 | 核對結果與影響 |
|---|---|
| 正逆矩陣 | src/color.py 與作業規格一致，保留逆矩陣小係數，正轉換後 clip 0～255。 |
| RAW | lena.raw / baboon.raw 均在，786432 bytes，rgb-planar Sequential；本輪讀取 required 副本並驗證既有 SHA-256。 |
| RGB 輸入 | uint8，512×512×3，RGB 順序；一般 PNG 使用既有共同前處理。 |
| Y | float64，所有組直接旁通；每組以原始 RGB 的獨立亮度式逐值核對完全不變。另驗 Y.raw 的捨入值。 |
| UV | Block Average 或每塊左上角 Point；先取樣、可選量化，再放大。 |
| 放大 | Nearest 複製、Bilinear 區塊中心對齊；未使用 Pillow 的 UV 插值替代。 |
| 量化 | bits=None 不量化，8/6/4/2 bits 分別 256/64/16/4 級，含端點。np.rint 使用 ties-to-even；沒有另改捨入規則。 |
| 單通道顯示 | PNG 為 L 灰階，總覽固定 0～255，沒有逐圖 min-max。 |
| 差異圖差異 | 原工具 diff.png 為 abs(RGB差) 的通道平均；本輪額外保存需求中的三通道 diff_rgb.png，以及明示×8的輔助圖，未改演算法。 |

本次未取得使用者原書面報告 Word/PDF 正文；只能依「實作方法已用圖一至圖七」的資訊安排編號，不能宣稱已逐句核對原報告。

## 2. 四張測試影像

| image_id | 實際讀取來源（相對專案根目錄） | 共同輸入尺寸 | 本輪 ROI (x,y,w,h) |
|---|---|---|---|
| lena | data/required/lena.raw | 512×512 | (192,192,128,128) |
| baboon | data/required/baboon.raw | 512×512 | (192,192,128,128) |
| natural | data/extra/natural.png | 512×512 | (192,192,128,128) |
| color_pattern | data/extra/color_pattern.png | 512×512 | (192,32,128,128) |

影像未替換；來源、授權、檔案雜湊及實際 dtype/range 見 [datasets.json](logs/datasets.json)。前三圖 ROI 與既有設定相同；本輪將高色差圖的共同 ROI 訂為 1/2px 條紋區，所有組共用，仍保留完整全圖。ROI 在本輪 pipeline 執行前已寫入工具，局部展示固定 nearest 放大4倍。

## 3. 實際執行指令與順序

從專案根目錄執行。PowerShell 設定 `$env:PYTHONIOENCODING='utf-8'` 以正確記錄中文。

```powershell
.\.venv\Scripts\python.exe -m pytest -q 2>&1 | Tee-Object -FilePath report_results/logs/pytest.txt
.\.venv\Scripts\python.exe tools/run_report_experiments.py
.\.venv\Scripts\python.exe tools/build_report_assets.py
.\.venv\Scripts\python.exe tools/verify_outputs.py --out report_results 2>&1 | Tee-Object -FilePath report_results/logs/output_verification.txt
.\.venv\Scripts\python.exe tools/build_report_assets.py --charts-only
.\.venv\Scripts\python.exe tools/write_report_results.py
.\.venv\Scripts\python.exe tools/audit_report_results.py
```

run_report_experiments.py 呼叫既有 load_manifest、run_pipeline、save_experiment，實際順序記錄於 [execution.txt](logs/execution.txt)：

| 順序 | 實驗 | factor | down / up | bits | 實際執行組數 |
|---|---|---|---|---|---|
| 1 | 基本 | 2 | average / nearest | None | 4 |
| 2 | 未取樣控制 | 1 | average / nearest | None | 4 |
| 3 | A 新解析度 | 4,8,16 | average / nearest | None | 12 |
| 4 | B | 2 | average / nearest | 8,6,4,2 | 16 |
| 5 | C | 2,8 | average / nearest,bilinear | None | 16 |
| 6 | D | 2,8 | average,point / nearest | None | 16 |

A 表格另含 factor=1/2 控制，共20列；B 表格含不量化控制，共20列。C 的 nearest、D 的 average 與基本/A 對照雖是相同設定，仍獨立執行並確認逐像素相同。因此完整執行68次不是68種互異參數；四張影像合計52種不同的「影像＋處理參數」組合。

## 4. 成功與驗收結果

- 既有 pytest：**43 項通過**，詳 [pytest.txt](logs/pytest.txt)。
- 基本4組、控制4組、A12組、B16組、C16組、D16組均成功，沒有缺圖或未執行組。
- [verification.json](verification.json)：68組、680張指定 PNG 尺寸／像素正確；1360張 PNG 可解碼；RAW bytes、Sequential RGB 回讀、全部 UV 文字值及三位小數格式、CSV/metadata 指標均一致。
- [runtime_checks.json](logs/runtime_checks.json)：所有68組 float64 Y 完全不變；U′/V′ 尺寸及最終 RGB 512² 正確。
- 控制組：Lena/Baboon/natural 最大單分量誤差0，高色差圖最大誤差1；PSNR=∞ 僅對 MSE=0 組使用。
- [report_audit.json](report_audit.json)：由儲存後 RGB PNG 獨立重算 MSE/PSNR、檢查 Y.raw、兩種額外差異圖、跨組對照、CSV分表／曲線資料／報告表格、19張精選圖的複本雜湊及所有 Markdown 路徑。
- [fingerprints_before.json](logs/fingerprints_before.json) 與 [fingerprints_after.json](logs/fingerprints_after.json) 一致：核心程式、manifest、輸入影像與既有 outputs 索引未變更；所有本輪輸出均位於獨立資料夾。

圖表更新僅修正字型與呈現，未改實測數據；完整數字保存在 CSV。額外的條紋單列診斷見 [stripe_diagnostics.csv](tables/stripe_diagnostics.csv)，從原圖不含文字的 y=40/120/200/280、x=64:448 範圍讀取，未另造實驗影像。

## 5. 遇到的問題與處理

1. 先前沒有 D 的實際結果，且原曲線僅含個別影像 PSNR。本輪已執行D，新增四圖共同 MSE/PSNR、樣本量關係曲線及全部取樣比較圖。
2. 原差異圖與需求的三通道 D 表示方式不同。本輪保留原圖，另輸出 diff_rgb.png，報告清楚區分通道平均灰階及固定×8輔助圖。
3. MSE 跨影像量級差距大，線性圖容易遮蔽較小數值，改採明確標示的 symlog；∞ 不當有限高度繪製，另列控制組文字。
4. 重繪曲線時曾出現數學負號字型缺字警告，並在檢視時發現標題邊緣裁切；已改用數值刻度文字與完整外框保存並重繪，修正顯示，不變更數據。
5. 未發現需改動核心的實驗錯誤，未提出或套用演算法修補。
6. 文件連結驗收首次檢查時，驗收輸出 JSON 自身尚未建立而被判缺檔；已改為先建立 passed=false 狀態，完成全部檢查後才更新成功，沒有修改影像或數值。

## 6. 建議核對或修改原書面報告

- 把 D 從「未測／選做」更新為本輪已測的四張影像、兩個 UV 尺寸；新增結果章節及圖八至圖二十六。
- 明確寫 RAW 是 Sequential RGB；R/G/B/Y及UV顯示圖為灰階，原圖與重建為 RGB 彩色。
- 實際採平均次取樣、Nearest為預設、Bilinear中心對齊；Point採左上角，避免敘述為隨機抽樣。
- 註明量化前後仍是浮點運算、最終RGB用np.rint與clip；8-bit量化不等於不量化，中性128在低位元可能偏移。
- 「Y不變」指管線中的Y；不要將其寫成clip/round後RGB重算的亮度必定完全相同。
- 將理論樣本比例與理想位元量分開，不宣稱PNG實際壓縮率。最終比較圖差異欄有×8增強，指標使用原始差值。
- 自然圖為NASA地球自然色衛星合成影像，不是一般地面風景或單次曝光照片；來源沿用manifest。
- 檢查原文是否預設Bilinear一定較好、Lena一定優於Baboon，改以本輪實測與內容限制為依據。

本輪要求的實驗皆已完成。最終 Word/PDF 排版及使用者修改心得不在這份 Markdown 交付的執行範圍內。
