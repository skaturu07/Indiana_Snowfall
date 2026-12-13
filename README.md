## Snowfall Patterns in Indiana

**Project Overview**:
The project examines the snowfall patterns in Indiana over the years using Python and xarray. It observes the changes in the annual snowfall totals and the frequency of snowy days over the 36 years. The goal is to identify the patterns in snowfall over the four selected Indiana weather stations and understand the snowfall varaitions over the time. 

**Research Question**: How have annual snowfall totals and the frequency of snowy days at the selected Indiana station changed between 1990 and 2025?

**Dataset and Source**: The project uses the NOAA Global Historical Climatology Network Daily dataset. The dataset has daily weather observations that are collected from the different weather stations. They calculates the annual snowflal totals and the frequency of days with snowfall. 

Source: https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily

Study Region: Indiana, US

Time period: 1990-2025

Variables: Daily snowfall (SNOW)

Stations: Four selected Indiana weather stations 

 
**Setup**: 

The project uses Python and the libraries pandas, xarray, NumPy, pytest, and Matplotlib. 

Install the required libraries using: 

pip install -r requirements.txt


**Running the Analysis**:

Steps to run the project: 
1. Download the GitHub repository.
2. Install the required packages. 
3. Follow the data access instructions in data/README.md.
4. Then open notebooks/final_analysis.ipynb.
5. Run the notebook cells to check the analysis, check data quality, and to generate the figures.

The notebook has the reusable functions from src/analysis_tools.py.

**Description of the Project Files**:

- **README.md**: This explains the project, the research question, file description, data source, setup, and how to run the analysis. 
- **requirements.txt**: This lists the Python packages that are needed to run the project, including pandas, NumPy, xarray, matplotlib, requests, pytest, and jupyterlab.
- **final_analysis.ipynb**: This the full analysis of the project. It loads the data, inspects the data, and runs the data checks. It organizes the observations by the years, generates the figures, and tests for the trends. It also presents results, uncertanties, limitations, and next steps. 
- **analysis_tools.py**: There are five reusable functions for processing and analyzing the NOAA snowfall data. The functions include daily snowfall observations, combine data from multiple weather stations, organize the observations into an xarray dataset with the time and station dimensions. It also calculates annual snowfall totals and the number of snowy days, and checks data quality, missing observations, coverage, and snowfall ranges. 
- **test_analysis_tools.py**: This tests the reusable functions in analysis_tools.py to confirm the tests. 
- **figures**: There are three figures, showing annual snowfall totals at the four Indiana weather stations, the annual number of days with the recorded snowfall greater than 0 cm at each station, and comparing the mean annual snowfall across the four selected stations. 
- **data/README.md**: This explains where the data comes from, and provides links where the data is from and about the files. 


**Running the Tests**:

Run **pytest** to run the tests in tests/test_analysis_tools.py to check the reusable fucntions and calculations. 
