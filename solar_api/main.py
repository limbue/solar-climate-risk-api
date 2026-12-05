import httpx
from fastapi import FastAPI, HTTPException, Query

NASA_POWER_URL = "https://power.larc.nasa.gov/api/temporal/climatology/point"
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
          "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

app = FastAPI(title="solar-climate-risk-api", version="0.1.0")


def fetch_ghi_climatology(lat: float, lon: float) -> dict[str, float]:
    """Monthly and annual (ANN) mean GHI in kWh/m^2/day from NASA POWER climatology."""
    params = {
        "parameters": "ALLSKY_SFC_SW_DWN",
        "community": "RE",
        "latitude": lat,
        "longitude": lon,
        "format": "JSON",
    }
    try:
        resp = httpx.get(NASA_POWER_URL, params=params, timeout=30)
        resp.raise_for_status()
        values = resp.json()["properties"]["parameter"]["ALLSKY_SFC_SW_DWN"]
        result = {key: float(values[key]) for key in [*MONTHS, "ANN"]}
    except (httpx.HTTPError, KeyError, ValueError) as exc:
        raise HTTPException(status_code=502, detail="NASA POWER request failed") from exc
    if any(v < 0 for v in result.values()):  # NASA POWER uses -999 for missing data
        raise HTTPException(status_code=404, detail="No data for this location")
    return result


@app.get("/solar/site-assessment")
def site_assessment(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
):
    ghi = fetch_ghi_climatology(lat, lon)
    return {
        "latitude": lat,
        "longitude": lon,
        "annual_mean_ghi_kwh_m2_day": round(ghi["ANN"], 2),
        "annual_ghi_kwh_m2_year": round(ghi["ANN"] * 365),
        "monthly_mean_ghi_kwh_m2_day": {m: round(ghi[m], 2) for m in MONTHS},
        "source": "NASA POWER climatology (ALLSKY_SFC_SW_DWN)",
    }
