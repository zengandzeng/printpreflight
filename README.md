# PrintPreflight

A small, local, read-only Python toolkit for checking raster image metadata before large-format printing. Intended for designers, print shops and developers building artwork workflows.

## Install locally

Python 3.10 or newer. From this directory:

```sh
python3 -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install .
```

## Use

```sh
printpreflight poster.png --width-mm 3180 --height-mm 4800 --min-ppi 80
printpreflight front.jpg back.tif --width-mm 100 --height-mm 63 --min-ppi 300 --json
```

Each file is inspected at the same supplied target size. Set `--require-cmyk` only if the printer requests CMYK. The default 150 PPI is a configurable heuristic, not an industry-wide requirement.

```python
from printpreflight import inspect
report = inspect('poster.png', 3180, 4800, min_ppi=80)
print(report.to_dict())
```

Effective PPI is the pixel dimension divided by the corresponding physical dimension in inches; embedded DPI metadata alone does not determine the effective resolution. Aspect mismatch means the target placement needs scaling, cropping or padding. The program does not alter files. JSON reports can be redirected to a file. Exit status: 0 no metadata warnings, 1 warnings, 2 processing error.

## Scope and limitations

PNG, JPEG, TIFF and other raster formats readable by Pillow; only first-frame metadata for multi-frame images. EXIF orientation is taken into account. Alpha presence is a warning, not proof that pixels are transparent. ICC presence does not establish that the profile is valid or suitable. This is a metadata check, not a visual sharpness assessment or full print certification. No PDF, AI, bleed, overprint, ink coverage, actual pixel decoding, or color conversion checks yet. Follow your print provider's specifications. No network requests or upload of images.

## Development

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
```

Contributions welcome: useful areas include per-file target presets, report rendering, additional format fixtures, documentation and accessibility. Please open an issue for substantial changes; include reproducible test cases, use only images you can redistribute, and do not upload confidential client artwork.

## 中文说明

印刷前检测图片实际像素、目标物理尺寸对应的有效 PPI、比例差异、颜色模式、透明通道、ICC 配置文件及嵌入 DPI。支持批量检测和 JSON 输出。所有文件在本机读取，不会上传或修改。当前仅检测栅格图片元数据，不替代人工印刷审查。请按印厂要求设定 PPI 和颜色模式。

License: MIT (see LICENSE). Initial version: 0.1.0. This source package has not yet been published to a registry.
