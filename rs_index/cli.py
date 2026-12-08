"""命令行入口：python -m rs_index <ndvi|ndwi|ndbi|ndmi> ..."""

import argparse
import json
import sys

import rasterio

from .indices import INDEX_FORMULAS, INDEX_SPECS, normalized_difference, summarize


def _read_band(path):
    with rasterio.open(path) as ds:
        array = ds.read(1).astype("float32")
        profile = ds.profile.copy()
        shape = ds.shape
    return array, profile, shape


def _build_parser():
    parser = argparse.ArgumentParser(
        prog="rs_index",
        description="计算遥感归一化差值指数（NDVI / NDWI / NDBI / NDMI）",
    )
    sub = parser.add_subparsers(dest="index", required=True, metavar="{ndvi,ndwi,ndbi,ndmi}")

    for name, formula in INDEX_FORMULAS.items():
        first, second = INDEX_SPECS[name]
        p = sub.add_parser(name, help=formula, description=formula)
        p.add_argument(f"--{first}", required=True, metavar="FILE", help=f"{first} 波段（反射率 GeoTIFF）")
        p.add_argument(f"--{second}", required=True, metavar="FILE", help=f"{second} 波段（反射率 GeoTIFF）")
        p.add_argument("-o", "--output", required=True, metavar="FILE", help="输出 GeoTIFF 路径")
        p.add_argument("--json", action="store_true", help="以 JSON 格式输出统计信息")
    return parser


def main(argv=None):
    args = _build_parser().parse_args(argv)
    first_name, second_name = INDEX_SPECS[args.index]
    path_a = getattr(args, first_name)
    path_b = getattr(args, second_name)

    a, profile, shape_a = _read_band(path_a)
    b, _, shape_b = _read_band(path_b)
    if shape_a != shape_b:
        print(f"错误：两个波段尺寸不一致 {shape_a} vs {shape_b}", file=sys.stderr)
        return 2

    result = normalized_difference(a, b)

    profile.update(dtype="float32", count=1, nodata=float("nan"), compress="deflate")
    with rasterio.open(args.output, "w", **profile) as dst:
        dst.write(result, 1)

    stats = summarize(result)
    if args.json:
        payload = {"index": args.index, "output": args.output, "stats": stats}
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    elif stats is None:
        print(f"{args.index.upper()}: 全部像元无效 -> {args.output}")
    else:
        print(f"{args.index.upper()} 完成 -> {args.output}")
        print(f"  有效像元 {stats['valid_pixels']}")
        print(f"  范围 [{stats['min']:.4f}, {stats['max']:.4f}]")
        print(f"  均值 {stats['mean']:.4f}  标准差 {stats['std']:.4f}")
    return 0
