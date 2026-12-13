## Data Documentation 

**Data Source**: 

The project uses the NOAA Global Historical Climatology Network Daily dataset. 

Dataset: https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily

Daily Station Files: https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/

Selected Stations: 
The analysis uses four Indiana weather stations: Indianapolis, South Bend, Evansville, Fort Wayne.

**Data Information**:

Original Unit: Tenths of millimeters

Analysis Unit: Centimeters

Study period: 1990-2025

Variable: SNOW


**Accessing the Data**: 

Each station's daily data file can be accessed using this URL format: https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/{station_id}.dly

The corresponding station ID can be replaced in {station_id}. 

The notebook downloads and processes the station files directly from NOAA. 
