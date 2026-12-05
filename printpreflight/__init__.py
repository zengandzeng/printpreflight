"""Local, read-only preflight checks for raster images."""
from dataclasses import dataclass, asdict
from math import isfinite, ceil
from pathlib import Path
from PIL import Image

__version__ = "0.1.0"

@dataclass(frozen=True)
class Report:
    path: str
    format: str
    pixels: tuple[int, int]
    target_mm: tuple[float, float]
    effective_ppi: tuple[float, float]
    minimum_ppi: float
    required_pixels: tuple[int, int]
    aspect_error_percent: float
    embedded_dpi: tuple[float, float] | None
    color_mode: str
    has_alpha: bool
    has_icc: bool
    frames: int
    warnings: tuple[str, ...]
    def to_dict(self):
        return asdict(self)

def inspect(path, width_mm: float, height_mm: float, min_ppi: float = 150,
            aspect_tolerance: float = 1.0, require_cmyk: bool = False) -> Report:
    """Inspect first frame metadata; PPI assumes placement at exact target size."""
    vals = (width_mm, height_mm, min_ppi)
    if not all(isfinite(x) and x > 0 for x in vals):
        raise ValueError('dimensions and minimum PPI must be finite and positive')
    if not isfinite(aspect_tolerance) or aspect_tolerance < 0:
        raise ValueError('aspect tolerance must be finite and non-negative')
    with Image.open(path) as im:
        w,h = im.size
        dpi = im.info.get('dpi')
        if isinstance(dpi, (tuple,list)) and len(dpi) == 2:
            try:
                dpi = tuple(float(x) for x in dpi)
                if not all(isfinite(x) and x > 0 for x in dpi): dpi = None
            except (TypeError, ValueError, ZeroDivisionError): dpi = None
        else: dpi = None
        if im.getexif().get(274, 1) in (5,6,7,8):
            w,h = h,w
            if dpi: dpi = dpi[::-1]
        ppi = (w * 25.4 / width_mm, h * 25.4 / height_mm)
        required = (ceil(width_mm / 25.4 * min_ppi), ceil(height_mm / 25.4 * min_ppi))
        aspect = abs((w/h)/(width_mm/height_mm)-1)*100
        alpha = 'A' in im.getbands() or 'transparency' in im.info
        icc = bool(im.info.get('icc_profile'))
        frames = getattr(im, 'n_frames', 1)
        warnings = []
        if min(ppi) < min_ppi: warnings.append('LOW_PPI')
        if aspect > aspect_tolerance: warnings.append('ASPECT_MISMATCH')
        if alpha: warnings.append('TRANSPARENCY_PRESENT_OR_POSSIBLE')
        if not icc: warnings.append('ICC_PROFILE_MISSING')
        if require_cmyk and im.mode != 'CMYK': warnings.append('NOT_CMYK')
        if frames > 1: warnings.append('MULTIFRAME_FIRST_ONLY')
        return Report(str(Path(path)), im.format or 'UNKNOWN', (w,h), (width_mm,height_mm),
                      tuple(round(x,2) for x in ppi), min_ppi, required, round(aspect,3),
                      dpi, im.mode, alpha, icc, frames, tuple(warnings))
