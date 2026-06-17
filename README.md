# DEM Route Profile & Terrain Cost Analyzer

A QGIS plugin for DEM-based route profiling, terrain cost analysis, multi-DEM comparison, and 3D profile visualization.

## Key Features

- Create a route by clicking points on the QGIS map canvas
- Generate a 2D DEM elevation profile
- Display a 3D line profile
- Compare multiple DEM raster layers
- Calculate elevation differences between DEMs
- Estimate terrain COST using distance, slope, and ascent penalties
- Export profile results to CSV
- Export sample points to GeoPackage
- Export a 3D LineStringZ route to GeoPackage
- Show project CRS and DEM CRS information
- Korean and English UI support
- Compatible with QGIS 3.x and QGIS 4.x

## Basic Usage

1. Load a DEM raster layer in QGIS.
2. Click **DEM Profile Click** on the toolbar.
3. Click two or more points on the map canvas to create a route.
4. The elevation profile, 3D profile, and terrain statistics are generated automatically.
5. Right-click on the map canvas to clear the current route.

## Terrain COST Model

The plugin calculates a terrain difficulty index based on:

- Total route distance
- Slope penalty
- Elevation gain penalty
- Steep slope distance

This can support:

- Hiking route analysis
- Forestry and mountain operation planning
- Agricultural machinery path assessment
- Terrain accessibility studies
- Infrastructure route planning
- DEM quality comparison

## Multi-DEM Comparison

The plugin can compare two or more DEM layers along the same clicked route. The first selected DEM is used as the reference layer, and elevation differences are plotted automatically.

## Export Options

- CSV profile table
- GeoPackage sample points
- GeoPackage 3D LineStringZ
- Graph image export

## Language Support

- Korean
- English

The plugin automatically uses English when the QGIS/system locale starts with `en`. Korean is used as the default language.

## Requirements

- QGIS 3.x or QGIS 4.x
- At least one raster DEM layer

## Developer

CarbonAce Co., Ltd.

Email: aliasgis@gmail.com

## License

GPL-compatible open-source plugin for QGIS.
