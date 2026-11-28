# HW2 書面報告章節

本檔為整理用大綱，不是最終繳交報告；請依課堂要求輸出 Word 或 PDF。

## 1. 作業題目與目的

RGB/YUV 轉換與色差次取樣；比較保留 Y、降低 UV 空間密度與數值精度對影像的影響。

## 2. 實作方法

引用 PPT 完整矩陣與 Raw_Data_Format.pdf 的 Sequential RGB；解釋 float64、clip/round、平均取樣、nearest、區塊中心對齊 bilinear，以及含 0/255 端點的均勻量化。列出軟體分層與共同原圖前處理。方法細節見 README 與實作計畫。

## 3. 工作進度

使用 experiment_notes.md 中的實際進度，說明發現 PDF 補充要求後如何修訂計畫，以及 Windows UTF-8 處理。

## 4. 結果測試

納入四張基本十圖（各 overview 另計）、A/B/C 控制變因、results.md 實測表、comparisons 曲線、固定 ROI=(192,192,128,128)、差異圖與 verification.json 驗收紀錄。自然圖為 NASA 衛星合成影像，自製條紋須明示來源。說明理論樣本量與實際輸出檔案大小的差別，以及中性色量化偏色。

## 5. 參考資料

- 本專案原始 HW2_YUV_subsampling.ppt，第 1–4 頁。
- 本專案原始 Raw_Data_Format.pdf，第 1–2 頁，2004-09-22。
- NASA Earth Observatory：[Blue Marble 2002](https://science.nasa.gov/resource/blue-marble-2002/)。
- NASA：[Images and Media Usage Guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/)。
- Python / NumPy / Pillow / Matplotlib 官方文件（實際使用版本列於 requirements-lock.txt）。

## 6. 個人心得（由使用者撰寫）

請依自己操作與 Demo 經驗補寫，例如對 Y/UV 分離的理解、條紋 aliasing、插值取捨與 RAW 格式判讀。不要將自動產生的文字冒稱個人學習經驗。
