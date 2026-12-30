"""
Seems like there is a new FastAPI-based server to serve this data.  Swagger page:
https://api.weather.gc.ca/openapi?f=html


"""
import datetime
import requests
import pandas

base_url = "https://api.weather.gc.ca"


def get_hourly_for_station(
    station_id, start: datetime.datetime, stop: datetime.datetime, limit=24
) -> pandas.DataFrame:
    """`day` should be tz naive, and is assumed to be in local time."""
    if start.tzinfo or stop.tzinfo:
        raise ValueError("start/stop should not have timezone info")

    route_hourly = "/collections/climate-hourly/items"

    properties = ["LOCAL_DATE", "TEMP", "WIND_DIRECTION", "WIND_SPEED"]
    params = {
        "f": "json",
        "limit": limit,
        "properties": ",".join(properties),
        "skipGeometry": True,
        "datetime": f"{start.isoformat()}Z/{stop.isoformat()}Z",
        "CLIMATE_IDENTIFIER": station_id,
    }

    r = requests.get(f"{base_url}{route_hourly}", params=params)
    if r.status_code != 200:
        raise ValueError(f"Failed to get hourly data: {r.status_code}")
    properties = [f["properties"] for f in r.json()["features"]]
    df = pandas.DataFrame(properties)
    return df
