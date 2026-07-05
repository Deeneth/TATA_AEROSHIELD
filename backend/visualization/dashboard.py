"""
Physics-based aerospace digital twin dashboard.

The dashboard reads the latest persisted telemetry from SQLite and uses the
same canonical NASA telemetry schema as the simulator.
"""
import streamlit as st

from config import SENSOR_BOUNDS, TELEMETRY_COLUMNS
from digital_twin.synchronization import Synchronizer
from digital_twin.twin import DigitalTwin
from sensors.dataset_reader import DatasetReader
from sensors.sensor_manager import SensorManager
from sensors.simulator import SensorSimulator
from storage.database import Database
from storage.logger import FileLogger
from visualization.gauges import create_gauge_chart
from visualization.graphs import create_trend_chart

PLOTLY_CONFIG = {
    "displayModeBar": False,
    "responsive": True,
}

# Make plotly resizing less likely to contribute to layout jump/flicker.
PLOTLY_LAYOUT_BASE = {
    "paper_bgcolor": "rgba(0,0,0,0)",
    "plot_bgcolor": "rgba(0,0,0,0)",
    "margin": {"l": 10, "r": 10, "t": 30, "b": 10},
    # Avoid autosize-driven reflow; rely on container sizing.
    "autosize": True,
}



def _persist_runtime():
    st.session_state.db.update_runtime_state(
        running=1 if st.session_state.running else 0,
        source_type=st.session_state.source_type,
        simulation_speed=st.session_state.simulation_speed,
        wear_multiplier=st.session_state.wear_mult,
        dataset_position=st.session_state.dataset_reader.current_row,
        scenario_profile=st.session_state.scenario_profile,
        throttle=st.session_state.throttle,
    )


def _start_sync():
    st.session_state.running = True
    _persist_runtime()


def _pause_sync():
    st.session_state.running = False
    _persist_runtime()


def _clear_runtime_history():
    st.session_state.db.clear_data()
    st.session_state.twin = DigitalTwin()
    st.session_state.sensor_mgr.reset()
    st.session_state.simulator.reset()
    st.session_state.dataset_reader.reset()
    st.session_state.synchronizer = Synchronizer(
        twin=st.session_state.twin,
        sensor_mgr=st.session_state.sensor_mgr,
        db=st.session_state.db,
        logger=st.session_state.logger,
    )
    st.session_state.running = False
    st.session_state.source_type = "Simulated Core"
    st.session_state.simulation_speed = 1.0
    st.session_state.wear_mult = 1.0
    st.session_state.scenario_profile = "Normal Operation"
    st.session_state.throttle = 60.0
    st.session_state.flash_message = "Database history wiped clean."
    _persist_runtime()


def _perform_maintenance():
    st.session_state.twin.inject_maintenance()
    st.session_state.db.log_event(
        "MAINTENANCE",
        "INFO",
        "Subsystem wear reset and lubrication service applied.",
    )
    st.session_state.flash_message = "Physics maintenance service applied."


st.set_page_config(
    page_title="Aerospace Engine Digital Twin Dashboard",
    page_icon="A",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=Share+Tech+Mono&display=swap');

        /* Main application background with a dark radial gradient and grid pattern */
        .stApp {
            background: radial-gradient(circle at 50% 50%, #0d1117 0%, #07090e 100%);
            color: #c9d1d9;
            font-family: 'Outfit', sans-serif;
        }

        /* Glassmorphism sidebar */
        [data-testid="stSidebar"] {
            background: rgba(13, 17, 23, 0.85) !important;
            backdrop-filter: blur(12px);
            border-right: 1px solid rgba(102, 252, 241, 0.1);
        }

        /* Custom premium metric card with left gradient indicator, glass surface, and shadow */
        .metric-card {
            background: linear-gradient(135deg, rgba(31, 40, 51, 0.75) 0%, rgba(21, 28, 36, 0.85) 100%);
            border-left: 4px solid #66fcf1;
            border-top: 1px solid rgba(255, 255, 255, 0.05);
            border-right: 1px solid rgba(255, 255, 255, 0.02);
            border-bottom: 1px solid rgba(255, 255, 255, 0.02);
            padding: 16px 20px;
            border-radius: 12px;
            margin-bottom: 12px;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
            backdrop-filter: blur(4px);
            transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
        }

        .metric-card:hover {
            transform: translateY(-2px);
            border-left-color: #00ffcc;
            box-shadow: 0 12px 40px 0 rgba(0, 255, 204, 0.15);
        }

        .metric-header {
            font-size: 0.78em;
            color: #8b949e;
            text-transform: uppercase;
            font-weight: 600;
            letter-spacing: 0.1em;
            margin-bottom: 6px;
        }

        .metric-value {
            font-size: 1.9em;
            color: #ffffff;
            font-family: 'Share Tech Mono', monospace;
            font-weight: 700;
            text-shadow: 0 0 10px rgba(102, 252, 241, 0.3);
        }

        /* Futuristic neon control buttons */
        .stButton>button {
            background: linear-gradient(135deg, #1f2833 0%, #151c24 100%);
            color: #66fcf1;
            font-weight: 600;
            font-family: 'Outfit', sans-serif;
            border: 1px solid rgba(102, 252, 241, 0.4);
            border-radius: 8px;
            padding: 10px 24px;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
            transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
            width: 100%;
        }

        .stButton>button:hover {
            background: linear-gradient(135deg, #66fcf1 0%, #45a29e 100%) !important;
            color: #0b0c10 !important;
            border-color: #66fcf1 !important;
            box-shadow: 0 0 20px rgba(102, 252, 241, 0.6) !important;
            transform: scale(1.02);
        }

        .stButton>button:active {
            transform: scale(0.98);
        }

        /* Banners styled with glow effects */
        .warning-banner {
            background: linear-gradient(90deg, rgba(255, 75, 75, 0.15) 0%, rgba(255, 75, 75, 0.05) 100%);
            border: 1px solid rgba(255, 75, 75, 0.6);
            border-left: 5px solid #ff4b4b;
            padding: 14px;
            border-radius: 8px;
            color: #ff6b6b;
            font-weight: 600;
            margin-bottom: 20px;
            box-shadow: 0 4px 20px rgba(255, 75, 75, 0.15);
        }

        .normal-banner {
            background: linear-gradient(90deg, rgba(0, 225, 217, 0.1) 0%, rgba(0, 225, 217, 0.02) 100%);
            border: 1px solid rgba(0, 225, 217, 0.4);
            border-left: 5px solid #00e1d9;
            padding: 14px;
            border-radius: 8px;
            color: #00e1d9;
            font-weight: 600;
            margin-bottom: 20px;
            box-shadow: 0 4px 20px rgba(0, 225, 217, 0.1);
        }

        /* Custom styled headers */
        h1, h2, h3, h4, h5, h6 {
            color: #ffffff !important;
            font-family: 'Outfit', sans-serif;
            font-weight: 700;
            letter-spacing: -0.02em;
        }

        h1 {
            background: linear-gradient(90deg, #ffffff 0%, #a5b4fc 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 25px !important;
        }

        /* Tables and scrollbars style overrides */
        [data-testid="stTable"] {
            background-color: rgba(31, 40, 51, 0.4) !important;
            border-radius: 10px;
            overflow: hidden;
        }

        ::-webkit-scrollbar {
            width: 8px;
            height: 8px;
        }
        ::-webkit-scrollbar-track {
            background: #0d1117;
        }
        ::-webkit-scrollbar-thumb {
            background: #1f2833;
            border-radius: 4px;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: #66fcf1;
        }

        /* Add spacing around the Plotly charts to prevent vertical overlapping */
        .stPlotlyChart {
            margin-top: 25px !important;
            margin-bottom: 25px !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


if "db" not in st.session_state:
    st.session_state.db = Database()
if "logger" not in st.session_state:
    st.session_state.logger = FileLogger()
runtime_state = st.session_state.db.get_runtime_state()
latest_db_state = st.session_state.db.get_latest_state()

if "twin" not in st.session_state:
    st.session_state.twin = DigitalTwin()
    st.session_state.twin.load_state(latest_db_state)
if "sensor_mgr" not in st.session_state:
    st.session_state.sensor_mgr = SensorManager()
if "simulator" not in st.session_state:
    st.session_state.simulator = SensorSimulator()
if "dataset_reader" not in st.session_state:
    st.session_state.dataset_reader = DatasetReader()
    st.session_state.dataset_reader.set_position(runtime_state["dataset_position"])
if "synchronizer" not in st.session_state:
    st.session_state.synchronizer = Synchronizer(
        twin=st.session_state.twin,
        sensor_mgr=st.session_state.sensor_mgr,
        db=st.session_state.db,
        logger=st.session_state.logger,
    )
if "running" not in st.session_state:
    st.session_state.running = bool(runtime_state["running"])
if "simulation_speed" not in st.session_state:
    st.session_state.simulation_speed = float(runtime_state["simulation_speed"])
if "wear_mult" not in st.session_state:
    st.session_state.wear_mult = float(runtime_state["wear_multiplier"])
if "source_type" not in st.session_state:
    st.session_state.source_type = runtime_state["source_type"]
if "scenario_profile" not in st.session_state:
    st.session_state.scenario_profile = runtime_state["scenario_profile"]
if "throttle" not in st.session_state:
    st.session_state.throttle = float(runtime_state["throttle"])
if "flash_message" not in st.session_state:
    st.session_state.flash_message = None

st.session_state.dataset_reader.set_position(runtime_state["dataset_position"])
st.session_state.simulator.set_scenario_profile(st.session_state.scenario_profile)
st.session_state.simulator.set_throttle(st.session_state.throttle)

st.sidebar.markdown("## Control Room")
col_start, col_stop = st.sidebar.columns(2)
col_start.button("START SYNC", on_click=_start_sync)
col_stop.button("PAUSE", on_click=_pause_sync)

st.session_state.simulation_speed = st.sidebar.slider(
    "Update Interval (seconds)",
    min_value=0.5,
    max_value=5.0,
    value=float(st.session_state.simulation_speed),
    step=0.5,
)
st.sidebar.markdown("---")

st.session_state.source_type = st.sidebar.selectbox(
    "Telemetry Data Source",
    options=["Simulated Core", "NASA C-MAPSS Dataset Replay"],
    index=0 if st.session_state.source_type == "Simulated Core" else 1,
)

if st.session_state.source_type == "Simulated Core":
    st.sidebar.markdown("### Physics Scenario")
    st.session_state.scenario_profile = st.sidebar.selectbox(
        "Scenario Profile",
        options=st.session_state.simulator.get_available_scenarios(),
        index=st.session_state.simulator.get_available_scenarios().index(st.session_state.scenario_profile),
    )
    st.session_state.simulator.set_scenario_profile(st.session_state.scenario_profile)

    st.sidebar.markdown("### Operations Control")
    st.session_state.throttle = st.sidebar.slider(
        "Throttle Demand (%)",
        min_value=10.0,
        max_value=100.0,
        value=float(st.session_state.throttle),
        step=5.0,
    )
    st.session_state.simulator.set_throttle(st.session_state.throttle)

st.session_state.wear_mult = st.sidebar.slider(
    "Wear Acceleration",
    min_value=1.0,
    max_value=50.0,
    value=float(st.session_state.wear_mult),
    step=1.0,
)

st.sidebar.markdown("---")
st.sidebar.button("Perform Maintenance", on_click=_perform_maintenance)
st.sidebar.button("Clear Historic Database", on_click=_clear_runtime_history)
scenario_count = len(st.session_state.simulator.generate_scenario_catalog(limit=8000))
st.sidebar.caption(f"Scenario generator catalog size: {scenario_count}")

if st.session_state.flash_message:
    st.sidebar.success(st.session_state.flash_message)
    st.session_state.flash_message = None

_persist_runtime()

st.title("Aerospace Engine Digital Twin Dashboard")


# Alert banner slot
alert_slot = st.empty()

# Metric cards (create STATIC cards once; update only values in fragment)
mcols = st.columns(4)
ai_cols_static = st.columns(4)

def _render_metric_card(slot, header_text: str, value: str, border_color: str = "#66fcf1"):
    slot.markdown(
        f"""
        <div class="metric-card" style="min-height:88px; border-left-color: {border_color};">
            <div class="metric-header">{header_text}</div>
            <div class="metric-value" style="text-shadow: 0 0 10px {border_color}4d;">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# Keep placeholders for the metric cards
mode_slot = mcols[0].empty()
runhrs_slot = mcols[1].empty()
cycle_slot = mcols[2].empty()
source_slot = mcols[3].empty()

# Keep placeholders for the AI metric cards
ai_health_slot = ai_cols_static[0].empty()
ai_rul_slot = ai_cols_static[1].empty()
ai_risk_slot = ai_cols_static[2].empty()
ai_status_slot = ai_cols_static[3].empty()


# Live gauge slots
gcols = st.columns(5)
gauge_slots = [gcols[i].empty() for i in range(5)]

# Trend chart slots
tcols = st.columns(3)
trend_slots = [tcols[0].empty(), tcols[1].empty(), tcols[2].empty()]

# ---- STATIC Section headings (must never disappear during refresh) ----
logs_cols_static = st.columns([2, 1])
with logs_cols_static[0]:
    st.markdown("#### Telemetry History (`engine_history`)")
with logs_cols_static[1]:
    st.markdown("#### Physics Alerts (`engine_events`)")

# Logs slots (data only; headings will be outside fragment)
lcols = st.columns([2, 1])
logs_left_slot = lcols[0].empty()
logs_right_slot = lcols[1].empty()

# Expose current run's placeholders to fragment updates
st.session_state._alert_slot = alert_slot
st.session_state._mode_slot = mode_slot
st.session_state._runhrs_slot = runhrs_slot
st.session_state._cycle_slot = cycle_slot
st.session_state._source_slot = source_slot
st.session_state._ai_health_slot = ai_health_slot
st.session_state._ai_rul_slot = ai_rul_slot
st.session_state._ai_risk_slot = ai_risk_slot
st.session_state._ai_status_slot = ai_status_slot
st.session_state._gauge_slots = gauge_slots
st.session_state._trend_slots = trend_slots
st.session_state._logs_left_slot = logs_left_slot
st.session_state._logs_right_slot = logs_right_slot



def _render_alert_banner(latest_events, state_mgr, latest_state):
    active_keys = [k for k, active in state_mgr._alert_active.items() if active]
    
    # Check for AI warning
    ai_anomaly = latest_state.get("anomaly", 0) == 1
    ai_risk = latest_state.get("risk_level", "Low")
    
    if ai_anomaly or ai_risk in ("High", "Critical"):
        banner_class = "warning-banner"
        icon = "⚠"
        if ai_risk == "Critical":
            border_color = "#ff3333"
            color = "#ff6b6b"
            shadow = "rgba(255, 51, 51, 0.25)"
        else:
            border_color = "#ff8800"
            color = "#ffaa44"
            shadow = "rgba(255, 136, 0, 0.25)"
        return (
            f'<div class="{banner_class}" style="border-left-color: {border_color}; color: {color}; box-shadow: 0 4px 20px {shadow};">'
            f'{icon} AI WARNING ({ai_risk} Risk): Engine degradation or anomaly detected! '
            f'Health Score: {latest_state.get("health_score", 100.0):.1f}% | RUL: {latest_state.get("predicted_rul", 125.0):.1f} cycles.</div>'
        )

    if not active_keys:
        return '<div class="normal-banner">✔ Engine operating within normal limits. AI Monitor Status: NOMINAL</div>'

    latest_events_records = (
        latest_events.to_dict("records")
        if latest_events is not None and not latest_events.empty
        else []
    )
    for event in latest_events_records:
        if event.get("event_type") in active_keys:
            severity = event.get("severity", "WARNING")
            banner_class = "warning-banner" if severity in ("WARNING", "CRITICAL") else "normal-banner"
            return (
                f'<div class="{banner_class}">ALERT ({event["event_type"]}): '
                f'{event["description"]} (Logged: {event["timestamp"]})</div>'
            )

    primary_active = active_keys[0]
    return f'<div class="warning-banner">ALERT ({primary_active}): Active threshold breach detected.</div>'


@st.fragment(run_every=st.session_state.simulation_speed if st.session_state.running else None)
def render_live_dashboard():

    if st.session_state.running:
        if st.session_state.source_type == "Simulated Core":
            raw_sensors = st.session_state.simulator.get_raw_readings(
                st.session_state.twin.engine.running_hours
            )
        else:
            st.session_state.dataset_reader.set_position(
                st.session_state.db.get_runtime_state()["dataset_position"]
            )
            raw_sensors = st.session_state.dataset_reader.get_next_reading()
            st.session_state.db.update_runtime_state(
                dataset_position=st.session_state.dataset_reader.current_row
            )

        step_result = st.session_state.synchronizer.sync_step(
            raw_sensors=raw_sensors,
            delta_seconds=st.session_state.simulation_speed,
            wear_multiplier=st.session_state.wear_mult,
        )
        st.session_state.twin.load_state(step_result["state"])

    db_history = st.session_state.db.get_history(limit=120)
    latest_state = st.session_state.db.get_latest_state() or st.session_state.twin.get_state()
    latest_events = st.session_state.db.get_events(limit=8)

    st.session_state._alert_slot.markdown(
        _render_alert_banner(latest_events, st.session_state.synchronizer.state_mgr, latest_state),
        unsafe_allow_html=True,
    )

    # Metric card values (render dynamically inside slots)
    mode_value = "RUNNING" if st.session_state.running else "PAUSED"
    _render_metric_card(st.session_state._mode_slot, "Simulation Mode", mode_value)

    runhrs_value = f"{latest_state.get('running_hours', 0.0):.4f} hrs"
    _render_metric_card(st.session_state._runhrs_slot, "Run Hours", runhrs_value)

    cycle_value = str(int(latest_state.get('cycle', 0)))
    _render_metric_card(st.session_state._cycle_slot, "Cycle", cycle_value)

    source_value = (
        "LIVE NASA REPLAY"
        if st.session_state.source_type != "Simulated Core"
        else st.session_state.scenario_profile
    )
    _render_metric_card(st.session_state._source_slot, "Source / Scenario", source_value)

    # AI prediction metrics
    health_score = latest_state.get("health_score", 100.0)
    predicted_rul = latest_state.get("predicted_rul", 125.0)
    risk_level = latest_state.get("risk_level", "Low")
    anomaly = latest_state.get("anomaly", 0)

    # Color based on risk level
    if risk_level == "Low":
        risk_color = "#00ffcc"
    elif risk_level == "Medium":
        risk_color = "#ffcc00"
    elif risk_level == "High":
        risk_color = "#ff8800"
    else:  # Critical
        risk_color = "#ff3333"

    _render_metric_card(st.session_state._ai_health_slot, "AI Engine Health", f"{health_score:.1f}%", border_color="#00ffcc")
    _render_metric_card(st.session_state._ai_rul_slot, "AI Predicted RUL", f"{predicted_rul:.1f} cycles", border_color="#cc00ff")
    _render_metric_card(st.session_state._ai_risk_slot, "AI Risk Level", f"{risk_level} Risk", border_color=risk_color)
    
    anomaly_text = "ANOMALY DETECTED" if anomaly == 1 else "NOMINAL"
    anomaly_color = "#ff3333" if anomaly == 1 else "#00ffcc"
    _render_metric_card(st.session_state._ai_status_slot, "AI Anomaly Status", anomaly_text, border_color=anomaly_color)


    # Live gauges (update chart slots; keep same slot keys mounted)
    with st.session_state._gauge_slots[0]:
        st.plotly_chart(
            create_gauge_chart(
                "Physical Fan Speed (Nf)",
                round(latest_state.get("Nf", SENSOR_BOUNDS["Nf"]["default"]), 1),
                SENSOR_BOUNDS["Nf"]["min"],
                SENSOR_BOUNDS["Nf"]["max"],
                "RPM",
                color="#00ffcc",
            ),
            width="stretch",
            config=PLOTLY_CONFIG,
            key="gauge_nf",
        )

    with st.session_state._gauge_slots[1]:
        st.plotly_chart(
            create_gauge_chart(
                "Physical Core Speed (Nc)",
                round(latest_state.get("Nc", SENSOR_BOUNDS["Nc"]["default"]), 1),
                SENSOR_BOUNDS["Nc"]["min"],
                SENSOR_BOUNDS["Nc"]["max"],
                "RPM",
                color="#ff8800",
            ),
            width="stretch",
            config=PLOTLY_CONFIG,
            key="gauge_nc",
        )

    with st.session_state._gauge_slots[2]:
        st.plotly_chart(
            create_gauge_chart(
                "HPC Outlet Temp (T30)",
                round(latest_state.get("T30", SENSOR_BOUNDS["T30"]["default"]), 1),
                SENSOR_BOUNDS["T30"]["min"],
                SENSOR_BOUNDS["T30"]["max"],
                "degR",
                color="#ff3300",
            ),
            width="stretch",
            config=PLOTLY_CONFIG,
            key="gauge_t30",
        )

    with st.session_state._gauge_slots[3]:
        st.plotly_chart(
            create_gauge_chart(
                "HPC Outlet Pressure (P30)",
                round(latest_state.get("P30", SENSOR_BOUNDS["P30"]["default"]), 1),
                SENSOR_BOUNDS["P30"]["min"],
                SENSOR_BOUNDS["P30"]["max"],
                "psia",
                color="#00bbff",
                critical_threshold=549.5,
                is_low_critical=True,
            ),
            width="stretch",
            config=PLOTLY_CONFIG,
            key="gauge_p30",
        )

    with st.session_state._gauge_slots[4]:
        st.plotly_chart(
            create_gauge_chart(
                "HPC Static Pressure (Ps30)",
                round(latest_state.get("Ps30", SENSOR_BOUNDS["Ps30"]["default"]), 2),
                SENSOR_BOUNDS["Ps30"]["min"],
                SENSOR_BOUNDS["Ps30"]["max"],
                "psia",
                color="#cc00ff",
            ),
            width="stretch",
            config=PLOTLY_CONFIG,
            key="gauge_ps30",
        )

    # Trends
    with st.session_state._trend_slots[0]:
        st.plotly_chart(
            create_trend_chart(
                df=db_history,
                y_col="T30",
                title="T30 Temperature History",
                y_label="T30 (degR)",
                color="#ff3300",
            ),
            width="stretch",
            config=PLOTLY_CONFIG,
            key="trend_t30",
        )

    with st.session_state._trend_slots[1]:
        st.plotly_chart(
            create_trend_chart(
                df=db_history,
                y_col="Nc",
                title="Nc Core Speed History",
                y_label="Nc (RPM)",
                color="#ffaa00",
            ),
            width="stretch",
            config=PLOTLY_CONFIG,
            key="trend_nc",
        )

    with st.session_state._trend_slots[2]:
        st.plotly_chart(
            create_trend_chart(
                df=db_history,
                y_col="health_score",
                title="AI Health Score Trend (%)",
                y_label="Health (%)",
                color="#00ffcc",
            ),
            width="stretch",
            config=PLOTLY_CONFIG,
            key="trend_health_score",
        )

    # Logs (headings are STATIC above; update only data)
    with st.session_state._logs_left_slot:
        if not db_history.empty:
            display_cols = ["timestamp", "running_hours", *TELEMETRY_COLUMNS]
            available = [column for column in display_cols if column in db_history.columns]
            st.dataframe(
                db_history[available].iloc[::-1].head(15).reset_index(drop=True),
                width="stretch",
            )
        else:
            st.info("Database history is empty. Click START SYNC in the sidebar.")

    with st.session_state._logs_right_slot:
        if latest_events is not None and not latest_events.empty:
            st.dataframe(
                latest_events[["timestamp", "event_type", "severity", "description"]].head(15),
                width="stretch",
            )
        else:
            st.info("No system events recorded.")



# Render live dashboard loop
render_live_dashboard()

