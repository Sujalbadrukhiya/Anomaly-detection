import os
import time
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.cluster import KMeans
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ---------- App config ----------
st.set_page_config(page_title="AI Cyber Defense Dashboard", layout="wide")

# ---------- Sidebar controls ----------
st.sidebar.header("Controls")
k_value = st.sidebar.slider("K-Means: number of clusters (k)", 2, 6, 3, 1)
alert_threshold = st.sidebar.slider("Alert threshold (Risk %)", 10, 90, 50, 5)
refresh_secs = st.sidebar.slider("Auto-refresh (seconds)", 5, 30, 10, 1)
data_file = "login_data_large.csv"
st.sidebar.write(f"🔄 Auto-refresh every **{refresh_secs}s**")
st.sidebar.write(f"💾 Monitoring: `{data_file}`")

# ---------- Data loader ----------
def load_data(path: str) -> pd.DataFrame:
    if not os.path.exists(path):
        st.error(f"❌ File not found: {path}")
        st.stop()
    df = pd.read_csv(path)
    required = {"hour", "failed_attempts", "country", "country_code"}
    missing = required - set(df.columns)
    if missing:
        st.error(f"❌ Missing columns in CSV: {', '.join(sorted(missing))}")
        st.stop()
    return df


# ---------- Live refresh loop ----------
while True:
    df = load_data(data_file)

    # ---- Step 1: Clustering ----
    X = df[["hour", "failed_attempts", "country_code"]]
    kmeans = KMeans(n_clusters=k_value, random_state=42)
    df["cluster"] = kmeans.fit_predict(X)

    # ---- Step 2: Risk metrics ----
    country_risk = (
        df.groupby("country")["cluster"]
          .value_counts(normalize=True)
          .unstack()
          .fillna(0)
          .rename(columns=lambda c: int(c))
    )
    if 0 not in country_risk.columns:
        country_risk[0] = 0.0
    if 1 not in country_risk.columns:
        country_risk[1] = 0.0
    country_risk["risk_score"] = (country_risk[0]*1.0 + country_risk[1]*0.7) * 100
    country_risk = country_risk.sort_values("risk_score", ascending=False)

    df["is_night"] = df["hour"].apply(lambda x: 1 if (x <= 6 or x >= 22) else 0)
    night_risk = df.groupby("is_night")["cluster"].apply(lambda s: (s == 0).mean() * 100)

    df["risk_final"] = df["is_night"] * 1.5 + df["cluster"].map({0: 2, 1: 1, 2: 0})
    risk_summary = df.groupby("country")["risk_final"].mean().sort_values(ascending=False)

    overall_risk = float(country_risk["risk_score"].mean()) if not country_risk.empty else 0.0

    # --------- ALERT LOGGING & HISTORY ----------
    LOGFILE = "security_alerts.log"

    def write_alert_log(msg: str):
        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        with open(LOGFILE, "a") as f:
            f.write(f"{ts} | {msg}\n")

    if "alert_active" not in st.session_state:
        st.session_state["alert_active"] = False

    is_alert_now = overall_risk >= alert_threshold

    # Start or end logging
    if is_alert_now and not st.session_state["alert_active"]:
        top_countries = ", ".join(
            [f"{c}({v:.1f}%)" for c, v in country_risk["risk_score"].head(3).items()]
        ) if not country_risk.empty else "N/A"
        write_alert_log(
            f"ALERT START | overall={overall_risk:.1f}% >= threshold={alert_threshold}% | top={top_countries}"
        )
        st.session_state["alert_active"] = True

    if (not is_alert_now) and st.session_state["alert_active"]:
        write_alert_log(f"ALERT END   | overall={overall_risk:.1f}% < threshold={alert_threshold}%")
        st.session_state["alert_active"] = False

    # ---------- Dashboard ----------
    st.title("🔐 AI Cyber Defense Dashboard")
    st.caption(f"Last updated: {time.strftime('%H:%M:%S')} • k={k_value} • refresh={refresh_secs}s")

    # Show current alert banner
    if is_alert_now:
        st.error(f"⚠️ High Risk: overall {overall_risk:.1f}% ≥ threshold {alert_threshold}%")
    else:
        st.success(f"✅ Risk Normal: overall {overall_risk:.1f}% < threshold {alert_threshold}%")

    # Show alert history
    st.markdown("### Recent Alert Log")
    if os.path.exists(LOGFILE):
        with open(LOGFILE, "r") as f:
            lines = f.read().strip().splitlines()
        recent = lines[-10:] if lines else []
        if recent:
            for ln in reversed(recent):
                st.write(ln)
        else:
            st.write("_No alerts recorded yet._")
    else:
        st.write("_No alert log file found yet._")

    # ---------- Plots ----------
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=(
            "Cluster Distribution by Country",
            "Country Risk Scores",
            "Day vs Night Risk",
            "Overall Risk by Country"
        )
    )

    # Cluster distribution
    country_cluster_counts = df.groupby("country")["cluster"].value_counts().unstack().fillna(0)
    for c in country_cluster_counts.columns:
        fig.add_trace(
            go.Bar(x=country_cluster_counts.index, y=country_cluster_counts[c], name=f"Cluster {c}"),
            row=1, col=1
        )

    # Country risk
    fig.add_trace(
        go.Bar(x=country_risk.index, y=country_risk["risk_score"], name="Risk Score", marker_color="crimson"),
        row=1, col=2
    )

    # Day vs night risk
    fig.add_trace(
        go.Bar(x=["Daytime", "Nighttime"], y=[night_risk.get(0, 0.0), night_risk.get(1, 0.0)],
               name="High-Risk Rate", marker_color=["skyblue", "darkred"]),
        row=2, col=1
    )

    # Overall risk
    fig.add_trace(
        go.Bar(x=risk_summary.index, y=risk_summary.values, name="Overall Risk", marker_color="orange"),
        row=2, col=2
    )

    fig.update_layout(height=800, width=1000, template="plotly_dark", showlegend=False)
    st.plotly_chart(fig, use_container_width=True, key=f"chart_{time.time()}")

    # ---------- NEW: Alert Timeline Chart ----------
    if os.path.exists(LOGFILE):
        st.markdown("### 🕒 Alert Timeline (Risk Over Time)")

        # Parse the log file
        log_df = []
        with open(LOGFILE, "r") as f:
            for line in f:
                if "ALERT" in line:
                    parts = line.strip().split("|")
                    if len(parts) >= 3:
                        ts_str = parts[0].strip()
                        event = parts[1].strip()
                        try:
                            overall = float(parts[2].split("overall=")[1].split("%")[0])
                        except Exception:
                            overall = None
                        log_df.append({"time": ts_str, "event": event, "risk": overall})

        if log_df:
            timeline_df = pd.DataFrame(log_df)
            timeline_df["time"] = pd.to_datetime(timeline_df["time"])
            timeline_df = timeline_df.sort_values("time")

            # Create the timeline figure
            fig_timeline = go.Figure()

            # Line for overall risk
            fig_timeline.add_trace(
                go.Scatter(
                    x=timeline_df["time"],
                    y=timeline_df["risk"],
                    mode="lines+markers",
                    name="Overall Risk (%)",
                    line=dict(color="skyblue", width=2)
                )
            )

            # Highlight ALERT START/END points
            starts = timeline_df[timeline_df["event"].str.contains("START")]
            ends = timeline_df[timeline_df["event"].str.contains("END")]

            fig_timeline.add_trace(
                go.Scatter(
                    x=starts["time"],
                    y=starts["risk"],
                    mode="markers+text",
                    name="Alert START",
                    marker=dict(color="red", size=10),
                    text=["START"] * len(starts),
                    textposition="top center"
                )
            )

            fig_timeline.add_trace(
                go.Scatter(
                    x=ends["time"],
                    y=ends["risk"],
                    mode="markers+text",
                    name="Alert END",
                    marker=dict(color="green", size=10),
                    text=["END"] * len(ends),
                    textposition="bottom center"
                )
            )

            fig_timeline.update_layout(
                height=400,
                template="plotly_dark",
                xaxis_title="Time",
                yaxis_title="Overall Risk (%)",
                legend_title="Events",
            )

            st.plotly_chart(fig_timeline, use_container_width=True, key=f"timeline_{time.time()}")
        else:
            st.info("No alerts recorded yet — run the simulator to generate activity.")
    


    # ---------- Refresh ----------
    time.sleep(refresh_secs)
    st.rerun()
