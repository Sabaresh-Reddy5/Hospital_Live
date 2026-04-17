import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import random
import time
import requests
from datetime import datetime
from streamlit_autorefresh import st_autorefresh

import plotly.io as pio

pio.templates.default = "plotly_dark"

st.set_page_config(
    page_title="ER Command Center",
    layout="wide",
    page_icon="🏥"
)

st.markdown("""
<style>

/* Main app */
.stApp {
    background: linear-gradient(180deg, #020617, #0a0f1c);
    color: #e0e6ff;
}

/* Title */
h1 {
    color: #00f5ff;
    text-shadow: 0 0 12px #00f5ff;
}

/* KPI Cards */
[data-testid="metric-container"] {
    background: #020617;
    border: 1px solid rgba(0,245,255,0.3);
    padding: 15px;
    border-radius: 12px;
    box-shadow: 0 0 10px rgba(0,245,255,0.4);
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #020617;
    border-right: 1px solid rgba(0,245,255,0.3);
}

/* Remove white blocks */
.block-container {
    padding-top: 1rem;
    background: transparent;
}

/* Tables */
[data-testid="stDataFrame"] {
    background: #020617;
    border: 1px solid rgba(0,245,255,0.3);
}

/* Alert box fix */
.stAlert {
    background-color: rgba(255,0,76,0.1);
    border: 1px solid #ff004c;
}

/* Chart spacing fix */
.css-1d391kg {
    gap: 1rem;
}

</style>
""", unsafe_allow_html=True)

st.title("🏥 ER COMMAND CENTER - LIVE OPERATIONS")


st_autorefresh(interval=10 * 1000, key="refresh")


if "patients" not in st.session_state:
    st.session_state.patients = pd.DataFrame(columns=[
        "PatientID", "Triage", "WaitTime", "Department", "City", "ArrivalTime"
    ])


departments = ["Cardiology", "Orthopedics", "General", "Neurology", "Emergency"]
cities = ["Chennai", "Coimbatore", "Bangalore", "Hyderabad"]


def generate_patient():
    return {
        "PatientID": f"P{random.randint(1000,9999)}",
        "Triage": random.randint(1, 5),  # 1 = critical
        "WaitTime": random.randint(1, 120),
        "Department": random.choice(departments),
        "City": random.choice(cities),
        "ArrivalTime": datetime.now().strftime("%H:%M:%S")
    }


new_entries = [generate_patient() for _ in range(random.randint(1, 3))]
st.session_state.patients = pd.concat(
    [st.session_state.patients, pd.DataFrame(new_entries)],
    ignore_index=True
)


st.session_state.patients = st.session_state.patients.tail(100)

df = st.session_state.patients

API_KEY = "8d7623acd3e8bebfa3aa5f948da0b485"

def get_weather(city):
    try:
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}"
        res = requests.get(url, timeout=5)

        if res.status_code != 200:
            return "N/A", 0

        data = res.json()

        weather = data["weather"][0]["main"]
        temp = round(data["main"]["temp"] - 273.15, 1)

        return weather, temp

    except Exception as e:
        print("Weather Error:", e)
        return "N/A", 0


cities = ["Chennai", "Coimbatore", "Bangalore", "Hyderabad"]
selected_city = st.selectbox("Select City", cities)
weather, temp = get_weather(selected_city)



occupancy = len(df)
avg_wait = round(df["WaitTime"].mean(), 1) if occupancy > 0 else 0
critical_cases = len(df[df["Triage"] == 1])


col1, col2, col3, col4 = st.columns(4)

col1.metric("🚑 ER Occupancy", occupancy)
col2.metric("⏱ Avg Wait Time (min)", avg_wait)
col3.metric("🔴 Critical Patients", critical_cases)
col4.metric("🌦 Weather Impact", f"{weather} | {temp}°C")

# ALERT
if critical_cases > 5:
    st.error("⚠️ ALERT: High number of CRITICAL patients!")



colA, colB = st.columns(2)

# Department Load
dept_count = df["Department"].value_counts().reset_index()
dept_count.columns = ["Department", "Patients"]

fig1 = px.bar(
    dept_count,
    x="Department",
    y="Patients",
    title="Department Load"
)

colA.plotly_chart(fig1, use_container_width=True)


triage_count = df["Triage"].value_counts().reset_index()
triage_count.columns = ["Triage", "Count"]

fig2 = px.pie(
    triage_count,
    names="Triage",
    values="Count",
    title="Triage Distribution"
)

colB.plotly_chart(fig2, use_container_width=True)


heatmap_data = df.pivot_table(
    index="Department",
    columns="Triage",
    values="WaitTime",
    aggfunc="mean"
).fillna(0)

fig3 = px.imshow(
    heatmap_data,
    title="Wait Time Heatmap"
)

st.plotly_chart(fig3, use_container_width=True)


st.subheader("🧾 Live Patient Feed")
st.dataframe(df.sort_values(by="ArrivalTime", ascending=False), use_container_width=True)


st.subheader("🌦 Weather Impact Analysis")

if weather in ["Rain", "Thunderstorm"]:
    st.warning("🌧 Rain detected → Possible increase in accident cases")
elif temp > 35:
    st.warning("🔥 High temperature → Heatstroke cases may rise")
else:
    st.success("✅ Weather conditions normal")


st.caption("Live ER Simulation Dashboard | Auto-refresh every 30s")

fig1.update_layout(
    paper_bgcolor="#020617",
    plot_bgcolor="#020617",
    font=dict(color="#00f5ff")
)

fig2.update_layout(
    paper_bgcolor="#020617",
    plot_bgcolor="#020617",
    font=dict(color="#00f5ff")
)

fig3.update_layout(
    paper_bgcolor="#020617",
    plot_bgcolor="#020617",
    font=dict(color="#00f5ff")
)
