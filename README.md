# 🚲 Bike Sharing Demand Explorer

An interactive Streamlit app analysing hourly Capital Bikeshare rentals in Washington D.C. (2011–2012).

**Live app:** (https://bikes-sharing-app-app-cd5h5gzkzlkpgzfzpakdr6.streamlit.app/)
## What the app shows
- **KPIs:** total rentals, average rentals per hour, busiest hour, casual-rider share.
- **Charts:** hourly demand on working vs. non-working days, casual vs. registered riders by hour,
  demand by temperature and weather, monthly trend for 2011 vs. 2012, and a weekday × hour heatmap.
- **Filters:** year, season, weather, day type, hour range and temperature range. Everything updates together.
- **Conclusion:** a plain-language summary of the main findings.

## Headline result
Demand is driven by commuting (peaks at 8:00 and 17:00 on working days), rises with temperature,
drops sharply in rain or snow, and grew about 65% from 2011 to 2012.

## Data
[UCI Bike Sharing Dataset](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset), `hour.csv`
(17,379 hourly records, no missing values). Temperature and wind speed were de-normalised to °C and km/h
using the scaling factors in the dataset's readme.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
