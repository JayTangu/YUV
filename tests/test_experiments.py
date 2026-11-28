import json
import numpy as np
import pytest
from PIL import Image

from main import main
from src.experiments import save_experiment, run_batch, write_json, load_manifest
from src.pipeline import run_pipeline
from src.image_io import load_image


def test_complete_exports_and_rerun(tmp_path):
    rgb = np.random.default_rng(20).integers(0, 256, (8, 8, 3), dtype=np.uint8)
    r = run_pipeline(rgb, bits=2)
    save_experiment(r, tmp_path, roi=[1, 1, 4, 4])
    for p in tmp_path.glob('[0-9][0-9]_*.png'):
        with Image.open(p) as im:
            assert im.size == ((4, 4) if p.name.startswith(('08_', '09_')) else (8, 8))
    assert len(list(tmp_path.glob('[0-9][0-9]_*.png'))) == 10
    np.testing.assert_array_equal(load_image(tmp_path/'reconstructed.raw', width=8, height=8,
        raw_layout='rgb-planar'), r.reconstructed)
    np.testing.assert_allclose(np.loadtxt(tmp_path/'U_sub.txt'), r.u_quantized.ravel(), atol=0.0005)
    assert (tmp_path/'Y.raw').stat().st_size == 64
    save_experiment(run_pipeline(rgb), tmp_path)
    assert not (tmp_path/'U_sub_unquantized.png').exists()
    assert not (tmp_path/'roi.png').exists()


def test_json_perfect_match(tmp_path):
    path = tmp_path/'metadata.json'
    write_json(path, {'psnr_db': float('inf'), 'perfect_match': True})
    assert json.loads(path.read_text()) == {'psnr_db': None, 'perfect_match': True}


def test_all_missing_batch_and_cli(tmp_path):
    manifest = tmp_path/'manifest.json'
    manifest.write_text(json.dumps({'images': [
        dict(id=n, path=f'{n}.raw', width=512, height=512, raw_layout='rgb-planar',
             source='teacher', license='classroom') for n in ['lena', 'baboon']]}))
    assert run_batch(manifest, tmp_path/'out') == 1
    status = json.loads((tmp_path/'out'/'batch_status.json').read_text(encoding='utf-8'))
    assert len(status['input_errors']) == 2 and not status['complete']
    assert main(['single', '--input', str(tmp_path/'missing.raw'), '--out', str(tmp_path/'out')]) == 1


def test_input_protection(tmp_path):
    original = tmp_path/'input.png'
    Image.new('RGB', (8, 8)).save(original)
    with pytest.raises(ValueError, match='輸入'):
        save_experiment(run_pipeline(np.zeros((8, 8, 3), dtype=np.uint8)), tmp_path,
                        source={'path': str(original)})


def test_invalid_manifest_root(tmp_path):
    manifest = tmp_path/'manifest.json'
    manifest.write_text('[]', encoding='utf-8')
    with pytest.raises(ValueError, match='JSON'):
        load_manifest(manifest)
