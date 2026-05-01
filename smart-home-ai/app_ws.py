import streamlit as st
import numpy as np
import json
import os
from rules_engine import evaluate_rules
from tensorflow.keras.models import load_model
from db import insert_log, fetch_latest
from pdf_report import create_pdf_report

# ---------------------- MUST BE FIRST ----------------------
st.set_page_config(page_title="Smart Home AI", layout="wide")

# ---------------------- BACKGROUND CSS ----------------------
st.markdown("""
<style>
@keyframes gradientMove {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

[data-testid="stAppViewContainer"] {
    background: linear-gradient(-45deg, #FF5F6D, #FFC371, #36D1DC, #5B86E5);
    background-size: 400% 400%;
    animation: gradientMove 12s ease infinite;
    color: white !important;
}

h1, h2, h3, label {
    color: white !important;
}
</style>

""", unsafe_allow_html=True)

# ---------------------- LOAD MODEL ----------------------
MODEL_PATH = "energy_model.h5"
model = None
if os.path.exists(MODEL_PATH):
    model = load_model(MODEL_PATH, compile=False)

# ---------------------- TITLE ----------------------
st.markdown("""
<h1 style='text-align:center; margin-bottom:30px; color:white;'>Smart Home — Real-time  Dashboard</h1>
""", unsafe_allow_html=True)

# ---------------------- CONTROLS ----------------------
st.markdown("### Controls", unsafe_allow_html=True)

room = st.selectbox("Room", ["hall", "bedroom", "kitchen", "study"])
occupancy = st.radio("Occupancy", ["occupied", "empty"], horizontal=True)
temperature = st.slider("Temperature (°C)", 10, 40, 25)
light = st.radio("Light", ["bright", "dark"], horizontal=True)
hour = st.slider("Hour (0-23)", 0, 23, 19)

run_btn = st.button("Compute & Broadcast")


# ---------------------- PROCESS ----------------------
if run_btn:

    tcat = "low" if temperature <= 18 else (
           "normal" if temperature <= 26 else "high"
    )
    time_cat = "night" if hour >= 18 or hour < 6 else \
               ("morning" if hour < 12 else "day")

    actions = evaluate_rules(room, occupancy, tcat, light, time_cat)

    pred = None
    if model:
        X = np.array([[(temperature - 20)/10, hour/23,
                       1 if occupancy == "occupied" else 0]])
        pred = float(model.predict(X)[0][0])

    insert_log(room, occupancy, tcat, light, time_cat, actions, pred or 0.0)

    payload = {
        "type": "actions",
        "payload": {
            "room": room,
            "actions": actions,
            "predicted_energy": pred
        }
    }

    js = f"""
    <script>
        const ws = new WebSocket(
            (location.protocol === 'https:' ? 'wss://' : 'ws://')
            + window.location.hostname + ':8000/ws'
        );
        ws.onopen = () => {{
            ws.send('{json.dumps(payload)}');
            setTimeout(() => ws.close(), 600);
        }};
    </script>
    """

    st.components.v1.html(js, height=0)

    st.success("✅ Actions Sent!")
    st.json(actions)
    if pred:
        st.metric("Predicted Energy (W)", f"{pred:.2f}")
