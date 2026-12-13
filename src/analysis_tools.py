from __future__ import annotations

import pandas as pd
import xarray as xr


def parse_ghcn_daily_snow(
    file_text: str,
    station_id: str,
    station_name: str,
    start_date: str,
    end_date: str,
) -> pd.DataFrame:
    """Read SNOW observations from one NOAA GHCN-Daily .dly file.

    NOAA stores SNOW values in tenths of millimeters. The values are converted
    to centimeters by dividing by 100. Missing values and observations with
    a nonblank quality flag are not included. Trace observations are recorded
    as 0 cm so they count as observed days without adding measurable snow.

    It returns a DataFrame with date, station, and snowfall_cm columns.
    """
    start = pd.Timestamp(start_date)
    end = pd.Timestamp(end_date)
    if start > end:
        raise ValueError("start_date must be on or before end_date")

    records = []

    for line in file_text.splitlines():
        if len(line) < 21 or line[17:21] != "SNOW":
            continue

        year = int(line[11:15])
        month = int(line[15:17])

        # Each day uses eight characters, includes value, measurement flag, quality flag, and source flag.
        for day in range(1, 32):
            position = 21 + (day - 1) * 8
            value_text = line[position:position + 5]
            if len(value_text) < 5:
                continue

            try:
                value = int(value_text)
                observation_date = pd.Timestamp(year=year, month=month, day=day)
            except (ValueError, OverflowError):
                continue

            if observation_date < start or observation_date > end:
                continue

            measurement_flag = line[position + 5:position + 6]
            quality_flag = line[position + 6:position + 7]

            # -9999 means missing, and nonblank quality flags identify values that shouldn't be used in this analysis
            if value == -9999 or quality_flag.strip():
                continue

            # T measurement flag is the trace snowfall.
            snowfall_cm = 0.0 if measurement_flag == "T" else value / 100.0

            records.append(
                {
                    "date": observation_date,
                    "station": station_name,
                    "snowfall_cm": snowfall_cm,
                }
            )

    return pd.DataFrame(records, columns=["date", "station", "snowfall_cm"])


def combine_station_data(station_frames: list[pd.DataFrame]) -> pd.DataFrame:
    """Combine station DataFrames into one DataFrame."""
    if not station_frames:
        raise ValueError("station_frames cannot be empty")

    required = {"date", "station", "snowfall_cm"}
    for frame in station_frames:
        if not required.issubset(frame.columns):
            raise ValueError(f"Each station DataFrame must contain {sorted(required)}")

    combined = pd.concat(station_frames, ignore_index=True)
    combined["date"] = pd.to_datetime(combined["date"])
    combined = combined.drop_duplicates(["date", "station"], keep="last")
    return combined.sort_values(["station", "date"]).reset_index(drop=True)


def make_snowfall_dataset(
    snowfall_df: pd.DataFrame,
    start_date: str,
    end_date: str,
    station_names: list[str],
) -> xr.Dataset:
    """Create an xarray Dataset with daily time and station dimensions."""
    required = {"date", "station", "snowfall_cm"}
    if not required.issubset(snowfall_df.columns):
        raise ValueError(f"snowfall_df must contain {sorted(required)}")
    if pd.Timestamp(start_date) > pd.Timestamp(end_date):
        raise ValueError("start_date must be on or before end_date")
    if not station_names:
        raise ValueError("station_names cannot be empty")

    dates = pd.date_range(start_date, end_date, freq="D")
    clean = snowfall_df.copy()
    clean["date"] = pd.to_datetime(clean["date"])
    clean = clean[
        clean["date"].between(pd.Timestamp(start_date), pd.Timestamp(end_date))
        & clean["station"].isin(station_names)
    ]

    if clean.duplicated(["date", "station"]).any():
        clean = clean.drop_duplicates(["date", "station"], keep="last")
    # Organizing data so each station has its own column 
    wide = clean.pivot(index="date", columns="station", values="snowfall_cm")
    # Including every date and station 
    wide = wide.reindex(index=dates, columns=station_names)

    dataset = xr.Dataset(
        {
            "snowfall": (
                ("time", "station"),
                wide.to_numpy(dtype=float),
            )
        },
        coords={"time": dates, "station": station_names},
    )
    dataset["snowfall"].attrs["units"] = "cm"
    dataset["snowfall"].attrs["long_name"] = "daily new snowfall"
    return dataset


def calculate_annual_metrics(
    snowfall_ds: xr.Dataset,
    minimum_coverage: float = 0.90,
) -> pd.DataFrame:
    """Calculate annual snowfall totals and snowy-day counts by station.

    A year is included only when at least minimum_coverage of its daily
    observations are present. Missing observations are not counted as zero.
    """
    if not 0 < minimum_coverage <= 1:
        raise ValueError("minimum_coverage must be greater than 0 and at most 1")
    if "snowfall" not in snowfall_ds:
        raise ValueError("Dataset must contain a 'snowfall' variable")
    if "time" not in snowfall_ds.dims or "station" not in snowfall_ds.dims:
        raise ValueError("Dataset must have time and station dimensions")

    snowfall = snowfall_ds["snowfall"]
    valid_days = snowfall.notnull().resample(time="YS").sum()
    # The missing values are excluded from the snowfall total
    annual_total = snowfall.fillna(0).resample(time="YS").sum()
    snowy_days = (snowfall > 0).where(snowfall.notnull()).resample(time="YS").sum()

    # The time coordinate is daily and continuous, so each resampled year's
    # number of entries is the number of calendar days represented.
    days_in_year = snowfall["time"].resample(time="YS").count()
    coverage = valid_days / days_in_year

    rows = []
    for time_value in annual_total["time"].values:
        year = pd.Timestamp(time_value).year
        for station in snowfall_ds["station"].values:
            station_name = str(station)
            station_coverage = float(coverage.sel(time=time_value, station=station).values)
            valid_count = int(valid_days.sel(time=time_value, station=station).values)

            if station_coverage >= minimum_coverage:
                rows.append(
                    {
                        "station": station_name,
                        "year": year,
                        "annual_snowfall_cm": float(
                            annual_total.sel(time=time_value, station=station).values
                        ),
                        "snowy_days": int(
                            snowy_days.sel(time=time_value, station=station).values
                        ),
                        "valid_days": valid_count,
                        "coverage": station_coverage,
                    }
                )

    return pd.DataFrame(
        rows,
        columns=[
            "station",
            "year",
            "annual_snowfall_cm",
            "snowy_days",
            "valid_days",
            "coverage",
        ],
    )


def check_data_quality(
    snowfall_df: pd.DataFrame,
    snowfall_ds: xr.Dataset,
) -> pd.DataFrame:
    """Summarize valid, missing, and coverage information for each station."""
    if "snowfall" not in snowfall_ds:
        raise ValueError("Dataset must contain a 'snowfall' variable")

    rows = []
    total_days = snowfall_ds.sizes["time"]

    for station in snowfall_ds["station"].values:
        station_name = str(station)
        values = snowfall_ds["snowfall"].sel(station=station).values
        valid_count = int(pd.notna(values).sum())
        missing_count = int(total_days - valid_count)
        valid_values = values[pd.notna(values)]

        rows.append(
            {
                "station": station_name,
                "valid_observations": valid_count,
                "missing_observations": missing_count,
                "coverage": valid_count / total_days if total_days else 0.0,
                "minimum_snowfall_cm": (
                    float(valid_values.min()) if len(valid_values) else float("nan")
                ),
                "maximum_snowfall_cm": (
                    float(valid_values.max()) if len(valid_values) else float("nan")
                ),
                "negative_values_in_source": int(
                    (
                        (snowfall_df["station"] == station_name)
                        & (snowfall_df["snowfall_cm"] < 0)
                    ).sum()
                ),
            }
        )

    return pd.DataFrame(rows)