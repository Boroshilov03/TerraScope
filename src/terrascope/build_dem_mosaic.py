"""Inspect and validate the raw DEM tiles selected for a mosaic."""

from __future__ import annotations

import math
import os
import shutil
import sys
from pathlib import Path

from terrascope.raster_metadata import RasterMetadata, inspect_raster


def find_gdalinfo() -> Path:
    """Find gdalinfo via GDAL_BIN or the current PATH."""
    gdal_bin = os.environ.get("GDAL_BIN")
    if gdal_bin:
        for executable_name in ("gdalinfo.exe", "gdalinfo"):
            candidate = Path(gdal_bin) / executable_name
            if candidate.is_file():
                return candidate
        raise FileNotFoundError(
            f"GDAL_BIN points to {gdal_bin!r}, but gdalinfo was not found there."
        )

    executable = shutil.which("gdalinfo")
    if executable:
        return Path(executable)
    raise FileNotFoundError(
        "Could not find gdalinfo. Set GDAL_BIN to the folder containing gdalinfo.exe."
    )


def discover_input_tiles(raw_dir: Path) -> tuple[Path, ...]:
    """Discover GeoTIFF inputs in the raw-data folder."""
    return tuple(sorted(raw_dir.glob("*.tif")))


def _same_nodata(left: float | int | None, right: float | int | None) -> bool:
    if left is None or right is None:
        return left is right
    return math.isclose(float(left), float(right), rel_tol=0.0, abs_tol=1e-9)


def validate_mosaic_inputs(rasters: tuple[RasterMetadata, ...]) -> tuple[int, int, tuple[float, float, float, float]]:
    """Check that raster grids are compatible and tile extents form a solid rectangle."""
    if len(rasters) < 2:
        raise ValueError("A mosaic needs at least two GeoTIFF input tiles.")

    reference = rasters[0]
    reference_crs = "".join(reference.crs_wkt.split())
    reference_transform = reference.transform
    reference_pixel_width = reference.transform[1]
    reference_pixel_height = reference.transform[5]

    for raster in rasters:
        if "".join(raster.crs_wkt.split()) != reference_crs:
            raise ValueError(f"{raster.path.name}: CRS differs from the first tile.")
        if raster.band_count != reference.band_count:
            raise ValueError(f"{raster.path.name}: band count differs from the first tile.")
        if raster.data_type != reference.data_type:
            raise ValueError(f"{raster.path.name}: data type differs from the first tile.")
        if raster.unit != reference.unit:
            raise ValueError(f"{raster.path.name}: elevation unit differs from the first tile.")
        if not _same_nodata(raster.nodata, reference.nodata):
            raise ValueError(f"{raster.path.name}: NoData value differs from the first tile.")
        if not (
            math.isclose(raster.transform[1], reference_pixel_width, abs_tol=1e-9)
            and math.isclose(raster.transform[5], reference_pixel_height, abs_tol=1e-9)
            and math.isclose(raster.transform[2], 0.0, abs_tol=1e-9)
            and math.isclose(raster.transform[4], 0.0, abs_tol=1e-9)
        ):
            raise ValueError(f"{raster.path.name}: pixel grid differs or is rotated.")
        if raster.band_count != 1:
            raise ValueError(f"{raster.path.name}: expected a single-band elevation raster.")
        if reference_pixel_width <= 0 or reference_pixel_height >= 0:
            raise ValueError("Only north-up rasters are supported by this mosaic step.")

    left = min(raster.bounds[0] for raster in rasters)
    bottom = min(raster.bounds[1] for raster in rasters)
    right = max(raster.bounds[2] for raster in rasters)
    top = max(raster.bounds[3] for raster in rasters)
    pixel_width = reference_pixel_width
    pixel_height = abs(reference_pixel_height)

    columns_float = (right - left) / pixel_width
    rows_float = (top - bottom) / pixel_height
    columns = round(columns_float)
    rows = round(rows_float)
    if not (
        math.isclose(columns_float, columns, abs_tol=1e-7)
        and math.isclose(rows_float, rows, abs_tol=1e-7)
    ):
        raise ValueError("Combined tile bounds do not align to the shared pixel grid.")

    windows: list[tuple[int, int, int, int]] = []
    for raster in rasters:
        col_start_float = (raster.bounds[0] - left) / pixel_width
        row_start_float = (top - raster.bounds[3]) / pixel_height
        col_start = round(col_start_float)
        row_start = round(row_start_float)
        if not (
            math.isclose(col_start_float, col_start, abs_tol=1e-7)
            and math.isclose(row_start_float, row_start, abs_tol=1e-7)
        ):
            raise ValueError(f"{raster.path.name}: tile origin is not pixel-aligned.")
        windows.append((col_start, row_start, col_start + raster.width, row_start + raster.height))

    for index, first in enumerate(windows):
        for second in windows[index + 1:]:
            overlaps_columns = max(first[0], second[0]) < min(first[2], second[2])
            overlaps_rows = max(first[1], second[1]) < min(first[3], second[3])
            if overlaps_columns and overlaps_rows:
                raise ValueError("Input tile extents overlap; review the selected inputs.")

    source_cell_count = sum(raster.width * raster.height for raster in rasters)
    mosaic_cell_count = columns * rows
    if source_cell_count != mosaic_cell_count:
        raise ValueError(
            "Tile extents leave gaps in their combined rectangular grid; review the selected inputs."
        )

    return columns, rows, (left, bottom, right, top)


def print_raster_metadata(raster: RasterMetadata) -> None:
    """Print the values read from one source file."""
    pixel_width, pixel_height = raster.pixel_size
    epsg_ids = ", ".join(str(code) for code in raster.epsg_authority_ids) or "not listed"
    print(f"\n{raster.path.name}")
    print(f"  dimensions: {raster.width} x {raster.height} pixels")
    print(f"  CRS: {raster.crs_name}")
    print(f"  EPSG identifiers in CRS metadata: {epsg_ids}")
    print(f"  pixel size: {pixel_width:g} x {pixel_height:g} map units")
    print(f"  bounds: {raster.bounds} (left, bottom, right, top)")
    print(f"  band: {raster.band_count}, {raster.data_type}, unit={raster.unit}")
    print(f"  NoData: {raster.nodata}")


def main() -> int:
    """Discover source rasters, show their metadata, and check compatibility."""
    project_root = Path(__file__).resolve().parents[2]
    raw_dir = project_root / "data" / "raw"
    input_tiles = discover_input_tiles(raw_dir)
    if not input_tiles:
        print(f"No .tif files found in {raw_dir}", file=sys.stderr)
        return 1

    try:
        gdalinfo = find_gdalinfo()
        print(f"Using GDAL metadata tool: {gdalinfo}")
        rasters = tuple(inspect_raster(gdalinfo, path) for path in input_tiles)
        for raster in rasters:
            print_raster_metadata(raster)
        columns, rows, bounds = validate_mosaic_inputs(rasters)
    except (FileNotFoundError, OSError, RuntimeError, ValueError) as exc:
        print(f"DEM inspection failed: {exc}", file=sys.stderr)
        return 1

    print("\nInput tiles are mutually compatible and form a gap-free grid.")
    print(f"  combined dimensions: {columns} x {rows} pixels")
    print(f"  combined bounds: {bounds} (left, bottom, right, top)")
    print("No mosaic file has been created yet.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
