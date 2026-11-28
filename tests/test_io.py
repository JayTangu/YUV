import numpy as np
import pytest
from PIL import Image
from src.image_io import load_image, save_gray_raw, save_rgb_raw, save_channel_text


@pytest.mark.parametrize('layout', ['rgb-planar', 'rgb-interleaved', 'bgr-interleaved'])
def test_layouts(tmp_path, layout):
    rgb = np.arange(18, dtype=np.uint8).reshape(2, 3, 3)
    data = rgb.transpose(2, 0, 1) if layout == 'rgb-planar' else rgb
    if layout == 'bgr-interleaved':
        data = rgb[:, :, ::-1]
    path = tmp_path/'tiny.raw'
    data.copy().tofile(path)
    np.testing.assert_array_equal(load_image(path, width=3, height=2, raw_layout=layout), rgb)


def test_invalid_raw(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_image(tmp_path/'absent.raw', raw_layout='rgb-planar')
    p = tmp_path/'bad.raw'
    p.write_bytes(b'123')
    with pytest.raises(ValueError, match='排列'):
        load_image(p)
    with pytest.raises(ValueError, match='長度'):
        load_image(p, raw_layout='rgb-planar')


def test_raw_and_text_export(tmp_path):
    a = np.array([[0, 128], [254, 255]], dtype=np.uint8)
    save_gray_raw(tmp_path/'Y.raw', a)
    assert (tmp_path/'Y.raw').read_bytes() == bytes([0, 128, 254, 255])
    rgb = np.stack([a, a//2, a//3], axis=-1)
    save_rgb_raw(tmp_path/'rgb.raw', rgb)
    np.testing.assert_array_equal(load_image(tmp_path/'rgb.raw', width=2, height=2,
                                            raw_layout='rgb-planar'), rgb)
    save_channel_text(tmp_path/'U.txt', np.array([[1.23456, 128.]]))
    assert (tmp_path/'U.txt').read_text().splitlines() == ['1.235', '128.000']


def test_center_crop_without_distortion(tmp_path):
    rgb = np.zeros((4, 6, 3), dtype=np.uint8)
    rgb[:, :1] = [255, 0, 0]
    rgb[:, 1:5] = [0, 255, 0]
    rgb[:, 5:] = [0, 0, 255]
    path = tmp_path/'wide.png'
    Image.fromarray(rgb).save(path)
    result = load_image(path, width=4, height=4)
    np.testing.assert_array_equal(result, np.tile([0, 255, 0], (4, 4, 1)))
    # 輸入原件保留不變。
    np.testing.assert_array_equal(np.array(Image.open(path)), rgb)
