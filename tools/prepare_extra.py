"""準備額外圖：保留 NASA 下載原件，產生共同 512² 輸入與自製色差圖。"""
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.image_io import load_image, save_image


def main():
    extra = ROOT/'data'/'extra'
    original = extra/'nasa_blue_marble_original.jpg'
    if not original.is_file():
        raise FileNotFoundError('缺少 NASA 原始下載檔；請參照 README，不建立替代照片')
    save_image(extra/'natural.png', load_image(original))
    pattern = np.zeros((512, 512, 3), dtype=np.uint8)
    # 四條近似等亮度紅綠條紋，各自使用 1、2、4、8 像素寬。
    for row, stripe in enumerate((1, 2, 4, 8)):
        mask = (np.arange(512)//stripe) % 2 == 0
        pattern[row*80:(row+1)*80, mask] = (255, 0, 0)
        pattern[row*80:(row+1)*80, ~mask] = (0, 130, 0)
    # 色彩漸層保留量化實驗的連續色差；文字測試細邊界。
    ramp = np.arange(512)/511
    pattern[320:416, :, 0] = np.rint(255*ramp).astype(np.uint8)
    pattern[320:416, :, 1] = np.rint(255*(1-ramp)).astype(np.uint8)
    pattern[320:416, :, 2] = 128
    image = Image.fromarray(pattern)
    draw = ImageDraw.Draw(image)
    for row, width in enumerate((1, 2, 4, 8)):
        draw.text((8, row*80+4), f'{width}px red/green', fill='white', stroke_width=1, stroke_fill='black')
    draw.text((16, 440), 'RGB / YUV   Color edges   0123456789', fill=(255, 255, 0), font_size=20)
    draw.text((16, 476), 'CHROMA   SUBSAMPLING', fill=(0, 255, 255), font_size=20)
    image.save(extra/'color_pattern.png')
    print('已產生 natural.png 與 color_pattern.png；沒有變更老師 RAW')


if __name__ == '__main__':
    main()
