"""RAW 採明確排列；一般圖片先中心裁切再縮放。"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

RAW_LAYOUTS = ('rgb-planar', 'rgb-interleaved', 'bgr-interleaved')


def load_image(path, *, width=512, height=512, raw_layout=None):
    path = Path(path)
    if not isinstance(width, int) or not isinstance(height, int) or min(width, height) <= 0:
        raise ValueError('影像寬高必須是正整數')
    if not path.is_file():
        raise FileNotFoundError(f'缺少輸入影像：{path}')
    if path.suffix.lower() == '.raw':
        if raw_layout not in RAW_LAYOUTS:
            raise ValueError(f'RAW 必須明確指定排列：{RAW_LAYOUTS}')
        expected = width * height * 3
        if path.stat().st_size != expected:
            raise ValueError(f'RAW 長度錯誤：{path}，預期 {expected} bytes，實際 {path.stat().st_size}')
        raw = np.fromfile(path, dtype=np.uint8)
        if raw_layout == 'rgb-planar':
            return raw.reshape(3, height, width).transpose(1, 2, 0).copy()
        rgb = raw.reshape(height, width, 3)
        return rgb[:, :, ::-1].copy() if raw_layout == 'bgr-interleaved' else rgb.copy()
    with Image.open(path) as image:
        image = ImageOps.exif_transpose(image).convert('RGB')
        # 只有輸入前處理可使用 Pillow 縮放；UV 插值另自行實作。
        image = ImageOps.fit(image, (width, height), method=Image.Resampling.LANCZOS,
                             centering=(0.5, 0.5))
        return np.array(image, dtype=np.uint8)


def as_uint8(image):
    return np.clip(np.rint(image), 0, 255).astype(np.uint8)


def save_image(path, image):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(as_uint8(image)).save(path, format='PNG')


def save_gray_raw(path, channel):
    as_uint8(channel).tofile(path)


def save_rgb_raw(path, rgb):
    # Sequential：先整張 R，再整張 G，最後整張 B。
    as_uint8(rgb).transpose(2, 0, 1).copy().tofile(path)


def save_channel_text(path, channel):
    np.savetxt(path, np.asarray(channel).reshape(-1), fmt='%.3f', encoding='utf-8')
