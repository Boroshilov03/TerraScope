# Elevation data for the Don Knabe Park pilot

## Source

USGS 3D Elevation Program (3DEP), LidarExplorer project **CA LosAngeles 1 B23**.
The LidarExplorer project panel reports Quality Level 1, collection dates 2023-01-07 through 2024-01-06, publication date 2025-06-13, and 0.5-meter source DEMs.

- [USGS LidarExplorer](https://apps.nationalmap.gov/lidar-explorer/)
- [USGS project metadata directory](https://prd-tnm.s3.amazonaws.com/index.html?prefix=StagedProducts/Elevation/metadata/CA_LosAngeles_B23/CA_LosAngeles_1_B23)

## Raw tiles

Four adjacent GeoTIFF tiles were downloaded on 2026-12-01:

- `USGS_OPR_CA_LosAngeles_B23_11SMT040100374500.tif`
- `USGS_OPR_CA_LosAngeles_B23_11SMT040100374600.tif`
- `USGS_OPR_CA_LosAngeles_B23_11SMT040200374500.tif`
- `USGS_OPR_CA_LosAngeles_B23_11SMT040200374600.tif`

Each tile is 2,000 by 2,000 pixels at 0.5-meter resolution. The horizontal CRS is EPSG:6340 (NAD83(2011) / UTM zone 11N); the vertical CRS is EPSG:5703 (NAVD88 height). The NoData value is -999999. The four source tiles cover a contiguous 2 km by 2 km block. A coverage check against the mapped park boundary found no NoData cell centers inside the park polygon.

## Local data policy

Keep original inputs in `data/raw/` and generated rasters in `data/processed/`. Both directories are ignored by Git; this file records provenance without committing the large raster data.
