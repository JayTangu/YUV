"""Windows 本機 CLI；不需要伺服器或資料庫。"""
import argparse
import sys

from src.experiments import run_batch, save_experiment, source_metadata, validate_roi
from src.image_io import load_image, RAW_LAYOUTS
from src.pipeline import run_pipeline


def build_parser():
    parser = argparse.ArgumentParser(description='HW2 YUV 色彩次取樣實驗',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='範例：\n  python main.py single --input data/required/lena.raw --raw-layout rgb-planar --out outputs/single/lena\n'
               '  python main.py batch --manifest data/manifest.json --suite basic --out outputs\n'
               '  python main.py batch --manifest data/manifest.json --suite all --roi 192 192 128 128 --out outputs')
    commands = parser.add_subparsers(dest='command', required=True)
    single = commands.add_parser('single', help='單張實驗，輸出十圖與 RAW/文字檔')
    single.add_argument('--input', required=True, help='RAW/PNG/JPEG 路徑')
    single.add_argument('--raw-layout', choices=RAW_LAYOUTS, help='老師指定 RAW 為 rgb-planar')
    single.add_argument('--factor', type=int, choices=[1, 2, 4, 8, 16], default=2)
    single.add_argument('--bits', type=int, choices=[2, 4, 6, 8], help='省略才是不量化')
    single.add_argument('--down', choices=['average', 'point'], default='average')
    single.add_argument('--up', choices=['nearest', 'bilinear'], default='nearest')
    single.add_argument('--out', required=True, help='獨立輸出資料夾')
    single.add_argument('--roi', nargs=4, type=int, metavar=('X', 'Y', 'W', 'H'))
    batch = commands.add_parser('batch', help='讀 manifest 批次執行；缺檔回傳非零')
    batch.add_argument('--manifest', required=True)
    batch.add_argument('--suite', choices=['basic', 'all', 'all-with-point'], default='basic')
    batch.add_argument('--out', required=True)
    batch.add_argument('--roi', nargs=4, type=int, metavar=('X', 'Y', 'W', 'H'))
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == 'batch':
            return run_batch(args.manifest, args.out, suite=args.suite, roi=args.roi)
        validate_roi(args.roi, 512, 512)
        rgb = load_image(args.input, raw_layout=args.raw_layout)
        source = source_metadata(args.input, raw_layout=args.raw_layout,
                                 source='user supplied CLI input', license='not specified by CLI')
        result = run_pipeline(rgb, factor=args.factor, bits=args.bits,
                              down_method=args.down, up_method=args.up)
        save_experiment(result, args.out, source=source, roi=args.roi)
        print(f"完成：{args.out}\nMSE={result.metrics['mse']:.6f}, PSNR={result.metrics['psnr_db']:.3f} dB")
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f'錯誤：{exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
