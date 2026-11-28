# 結果測試交付資料

寫報告建議先使用 [REPORT_RESULTS_SHORT.md（精簡版）](REPORT_RESULTS_SHORT.md)：保留四張基本十圖、A～D 重點，將正文減為 8 張圖、2 個表格。精簡版圖號為圖八至圖十五；與完整版擇一使用，不混用兩套圖號。

[REPORT_RESULTS.md（完整版）](REPORT_RESULTS.md) 保留完整數據及討論，供查證或整理為附錄。本輪使用既有四張影像與既有核心程式，依序重跑基本、控制、A/B/C/D，未刪除或覆寫先前 `outputs/`。

- [EXPERIMENT_SUMMARY.md](EXPERIMENT_SUMMARY.md)：Demo 快速複習。
- [FIGURE_INDEX.md](FIGURE_INDEX.md)：圖八至圖二十六的相對路徑、參數、插入位置；圖片集中於 `selected_figures/`。
- [TEST_LOG.md](TEST_LOG.md)：指令、測試條件、實際結果、問題及原報告須注意事項。
- [REFLECTION_DRAFT.md](REFLECTION_DRAFT.md)：可自行修改的心得草稿。
- [tables/all_metrics.csv](tables/all_metrics.csv)：68 次執行的完整精度數據，與根目錄 `metrics.csv` 相同。
- [verification.json](verification.json)：逐像素、RAW、文字及指標驗收。
- [report_audit.json](report_audit.json)：由儲存後 PNG 獨立重算指標，以及表格、圖表、圖片路徑的一致性驗收。

## 完整影像位置

```text
basic/{image_id}/                         基本組，4 組
baseline/{image_id}/                      未次取樣控制，4 組
sampling/{image_id}/{4,8,16}/              實驗 A，12 組；factor 1/2 共用控制／基本
quantization/{image_id}/{8,6,4,2}/         實驗 B，16 組；不量化對照共用基本
interpolation/{image_id}/{2,8}/{method}/  實驗 C，16 組
point/{image_id}/{2,8}/{method}/           實驗 D，16 組
comparisons/                             四張影像各組綜合圖、UV/差異、ROI
charts/                                  A/B 品質曲線、樣本量曲線及實際繪圖資料
tables/                                  基本、控制、A/B/C/D 分表及驗收／條紋診斷
selected_figures/                         報告精選 19 張，圖八至圖二十六
logs/                                    執行／pytest／驗證紀錄、資料及程式雜湊
```

各實驗保留 `01_original.png` 至 `10_reconstructed.png`，小 UV PNG 保持實際矩陣尺寸。`diff_rgb.png` 是 RGB 絕對差；既有風格 `diff.png` 是三通道絕對差平均灰階；`diff_x8.png` 及綜合圖中的差異欄均固定乘 8、clip 後顯示，沒有個別正規化。這些增強圖不參與指標計算。

## 重現本輪資料

以下從專案根目錄 YUV 執行，使用原有 `.venv` 與 manifest。完整實驗會寫入本資料夾，保留先前 `outputs/`；需要數百 MB 以上空間。若要保留本輪快照，先複製本資料夾。

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe tools/run_report_experiments.py
.\.venv\Scripts\python.exe tools/build_report_assets.py
.\.venv\Scripts\python.exe tools/verify_outputs.py --out report_results
.\.venv\Scripts\python.exe tools/write_report_results.py
.\.venv\Scripts\python.exe tools/audit_report_results.py
```

新增的 `tools/*report*.py` 僅負責呼叫既有 pipeline、實驗順序、檔案輸出及報告整理；未更動 `src/` 或 `main.py`。主報告將完整數據四捨五入成 MSE 六位、PSNR 四位，CSV 保留完整精度；∞ 不替換成任意有限數值。曲線的 MSE 使用 symlog（線性區 ±0.1、其餘對數），避免不同量級互相遮蔽，PSNR 維持線性並另註 ∞ 控制結果。
