# 結果測試圖片索引

正式圖片接續既有圖一至圖七，依 REPORT_RESULTS.md 出現順序從圖八開始。以下路徑皆相對於 report_results/；精選檔為來源 PNG 的副本。

## 圖八、Lena基本實作十圖

- 圖片路徑：[精選 PNG](selected_figures/fig_08.png)
- 完整來源：[來源 PNG](basic/lena/overview.png)
- 建議插入位置：「參、結果測試」之「1. 基本實作結果」，依主報告順序置於條件／數據表後、討論前。
- 圖說與實際參數：lena；k=2，UV=256²，average/nearest，bits=None；灰階固定 0–255。

## 圖九、Baboon基本實作十圖

- 圖片路徑：[精選 PNG](selected_figures/fig_09.png)
- 完整來源：[來源 PNG](basic/baboon/overview.png)
- 建議插入位置：「參、結果測試」之「1. 基本實作結果」，依主報告順序置於條件／數據表後、討論前。
- 圖說與實際參數：baboon；k=2，UV=256²，average/nearest，bits=None；灰階固定 0–255。

## 圖十、自然色地球基本實作十圖

- 圖片路徑：[精選 PNG](selected_figures/fig_10.png)
- 完整來源：[來源 PNG](basic/natural/overview.png)
- 建議插入位置：「參、結果測試」之「1. 基本實作結果」，依主報告順序置於條件／數據表後、討論前。
- 圖說與實際參數：natural；k=2，UV=256²，average/nearest，bits=None；灰階固定 0–255。

## 圖十一、高色差圖案基本實作十圖

- 圖片路徑：[精選 PNG](selected_figures/fig_11.png)
- 完整來源：[來源 PNG](basic/color_pattern/overview.png)
- 建議插入位置：「參、結果測試」之「1. 基本實作結果」，依主報告順序置於條件／數據表後、討論前。
- 圖說與實際參數：color_pattern；k=2，UV=256²，average/nearest，bits=None；灰階固定 0–255。

## 圖十二、四張影像基本組重建及差異比較

- 圖片路徑：[精選 PNG](selected_figures/fig_12.png)
- 完整來源：[來源 PNG](comparisons/basic_all.png)
- 建議插入位置：「參、結果測試」之「1. 基本實作結果」，依主報告順序置於條件／數據表後、討論前。
- 圖說與實際參數：四圖；k=2；average/nearest；無量化；灰階差異固定×8。

## 圖十三、實驗 A：MSE 與 PSNR 曲線

- 圖片路徑：[精選 PNG](selected_figures/fig_13.png)
- 完整來源：[來源 PNG](charts/A_quality.png)
- 建議插入位置：「參、結果測試」之「2. 實驗 A：降低取樣解析度」，依主報告順序置於條件／數據表後、討論前。
- 圖說與實際參數：四圖；k=1/2/4/8/16；average/nearest；無量化；MSE symlog 軸。

## 圖十四、實驗 A：理論樣本量與品質

- 圖片路徑：[精選 PNG](selected_figures/fig_14.png)
- 完整來源：[來源 PNG](charts/A_storage_quality.png)
- 建議插入位置：「參、結果測試」之「2. 實驗 A：降低取樣解析度」，依主報告順序置於條件／數據表後、討論前。
- 圖說與實際參數：四圖；與前圖相同；橫軸為理論樣本量百分比，非實際檔案大小。

## 圖十五、實驗 A：Baboon 解析度比較

- 圖片路徑：[精選 PNG](selected_figures/fig_15.png)
- 完整來源：[來源 PNG](comparisons/baboon_A.png)
- 建議插入位置：「參、結果測試」之「2. 實驗 A：降低取樣解析度」，依主報告順序置於條件／數據表後、討論前。
- 圖說與實際參數：Baboon 原圖及 k=1/2/4/8/16；average/nearest；無量化。

## 圖十六、實驗 A：高色差圖案解析度比較

- 圖片路徑：[精選 PNG](selected_figures/fig_16.png)
- 完整來源：[來源 PNG](comparisons/color_pattern_A.png)
- 建議插入位置：「參、結果測試」之「2. 實驗 A：降低取樣解析度」，依主報告順序置於條件／數據表後、討論前。
- 圖說與實際參數：高色差圖案原圖及 k=1/2/4/8/16；average/nearest；無量化。

## 圖十七、實驗 B：量化位元數與品質

- 圖片路徑：[精選 PNG](selected_figures/fig_17.png)
- 完整來源：[來源 PNG](charts/B_quality.png)
- 建議插入位置：「參、結果測試」之「3. 實驗 B：降低量化級數」，依主報告順序置於條件／數據表後、討論前。
- 圖說與實際參數：四圖；k=2；average/nearest；bits=None/8/6/4/2；MSE symlog 軸。

## 圖十八、實驗 B：自然色地球量化比較

- 圖片路徑：[精選 PNG](selected_figures/fig_18.png)
- 完整來源：[來源 PNG](comparisons/natural_B.png)
- 建議插入位置：「參、結果測試」之「3. 實驗 B：降低量化級數」，依主報告順序置於條件／數據表後、討論前。
- 圖說與實際參數：natural 原圖及不量化/8/6/4/2 bits；UV=256²；average/nearest。

## 圖十九、實驗 B：自然色地球局部比較

- 圖片路徑：[精選 PNG](selected_figures/fig_19.png)
- 完整來源：[來源 PNG](comparisons/natural_B_ROI.png)
- 建議插入位置：「參、結果測試」之「3. 實驗 B：降低量化級數」，依主報告順序置於條件／數據表後、討論前。
- 圖說與實際參數：前圖相同參數；ROI=(192,192,128,128)，nearest 顯示放大4倍。

## 圖二十、實驗 C：UV 256² 放大方式比較

- 圖片路徑：[精選 PNG](selected_figures/fig_20.png)
- 完整來源：[來源 PNG](comparisons/C_2_all.png)
- 建議插入位置：「參、結果測試」之「4. 實驗 C：比較放大方式」，依主報告順序置於條件／數據表後、討論前。
- 圖說與實際參數：四圖；k=2；average；nearest/bilinear；無量化；差異×8。

## 圖二十一、實驗 C：UV 256² 局部比較

- 圖片路徑：[精選 PNG](selected_figures/fig_21.png)
- 完整來源：[來源 PNG](comparisons/C_2_ROI_all.png)
- 建議插入位置：「參、結果測試」之「4. 實驗 C：比較放大方式」，依主報告順序置於條件／數據表後、討論前。
- 圖說與實際參數：同前圖；各圖固定128² ROI，nearest 顯示放大4倍；座標見共同條件。

## 圖二十二、實驗 C：UV 64² 放大方式比較

- 圖片路徑：[精選 PNG](selected_figures/fig_22.png)
- 完整來源：[來源 PNG](comparisons/C_8_all.png)
- 建議插入位置：「參、結果測試」之「4. 實驗 C：比較放大方式」，依主報告順序置於條件／數據表後、討論前。
- 圖說與實際參數：四圖；k=8；average；nearest/bilinear；無量化；差異×8。

## 圖二十三、實驗 D：UV 256² 取樣方式比較

- 圖片路徑：[精選 PNG](selected_figures/fig_23.png)
- 完整來源：[來源 PNG](comparisons/D_2_all.png)
- 建議插入位置：「參、結果測試」之「5. 實驗 D：比較取樣方式」，依主報告順序置於條件／數據表後、討論前。
- 圖說與實際參數：四圖；k=2；average/point（左上角）；nearest；無量化；差異×8。

## 圖二十四、實驗 D：UV 256² 局部比較

- 圖片路徑：[精選 PNG](selected_figures/fig_24.png)
- 完整來源：[來源 PNG](comparisons/D_2_ROI_all.png)
- 建議插入位置：「參、結果測試」之「5. 實驗 D：比較取樣方式」，依主報告順序置於條件／數據表後、討論前。
- 圖說與實際參數：同前圖；各圖固定128² ROI，nearest 顯示放大4倍；座標見共同條件。

## 圖二十五、實驗 D：UV 64² 取樣方式比較

- 圖片路徑：[精選 PNG](selected_figures/fig_25.png)
- 完整來源：[來源 PNG](comparisons/D_8_all.png)
- 建議插入位置：「參、結果測試」之「5. 實驗 D：比較取樣方式」，依主報告順序置於條件／數據表後、討論前。
- 圖說與實際參數：四圖；k=8；average/point（左上角）；nearest；無量化；差異×8。

## 圖二十六、實驗 D：高色差圖案 UV 分量

- 圖片路徑：[精選 PNG](selected_figures/fig_26.png)
- 完整來源：[來源 PNG](comparisons/D_pattern_UV.png)
- 建議插入位置：「參、結果測試」之「5. 實驗 D：比較取樣方式」，依主報告順序置於條件／數據表後、討論前。
- 圖說與實際參數：color_pattern；原始UV 512²、average/point之UV 256²；固定0–255灰階。
