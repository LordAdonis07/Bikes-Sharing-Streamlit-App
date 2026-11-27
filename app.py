import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Bike Sharing Demand", page_icon="🚲", layout="wide")

SEASONS = {1: "Winter", 2: "Spring", 3: "Summer", 4: "Fall"}
WEATHER = {1: "Clear", 2: "Mist/Cloudy", 3: "Light rain/snow", 4: "Heavy rain/snow"}
DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]


@st.cache_data
def load():
    df = pd.read_csv("hour.csv", parse_dates=["dteday"])
    df["Year"] = df.yr.map({0: 2011, 1: 2012})
    df["Season"] = df.season.map(SEASONS)
    df["Weather"] = df.weathersit.map(WEATHER)
    df["Day type"] = df.workingday.map({1: "Working day", 0: "Weekend / holiday"})
    df["Weekday"] = df.weekday.map(dict(enumerate(DAYS)))
    df["temp_c"] = df.temp * 41          # de-normalised (UCI: t_max = 41 °C)
    df["hum_pct"] = df.hum * 100
    df["wind_kmh"] = df.windspeed * 67   # de-normalised (UCI: max = 67)
    return df


df = load()

st.title("🚲 Bike Sharing Demand — Washington D.C., 2011–2012")
st.caption("Source: UCI Bike Sharing Dataset (Capital Bikeshare), hourly data, 17,379 hours.")

# ---------- Filters ----------
st.sidebar.header("Filters")
years = st.sidebar.multiselect("Year", [2011, 2012], default=[2011, 2012])
seasons = st.sidebar.multiselect("Season", list(SEASONS.values()), default=list(SEASONS.values()))
weather = st.sidebar.multiselect("Weather", list(WEATHER.values()), default=list(WEATHER.values()))
daytype = st.sidebar.multiselect("Day type", ["Working day", "Weekend / holiday"],
                                 default=["Working day", "Weekend / holiday"])
hours = st.sidebar.slider("Hour of day", 0, 23, (0, 23))
tmin, tmax = float(df.temp_c.min()), float(df.temp_c.max())
temps = st.sidebar.slider("Temperature (°C)", tmin, tmax, (tmin, tmax))

f = df[
    df.Year.isin(years) & df.Season.isin(seasons) & df.Weather.isin(weather)
    & df["Day type"].isin(daytype) & df.hr.between(*hours) & df.temp_c.between(*temps)
]

if f.empty:
    st.warning("No data matches these filters. Widen the selection in the sidebar.")
    st.stop()

# ---------- KPIs ----------
by_hr = f.groupby("hr").cnt.mean()
k1, k2, k3, k4 = st.columns(4)
k1.metric("Total rentals", f"{f.cnt.sum():,}")
k2.metric("Avg rentals / hour", f"{f.cnt.mean():.0f}")
k3.metric("Busiest hour", f"{by_hr.idxmax()}:00", f"{by_hr.max():.0f} avg rentals")
k4.metric("Casual-rider share", f"{f.casual.sum() / f.cnt.sum():.0%}")

st.divider()

# ---------- Charts ----------
c1, c2 = st.columns(2)

with c1:
    st.subheader("When do people ride?")
    d = f.groupby(["hr", "Day type"], as_index=False).cnt.mean()
    fig = px.line(d, x="hr", y="cnt", color="Day type", markers=True,
                  labels={"hr": "Hour of day", "cnt": "Avg rentals per hour"})
    fig.update_layout(legend_title_text="", legend=dict(orientation="h", y=-0.25))
    st.plotly_chart(fig, width="stretch")
    st.caption("Working days show two commuter peaks (≈8:00 and 17:00–18:00); "
               "weekends have one broad midday peak.")

with c2:
    st.subheader("Who rides, and when?")
    d = f.groupby("hr")[["casual", "registered"]].mean().reset_index().melt(
        "hr", var_name="Rider type", value_name="Avg rentals per hour")
    fig = px.area(d, x="hr", y="Avg rentals per hour", color="Rider type",
                  labels={"hr": "Hour of day"})
    fig.update_layout(legend_title_text="", legend=dict(orientation="h", y=-0.25))
    st.plotly_chart(fig, width="stretch")
    st.caption("Registered riders drive the commuter peaks; casual riders are a steadier afternoon crowd.")

c3, c4 = st.columns(2)

with c3:
    st.subheader("Weather and temperature")
    f2 = f.assign(Temp=pd.cut(f.temp_c, [-1, 10, 20, 30, 42],
                              labels=["<10 °C", "10–20 °C", "20–30 °C", ">30 °C"]))
    d = f2.groupby(["Temp", "Weather"], observed=True, as_index=False).cnt.mean()
    fig = px.bar(d, x="Temp", y="cnt", color="Weather", barmode="group",
                 category_orders={"Weather": list(WEATHER.values())},
                 labels={"cnt": "Avg rentals per hour", "Temp": "Temperature"})
    fig.update_layout(legend_title_text="", legend=dict(orientation="h", y=-0.25))
    st.plotly_chart(fig, width="stretch")
    st.caption("Warmer and clearer means more rides. Heavy rain/snow has only 3 recorded hours, so read it with care.")

with c4:
    st.subheader("Growth and seasonality")
    d = f.groupby(["Year", "mnth"], as_index=False).cnt.mean()
    d["Year"] = d.Year.astype(str)
    fig = px.line(d, x="mnth", y="cnt", color="Year", markers=True,
                  labels={"mnth": "Month", "cnt": "Avg rentals per hour"})
    fig.update_xaxes(dtick=1)
    fig.update_layout(legend=dict(orientation="h", y=-0.25))
    st.plotly_chart(fig, width="stretch")
    st.caption("Demand peaks in summer/early fall, bottoms out in winter, and 2012 sits well above 2011 all year.")

st.subheader("Weekday × hour heatmap")
d = f.pivot_table(index="Weekday", columns="hr", values="cnt", aggfunc="mean").reindex(DAYS)
fig = px.imshow(d, aspect="auto", color_continuous_scale="YlOrRd",
                labels=dict(x="Hour of day", y="", color="Avg rentals"))
st.plotly_chart(fig, width="stretch")

st.divider()

# ---------- Conclusion ----------
st.header("Key findings")
st.markdown("""
*(Based on the full, unfiltered dataset.)*

**Bike demand is mostly a commuting story, shaped by weather and season, on top of strong growth.**

- **Two kinds of days.** On working days the system peaks at about **525 rentals/hour at 17:00**, with a second
  peak at 8:00. On weekends it peaks at about **370/hour around midday**. Registered riders (81% of all rentals)
  drive the commuter peaks; casual riders make up 32% of weekend rentals but only 13% on working days.
- **Weather matters.** Compared with clear hours, average demand is about **15% lower in mist/cloud** and
  **36% lower in light rain or snow**. Demand rises steadily with temperature: from about 70 rentals/hour
  below 10 °C to about 330 above 30 °C.
- **Seasons and growth.** Summer is the busiest season (~236/hour) and winter the quietest (~111/hour).
  Total rentals grew about **65% from 2011 to 2012** (1.24M to 2.05M).
- **Practical takeaway.** Bike availability matters most at rush hour on warm, dry weekdays; weather forecasts
  and the hour of day are the most useful inputs for predicting demand.
- **Caveat.** These are correlations from two years in one city. Weather, season and growth overlap
  (2012 had a larger system), so the effects above are not fully separated from each other.
""")
