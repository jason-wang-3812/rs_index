"""遥感指数计算器：从两个波段的 GeoTIFF 计算 NDVI / NDWI / NDBI / NDMI。"""

__version__ = "0.1.0"

from .indices import INDEX_SPECS, INDEX_FORMULAS, normalized_difference, summarize

__all__ = [
    "INDEX_SPECS",
    "INDEX_FORMULAS",
    "normalized_difference",
    "summarize",
]
