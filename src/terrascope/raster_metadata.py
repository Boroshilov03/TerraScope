"""Read raster metadata from GDAL's machine-readable output."""

from __future__ import annotations

from dataclasses import dataclass
import json
import re
import subprocess
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class RasterMetadata:
    """Metadata needed to report and compare raster grids."""

    path: Path
    width: int
    height: int
    crs_wkt: str
    crs_name: str
    epsg_authority_ids: tuple[int, ...]
    transform: tuple[float, float, float, float, float, float]
    bounds: tuple[float, float, float, float]
    band_count: int
    data_type: str | None
    unit: str | None
    nodata: float | int | None

    @property
    def pixel_size(self) -> tuple[float, float]:
        """Return pixel width and height as positive map-unit distances."""
        return abs(self.transform[1]), abs(self.transform[5])


def _crs_name(wkt: str) -> str:
    """Extract the root CRS name for display."""
    match = re.match(r'\s*[A-Z0-9_]+\["([^"]+)"', wkt)
    return match.group(1) if match else "CRS name unavailable"


def _bounds_from_gdal(info: dict[str, Any], transform: tuple[float, ...], width: int, height: int) -> tuple[float, float, float, float]:
    """Get the raster's outer bounds from GDAL's corner coordinates."""
    corners = info.get("cornerCoordinates", {})
    points = [value for value in corners.values() if isinstance(value, list) and len(value) == 2]
    if points:
        xs = [float(point[0]) for point in points]
        ys = [float(point[1]) for point in points]
        return min(xs), min(ys), max(xs), max(ys)

    # Fallback for a north-up raster if cornerCoordinates are absent.
    left, pixel_width, _, top, _, pixel_height = transform
    return left, top + height * pixel_height, left + width * pixel_width, top


def inspect_raster(gdalinfo: Path, raster_path: Path) -> RasterMetadata:
    """Read one raster's metadata by running `gdalinfo -json`."""
    try:
        result = subprocess.run(
            [str(gdalinfo), "-json", str(raster_path)],
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.CalledProcessError as exc:
        detail = exc.stderr.strip() or "no error details returned"
        raise RuntimeError(f"gdalinfo could not read {raster_path.name}: {detail}") from exc

    info = json.loads(result.stdout)
    size = info.get("size")
    transform_values = info.get("geoTransform")
    wkt = info.get("coordinateSystem", {}).get("wkt", "")
    bands = info.get("bands", [])
    if not size or len(size) != 2 or not transform_values or len(transform_values) != 6:
        raise ValueError(f"{raster_path.name}: GDAL returned incomplete raster metadata.")

    width, height = (int(value) for value in size)
    transform = tuple(float(value) for value in transform_values)
    band = bands[0] if bands else {}
    epsg_ids = tuple(
        dict.fromkeys(
            int(value)
            for value in re.findall(r'ID\["EPSG",\s*(\d+)\]', wkt)
        )
    )
    return RasterMetadata(
        path=raster_path,
        width=width,
        height=height,
        crs_wkt=wkt,
        crs_name=_crs_name(wkt),
        epsg_authority_ids=epsg_ids,
        transform=transform,
        bounds=_bounds_from_gdal(info, transform, width, height),
        band_count=len(bands),
        data_type=band.get("type"),
        unit=band.get("unit"),
        nodata=band.get("noDataValue"),
    )
