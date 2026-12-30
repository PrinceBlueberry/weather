from weather_api_2 import get_hourly_for_station
import datetime
import numpy
import pandas

STATION_ID_GRETNA = "5021220"

# One day per line
DAYS = """
2026-05-22
2026-05-30
"""


def degrees_to_compass_letters(deg):
    if deg < -11.25 or deg > 371.35:
        raise ValueError(f"invalid degree value: {deg}")
    elif deg < 11.25:
        return "N"
    elif deg < 33.75:
        return "NNE"
    elif deg < 56.25:
        return "NE"
    elif deg < 78.75:
        return "ENE"
    elif deg < 101.25:
        return "E"
    elif deg < 123.75:
        return "ESE"
    elif deg < 146.25:
        return "SE"
    elif deg < 168.75:
        return "SSE"
    elif deg < 191.25:
        return "S"
    elif deg < 213.75:
        return "SSW"
    elif deg < 236.25:
        return "SW"
    elif deg < 258.75:
        return "WSW"
    elif deg < 281.25:
        return "W"
    elif deg < 303.75:
        return "WNW"
    elif deg < 326.25:
        return "NW"
    elif deg < 348.75:
        return "NNW"
    else:
        return "N"


def mean_wind_direction(df):
    """Circular mean of the hourly wind directions in degrees [0, 360), or NaN if there is none.

    A plain mean doesn't work for angles: 350° and 10° would average to 180° (S) instead of 0° (N).
    """
    # Calm hours are reported with a direction of 0, which isn't a real direction.
    radians = numpy.radians(df.loc[df["WIND_SPEED"] > 0, "WIND_DIRECTION"].astype(float) * 10)
    return numpy.degrees(numpy.arctan2(numpy.sin(radians).mean(), numpy.cos(radians).mean())) % 360


def stats_row(day: datetime.date):
    """One row for the given day.  Cells are left blank where there is no data."""
    # The period of time that is more likely to be when we were driving, between 9am and 9pm
    start = datetime.datetime.combine(day, datetime.time(hour=9))
    stop = start + datetime.timedelta(hours=12)
    df = get_hourly_for_station(station_id=STATION_ID_GRETNA, start=start, stop=stop)
    if df.empty:
        return [str(day), "", "", ""]

    temp = df["TEMP"].mean()
    wind_speed = df["WIND_SPEED"].mean()
    # NOTE: wind direction can vary wildly during the day
    wind_dir = mean_wind_direction(df)
    return [
        str(day),
        "" if pandas.isna(temp) else f"{temp:.1f}",
        "" if pandas.isna(wind_speed) else f"{wind_speed:.1f}",
        "" if pandas.isna(wind_dir) else degrees_to_compass_letters(wind_dir),
    ]


# Tab-separated, so that pasting into Google Sheets puts each value in its own cell.
print("Day", "Mean temp [°C]", "Mean wind speed [km/h]", "Mean wind direction", sep="\t")
for line in DAYS.split():
    print(*stats_row(datetime.date.fromisoformat(line)), sep="\t")
