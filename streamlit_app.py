import streamlit as st
import pandas as pd
import uuid

# -----------------------------------------------------------------------------
# 1. Page Configuration & Theming
# -----------------------------------------------------------------------------
st.set_page_config(page_title="Interactive PK Trainer", layout="wide")

# -----------------------------------------------------------------------------
# 2. Medical Disclaimer
# -----------------------------------------------------------------------------
with st.expander("⚖️ Legal Disclaimer & Terms of Use"):
    st.caption("""
    This software is for educational and training purposes only. It is strictly NOT intended for clinical decision-making and it not intended for use in actual patient care under any circumstances.
    """)

# -----------------------------------------------------------------------------
# 3. Session State Initialization (Source of Truth)
# -----------------------------------------------------------------------------
def initialize_simulation():
    if 'sim_active' not in st.session_state:
        st.session_state.sim_active = True
        st.session_state.current_hour = 0.0

        # Patient Profile (Pulls from your generated image store)
        st.session_state.patient = {
            "patient_id": str(uuid.uuid4())[:8],
            "age": 58,
            "weight_kg": 82.0,
            "height_cm": 178,
            "image_url": "assets/patient_cases/case_001.png" 
        }
        
        # Continuous Renal Function Tracking
        # This replaces static "scenario modeling" by plotting SCr on a continuous timeline
        st.session_state.renal_trajectory = [{"hour": 0.0, "scr": 1.1}]
        
        # Event Logs
        st.session_state.dosing_log = []
        st.session_state.level_log = []
        
        # Educational Engine State
        st.session_state.teaching_points = []

initialize_simulation()

# -----------------------------------------------------------------------------
# 4. Helper Functions (State Mutators)
# -----------------------------------------------------------------------------
def administer_dose(dose_amount, infusion_time):
    """Appends a dose to the log and triggers a solver recalculation."""
    dose_id = f"dose_{uuid.uuid4().hex[:8]}"
    st.session_state.dosing_log.append({
        "id": dose_id,
        "hour_given": st.session_state.current_hour,
        "amount_mg": dose_amount,
        "infusion_hrs": infusion_time
    })
    # TODO: Trigger dynamic PK solver update here

def advance_time(hours):
    """Steps the simulation forward."""
    st.session_state.current_hour += hours
    # TODO: Calculate continuous SCr drift / AKI progression for the new time step

def reset_simulation():
    """Clears the session state to start over."""
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    initialize_simulation()

# -----------------------------------------------------------------------------
# 5. User Interface
# -----------------------------------------------------------------------------
st.title("Pharmacokinetics Trainer")

# Layout: Sidebar for controls, Main area for the chart
col_chart, col_controls = st.columns([3, 1])

with col_controls:
    st.header("Actions")
    
    # Time Controls
    st.subheader("Clock")
    st.metric("Current Sim Hour", f"{st.session_state.current_hour:.1f} h")
    step_hours = st.number_input("Advance Time (hours)", min_value=0.5, value=12.0, step=0.5, key="time_input")
    if st.button("Advance Clock", key="btn_advance", use_container_width=True):
        advance_time(step_hours)
        st.rerun()

    st.divider()
    
    # Dosing Controls
    st.subheader("Dosing")
    dose_input = st.number_input("Dose (mg)", min_value=0, value=1000, step=250, key="dose_input")
    infusion_input = st.number_input("Infusion Time (h)", min_value=0.5, value=1.0, step=0.5, key="inf_input")
    
    if st.button("Administer Dose", key="btn_administer", type="primary", use_container_width=True):
        administer_dose(dose_input, infusion_input)
        st.rerun()
        
    st.divider()
    
    # System Controls
    if st.button("Start Over", key="btn_reset", use_container_width=True):
        reset_simulation()
        st.rerun()

with col_chart:
    st.header("Patient Data")
    
    # Placeholder for the Plotly visualization
    st.info("Dynamic concentration-time curve will render here.")
    
    # Display current state for debugging
    with st.expander("View Raw Logs (Debug)"):
        st.write("Dosing Log", st.session_state.dosing_log)
        st.write("Renal Trajectory", st.session_state.renal_trajectory)