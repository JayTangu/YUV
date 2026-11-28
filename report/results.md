# 實際執行結果

本檔由 `tools/export_tables.py` 讀取 `outputs/metrics.csv` 產生。

PSNR 單位為 dB；inf 表示該組最終 uint8 RGB 與原圖完全相同，不能推論所有影像皆如此。

## lena

| 組別 | factor | UV 尺寸 | bits | down | up | MSE | PSNR | MAE | 樣本比例 |
|---|---:|---|---|---|---|---:|---:|---:|---:|
| basic | 2 | 256×256 | None | average | nearest | 1.413568 | 46.628 | 0.570250 | 50.000000% |
| baseline | 1 | 512×512 | None | average | nearest | 0.000000 | inf | 0.000000 | 100.000000% |
| sampling | 4 | 128×128 | None | average | nearest | 6.152832 | 40.240 | 1.274378 | 37.500000% |
| sampling | 8 | 64×64 | None | average | nearest | 17.959302 | 35.588 | 2.289281 | 34.375000% |
| sampling | 16 | 32×32 | None | average | nearest | 38.154480 | 32.315 | 3.598063 | 33.593750% |
| quantization | 2 | 256×256 | 8 | average | nearest | 1.531353 | 46.280 | 0.598291 | 50.000000% |
| quantization | 2 | 256×256 | 6 | average | nearest | 4.034200 | 42.073 | 1.512685 | 50.000000% |
| quantization | 2 | 256×256 | 4 | average | nearest | 51.329805 | 31.027 | 6.031974 | 50.000000% |
| quantization | 2 | 256×256 | 2 | average | nearest | 1020.919624 | 18.041 | 25.584900 | 50.000000% |
| interpolation | 2 | 256×256 | None | average | nearest | 1.413568 | 46.628 | 0.570250 | 50.000000% |
| interpolation | 2 | 256×256 | None | average | bilinear | 0.644787 | 50.037 | 0.405717 | 50.000000% |
| interpolation | 8 | 64×64 | None | average | nearest | 17.959302 | 35.588 | 2.289281 | 34.375000% |
| interpolation | 8 | 64×64 | None | average | bilinear | 13.245013 | 36.910 | 2.093943 | 34.375000% |

## baboon

| 組別 | factor | UV 尺寸 | bits | down | up | MSE | PSNR | MAE | 樣本比例 |
|---|---:|---|---|---|---|---:|---:|---:|---:|
| basic | 2 | 256×256 | None | average | nearest | 3.688388 | 42.462 | 1.057907 | 50.000000% |
| baseline | 1 | 512×512 | None | average | nearest | 0.000000 | inf | 0.000000 | 100.000000% |
| sampling | 4 | 128×128 | None | average | nearest | 15.327611 | 36.276 | 2.085037 | 37.500000% |
| sampling | 8 | 64×64 | None | average | nearest | 52.707785 | 30.912 | 3.890443 | 34.375000% |
| sampling | 16 | 32×32 | None | average | nearest | 114.691497 | 27.535 | 5.934099 | 33.593750% |
| quantization | 2 | 256×256 | 8 | average | nearest | 3.823175 | 42.307 | 1.073071 | 50.000000% |
| quantization | 2 | 256×256 | 6 | average | nearest | 6.255722 | 40.168 | 1.768885 | 50.000000% |
| quantization | 2 | 256×256 | 4 | average | nearest | 48.979431 | 31.231 | 5.674700 | 50.000000% |
| quantization | 2 | 256×256 | 2 | average | nearest | 1640.599088 | 15.981 | 35.405627 | 50.000000% |
| interpolation | 2 | 256×256 | None | average | nearest | 3.688388 | 42.462 | 1.057907 | 50.000000% |
| interpolation | 2 | 256×256 | None | average | bilinear | 1.273188 | 47.082 | 0.628657 | 50.000000% |
| interpolation | 8 | 64×64 | None | average | nearest | 52.707785 | 30.912 | 3.890443 | 34.375000% |
| interpolation | 8 | 64×64 | None | average | bilinear | 37.751472 | 32.361 | 3.611618 | 34.375000% |

## natural

| 組別 | factor | UV 尺寸 | bits | down | up | MSE | PSNR | MAE | 樣本比例 |
|---|---:|---|---|---|---|---:|---:|---:|---:|
| basic | 2 | 256×256 | None | average | nearest | 1.106843 | 47.690 | 0.372761 | 50.000000% |
| baseline | 1 | 512×512 | None | average | nearest | 0.000000 | inf | 0.000000 | 100.000000% |
| sampling | 4 | 128×128 | None | average | nearest | 4.701712 | 41.408 | 0.793774 | 37.500000% |
| sampling | 8 | 64×64 | None | average | nearest | 11.912856 | 37.371 | 1.335255 | 34.375000% |
| sampling | 16 | 32×32 | None | average | nearest | 23.871432 | 34.352 | 2.026138 | 33.593750% |
| quantization | 2 | 256×256 | 8 | average | nearest | 1.193667 | 47.362 | 0.413795 | 50.000000% |
| quantization | 2 | 256×256 | 6 | average | nearest | 4.469107 | 41.629 | 1.701560 | 50.000000% |
| quantization | 2 | 256×256 | 4 | average | nearest | 67.277270 | 29.852 | 6.659330 | 50.000000% |
| quantization | 2 | 256×256 | 2 | average | nearest | 2059.878136 | 14.992 | 38.485842 | 50.000000% |
| interpolation | 2 | 256×256 | None | average | nearest | 1.106843 | 47.690 | 0.372761 | 50.000000% |
| interpolation | 2 | 256×256 | None | average | bilinear | 0.641218 | 50.061 | 0.289673 | 50.000000% |
| interpolation | 8 | 64×64 | None | average | nearest | 11.912856 | 37.371 | 1.335255 | 34.375000% |
| interpolation | 8 | 64×64 | None | average | bilinear | 9.501953 | 38.353 | 1.301936 | 34.375000% |

## color_pattern

| 組別 | factor | UV 尺寸 | bits | down | up | MSE | PSNR | MAE | 樣本比例 |
|---|---:|---|---|---|---|---:|---:|---:|---:|
| basic | 2 | 256×256 | None | average | nearest | 1074.625242 | 17.818 | 10.410507 | 50.000000% |
| baseline | 1 | 512×512 | None | average | nearest | 0.102740 | 58.013 | 0.102740 | 100.000000% |
| sampling | 4 | 128×128 | None | average | nearest | 2157.697258 | 14.791 | 20.712967 | 37.500000% |
| sampling | 8 | 64×64 | None | average | nearest | 3231.094117 | 13.037 | 30.822702 | 34.375000% |
| sampling | 16 | 32×32 | None | average | nearest | 4293.007397 | 11.803 | 40.961102 | 33.593750% |
| quantization | 2 | 256×256 | 8 | average | nearest | 1074.733065 | 17.818 | 10.532534 | 50.000000% |
| quantization | 2 | 256×256 | 6 | average | nearest | 1082.807919 | 17.785 | 10.971734 | 50.000000% |
| quantization | 2 | 256×256 | 4 | average | nearest | 1107.981473 | 17.685 | 13.261742 | 50.000000% |
| quantization | 2 | 256×256 | 2 | average | nearest | 1938.833944 | 15.255 | 26.435822 | 50.000000% |
| interpolation | 2 | 256×256 | None | average | nearest | 1074.625242 | 17.818 | 10.410507 | 50.000000% |
| interpolation | 2 | 256×256 | None | average | bilinear | 1553.498067 | 16.218 | 19.325221 | 50.000000% |
| interpolation | 8 | 64×64 | None | average | nearest | 3231.094117 | 13.037 | 30.822702 | 34.375000% |
| interpolation | 8 | 64×64 | None | average | bilinear | 3602.768431 | 12.564 | 36.090514 | 34.375000% |

樣本比例與 estimated_bits 均為理論量，未執行位元打包，不代表實際 PNG 檔案壓縮率。
