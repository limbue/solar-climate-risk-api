# solar-climate-risk-api
Solar site assessment and climate risk summaries from NASA POWER and DWD open data.

## Quick start
```bash
pip install -r requirements.txt
uvicorn solar_api.main:app --reload
curl "http://127.0.0.1:8000/solar/site-assessment?lat=52.52&lon=13.405&kwp=5"
```

Interactive docs: http://127.0.0.1:8000/docs

## Endpoints

### GET /solar/site-assessment

| Parameter | Required | Description |
|---|---|---|
| `lat`, `lon` | yes | Site coordinates (degrees) |
| `kwp` | no | Installed PV capacity in kWp; adds an energy estimate |
| `performance_ratio` | no | System performance ratio, default 0.75 |

Example response (Berlin, 5 kWp):

```json
{
  "latitude": 52.52,
  "longitude": 13.405,
  "annual_mean_ghi_kwh_m2_day": 2.83,
  "annual_ghi_kwh_m2_year": 1034,
  "monthly_mean_ghi_kwh_m2_day": {
    "JAN": 0.64,
    "FEB": 1.35,
    "MAR": 2.44,
    "APR": 4.04,
    "MAY": 4.88,
    "JUN": 5.28,
    "JUL": 4.94,
    "AUG": 4.24,
    "SEP": 3.1,
    "OCT": 1.72,
    "NOV": 0.79,
    "DEC": 0.48
  },
  "energy_estimate": {
    "kwp": 5.0,
    "performance_ratio": 0.75,
    "annual_kwh": 3877,
    "monthly_kwh": {
      "JAN": 75,
      "FEB": 141,
      "MAR": 284,
      "APR": 454,
      "MAY": 567,
      "JUN": 595,
      "JUL": 575,
      "AUG": 493,
      "SEP": 349,
      "OCT": 199,
      "NOV": 89,
      "DEC": 56
    },
    "assumptions": "Horizontal-plane irradiance (no tilt/orientation), flat performance ratio, no shading or degradation."
  },
  "source": "NASA POWER climatology (ALLSKY_SFC_SW_DWN)"
}
```

Energy estimate per month: `kWp x PR x mean GHI (kWh/m2/day) x days in month`.
It uses horizontal-plane irradiance (no tilt or orientation), a flat performance
ratio, and ignores shading and degradation, so treat it as a first-pass screening value.

### Planned
- `GET /climate/risk-summary`
- `GET /dwd/anomaly`

## Data sources
NASA POWER (climatology, 1/2-degree grid), DWD Open Data

## License
MIT
