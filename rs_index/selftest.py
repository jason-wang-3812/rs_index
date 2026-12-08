"""端到端自测：用合成数据验证公式、无效值处理、地理参考保留。

运行方式（在仓库根目录）：

    python -c "import runpy; runpy.run_module('rs_index.selftest', run_name='__main__')"
"""

import tempfile
from pathlib import Path

import numpy as np
import rasterio
from rasterio.transform import from_origin

from .cli import main
from .indices import normalized_difference, summarize


def _write_raster(path, array, crs="EPSG:32649", transform=None):
    if transform is None:
        transform = from_origin(500000, 3000000, 30, 30)
    profile = {
        "driver": "GTiff",
        "height": array.shape[0],
        "width": array.shape[1],
        "count": 1,
        "dtype": "float32",
        "crs": crs,
        "transform": transform,
        "nodata": float("nan"),
    }
    with rasterio.open(path, "w", **profile) as dst:
        dst.write(array.astype("float32"), 1)
    return transform


def _check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    suffix = f"   {detail}" if detail else ""
    print(f"[{status}] {name}{suffix}")
    if not condition:
        raise SystemExit(1)


def run():
    a = np.array([[0.4, 0.2], [0.0, 0.1]], dtype="float32")
    b = np.array([[0.1, 0.2], [0.0, -0.1]], dtype="float32")
    out = normalized_difference(a, b)

    _check("公式数值", np.allclose(out[0], [0.6, 0.0], atol=1e-6), str(out[0].tolist()))
    _check("除零保护", np.isnan(out[1, 0]) and np.isnan(out[1, 1]))

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        nir_path = tmp / "B5.tif"
        red_path = tmp / "B4.tif"
        out_path = tmp / "ndvi.tif"
        transform = _write_raster(nir_path, a)
        _write_raster(red_path, b)

        code = main(["ndvi", "--nir", str(nir_path), "--red", str(red_path), "-o", str(out_path)])
        _check("CLI 返回码", code == 0)
        _check("输出文件存在", out_path.exists())

        with rasterio.open(out_path) as ds:
            data = ds.read(1)
            _check("输出 float32", data.dtype == "float32")
            _check("地理变换保留", ds.transform.almost_equals(transform))
            _check("CRS 保留", ds.crs is not None and ds.crs.to_string() == "EPSG:32649")
            _check("像元值正确", np.allclose(data[0], [0.6, 0.0], atol=1e-6))
            _check("无效值写成 NaN", np.isnan(data[1, 0]) and np.isnan(data[1, 1]))

        code = main(["ndvi", "--nir", str(nir_path), "--red", str(red_path), "-o", str(out_path), "--json"])
        _check("--json 返回码", code == 0)

        stats = summarize(out)
        _check("有效像元数", stats["valid_pixels"] == 2, str(stats))
        _check("最大值", abs(stats["max"] - 0.6) < 1e-6, f"{stats['max']:.6f}")

    print("=" * 56)
    print("全部通过")
    print("=" * 56)


if __name__ == "__main__":
    run()
