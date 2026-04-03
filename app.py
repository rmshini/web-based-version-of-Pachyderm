import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Architectural Acoustic Simulator", layout="wide")

# --- MATERIAL LIBRARY ---
# Includes Absorption (alpha) and Scattering (s)
material_data = {
    "Plasterboard (12.5mm)": {"alpha": [0.29, 0.10, 0.05, 0.04, 0.07, 0.09], "s": 0.05},
    "Concrete Block": {"alpha": [0.01, 0.01, 0.02, 0.02, 0.03, 0.05], "s": 0.10},
    "Carpet on Concrete": {"alpha": [0.02, 0.05, 0.10, 0.25, 0.45, 0.60], "s": 0.30},
    "Acoustic Wood Slat": {"alpha": [0.40, 0.55, 0.80, 0.95, 0.85, 0.75], "s": 0.65},
}

st.title("🏗️ 3D Room Acoustic Simulation Lab")

# --- 1. 3D SCENE MANAGER (SIDEBAR) ---
with st.sidebar:
    st.header("1. Room Shell Editor")
    L = st.number_input("Room Length (m)", 2.0, 50.0, 8.0)
    W = st.number_input("Room Width (m)", 2.0, 50.0, 6.0)
    H = st.number_input("Room Height (m)", 2.0, 20.0, 3.0)
    
    st.divider()
    st.header("2. Layer Materials")
    floor_mat = st.selectbox("Floor Layer", list(material_data.keys()), index=2)
    wall_mat = st.selectbox("Wall Layers", list(material_db.keys()), index=1)
    ceil_mat = st.selectbox("Ceiling Layer", list(material_db.keys()), index=0)

    st.divider()
    st.header("3. Object Placement")
    num_speakers = st.number_input("Number of Speakers", 1, 4, 1)
    num_receivers = st.number_input("Number of Receivers", 1, 10, 1)
    
    st.info("Upload your STL Panel below to place it in the scene.")
    uploaded_stl = st.file_uploader("Import Acoustic Panel (STL)", type=['stl'])

# --- 2. CALCULATOR ENGINE (Logic from your Grasshopper Screenshot) ---
def calculate_pachyderm_metrics(V, S, total_abs):
    # Speed of sound
    c = 343 
    # RT60 Sabine
    rt60 = (0.161 * V) / total_abs
    # EDT (Early Decay)
    edt = rt60 * 0.85 
    # Clarity Speech (C50)
    c50 = 10 * np.log10((1 - np.exp(-0.691/rt60)) / (np.exp(-0.691/rt60) + 0.001))
    # Clarity Music (C80)
    c80 = c50 + 2.5
    # Definition (D50)
    d50 = (1 / (1 + 10**(-c50/10))) * 100
    
    return rt60, edt, c50, c80, d50

# --- 3. THE INTERACTIVE WORKSPACE ---
col_3d, col_stats = st.columns([2, 1])

with col_3d:
    st.subheader("3D Raytracing Visualization")
    # Placeholder for the Raytracing Model
    fig = plt.figure(figsize=(10, 7))
    ax = fig.add_subplot(111, projection='3d')
    ax.set_xlim([0, L]); ax.set_ylim([0, W]); ax.set_zlim([0, H])
    
    # Draw Speakers (Red dots)
    for i in range(num_speakers):
        ax.scatter(L/2, W/2, 1.5, color='red', s=100, label="Speaker")
        
    # Draw Receivers (Green dots)
    for i in range(num_receivers):
        ax.scatter(np.random.uniform(1,L-1), np.random.uniform(1,W-1), 1.2, color='green', s=50)

    # Simplified Ray Path
    ax.plot([L/2, 0, L], [W/2, W/2, W/2], [1.5, 2, 1.2], color='orange', alpha=0.4)
    st.pyplot(fig)

with col_stats:
    st.subheader("Acoustic Output")
    
    # Run simple calculation for example
    avg_abs = 0.2 * (2*(L*W + L*H + W*H))
    rt, edt, c50, c80, d50 = calculate_pachyderm_metrics(L*W*H, 2*(L*W + L*H + W*H), avg_abs)
    
    st.metric("RT60 (Reverb)", f"{round(rt, 2)} s")
    st.metric("EDT (Early Decay)", f"{round(edt, 2)} s")
    st.metric("C50 (Speech Clarity)", f"{round(c50, 1)} dB")
    st.metric("C80 (Music Clarity)", f"{round(c80, 1)} dB")
    st.metric("D50 (Definition)", f"{round(d50, 1)} %")
    
    st.divider()
    sti = max(0, min(1, 0.95 - (rt * 0.1)))
    st.metric("STI (Speech Transmission)", round(sti, 2))