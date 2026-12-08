"""归一化差值指数的数值实现。

所有指数都是同一个形式：(A - B) / (A + B)，
不同指数只是 A、B 对应的波段不同。

输入必须是**反射率**（TOA 或地表反射率均可），不能是原始 DN 值，
否则算出来的数值没有物理意义。
"""

import numpy as np

# 指数 -> (分子正项波段, 分子负项波段)
INDEX_SPECS = {
    "ndvi": ("nir", "red"),
    "ndwi": ("green", "nir"),
    "ndbi": ("swir1", "nir"),
    "ndmi": ("nir", "swir1"),
}

INDEX_FORMULAS = {
    "ndvi": "NDVI = (NIR - Red) / (NIR + Red)",
    "ndwi": "NDWI = (Green - NIR) / (Green + NIR)",
    "ndbi": "NDBI = (SWIR1 - NIR) / (SWIR1 + NIR)",
    "ndmi": "NDMI = (NIR - SWIR1) / (NIR + SWIR1)",
}


def normalized_difference(a, b):
    """计算 (a - b) / (a + b)，返回 float32 数组。

    无效值规则：
    - 任一输入为 NaN 或无穷 -> NaN
    - 分母为 0 -> NaN（避免除零和 inf）
    """
    a = np.asarray(a, dtype="float32")
    b = np.asarray(b, dtype="float32")
    if a.shape != b.shape:
        raise ValueError(f"输入尺寸不一致: {a.shape} vs {b.shape}")

    denom = a + b
    out = np.full(a.shape, np.nan, dtype="float32")
    valid = np.isfinite(a) & np.isfinite(b) & (denom != 0)
    out[valid] = (a[valid] - b[valid]) / denom[valid]
    return out


def summarize(values):
    """统计有效像元的基本信息；全无效时返回 None。"""
    values = np.asarray(values, dtype="float32")
    valid = values[np.isfinite(values)]
    if valid.size == 0:
        return None
    return {
        "valid_pixels": int(valid.size),
        "min": float(np.min(valid)),
        "max": float(np.max(valid)),
        "mean": float(np.mean(valid)),
        "std": float(np.std(valid)),
    }
