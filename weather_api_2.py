"""
Seems like there is a new FastAPI-based server to serve this data.  Swagger page:
https://api.weather.gc.ca/openapi?f=html


"""
import datetime
import requests
import pandas

base_url = "https://api.weather.gc.ca"


def get_hourly_for_station(
    station_id, start: datetime.datetime, stop: datetime.datetime
) -> pandas.DataFrame:
    """Get the hourly readings from `start` to `stop` (inclusive), which must be tz aware."""
    if start.tzinfo is None or stop.tzinfo is None:
        raise ValueError("start/stop should have timezone info")
    start = start.astimezone(datetime.timezone.utc)
    stop = stop.astimezone(datetime.timezone.utc)

    # The server can only filter by LOCAL_DATE, which doesn't follow daylight saving time.  So ask for
    # a window wide enough for any Canadian timezone (UTC-9 to UTC-2), then narrow it down by UTC_DATE.
    query_start = (start - datetime.timedelta(hours=9)).replace(tzinfo=None)
    query_stop = (stop - datetime.timedelta(hours=2)).replace(tzinfo=None)
    limit = int((query_stop - query_start) / datetime.timedelta(hours=1)) + 1

    route_hourly = "/collections/climate-hourly/items"

    properties = ["UTC_DATE", "TEMP", "WIND_DIRECTION", "WIND_SPEED"]
    params = {
        "f": "json",
        "limit": limit,
        "properties": ",".join(properties),
        "skipGeometry": True,
        "datetime": f"{query_start.isoformat()}Z/{query_stop.isoformat()}Z",
        "CLIMATE_IDENTIFIER": station_id,
    }

    r = requests.get(f"{base_url}{route_hourly}", params=params)
    if r.status_code != 200:
        raise ValueError(f"Failed to get hourly data: {r.status_code}")
    properties = [f["properties"] for f in r.json()["features"]]
    df = pandas.DataFrame(properties)
    if df.empty:
        return df
    return df[pandas.to_datetime(df["UTC_DATE"], utc=True).between(start, stop)]
