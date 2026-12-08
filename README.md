# rs_index

遥感归一化差值指数计算器：输入两个波段的**反射率** GeoTIFF，输出带地理参考的指数栅格。

支持 NDVI / NDWI / NDBI / NDMI，纯命令行，无 GUI 依赖。

## 支持的指数

| 指数 | 公式 | 典型用途 |
|---|---|---|
| NDVI | `(NIR − Red) / (NIR + Red)` | 植被覆盖度 |
| NDWI | `(Green − NIR) / (Green + NIR)` | 水体提取 |
| NDBI | `(SWIR1 − NIR) / (SWIR1 + NIR)` | 建成区提取 |
| NDMI | `(NIR − SWIR1) / (NIR + SWIR1)` | 植被水分 |

## 安装

```bash
pip install -r requirements.txt
```

## 使用

在仓库根目录执行（Landsat 8/9 波段对应：B3=Green，B4=Red，B5=NIR，B6=SWIR1）：

```bash
# NDVI：植被
python -m rs_index ndvi --nir B5.tif --red B4.tif -o out/ndvi.tif

# NDWI：水体
python -m rs_index ndwi --green B3.tif --nir B5.tif -o out/ndwi.tif

# NDBI：建成区
python -m rs_index ndbi --swir1 B6.tif --nir B5.tif -o out/ndbi.tif

# NDMI：植被水分
python -m rs_index ndmi --nir B5.tif --swir1 B6.tif -o out/ndmi.tif

# 输出 JSON 统计（便于批处理脚本调用）
python -m rs_index ndvi --nir B5.tif --red B4.tif -o out/ndvi.tif --json
```

常用卫星波段对照：

| 传感器 | Green | Red | NIR | SWIR1 |
|---|---|---|---|---|
| Landsat 8/9 OLI | B3 | B4 | B5 | B6 |
| Sentinel-2 MSI | B3 | B4 | B8 | B11 |

## 参数说明

| 参数 | 说明 |
|---|---|
| `--nir / --red / --green / --swir1` | 对应波段的 GeoTIFF 路径 |
| `-o/--output` | 输出 GeoTIFF 路径 |
| `--json` | 统计信息以 JSON 输出 |

## 输出

- float32 单波段 GeoTIFF，Deflate 压缩
- 保留输入影像的 CRS、地理变换和像元尺寸
- 无效像元写为 NaN，可直接在 QGIS / ArcGIS 中用 `nodata` 样式显示

## 注意

- **输入必须是反射率**（TOA 或地表反射率）。直接输入原始 DN 值，结果没有物理意义。
- 如果没有大气校正产品，可以先用配套工具
  [landsat_calib](https://github.com/jason-wang-3812/landsat_calib)
  做辐射定标和简化大气校正，再计算指数。
- 两个输入波段必须尺寸一致，否则命令会报错退出（返回码 2）。

## 自测

不需要真实遥感数据，在仓库根目录运行：

```bash
python -c "import sys; sys.path.insert(0,'.'); import runpy; runpy.run_module('rs_index.selftest', run_name='__main__')"
```

自测覆盖：公式数值、除零保护、CLI 端到端、输出 dtype、CRS 与地理变换保留、NaN 写入、JSON 输出。

## 结构

```
rs_index/
  indices.py   纯数值实现（归一化差值、统计）
  cli.py       命令行解析与文件读写
  selftest.py  合成数据端到端自测
```

## 许可证

MIT License，详见 [LICENSE](LICENSE)。
