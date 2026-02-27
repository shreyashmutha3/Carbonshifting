"""
CarbonShift AI — Professional Dashboard v3.0
9-tab Streamlit dashboard with Plotly visualizations for carbon-aware
workload scheduling, ML forecasting, GPU optimization, job queue,
alerts, and organization carbon tracking.
"""

import json
import streamlit as st
import requests
import plotly.graph_objects as go
from datetime import datetime, timedelta

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
API_BASE = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="CarbonShift AI",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Custom CSS
# ---------------------------------------------------------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    * { font-family: 'Inter', sans-serif; }

    .main-header {
        background: linear-gradient(135deg, #0d9373 0%, #0a6b54 50%, #064e3b 100%);
        padding: 1.5rem 2rem; border-radius: 16px; margin-bottom: 1.5rem;
        box-shadow: 0 8px 32px rgba(13, 147, 115, 0.25);
    }
    .main-header h1 { color: white; margin: 0; font-size: 2rem; font-weight: 700; }
    .main-header p { color: rgba(255,255,255,0.8); margin: 0.25rem 0 0 0; font-size: 0.95rem; }

    .metric-card {
        background: linear-gradient(145deg, #1a1f2e, #151923);
        border: 1px solid rgba(0, 212, 170, 0.15); border-radius: 12px;
        padding: 1.2rem 1.5rem; text-align: center;
        transition: transform 0.2s, box-shadow 0.2s;
    }
    .metric-card:hover { transform: translateY(-2px); box-shadow: 0 8px 24px rgba(0,212,170,0.1); }
    .metric-card .label { color: #8892a4; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1px; font-weight: 500; }
    .metric-card .value { color: #00d4aa; font-size: 1.6rem; font-weight: 700; margin: 0.3rem 0; }
    .metric-card .unit { color: #5a6478; font-size: 0.72rem; }

    .rec-box {
        background: linear-gradient(135deg, rgba(0,212,170,0.1), rgba(0,212,170,0.03));
        border: 1px solid rgba(0, 212, 170, 0.3); border-radius: 12px;
        padding: 1.2rem 1.5rem; margin: 1rem 0; font-size: 1rem; line-height: 1.6;
    }

    .status-badge { padding: 0.2rem 0.6rem; border-radius: 6px; font-size: 0.75rem; font-weight: 600; }
    .status-PENDING { background: rgba(255,209,102,0.2); color: #ffd166; }
    .status-SCHEDULED { background: rgba(0,150,255,0.2); color: #0096ff; }
    .status-RUNNING { background: rgba(0,212,170,0.2); color: #00d4aa; }
    .status-COMPLETED { background: rgba(0,212,170,0.3); color: #00d4aa; }
    .status-CANCELLED { background: rgba(255,107,107,0.2); color: #ff6b6b; }
    .status-FAILED { background: rgba(255,107,107,0.3); color: #ff6b6b; }

    .alert-box-active {
        background: rgba(255,209,102,0.08); border: 1px solid rgba(255,209,102,0.3);
        border-radius: 10px; padding: 1rem; margin: 0.5rem 0;
    }
    .alert-box-triggered {
        background: rgba(255,107,107,0.08); border: 1px solid rgba(255,107,107,0.3);
        border-radius: 10px; padding: 1rem; margin: 0.5rem 0;
    }

    div[data-testid="stTabs"] button { font-weight: 600; font-size: 0.9rem; }
    #MainMenu {visibility: hidden;} footer {visibility: hidden;} header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown("""
<div class="main-header">
    <h1>🌍 CarbonShift AI</h1>
    <p>Carbon-aware workload scheduling — optimize when, where, and how to run compute for minimal CO₂ impact</p>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### ⚙️ Configuration")
    st.markdown("---")
    try:
        zones_resp = requests.get(f"{API_BASE}/zones", timeout=3)
        zone_data = zones_resp.json().get("zones", {})
    except Exception:
        zone_data = {"IN": "India", "DE": "Germany", "US-CAL-CISO": "California (US)"}

    zone_options = {f"{v} ({k})": k for k, v in zone_data.items()}
    selected_zone_label = st.selectbox("🌐 Primary Region", options=list(zone_options.keys()), index=0)
    primary_zone = zone_options[selected_zone_label]

    st.markdown("---")
    st.markdown("<div style='color:#5a6478;font-size:0.72rem;text-align:center;'>Powered by ElectricityMaps API<br>v3.0.0</div>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def mc(label, value, unit=""):
    st.markdown(f'<div class="metric-card"><div class="label">{label}</div><div class="value">{value}</div><div class="unit">{unit}</div></div>', unsafe_allow_html=True)

def dark_layout(title="", height=400):
    return dict(
        title=dict(text=title, font=dict(size=16, color="white")),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#8892a4", family="Inter"),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
        xaxis=dict(showgrid=False),
        height=height, margin=dict(t=50, b=40),
    )

def status_badge(status):
    return f'<span class="status-badge status-{status}">{status}</span>'

def parse_dt(s):
    try: return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception: return None


# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------
tab_optimize, tab_forecast, tab_ai, tab_gpu, tab_jobs, tab_alerts, tab_org, tab_region, tab_budget = st.tabs([
    "⚡ Optimize", "📈 Forecast", "🤖 AI Forecast", "🎮 GPU Optimizer",
    "📋 Job Queue", "🔔 Alerts", "🏢 Organization", "🌍 Multi-Region", "💰 Carbon Budget",
])


# ═══════════════════════════════════════════════════════════════════════════
# TAB 1 — Optimize
# ═══════════════════════════════════════════════════════════════════════════
with tab_optimize:
    ci, cr = st.columns([1, 2])
    with ci:
        st.markdown("### 🏷️ Workload Details")
        workload = st.text_input("Workload Name", value="ML Training Job", key="o_wl")
        energy = st.number_input("Energy (kWh)", min_value=0.1, value=10.0, step=0.5, key="o_en")
        use_dl = st.checkbox("Set deadline", key="o_dl_chk")
        deadline_str = None
        if use_dl:
            dl_date = st.date_input("Deadline date", key="o_dl_d")
            dl_time = st.time_input("Deadline time", key="o_dl_t")
            deadline_str = datetime.combine(dl_date, dl_time).isoformat()
        opt_btn = st.button("🚀 Optimize Schedule", use_container_width=True, type="primary", key="o_btn")
    with cr:
        if opt_btn and workload:
            with st.spinner("Analyzing..."):
                try:
                    params = {"workload": workload, "energy": energy, "zone": primary_zone}
                    if deadline_str:
                        params["deadline"] = deadline_str
                    resp = requests.get(f"{API_BASE}/optimize", params=params, timeout=15)
                    resp.raise_for_status()
                    data = resp.json()
                    st.markdown(f'<div class="rec-box">💡 {data["recommendation"]}</div>', unsafe_allow_html=True)
                    m1, m2, m3, m4 = st.columns(4)
                    with m1: mc("Intensity", f'{data["current_intensity"]}', "gCO₂/kWh")
                    with m2: mc("Run Now", f'{data["current_emission"]}', "kg CO₂")
                    with m3: mc("Best Time", f'{data["best_emission"]}', "kg CO₂")
                    with m4: mc("Savings", f'{data["savings_percent"]}%', f'\u20b9{data.get("savings_inr", 0)} saved')
                    st.markdown("---")
                    fig = go.Figure()
                    fig.add_trace(go.Bar(x=["Run Now", "Best Time"], y=[data["current_emission"], data["best_emission"]],
                                        marker=dict(color=["#ff6b6b", "#00d4aa"], cornerradius=8),
                                        text=[f'{data["current_emission"]} kg', f'{data["best_emission"]} kg'],
                                        textposition="outside", textfont=dict(color="white", size=14)))
                    fig.update_layout(**dark_layout("CO₂ Emission Comparison", 320))
                    fig.update_layout(yaxis_title="kg CO₂")
                    st.plotly_chart(fig, use_container_width=True)
                except Exception as e:
                    st.error(f"Error: {e}")
        elif not opt_btn:
            st.info("👈 Enter workload details and click **Optimize Schedule** to get started.")


# ═══════════════════════════════════════════════════════════════════════════
# TAB 2 — Forecast (Polynomial)
# ═══════════════════════════════════════════════════════════════════════════
with tab_forecast:
    st.markdown("### 📈 24-Hour Carbon Intensity Forecast")
    if st.button("🔄 Load Forecast", use_container_width=True, key="f_btn"):
        with st.spinner("Fetching..."):
            try:
                data = requests.get(f"{API_BASE}/predict/{primary_zone}", timeout=15).json()
                hist = data.get("history", [])
                preds = data.get("predictions", [])
                bw = data.get("best_window")
                ht, hv = [], []
                for h in hist:
                    t = parse_dt(h["datetime"])
                    if t: ht.append(t); hv.append(h["carbonIntensity"])
                pt, pv = [], []
                for p in preds:
                    t = parse_dt(p["datetime"])
                    if t: pt.append(t); pv.append(p["predicted_intensity"])
                if bw:
                    b1, b2, b3 = st.columns(3)
                    with b1: mc("Current Avg", f"{sum(hv[-3:])/max(len(hv[-3:]),1):.0f}", "gCO₂/kWh")
                    with b2:
                        bt = parse_dt(bw["best_time"])
                        mc("Best Time", bt.strftime("%H:%M UTC") if bt else "N/A", bt.strftime("%b %d") if bt else "")
                    with b3: mc("Best Intensity", f'{bw["best_intensity"]}', "gCO₂/kWh")
                fig = go.Figure()
                if ht: fig.add_trace(go.Scatter(x=ht, y=hv, mode="lines", name="Historical", line=dict(color="#00d4aa", width=2), fill="tozeroy", fillcolor="rgba(0,212,170,0.08)"))
                if pt:
                    bx = ([ht[-1]] + pt) if ht else pt
                    by = ([hv[-1]] + pv) if hv else pv
                    fig.add_trace(go.Scatter(x=bx, y=by, mode="lines", name="Predicted", line=dict(color="#ffd166", width=2, dash="dash"), fill="tozeroy", fillcolor="rgba(255,209,102,0.06)"))
                if bw:
                    bt = parse_dt(bw["best_time"])
                    if bt: fig.add_trace(go.Scatter(x=[bt], y=[bw["best_intensity"]], mode="markers+text", name="Best Window", marker=dict(color="#00d4aa", size=14, symbol="star", line=dict(width=2, color="white")), text=["Best"], textposition="top center", textfont=dict(color="#00d4aa", size=12)))
                fig.update_layout(**dark_layout(f"Carbon Intensity — {primary_zone}", 420))
                fig.update_layout(yaxis_title="gCO₂/kWh", xaxis_title="Time (UTC)", legend=dict(orientation="h", y=-0.15))
                st.plotly_chart(fig, use_container_width=True)
            except Exception as e:
                st.error(f"Error: {e}")
    else:
        st.info("Click **Load Forecast** to generate a 24-hour prediction.")


# ═══════════════════════════════════════════════════════════════════════════
# TAB 3 — AI Forecast (LSTM + XGBoost)
# ═══════════════════════════════════════════════════════════════════════════
with tab_ai:
    st.markdown("### 🤖 ML-Powered Carbon Forecast")
    st.caption("Uses LSTM neural network + XGBoost ensemble for higher accuracy predictions")
    if st.button("🧠 Generate AI Forecast", use_container_width=True, type="primary", key="ai_btn"):
        with st.spinner("Training models and generating forecast..."):
            try:
                data = requests.get(f"{API_BASE}/forecast/{primary_zone}", timeout=60).json()
                models = data.get("models_available", {})
                weights = data.get("weights", {})
                ensemble = data.get("predictions", [])
                xgb_preds = data.get("xgboost_predictions", [])
                lstm_preds = data.get("lstm_predictions", [])
                hist = data.get("history", [])
                bw = data.get("best_window")
                metrics = data.get("training_metrics", {}).get("models", {})

                # Model status cards
                m1, m2, m3 = st.columns(3)
                with m1: mc("XGBoost", "✅ Active" if models.get("xgboost") else "❌ N/A", f"Weight: {weights.get('xgboost', 0):.0%}")
                with m2: mc("LSTM", "✅ Active" if models.get("lstm") else "❌ N/A", f"Weight: {weights.get('lstm', 0):.0%}")
                with m3:
                    if bw: mc("Best Window", parse_dt(bw["best_time"]).strftime("%H:%M UTC") if parse_dt(bw["best_time"]) else "N/A", f'{bw["best_intensity"]} gCO₂/kWh')
                    else: mc("Best Window", "N/A", "")

                # Model accuracy
                if metrics:
                    st.markdown("#### Model Performance")
                    ac1, ac2 = st.columns(2)
                    xm = metrics.get("xgboost", {})
                    lm = metrics.get("lstm", {})
                    with ac1:
                        if xm.get("val_mae"): mc("XGBoost MAE", f'{xm["val_mae"]}', f'RMSE: {xm.get("val_rmse", "N/A")}')
                    with ac2:
                        if lm.get("val_mae"): mc("LSTM MAE", f'{lm["val_mae"]}', f'RMSE: {lm.get("val_rmse", "N/A")}')

                # Multi-model comparison chart
                fig = go.Figure()
                ht, hv = [], []
                for h in hist:
                    t = parse_dt(h["datetime"])
                    if t: ht.append(t); hv.append(h["carbonIntensity"])
                if ht: fig.add_trace(go.Scatter(x=ht, y=hv, mode="lines", name="Historical", line=dict(color="#00d4aa", width=2)))

                # XGBoost
                if xgb_preds:
                    xt = [parse_dt(p["datetime"]) for p in xgb_preds if parse_dt(p["datetime"])]
                    xv = [p["predicted_intensity"] for p in xgb_preds]
                    bx = ([ht[-1]] + xt) if ht else xt
                    by = ([hv[-1]] + xv) if hv else xv
                    fig.add_trace(go.Scatter(x=bx, y=by, mode="lines", name="XGBoost", line=dict(color="#ff6b6b", width=2, dash="dot")))
                # LSTM
                if lstm_preds:
                    lt = [parse_dt(p["datetime"]) for p in lstm_preds if parse_dt(p["datetime"])]
                    lv = [p["predicted_intensity"] for p in lstm_preds]
                    bx = ([ht[-1]] + lt) if ht else lt
                    by = ([hv[-1]] + lv) if hv else lv
                    fig.add_trace(go.Scatter(x=bx, y=by, mode="lines", name="LSTM", line=dict(color="#a855f7", width=2, dash="dash")))
                # Ensemble
                if ensemble:
                    et = [parse_dt(p["datetime"]) for p in ensemble if parse_dt(p["datetime"])]
                    ev = [p["predicted_intensity"] for p in ensemble]
                    bx = ([ht[-1]] + et) if ht else et
                    by = ([hv[-1]] + ev) if hv else ev
                    fig.add_trace(go.Scatter(x=bx, y=by, mode="lines", name="Ensemble", line=dict(color="#ffd166", width=3)))

                fig.update_layout(**dark_layout(f"AI Carbon Forecast — {primary_zone}", 450))
                fig.update_layout(yaxis_title="gCO₂/kWh", xaxis_title="Time (UTC)", legend=dict(orientation="h", y=-0.15))
                st.plotly_chart(fig, use_container_width=True)
            except Exception as e:
                st.error(f"Error: {e}")
    else:
        st.info("Click **Generate AI Forecast** to train LSTM + XGBoost models and predict 24 hours ahead.")


# ═══════════════════════════════════════════════════════════════════════════
# TAB 4 — GPU Optimizer
# ═══════════════════════════════════════════════════════════════════════════
with tab_gpu:
    st.markdown("### 🎮 GPU-Aware Carbon Optimizer")
    # Fetch profiles
    try:
        gpu_data = requests.get(f"{API_BASE}/gpu-profiles", timeout=5).json()
        gpu_list = [p["name"] for p in gpu_data.get("profiles", [])]
    except Exception:
        gpu_list = ["NVIDIA A100", "NVIDIA H100", "AMD MI300X"]

    gc1, gc2, gc3 = st.columns(3)
    with gc1:
        sel_gpu = st.selectbox("GPU Model", gpu_list, key="g_gpu")
        gpu_count = st.number_input("GPU Count", min_value=1, value=1, key="g_cnt")
    with gc2:
        duration = st.number_input("Duration (hours)", min_value=0.1, value=2.0, step=0.5, key="g_dur")
        util = st.slider("Utilization %", 10, 100, 80, key="g_util")
    with gc3:
        g_dl = st.checkbox("Set deadline", key="g_dl_chk")
        g_deadline = None
        if g_dl:
            gd_d = st.date_input("Date", key="g_dl_d")
            gd_t = st.time_input("Time", key="g_dl_t")
            g_deadline = datetime.combine(gd_d, gd_t).isoformat()
        gpu_btn = st.button("⚡ Optimize GPU Workload", use_container_width=True, type="primary", key="g_btn")

    if gpu_btn:
        with st.spinner("Calculating GPU emissions..."):
            try:
                payload = {"gpu_type": sel_gpu, "duration_hours": duration, "zone": primary_zone, "gpu_count": gpu_count, "utilization": util / 100}
                if g_deadline: payload["deadline"] = g_deadline
                resp = requests.post(f"{API_BASE}/optimize-gpu", json=payload, timeout=15)
                resp.raise_for_status()
                data = resp.json()
                gpu_info = data.get("gpu", {})
                sched = data.get("schedule", {})

                st.markdown(f'<div class="rec-box">💡 {sched.get("recommendation", "N/A")}</div>', unsafe_allow_html=True)

                m1, m2, m3, m4 = st.columns(4)
                with m1: mc("GPU Power", f'{gpu_info.get("avg_power_watts", 0):.0f}', "Watts avg")
                with m2: mc("Energy", f'{gpu_info.get("energy_kwh", 0)}', "kWh")
                with m3: mc("Run Now CO₂", f'{sched.get("current_emission", 0)}', "kg")
                with m4: mc("Best CO₂", f'{sched.get("best_emission", 0)}', f'Save ₹{sched.get("savings_inr", 0)}')

                # GPU comparison chart
                st.markdown("---")
                st.markdown("#### GPU Comparison")
                comp = requests.get(f"{API_BASE}/gpu-compare", params={"gpus": gpu_list[:6], "duration": duration, "zone": primary_zone}, timeout=10).json()
                comps = comp.get("comparisons", [])
                if comps:
                    fig = go.Figure()
                    names = [c["gpu_type"] for c in comps]
                    emissions = [c["emission_kg"] for c in comps]
                    energies = [c["energy_kwh"] for c in comps]
                    n = len(comps)
                    colors = [f"rgba({int(255*i/max(n-1,1))},{int(212*(1-i/max(n-1,1)))},{int(170*(1-i/max(n-1,1)))},0.85)" for i in range(n)]
                    fig.add_trace(go.Bar(x=names, y=emissions, marker=dict(color=colors, cornerradius=8),
                                        text=[f"{e} kg" for e in emissions], textposition="outside", textfont=dict(color="white", size=12)))
                    fig.update_layout(**dark_layout(f"GPU CO₂ Emissions ({duration}h)", 350))
                    fig.update_layout(yaxis_title="kg CO₂")
                    st.plotly_chart(fig, use_container_width=True)
            except Exception as e:
                st.error(f"Error: {e}")
    else:
        st.info("Select a GPU, duration, and click **Optimize GPU Workload**.")


# ═══════════════════════════════════════════════════════════════════════════
# TAB 5 — Job Queue
# ═══════════════════════════════════════════════════════════════════════════
with tab_jobs:
    st.markdown("### 📋 Carbon-Aware Job Queue")
    jc1, jc2 = st.columns([1, 2])

    with jc1:
        st.markdown("#### Submit New Job")
        j_name = st.text_input("Job Name", value="Training Run", key="j_name")
        j_energy = st.number_input("Energy (kWh)", min_value=0.1, value=10.0, key="j_en")
        j_gpu = st.selectbox("GPU (optional)", ["None"] + gpu_list, key="j_gpu")
        j_dur = st.number_input("GPU Duration (h)", min_value=0.1, value=2.0, key="j_dur") if j_gpu != "None" else None
        j_dl = st.checkbox("Set deadline", key="j_dl_chk")
        j_deadline = None
        if j_dl:
            jd_d = st.date_input("Date", key="j_dl_d")
            jd_t = st.time_input("Time", key="j_dl_t")
            j_deadline = datetime.combine(jd_d, jd_t).isoformat()
        if st.button("📤 Submit Job", use_container_width=True, type="primary", key="j_sub"):
            payload = {"name": j_name, "energy_kwh": j_energy, "zone": primary_zone}
            if j_gpu != "None": payload["gpu_type"] = j_gpu; payload["gpu_duration_hours"] = j_dur
            if j_deadline: payload["deadline"] = j_deadline
            try:
                r = requests.post(f"{API_BASE}/jobs", json=payload, timeout=10).json()
                if "error" not in r:
                    st.success(f"Job #{r['id']} submitted!")
                else:
                    st.error(r["error"])
            except Exception as e:
                st.error(f"Error: {e}")

        st.markdown("---")
        if st.button("⚙️ Process Queue", use_container_width=True, key="j_proc"):
            try:
                r = requests.post(f"{API_BASE}/jobs/process", timeout=30).json()
                st.success(f"Scheduled {r['count']} jobs")
            except Exception as e:
                st.error(f"Error: {e}")

    with jc2:
        st.markdown("#### Job Queue")
        if st.button("🔄 Refresh", key="j_ref"):
            pass  # triggers rerun
        try:
            stats = requests.get(f"{API_BASE}/jobs/stats", timeout=5).json()
            sm1, sm2, sm3, sm4 = st.columns(4)
            with sm1: mc("Total Jobs", str(stats.get("total_jobs", 0)), "")
            statuses = stats.get("by_status", {})
            with sm2: mc("Pending", str(statuses.get("PENDING", 0)), "")
            with sm3: mc("Scheduled", str(statuses.get("SCHEDULED", 0)), "")
            with sm4: mc("Completed", str(statuses.get("COMPLETED", 0)), "")

            jobs_data = requests.get(f"{API_BASE}/jobs", params={"limit": 20}, timeout=5).json()
            jobs_list = jobs_data.get("jobs", [])
            if jobs_list:
                for j in jobs_list:
                    with st.container():
                        c1, c2, c3, c4, c5 = st.columns([2, 1.5, 1.5, 1.5, 1])
                        c1.markdown(f"**{j['name']}** {status_badge(j['status'])}", unsafe_allow_html=True)
                        c2.caption(f"⚡ {j['energy_kwh']} kWh | {j['zone']}")
                        c3.caption(f"{'🎮 ' + j['gpu_type'] if j.get('gpu_type') else '💻 CPU'}")
                        em = j.get('emission_kg')
                        c4.caption(f"{'🌿 ' + str(round(em, 2)) + ' kg CO₂' if em else '⏳ Pending'}")
                        if j['status'] in ('PENDING', 'SCHEDULED'):
                            if c5.button("❌", key=f"jc_{j['id']}"):
                                requests.post(f"{API_BASE}/jobs/{j['id']}/cancel", timeout=5)
                                st.rerun()
                        elif j['status'] == 'SCHEDULED':
                            if c5.button("✅", key=f"jd_{j['id']}"):
                                requests.post(f"{API_BASE}/jobs/{j['id']}/complete", timeout=5)
                                st.rerun()
            else:
                st.info("No jobs in queue. Submit a job to get started.")
        except Exception as e:
            st.error(f"Error loading jobs: {e}")


# ═══════════════════════════════════════════════════════════════════════════
# TAB 6 — Alerts
# ═══════════════════════════════════════════════════════════════════════════
with tab_alerts:
    st.markdown("### 🔔 Carbon Intensity Alerts")
    ac1, ac2 = st.columns([1, 2])

    with ac1:
        st.markdown("#### Create Alert Rule")
        a_thresh = st.number_input("Threshold (gCO₂/kWh)", min_value=50.0, value=500.0, step=50.0, key="a_th")
        a_dir = st.selectbox("Direction", ["above", "below"], key="a_dir")
        a_type = st.selectbox("Type", ["HIGH_INTENSITY", "LOW_CARBON_WINDOW", "BUDGET_WARNING"], key="a_type")
        if st.button("➕ Create Alert", use_container_width=True, type="primary", key="a_create"):
            try:
                payload = {"zone": primary_zone, "threshold": a_thresh, "direction": a_dir, "alert_type": a_type}
                r = requests.post(f"{API_BASE}/alerts", json=payload, timeout=5).json()
                if "error" not in r: st.success(f"Alert #{r['id']} created!")
                else: st.error(r["error"])
            except Exception as e:
                st.error(f"Error: {e}")

        st.markdown("---")
        if st.button("🔍 Check Alerts Now", use_container_width=True, key="a_check"):
            try:
                r = requests.post(f"{API_BASE}/alerts/check", timeout=10).json()
                triggered = r.get("triggered", [])
                if triggered:
                    for t in triggered:
                        st.markdown(f'<div class="alert-box-triggered">{t["message"]}</div>', unsafe_allow_html=True)
                else:
                    st.success("No alerts triggered!")
            except Exception as e:
                st.error(f"Error: {e}")

    with ac2:
        st.markdown("#### Active Alerts")
        if st.button("🔄 Refresh Alerts", key="a_ref"): pass
        try:
            alerts_data = requests.get(f"{API_BASE}/alerts", params={"active_only": True}, timeout=5).json()
            alerts_list = alerts_data.get("alerts", [])
            if alerts_list:
                for a in alerts_list:
                    icon = "⚠️" if a["direction"] == "above" else "🟢"
                    with st.container():
                        c1, c2, c3, c4 = st.columns([3, 2, 2, 1])
                        c1.markdown(f"{icon} **{a['zone']}** — {a['direction']} {a['threshold']} gCO₂/kWh")
                        c2.caption(f"Type: {a['alert_type']}")
                        c3.caption(f"Triggered {a.get('trigger_count', 0)}x")
                        if c4.button("🗑️", key=f"ad_{a['id']}"):
                            requests.post(f"{API_BASE}/alerts/{a['id']}/dismiss", timeout=5)
                            st.rerun()
            else:
                st.info("No active alerts. Create one to start monitoring.")
        except Exception as e:
            st.error(f"Error: {e}")


# ═══════════════════════════════════════════════════════════════════════════
# TAB 7 — Organization
# ═══════════════════════════════════════════════════════════════════════════
with tab_org:
    st.markdown("### 🏢 Organization Carbon Dashboard")

    # --- Global Impact Comparison (always visible) ---
    try:
        orgs_resp = requests.get(f"{API_BASE}/organizations", timeout=5).json()
        orgs_list = orgs_resp.get("organizations", [])
    except Exception:
        orgs_list = []

    if orgs_list:
        st.markdown("#### 🌐 Global Organization Impact")
        sorted_orgs = sorted(orgs_list, key=lambda o: o.get("total_emission", 0), reverse=True)
        org_labels = [o["name"] for o in sorted_orgs]
        emissions = [o["total_emission"] for o in sorted_orgs]
        savings = [o["total_savings"] for o in sorted_orgs]

        fig_impact = go.Figure()
        fig_impact.add_trace(go.Bar(
            name="Total Emissions", x=org_labels, y=emissions,
            marker=dict(color="#ff6b6b", cornerradius=6),
            text=[f"{e:,.0f} kg" for e in emissions], textposition="outside",
            textfont=dict(color="#ff6b6b", size=10),
        ))
        fig_impact.add_trace(go.Bar(
            name="CO₂ Saved", x=org_labels, y=savings,
            marker=dict(color="#00d4aa", cornerradius=6),
            text=[f"{s:,.0f} kg" for s in savings], textposition="outside",
            textfont=dict(color="#00d4aa", size=10),
        ))
        fig_impact.update_layout(
            **dark_layout("Carbon Emissions vs Savings by Organization", 420),
            barmode="group", yaxis_title="kg CO₂",
            legend=dict(orientation="h", y=-0.2, font=dict(size=12)),
        )
        st.plotly_chart(fig_impact, use_container_width=True)
        st.markdown("---")

    # --- Org Selection + Dashboard ---
    oc1, oc2 = st.columns([1, 2])
    with oc1:
        st.markdown("#### Select Organization")
        org_names = {o["name"]: o["id"] for o in orgs_list} if orgs_list else {}
        if org_names:
            sel_org = st.selectbox("Organization", list(org_names.keys()), key="org_sel")
            sel_org_id = org_names[sel_org]
            org_info = next((o for o in orgs_list if o["name"] == sel_org), None)
            if org_info and org_info.get("description"):
                st.caption(f"ℹ️ {org_info['description']}")
            load_org = st.button("📊 Load Dashboard", use_container_width=True, key="org_load")
        else:
            sel_org_id = None
            load_org = False
            st.info("No organizations yet.")
        st.markdown("---")
        st.markdown("#### Create New Organization")
        org_name = st.text_input("Organization Name", key="org_name")
        org_budget = st.number_input("Carbon Budget (kg)", min_value=0.0, value=100.0, key="org_bud")
        if st.button("🏢 Create", use_container_width=True, type="primary", key="org_create"):
            try:
                r = requests.post(f"{API_BASE}/organizations", json={"name": org_name, "carbon_budget": org_budget}, timeout=5).json()
                if "error" not in r: st.success(f"Created org #{r['id']}")
                else: st.error(r["error"])
            except Exception as e:
                st.error(f"Error: {e}")

    with oc2:
        if load_org and sel_org_id:
            try:
                data = requests.get(f"{API_BASE}/organizations/{sel_org_id}", timeout=10).json()
                if "error" in data:
                    st.error(data["error"])
                else:
                    desc = data.get("description", "")
                    if desc:
                        st.markdown(f'<div class="rec-box">🏢 <strong>{data["name"]}</strong> — {desc}</div>', unsafe_allow_html=True)
                    m1, m2, m3, m4 = st.columns(4)
                    with m1: mc("Total Emission", f'{data["total_emission_kg"]:,.1f}', "kg CO₂")
                    with m2: mc("Total Savings", f'{data["total_savings_kg"]:,.1f}', "kg CO₂")
                    with m3: mc("Total Jobs", f'{data["total_jobs"]:,}', "completed")
                    cost = data.get("cost_analysis", {})
                    with m4: mc("Carbon Cost", f'₹{cost.get("cost_inr", 0):,.2f}', "INR")

                    gc1, gc2 = st.columns(2)
                    with gc1:
                        if data.get("carbon_budget_kg") and data["carbon_budget_kg"] > 0:
                            fig = go.Figure(go.Indicator(
                                mode="gauge+number", value=data["budget_used_percent"],
                                title={"text": "Budget Used", "font": {"size": 14, "color": "white"}},
                                number={"suffix": "%", "font": {"size": 36, "color": "#00d4aa"}},
                                gauge={"axis": {"range": [0, 100]}, "bar": {"color": "#00d4aa"}, "bgcolor": "#1a1f2e",
                                       "steps": [{"range": [0, 75], "color": "rgba(0,212,170,0.1)"}, {"range": [75, 100], "color": "rgba(255,107,107,0.2)"}],
                                       "threshold": {"line": {"color": "#ff6b6b", "width": 3}, "thickness": 0.8, "value": 90}},
                            ))
                            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font=dict(color="#8892a4"), height=220, margin=dict(t=40, b=10))
                            st.plotly_chart(fig, use_container_width=True)
                    with gc2:
                        em = data["total_emission_kg"]
                        sv = data["total_savings_kg"]
                        fig_pie = go.Figure(go.Pie(
                            labels=["Emissions", "Saved"], values=[em, sv],
                            marker=dict(colors=["#ff6b6b", "#00d4aa"]), hole=0.5,
                            textinfo="label+percent", textfont=dict(color="white", size=12),
                        ))
                        fig_pie.update_layout(
                            paper_bgcolor="rgba(0,0,0,0)", font=dict(color="#8892a4"),
                            height=220, margin=dict(t=10, b=10), showlegend=False,
                            annotations=[dict(text=f'{sv/(em+sv)*100:.0f}%<br>saved' if (em+sv) > 0 else '',
                                              x=0.5, y=0.5, font_size=14, font_color="#00d4aa", showarrow=False)],
                        )
                        st.plotly_chart(fig_pie, use_container_width=True)

                    recent = data.get("recent_jobs", [])
                    if recent:
                        st.markdown("#### Recent Jobs")
                        for j in recent[:5]:
                            c1, c2, c3 = st.columns([3, 2, 2])
                            c1.markdown(f"**{j['name']}** {status_badge(j['status'])}", unsafe_allow_html=True)
                            c2.caption(f"⚡ {j['energy_kwh']} kWh")
                            em_j = j.get("emission_kg")
                            c3.caption(f"🌿 {round(em_j, 2)} kg CO₂" if em_j else "⏳")
            except Exception as e:
                st.error(f"Error: {e}")
        elif not load_org:
            st.info("Select an organization and click **Load Dashboard** to see its carbon impact.")


# ═══════════════════════════════════════════════════════════════════════════
# TAB 8 — Multi-Region
# ═══════════════════════════════════════════════════════════════════════════
with tab_region:
    st.markdown("### 🌍 Multi-Region Carbon Comparison")
    rc1, rc2 = st.columns([2, 1])
    with rc1:
        sel_zones = st.multiselect("Select regions", options=list(zone_data.keys()), default=["IN", "DE", "US-CAL-CISO"],
                                   format_func=lambda z: f"{zone_data.get(z, z)} ({z})", key="mr_zones")
    with rc2:
        mr_energy = st.number_input("Energy (kWh)", min_value=0.1, value=10.0, step=0.5, key="mr_en")
    if st.button("🔍 Compare Regions", use_container_width=True, key="mr_btn") and sel_zones:
        with st.spinner("Fetching..."):
            try:
                data = requests.get(f"{API_BASE}/compare-regions", params={"zones": sel_zones, "energy": mr_energy}, timeout=20).json()
                regions = data.get("regions", [])
                best = data.get("best_region")
                if best:
                    st.markdown(f'<div class="rec-box">🏆 <strong>Best Region:</strong> {best["zone_name"]} ({best["zone"]}) — {best["carbon_intensity"]} gCO₂/kWh → {best["emission_kg"]} kg CO₂</div>', unsafe_allow_html=True)
                fig = go.Figure()
                labels = [f'{r["zone_name"]}<br>({r["zone"]})' for r in regions]
                vals = [r["carbon_intensity"] for r in regions]
                n = len(regions)
                colors = [f"rgba({int(255*i/max(n-1,1))},{int(212*(1-i/max(n-1,1)))},{int(170*(1-i/max(n-1,1)))},0.85)" for i in range(n)]
                fig.add_trace(go.Bar(x=labels, y=vals, marker=dict(color=colors, cornerradius=8),
                                    text=[f"{v} g" for v in vals], textposition="outside", textfont=dict(color="white", size=12)))
                fig.update_layout(**dark_layout("Carbon Intensity by Region", 380))
                fig.update_layout(yaxis_title="gCO₂/kWh", showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
                st.markdown("#### Detailed Comparison")
                for i, r in enumerate(regions):
                    icon = "🥇" if i == 0 else ("🥈" if i == 1 else ("🥉" if i == 2 else f"#{i+1}"))
                    c1, c2, c3, c4 = st.columns([1, 3, 2, 2])
                    c1.markdown(f"**{icon}**"); c2.markdown(f"**{r['zone_name']}** ({r['zone']})"); c3.markdown(f"{r['carbon_intensity']} gCO₂/kWh"); c4.markdown(f"**{r['emission_kg']} kg** CO₂")
            except Exception as e:
                st.error(f"Error: {e}")
    elif not sel_zones:
        st.info("Select regions and click **Compare Regions**.")


# ═══════════════════════════════════════════════════════════════════════════
# TAB 9 — Carbon Budget
# ═══════════════════════════════════════════════════════════════════════════
with tab_budget:
    st.markdown("### 💰 Carbon Budget Analyzer")
    bc1, bc2, bc3 = st.columns(3)
    with bc1: budget = st.number_input("Carbon Budget (kg CO₂)", min_value=1.0, value=50.0, step=5.0, key="cb_bud")
    with bc2: cb_energy = st.number_input("Energy per Run (kWh)", min_value=0.1, value=10.0, step=0.5, key="cb_en")
    with bc3:
        st.markdown("<br>", unsafe_allow_html=True)
        budget_btn = st.button("📊 Analyze Budget", use_container_width=True, type="primary", key="cb_btn")
    if budget_btn:
        with st.spinner("Calculating..."):
            try:
                data = requests.get(f"{API_BASE}/carbon-budget", params={"budget": budget, "energy": cb_energy, "zone": primary_zone}, timeout=15).json()
                m1, m2, m3, m4 = st.columns(4)
                with m1: mc("Budget", f"{data['budget_kg']}", "kg CO₂")
                with m2: mc("Runs (Now)", f"{data['runs_if_run_now']}", f"@ {data['emission_if_run_now_kg']} kg")
                with m3: mc("Runs (Best)", f"{data['runs_at_best_slot']}", f"@ {data['emission_at_best_kg']} kg")
                imp = data['runs_at_best_slot'] - data['runs_if_run_now']
                with m4: mc("Extra Runs", f"+{imp}", "by scheduling smartly")

                fig = go.Figure(go.Indicator(
                    mode="gauge+number+delta", value=data["runs_at_best_slot"],
                    delta={"reference": data["runs_if_run_now"], "increasing": {"color": "#00d4aa"}},
                    title={"text": "Runs Within Budget", "font": {"size": 16, "color": "white"}},
                    number={"font": {"size": 48, "color": "#00d4aa"}},
                    gauge={"axis": {"range": [0, max(data["runs_at_best_slot"]*1.5, 10)]}, "bar": {"color": "#00d4aa"},
                           "bgcolor": "#1a1f2e", "steps": [{"range": [0, data["runs_if_run_now"]], "color": "rgba(255,107,107,0.2)"},
                           {"range": [data["runs_if_run_now"], data["runs_at_best_slot"]], "color": "rgba(0,212,170,0.2)"}],
                           "threshold": {"line": {"color": "#ff6b6b", "width": 3}, "thickness": 0.8, "value": data["runs_if_run_now"]}},
                ))
                fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font=dict(color="#8892a4"), height=280, margin=dict(t=50, b=10))
                st.plotly_chart(fig, use_container_width=True)

                slots = data.get("eligible_slots", [])
                if slots:
                    st.markdown("#### ⏰ Eligible Time Slots")
                    st2, si, se = [], [], []
                    for s in slots:
                        t = parse_dt(s["time"])
                        if t: st2.append(t); si.append(s["intensity"]); se.append(s["emission_kg"])
                    fig2 = go.Figure()
                    fig2.add_trace(go.Bar(x=st2, y=si, marker=dict(color=si, colorscale=[[0, "#00d4aa"], [1, "#ff6b6b"]], cornerradius=6),
                                         text=[f"{e} kg" for e in se], textposition="outside", textfont=dict(color="white", size=10)))
                    fig2.update_layout(**dark_layout("Time Slots by Intensity", 320))
                    fig2.update_layout(yaxis_title="gCO₂/kWh", xaxis_title="Time (UTC)", showlegend=False)
                    st.plotly_chart(fig2, use_container_width=True)

                # Cost comparison
                cost_now = data.get("cost_if_run_now_inr", 0)
                cost_opt = data.get("cost_optimized_inr", 0)
                st.markdown(f'<div class="rec-box">📊 Remaining budget: <strong>{data["remaining_budget_kg"]} kg</strong> CO₂ | Cost now: <strong>₹{cost_now}</strong> → Optimized: <strong>₹{cost_opt}</strong></div>', unsafe_allow_html=True)
            except Exception as e:
                st.error(f"Error: {e}")
    else:
        st.info("Set budget and energy, then click **Analyze Budget**.")