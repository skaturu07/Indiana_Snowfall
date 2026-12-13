import pandas as pd
import numpy as np
import xarray as xr
import pytest

from src.analysis_tools import (
    combine_station_data,
    make_snowfall_dataset,
    calculate_annual_metrics,
)

# Testing combining and sorting the station data
def test_combine_station_data_combines_and_sorts_stations():
    first = pd.DataFrame(
        {
            "date": ["1990-01-02"],
            "station": ["Indianapolis"],
            "snowfall_cm": [2.0],
        }
    )
    second = pd.DataFrame(
        {
            "date": ["1990-01-01"],
            "station": ["Fort Wayne"],
            "snowfall_cm": [1.0],
        }
    )

    result = combine_station_data([first, second])

    assert len(result) == 2
    assert result.iloc[0]["station"] == "Fort Wayne"
    assert result.iloc[1]["station"] == "Indianapolis"

# Testing the error when no station data is provided
def test_combine_station_data_raises_error_for_empty_list():
    with pytest.raises(ValueError):
        combine_station_data([])

# Testing creation of an xarray dataset with time and station dimensions
def test_make_snowfall_dataset_creates_time_and_station_dimensions():
    data = pd.DataFrame(
        {
            "date": ["1990-01-01", "1990-01-02", "1990-01-01"],
            "station": ["Indianapolis", "Indianapolis", "Fort Wayne"],
            "snowfall_cm": [1.0, 0.0, 2.0],
        }
    )

    result = make_snowfall_dataset(
        data,
        start_date="1990-01-01",
        end_date="1990-01-02",
        station_names=["Indianapolis", "Fort Wayne"],
    )

    assert result["snowfall"].shape == (2, 2)
    assert result["snowfall"].sel(time="1990-01-01", station="Indianapolis").item() == 1.0
    assert result["snowfall"].sel(time="1990-01-01", station="Fort Wayne").item() == 2.0

# Testing annual snowfall calculations across multiple stations
def test_calculate_annual_metrics_vectorized_across_stations():
    dates = pd.date_range("1990-01-01", "1990-12-31", freq="D")
    values = [
        [1.0, 0.0],
        [0.0, 2.0],
    ]
    # Building a full-year dataset with two observed days and missing values for the remaining days. A lower coverage threshold is used for this test.
    import numpy as np
    import xarray as xr

    array = np.full((len(dates), 2), np.nan)
    array[0, :] = values[0]
    array[1, :] = values[1]
    dataset = xr.Dataset(
        {"snowfall": (("time", "station"), array)},
        coords={"time": dates, "station": ["A", "B"]},
    )

    result = calculate_annual_metrics(dataset, minimum_coverage=2 / 365)

    assert len(result) == 2
    assert result.set_index("station").loc["A", "annual_snowfall_cm"] == 1.0
    assert result.set_index("station").loc["B", "annual_snowfall_cm"] == 2.0
    assert result.set_index("station").loc["A", "snowy_days"] == 1
    assert result.set_index("station").loc["B", "snowy_days"] == 1

# Testing error when the coverage threshold is invalid
def test_calculate_annual_metrics_rejects_invalid_coverage():
    import xarray as xr
    import numpy as np

    dataset = xr.Dataset(
        {"snowfall": (("time", "station"), np.array([[1.0]]))},
        coords={"time": pd.date_range("1990-01-01", periods=1), "station": ["A"]},
    )

    with pytest.raises(ValueError):
        calculate_annual_metrics(dataset, minimum_coverage=0)
