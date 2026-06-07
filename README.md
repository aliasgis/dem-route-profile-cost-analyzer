# DEM Route Profile and Terrain Cost Analyzer

A QGIS plugin for click-based DEM route profiling, 3D terrain section viewing, multi-DEM comparison, and terrain cost analysis.

## Features

- Click points on the QGIS map canvas to build a route line.
- Display a 2D elevation profile from a DEM raster.
- Display a 3D terrain section using sampled X/Y/Z values.
- Compare multiple DEM rasters along the same route.
- Show elevation difference charts against the base DEM.
- Calculate terrain cost using distance, slope penalty, and ascent penalty.
- Export profile samples to CSV.
- Export sample points to GeoPackage PointZ.
- Export the route to GeoPackage 3D LineStringZ.
- Display project CRS information including WGS84, Korea 2000, Web Mercator, and UTM examples.

## Requirements

- QGIS 3.28 or later is recommended.
- Matplotlib bundled with the QGIS Python environment.

## Usage

1. Load one or more DEM raster layers into QGIS.
2. Select a DEM layer as the base layer.
3. Activate **DEM Profile Click** from the toolbar or plugin menu.
4. Click two or more points on the map canvas.
5. The plugin creates point and line layers, then updates the 2D profile, 3D section, and cost summary.
6. Use **Multi DEM Compare** to select additional DEM layers for comparison.
7. Use the export buttons for CSV, GeoPackage sample points, and 3D LineStringZ.

## CRS note

For distance, slope, and cost analysis, use a projected CRS with meter units. For Korea, EPSG:5179 or EPSG:5186 is usually more suitable than EPSG:4326/WGS84.

## Developer

CarbonAce Co., Ltd.  
Contact: aliasgis@gmail.com

## License

GNU General Public License v2.0 or later.
