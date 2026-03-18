import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import os
from datetime import datetime, timezone, timedelta

# ─────────────────────────────────────────────
# Page Configuration
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="DHT Sensor Dashboard",
    page_icon="🌡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# Constants
# ─────────────────────────────────────────────
DATA_FILE = os.path.join(os.path.dirname(__file__), "..", "sensor_data.json")
IST_OFFSET = pd.Timedelta(hours=5, minutes=30)
SERVER_URL = "http://<YOUR_PC_IP>:5050"  # Update with your PC's local IP

# ─────────────────────────────────────────────
# Custom CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.metric-card {
    background: linear-gradient(135deg, #1e1e2e 0%, #2a2a3e 100%);
    border: 1px solid rgba(139, 92, 246, 0.3);
    border-radius: 16px;
    padding: 20px;
    text-align: center;
    box-shadow: 0 4px 20px rgba(139, 92, 246, 0.15);
    margin-bottom: 12px;
}

.metric-card .label {
    font-size: 0.85rem;
    color: #a0a0c0;
    margin-bottom: 6px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

.metric-card .value {
    font-size: 2.2rem;
    font-weight: 700;
    color: #e0e0ff;
    line-height: 1.1;
}

.metric-card .unit {
    font-size: 1rem;
    color: #8888aa;
    margin-left: 4px;
}

.temp-card .value { color: #f97316; }
.hum-card  .value { color: #38bdf8; }

.status-badge {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.05em;
}

.status-live {
    background: rgba(34, 197, 94, 0.15);
    border: 1px solid rgba(34, 197, 94, 0.4);
    color: #4ade80;
}

.status-offline {
    background: rgba(239, 68, 68, 0.15);
    border: 1px solid rgba(239, 68, 68, 0.4);
    color: #f87171;
}

.section-header {
    font-size: 1rem;
    font-weight: 600;
    color: #c4c4e0;
    margin-bottom: 4px;
    margin-top: 16px;
    border-left: 3px solid #8b5cf6;
    padding-left: 10px;
}

.info-box {
    background: rgba(99, 102, 241, 0.08);
    border: 1px solid rgba(99, 102, 241, 0.25);
    border-radius: 10px;
    padding: 12px 16px;
    font-size: 0.83rem;
    color: #a0a0c0;
    margin: 8px 0;
}

.info-box code {
    background: rgba(255,255,255,0.08);
    padding: 2px 6px;
    border-radius: 4px;
    font-size: 0.82rem;
    color: #e0e0ff;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# Data Loading
# ─────────────────────────────────────────────
def load_sensor_data() -> pd.DataFrame:
    """Load DHT readings from the local JSON file saved by sensor_server.py."""
    if not os.path.exists(DATA_FILE):
        return pd.DataFrame()

    try:
        with open(DATA_FILE, "r") as f:
            records = json.load(f)
        if not records:
            return pd.DataFrame()

        df = pd.DataFrame(records)
        df["created_at"] = pd.to_datetime(df["created_at"], utc=True)
        df["ist_time"] = df["created_at"] + IST_OFFSET
        df["ist_time_str"] = df["ist_time"].dt.strftime("%H:%M:%S")
        df["ist_date_str"] = df["ist_time"].dt.strftime("%Y-%m-%d")
        df["temperature"] = pd.to_numeric(df["temperature"], errors="coerce")
        df["humidity"] = pd.to_numeric(df["humidity"], errors="coerce")
        df.dropna(subset=["temperature", "humidity"], inplace=True)
        df.sort_values("ist_time", inplace=True)
        return df
    except Exception as e:
        st.error(f"Error reading sensor data: {e}")
        return pd.DataFrame()


# ─────────────────────────────────────────────
# Charts
# ─────────────────────────────────────────────
CHART_LAYOUT = dict(
    margin=dict(l=20, r=20, t=50, b=20),
    height=340,
    title_x=0.5,
    plot_bgcolor="rgba(20,20,35,0.6)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(size=12, color="#c4c4e0"),
    xaxis=dict(
        showgrid=True,
        gridcolor="rgba(255,255,255,0.05)",
        tickformat="%H:%M",
        nticks=12,
        title=None,
    ),
    yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.05)"),
    hovermode="x unified",
)


def create_temperature_chart(df: pd.DataFrame):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["ist_time"],
        y=df["temperature"],
        mode="lines+markers",
        name="Temperature",
        line=dict(color="#f97316", width=2.5, shape="spline"),
        marker=dict(size=4, color="#f97316"),
        customdata=df[["ist_time_str", "ist_date_str"]].values,
        hovertemplate=(
            "<b>Date</b>: %{customdata[1]}<br>"
            "<b>Time</b>: %{customdata[0]}<br>"
            "<b>Temperature</b>: %{y:.1f}°C<extra></extra>"
        ),
        fill="tozeroy",
        fillcolor="rgba(249,115,22,0.08)",
    ))
    layout = dict(CHART_LAYOUT)
    layout["title"] = "🌡️ Temperature over Time (IST)"
    layout["yaxis"] = dict(title="°C", showgrid=True, gridcolor="rgba(255,255,255,0.05)")
    fig.update_layout(**layout)
    return fig


def create_humidity_chart(df: pd.DataFrame):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["ist_time"],
        y=df["humidity"],
        mode="lines+markers",
        name="Humidity",
        line=dict(color="#38bdf8", width=2.5, shape="spline"),
        marker=dict(size=4, color="#38bdf8"),
        customdata=df[["ist_time_str", "ist_date_str"]].values,
        hovertemplate=(
            "<b>Date</b>: %{customdata[1]}<br>"
            "<b>Time</b>: %{customdata[0]}<br>"
            "<b>Humidity</b>: %{y:.1f}%<extra></extra>"
        ),
        fill="tozeroy",
        fillcolor="rgba(56,189,248,0.08)",
    ))
    layout = dict(CHART_LAYOUT)
    layout["title"] = "💧 Humidity over Time (IST)"
    layout["yaxis"] = dict(title="%", showgrid=True, gridcolor="rgba(255,255,255,0.05)")
    fig.update_layout(**layout)
    return fig


# ─────────────────────────────────────────────
# Sidebar Readings
# ─────────────────────────────────────────────
def display_sidebar(df: pd.DataFrame):
    st.sidebar.markdown("## 🛰️ Live Readings")

    if df.empty:
        st.sidebar.warning("No data yet. Start the sensor server and NodeMCU.")
        return

    latest = df.iloc[-1]
    temp = latest["temperature"]
    hum = latest["humidity"]

    # Temperature card
    st.sidebar.markdown(f"""
    <div class="metric-card temp-card">
        <div class="label">🌡️ Temperature</div>
        <div class="value">{temp:.1f}<span class="unit">°C</span></div>
    </div>
    """, unsafe_allow_html=True)

    # Humidity card
    st.sidebar.markdown(f"""
    <div class="metric-card hum-card">
        <div class="label">💧 Humidity</div>
        <div class="value">{hum:.1f}<span class="unit">%</span></div>
    </div>
    """, unsafe_allow_html=True)

    # Time info
    st.sidebar.markdown(
        f"**Last Reading (IST):** {latest['ist_time_str']}"
    )
    st.sidebar.caption(f"Date: {latest['ist_date_str']}")

    # Stats summary
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📊 Session Stats")
    col1, col2 = st.sidebar.columns(2)
    col1.metric("Total Readings", len(df))
    col2.metric("Temp Range", f"{df['temperature'].min():.1f}–{df['temperature'].max():.1f}")

    # Server setup guide
    st.sidebar.markdown("---")
    with st.sidebar.expander("⚙️ Server Setup Guide", expanded=False):
        st.markdown(f"""
**1. Install Flask:**
```
pip install flask
```
**2. Run the server:**
```
python sensor_server.py
```
**3. NodeMCU POST endpoint:**
```
http://<PC_IP>:5050/data
```
**4. POST body from NodeMCU:**
```json
{{"temperature": 28.5, "humidity": 65.0}}
```
        """)


# ─────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────
def main():
    # ── Header ──
    col_title, col_status = st.columns([3, 1])
    with col_title:
        st.title("🌡️ DHT Sensor Dashboard")
        st.caption("Real-time temperature & humidity monitoring via NodeMCU")

    df = load_sensor_data()

    with col_status:
        st.markdown("<br>", unsafe_allow_html=True)
        if not df.empty:
            st.markdown(
                '<span class="status-badge status-live">● LIVE</span>',
                unsafe_allow_html=True,
            )
            st.caption(f"{len(df)} readings loaded")
        else:
            st.markdown(
                '<span class="status-badge status-offline">● NO DATA</span>',
                unsafe_allow_html=True,
            )

    # ── Sidebar ──
    display_sidebar(df)

    # ── Setup instructions when no data ──
    if df.empty:
        st.markdown("---")
        st.info("📡 **No sensor data found yet.** Follow the steps below to connect your NodeMCU.")

        c1, c2 = st.columns(2)

        with c1:
            st.markdown("### 🖥️ Step 1: Run the Server (on your PC)")
            st.code("pip install flask\npython sensor_server.py", language="bash")
            st.markdown("Find your PC's local IP:")
            st.code("ipconfig", language="bash")
            st.caption("Look for the **IPv4 Address** under your Wi-Fi adapter.")

        with c2:
            st.markdown("### 📟 Step 2: NodeMCU Arduino Code")
            st.code("""
#include <ESP8266WiFi.h>
#include <ESP8266HTTPClient.h>
#include <DHT.h>

#define DHTPIN D4
#define DHTTYPE DHT11       // or DHT22

const char* ssid     = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";
const char* serverURL = "http://192.168.x.x:5050/data";

DHT dht(DHTPIN, DHTTYPE);
WiFiClient client;

void setup() {
  Serial.begin(115200);
  dht.begin();
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500); Serial.print(".");
  }
  Serial.println("WiFi connected!");
}

void loop() {
  float temp = dht.readTemperature();
  float hum  = dht.readHumidity();

  if (!isnan(temp) && !isnan(hum)) {
    if (WiFi.status() == WL_CONNECTED) {
      HTTPClient http;
      http.begin(client, serverURL);
      http.addHeader("Content-Type", "application/json");

      String body = "{\\"temperature\\":" + String(temp, 1) +
                    ",\\"humidity\\":" + String(hum, 1) + "}";
      int code = http.POST(body);
      Serial.println("HTTP code: " + String(code));
      http.end();
    }
  }
  delay(30000); // Send every 30 seconds
}
""", language="cpp")

        st.markdown("---")
        if st.button("🔄 Refresh (check for data)"):
            st.rerun()
        return

    # ── Charts ──
    st.markdown("---")
    col_temp, col_hum = st.columns(2)

    with col_temp:
        st.plotly_chart(create_temperature_chart(df), use_container_width=True)

    with col_hum:
        st.plotly_chart(create_humidity_chart(df), use_container_width=True)

    # ── Stats ──
    st.markdown("---")
    s1, s2, s3, s4 = st.columns(4)
    s1.metric("📊 Total Readings", len(df))
    s2.metric("🌡️ Avg Temperature", f"{df['temperature'].mean():.1f} °C")
    s3.metric("💧 Avg Humidity", f"{df['humidity'].mean():.1f} %")
    latest_ago = (
        datetime.now(timezone.utc) - df.iloc[-1]["created_at"].to_pydatetime()
    )
    seconds_ago = int(latest_ago.total_seconds())
    if seconds_ago < 60:
        ago_str = f"{seconds_ago}s ago"
    elif seconds_ago < 3600:
        ago_str = f"{seconds_ago // 60}m ago"
    else:
        ago_str = f"{seconds_ago // 3600}h ago"
    s4.metric("🕒 Last Reading", ago_str)

    # ── Raw Data Table ──
    with st.expander("📋 Raw Data Table"):
        display_df = df[["ist_date_str", "ist_time_str", "temperature", "humidity"]].copy()
        display_df.columns = ["Date (IST)", "Time (IST)", "Temperature (°C)", "Humidity (%)"]
        st.dataframe(display_df.tail(50), use_container_width=True)

    # ── Refresh ──
    st.markdown("---")
    col_btn, col_info = st.columns([1, 3])
    with col_btn:
        if st.button("🔄 Refresh Data"):
            st.rerun()
    with col_info:
        now_ist = datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)
        st.caption(f"Dashboard last refreshed at {now_ist.strftime('%H:%M:%S')} IST")


if __name__ == "__main__":
    main()
