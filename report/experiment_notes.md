# 實作進度與觀察

日期：2026-11-28（Asia/Taipei）。程式本機執行，使用 Windows、Python 3.12.2；套件版本見 requirements-lock.txt。

## 分階段進度

| 步驟 | 實際完成內容 | 接續工作 |
|---|---|---|
| 1 | 完整閱讀 HW2_YUV_IMPLEMENTATION.md、兩頁 Raw_Data_Format.pdf、四頁作業 PPT（含內嵌矩陣圖）；修訂計畫補入 Sequential RAW、灰階 RAW 及三位小數文字輸出。兩份指定原件已存在，保留並複製至 required，SHA-256 一致。 | 建立 I/O 與公式 |
| 2 | 自行實作正逆矩陣、clip/round、RAW 三種排列與錯誤檢查；與投影片內嵌 Lena/Baboon PNG 逐像素核對，兩者均一致。 | 實作取樣與管線 |
| 3 | 完成平均取樣、nearest、Y 旁通及純運算 pipeline；第一輪 37 項演算法與 I/O 測試通過。 | 實作基本輸出 |
| 4 | 先執行 Lena 單張，再執行四張基本組；40 張指定 PNG、RAW、文字值及指標全數驗證。擴充至 41 項測試並全過。 | A/B/C 延伸實驗 |
| 5 | 52 次實驗全部實際執行，完成 factor 1/2/4/8/16、固定 factor=2 的 8/6/4/2-bit 與無量化對照、factor=2/8 的兩種插值，曲線與表格讀取 CSV。 | 全部輸出驗收與文件 |
| 6 | 最終 43 項測試全過；52 組、520 張指定 PNG 的像素及尺寸、RAW、文字及 CSV/JSON 均核對通過，共驗證 899 張 PNG 完整性。README、報告章節與 CSV 生成實測表完成。計數詳 outputs/verification.json。 | 使用者依操作經驗補寫個人心得，整理 Word/PDF |
| 7（可選） | GUI 未列入必要範圍；目前 CLI 可完整操作與 Demo。 | 若日後需要再加入共用 pipeline 的本機 GUI |

## 資料與 RAW 核對證據

根目錄 lena.raw / baboon.raw 不是缺檔，不使用替代資料。每個檔案為 786432 bytes，PDF 第 2 頁明文指定 Sequential；以 `reshape(3,512,512).transpose(1,2,0)` 解讀後，逐像素等於 PPT 第 4 頁兩張內嵌 PNG。候選排列比較保存於 `outputs/validation/raw_candidates.png`；interleaved 會形成重複、錯列的灰色區塊。PPT 矩陣也已直接從內嵌 PNG 讀取確認，包括逆矩陣三個小係數。

額外圖 natural 是 NASA 自然色衛星合成影像，保留 1024² 原始下載檔，再縮到 512²；並非生成照片。NASA SVS 的第一個下載網址回傳 403，改用 NASA Science 官方資源頁之圖片網址成功取得，來源與使用條款記錄於 manifest。高色差圖是明示自製的觀察資料，不用來冒充老師 RAW。

## 本次實測觀察

數值依 outputs/metrics.csv；完整表格由 tools/export_tables.py 生成於 results.md。所有組使用固定 ROI=(192,192,128,128)。此共同 ROI 方便控制比較，但無法涵蓋條紋圖所有頻帶，仍須同時看全圖。

- 基本 nearest 組 PSNR：Lena 46.628 dB、Baboon 42.462 dB、自然圖 47.690 dB、自製高色差圖 17.818 dB。高色差細條紋明顯比這三張自然內容更容易受損。
- 不取樣、不量化的控制組：Lena、Baboon、自然圖最終 uint8 重建完全相同，PSNR=inf；條紋圖為 58.013 dB。控制組偶然 bit-exact 不代表老師近似矩陣對所有 RGB 都精確可逆；飽和色差 clip 尤其可能產生誤差。
- factor 從 2 增至 16，Lena PSNR 由 46.628 降至 32.315 dB，Baboon 42.462 降至 27.535 dB，自然圖 47.690 降至 34.352 dB，條紋圖 17.818 降至 11.803 dB。全圖比較可見色差細節逐漸減少。
- UV 量化降到 2 bits，Lena/Baboon/自然圖分別為 18.041/15.981/14.992 dB；少量化級數帶來色偏與色階斷裂。由於 128 會量化成 170，原本中性色也可能偏色。這與 UV 解析度降低是不同變因。
- factor=2 的 bilinear 對 Lena/Baboon/自然圖分別得到 50.037/47.082/50.061 dB，均高於 nearest；條紋圖卻從 nearest 的 17.818 降到 16.218 dB。factor=8 的條紋圖也從 13.037 降到 12.564 dB。因此不能宣稱 bilinear 必然較準。
- 基本組樣本比 50%，factor=16 為 33.59375%；這是理論樣本比例。float64 運算與 PNG/TXT/RAW 匯出均沒有實際壓縮編碼，輸出檔案總量不能拿來證明此壓縮率。

## 測試發現與修正

- Windows 預設 cp950 讀取中文 UTF-8 JSON 曾造成測試失敗；改成明確 `encoding='utf-8'` 後全過。
- 受限環境無法寫入使用者 Matplotlib 快取目錄，改存專案 `.mplconfig/`。
- 十圖總覽最初標題間距不足，改用 constrained layout；曲線對 PSNR=inf 的控制組另加文字標示，不以有限數值代替。
- 同一資料夾重跑無量化或不選 ROI 時，移除本程式前次生成的量化專屬圖／ROI；CSV 每次重新產生，不累加舊數據。

## 邊界與未完成的非程式工作

必要功能與 A/B/C 已實作；D 抽點比較為可選操作，未列入這次 52 組正式驗收。圖檔、程式與讀我文件可供 Demo；最終 Word/PDF 排版及使用者個人心得尚須自行整理。沒有建立伺服器、資料庫或 GUI。
