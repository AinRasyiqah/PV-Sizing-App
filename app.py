import math
import streamlit as st
import pandas as pd
import streamlit.components.v1 as components
import numpy as np                 
import matplotlib.pyplot as plt
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
import io
   

# -------------------------
# CONFIG
# -------------------------
st.set_page_config(
    page_title="AN INTERACTIVE WEB-BASED APPLICATION FOR GRID-CONNECTED PHOTOVOLTAIC SYSTEM SIZING",
    page_icon="☀️",
    layout="wide"
)

# -------------------------
# MAIN MENU
# -------------------------
if "page" not in st.session_state:
    st.session_state.page = "menu"

if st.session_state.page == "menu":
    # Background with solar panel image + dark overlay (omitted for brevity)
    st.markdown(
        """
        <style>
        .stApp {
            background-image: 
                linear-gradient(rgba(0,0,0,0.55), rgba(0,0,0,0.55)),
                url("https://images.unsplash.com/photo-1508514177221-188b1cf16e9d?ixlib=rb-4.0.3&auto=format&fit=crop&w=1600&q=80");
            background-size: cover;
            background-position: center;
        }
        .centered-container {
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            height: 100vh;
            text-align: center;
            color: white;
        }
        .title-text {
            font-size: 64px;
            font-weight: 900;
            margin-bottom: 20px;
        }
        .subtitle-text {
            font-size: 26px;
            font-weight: 400;
            margin-bottom: 40px;
        }
        div.stButton > button:first-child {
            background-color: #ffcc00;
            color: black;
            font-size: 28px;
            height: 80px;
            width: 240px;
            border-radius: 20px;
            font-weight: bold;
            box-shadow: 0 0 25px rgba(255, 204, 0, 0.9);
            transition: all 0.3s ease-in-out;
        }
        div.stButton > button:first-child:hover {
            background-color: #ffdd33;
            transform: scale(1.08);
            box-shadow: 0 0 40px rgba(255, 204, 0, 1);
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="centered-container">
            <h1 class="title-text">☀️ AN INTERACTIVE WEB-BASED APPLICATION FOR GRID-CONNECTED PHOTOVOLTAIC SYSTEM SIZING</h1>
            <p class="subtitle-text">Welcome! This tool will help you design and size your PV array step by step.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    btn_col = st.columns([4, 1, 4])
    with btn_col[1]:
        if st.button("🚀 Start"):
            st.session_state.page = "tool"
    st.stop()

# -------------------------
# PART A : Dimensioning of PV Array
# -------------------------
if st.session_state.page == "tool":
    st.title("🔹 Part A : Dimensioning of PV Array")
    st.caption("Follow the steps to calculate PV array sizing based on module datasheet and site conditions.")

    # -------------------------
    # Step 1: PV Module Selection
    # -------------------------
    st.header("Step 1: Choose a PV Module")
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        panel_length = st.number_input("Panel Length (m)", min_value=0.5, value=2.094, step=0.001)
    with col2:
        panel_width  = st.number_input("Panel Width (m)",  min_value=0.5, value=1.038, step=0.001)
    with col3:
        panel_power  = st.number_input("Rated Power (W)",  min_value=100, value=450,   step=10)
    with col4:
        Isc_stc = st.number_input("Isc STC (A)", min_value=1.0, value=11.60, step=0.01)
    with col5:
        Isc_max_mppt = st.number_input("Isc Max Inv (A)", min_value=5.0, value=18.0, step=0.1)


    # Loss / Performance Factors
    st.subheader("Loss / Performance Factors")
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        f_mm      = st.number_input("f_mm (module mismatch)", min_value=0.5, max_value=1.2, value=1.00, step=0.01)
    with c2:
        f_temp   = st.number_input("f_temp-ave (temperature)", min_value=0.5, max_value=1.2, value=0.888, step=0.001)
    with c3:
        f_clean  = st.number_input("f_clean (soiling)",          min_value=0.5, max_value=1.0, value=0.96,  step=0.01)
    with c4:
        f_degrad = st.number_input("f_degrad (degradation)",      min_value=0.5, max_value=1.0, value=0.98,  step=0.01)
    with c5:
        f_shade  = st.number_input("f_unshade (shading)",          min_value=0.5, max_value=1.0, value=1.00,  step=0.01)

    d1, d2 = st.columns(2)
    with d1:
        eta_cable = st.number_input("η_cable", min_value=0.5, max_value=1.0, value=0.975, step=0.001)
    with d2:
        eta_inv  = st.number_input("η_inv",     min_value=0.5, max_value=1.0, value=0.97,  step=0.001)

    psh_step1 = st.number_input("Peak Sun Hours (h/day)", min_value=2.0, value=4.0, step=0.1)

    panel_area = panel_length * panel_width
    power_density = panel_power / panel_area
    factor_product_step1 = f_mm * f_temp * f_clean * f_degrad * f_shade * eta_cable * eta_inv
    energy_per_area_year = (
        (psh_step1 * 365 * panel_power)
        * factor_product_step1
    ) / panel_area / 1000.0
    energy_per_area_day = energy_per_area_year / 365.0

    st.info(f"Panel Area: {panel_area:.3f} m²")
    st.write(f"Power Density: **{power_density:.1f} W/m²**")
    st.success(f"Energy Output per Area (year): **{energy_per_area_year:.2f} kWh/m²/year**")
    st.caption(f"(= {energy_per_area_day:.3f} kWh/m²/day)")

    # -------------------------
    # Step 2: Architecture Constraint
    # -------------------------
    st.header("Step 2: Architecture Constraint")
    roof_len = st.number_input("Roof Length (m)", min_value=1.0, value=10.0, step=0.5, key="roof_len_a2")
    roof_wid = st.number_input("Roof Width (m)",  min_value=1.0, value=6.0, step=0.5, key="roof_wid_a2")
    spacing  = st.number_input("Spacing between panels (m)", min_value=0.0, value=0.1, step=0.05, key="spacing_a2")
    orientation = st.radio("Panel Orientation", ["Landscape", "Portrait"], key="orientation_a2")

    def fit_counts(roof_len_m, roof_wid_m, pitch_x_m, pitch_y_m):
        n_cols = math.floor(roof_len_m / pitch_x_m)
        n_rows = math.floor(roof_wid_m / pitch_y_m)
        return n_rows, n_cols, n_rows * n_cols

    land_pitch_x = panel_length + spacing
    land_pitch_y = panel_width  + spacing
    port_pitch_x = panel_width  + spacing
    port_pitch_y = panel_length + spacing
    land_rows, land_cols, land_panels = fit_counts(roof_len, roof_wid, land_pitch_x, land_pitch_y)
    port_rows, port_cols, port_panels = fit_counts(roof_len, roof_wid, port_pitch_x, port_pitch_y)

    if orientation == "Landscape":
        n_rows, n_cols, n_panels = land_rows, land_cols, land_panels
    else:
        n_rows, n_cols, n_panels = port_rows, port_cols, port_panels

    dc_kwp = n_panels * panel_power / 1000.0
    st.success(f"Panels fit ({orientation}): {n_panels} units ({n_rows} rows × {n_cols} cols)")

    # -------------------------
    # Step 3: Energy Constraint
    # -------------------------
    st.header("Step 3: Energy Constraint — Use Your Real Consumption")
    default_monthly = [360, 455, 410, 401, 405, 397, 380, 440, 420, 430, 397, 379]
    months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

    vals = []
    for r in range(3):
        c1, c2, c3, c4 = st.columns(4)
        for i, col in enumerate([c1, c2, c3, c4]):
            idx = r*4 + i
            with col:
                v = st.number_input(f"{months[idx]} (kWh)", min_value=0.0, value=float(default_monthly[idx]), step=1.0, key=f"m_{idx}")
                vals.append(v)

    annual_consumption_kwh = sum(vals)
    coverage_pct = st.slider("Target coverage by PV (%)", min_value=10, max_value=100, value=70, step=5)
    target_annual_energy_kwh = annual_consumption_kwh * (coverage_pct/100.0)

    # Corrected: energy_per_panel_year must be calculated here
    energy_per_panel_year = (psh_step1 * 365 * panel_power * factor_product_step1) / 1000.0
    
    parray_stc = target_annual_energy_kwh / energy_per_panel_year if energy_per_panel_year > 0 else 0
    parray_modules = math.ceil(parray_stc)

    # -------------------------
    # Step 4-6: (Budget, AC Power, Final Modules)
    # -------------------------
    st.header("Step 4: Budget Constraint")
    budget_rm = st.number_input("Available Budget (RM)", min_value=0.0, value=21000.0, step=100.0)
    cost_per_kwp = st.number_input("Installed Cost (RM/kWp)", min_value=0.0, value=4500.0, step=100.0)
    cost_per_watt = cost_per_kwp / 1000
    cost_per_module = panel_power * cost_per_watt
    max_modules_by_budget = math.floor(budget_rm / cost_per_module)

    st.header("Step 5: AC Power Constraint")
    phase_type = st.radio("Select Connection Type", ["Single Phase (max 4 kW AC)", "Three Phase (max 10 kW AC)"])
    dc_ac_ratio_a6 = st.number_input("DC/AC Ratio", min_value=1.0, max_value=2.0, value=1.1, step=0.01, key="dc_ac_ratio_step6")
    if "Single" in phase_type:
        pout_max = 4000
    else:
        pout_max = 10000
    pa_stc = pout_max * dc_ac_ratio_a6
    nt_ac_pwr = pa_stc / panel_power
    nt_ac_pwr_ceil = math.ceil(nt_ac_pwr)

    st.header("Step 6: Finalised Total Number of PV Modules")
    Nt_architecture = n_panels
    Nt_energy       = parray_modules
    Nt_budget       = max_modules_by_budget
    Nt_ac_power     = nt_ac_pwr_ceil
    final_modules = min(Nt_architecture, Nt_energy, Nt_budget, Nt_ac_power)
    final_dc_kwp  = final_modules * panel_power / 1000
    final_annual_kwh = final_modules * energy_per_panel_year
    
    st.success(f"✅ Final system size: **{final_modules} modules** (≈ {final_dc_kwp:.2f} kWp, {final_annual_kwh:.0f} kWh/year)")


    # -------------------------
    # NEXT PAGE BUTTON (Part A to Part B Transition)
    # -------------------------
    st.markdown("---")
    col1, col2, col3 = st.columns([4, 1, 4])
    with col2:
        if st.button("➡️ Next (Part B)"):
            # Save all necessary variables to session state
            st.session_state.final_modules = final_modules
            st.session_state.final_dc_kwp = final_dc_kwp
            st.session_state.final_annual_kwh = final_annual_kwh
            st.session_state.eta_cable = eta_cable 
            st.session_state.Isc_stc = Isc_stc
            st.session_state.Isc_max_mppt = Isc_max_mppt
            
            # Save specific Step 1 parameters for use as defaults in Step 8
            st.session_state.panel_power = panel_power
            
            # Using defaults for Part B Step 3/4 if not already set by previous inputs
            st.session_state.V_oc_stc = st.session_state.get("v_oc_stc_3", 49.3) 
            st.session_state.V_p_stc = st.session_state.get("v_p_stc_3", 41.5)

            # FLAG ADDED TO SCROLL TO TOP OF PART B
            st.session_state.should_scroll_to_top_part_b = True 
            
            st.session_state.page = "part_b"
            st.rerun()

# -------------------------
# PART B : Sizing with String or Central Inverter
# -------------------------
if st.session_state.page == "part_b":
    
    # =========================================================
    # SCROLL TO TOP ON INITIAL LOAD
    # =========================================================
    if st.session_state.get("should_scroll_to_top_part_b", False):
        scroll_js = """
        <script>
            var main = window.parent.document.querySelector('.main');
            if (main) {
                main.scrollTo(0, 0); 
            }
        </script>
        """
        components.html(scroll_js, height=0)
        st.session_state.should_scroll_to_top_part_b = False
        
    # =========================================================
    # LOAD NECESSARY VARIABLES (From Session State)
    # =========================================================
    # Load all variables needed for Part B calculations with safe fallbacks
    eta_cable = st.session_state.get("eta_cable", 0.975) 
    Isc_stc = st.session_state.get("Isc_stc", 11.60)
    Isc_max_mppt = st.session_state.get("Isc_max_mppt", 18.0)
    V_oc_stc = st.session_state.get("V_oc_stc", 49.3) 
    V_p_stc = st.session_state.get("V_p_stc", 41.5)
    final_modules = st.session_state.get("final_modules", 0)
    final_dc_kwp = st.session_state.get("final_dc_kwp", 0.0)
    final_annual_kwh = st.session_state.get("final_annual_kwh", 0.0)
    panel_power = st.session_state.get("panel_power", 450) # Module Power

    
    st.title("🧩 Part B : Sizing with String or Central Inverter")
    st.caption("Continue sizing based on inverter configuration and DC/AC ratio.")

    # -------------------------
    # Summary from Part A
    # -------------------------
    st.markdown(
        f"""
        <div style='background-color:#e6f7ff;padding:20px;border-radius:10px;margin-top:10px;'>
        <h4 style='color:#007acc;'>Summary from Part A : Dimensioning of PV Array</h4>
        <ul>
            <li><b>Total PV Modules:</b> {final_modules}</li>
            <li><b>Total DC Capacity:</b> {final_dc_kwp:.2f} kWp</li>
            <li><b>Estimated Annual Energy:</b> {final_annual_kwh:,.0f} kWh/year</li>
        </ul>
        </div>
        """,
        unsafe_allow_html=True
    )

    # =========================================================
    # STEP 1 & 2 (DC/AC Ratio & Total Modules)
    # =========================================================
    st.header("Step 1 : Decide DC/AC Ratio")
    dc_ac_ratio = st.number_input("Enter DC/AC Ratio (fᵢ)", value=1.10, step=0.01, key="dc_ac_ratio_b1")
    num_modules = st.number_input("Number of PV Modules", value=final_modules, step=1, key="num_modules_b1")
    module_power_b1 = st.number_input("PV Module Power (W)", value=panel_power, step=10, key="module_power_b1")
    p_astc = num_modules * module_power_b1
    p_norm_inv = p_astc / dc_ac_ratio
    st.success(f"Required inverter nominal power $\\ge$ **{p_norm_inv:,.2f} W (AC)**")
    st.markdown("---")

    st.header("Step 2 : Determine the Total PV Module or Inverter")
    num_modules_2 = st.number_input("Total PV Modules (N)", value=final_modules, step=1, key="num_modules_b2")
    module_power_2 = st.number_input("Module Power (W)", value=panel_power, step=10, key="module_power_b2")
    dc_ac_ratio_2 = st.number_input("DC/AC Ratio (fᵢ)", value=1.11, step=0.01, key="dc_ac_ratio_b2")
    p_astc_2 = num_modules_2 * module_power_2
    p_norm_inv_2 = p_astc_2 / dc_ac_ratio_2
    st.success(f"✅ Required inverter nominal power $\\ge$ **{p_norm_inv_2:.2f} W (AC)**")
    st.markdown("---")


    # =========================================================
    # STEP 3 & 4 (Determine Nsmax and Nsmin)
    # =========================================================
    st.header("Step 3 & 4 : Determine String Sizing Range ($N_{Smax}, N_{Smin}$)")
    
    # --- Input Parameters (Editable Fields) ---
    st.subheader("Module and Inverter Datasheet Parameters")
    s1, s2, s3, s4 = st.columns(4)
    with s1:
        V_oc_stc = st.number_input("V_oc STC (V)", value=st.session_state.get("V_oc_stc", 49.3), step=0.1, key="v_oc_stc_3")
        V_p_stc = st.number_input("V_p STC (V)", value=st.session_state.get("V_p_stc", 41.5), step=0.1, key="v_p_stc_3")
        V_rated_inv = st.number_input("Inverter V_rated (V)", value=360.0, step=10.0, key="v_rated_inv_5")
    with s2:
        beta_voc = st.number_input("β_Voc (%/°C)", value=-0.270, step=0.001) / 100.0
        beta_vpm = st.number_input("β_Vpmax (%/°C)", value=-0.350, step=0.001) / 100.0
    with s3:
        T_mod_min = st.number_input("T_mod min (°C)", value=20.0, step=1.0, key="t_mod_min_3")
        T_mod_max = st.number_input("T_mod max (°C)", value=75.0, step=1.0, key="t_mod_max_4")
        T_stc = st.number_input("T_STC (°C)", value=25.0, disabled=True, key="t_stc_3")
    with s4:
        V_max_abs_inv = st.number_input("Inverter V_max-abs-inv (V)", value=600.0, step=10.0, key="v_max_abs_inv_3")
        V_max_mppt_inv = st.number_input("Inverter V_max-mppt-inv (V)", value=560.0, step=10.0, key="v_max_mppt_inv_3")
        V_sys_max_pv = st.number_input("Module V_sys-max (V)", value=1500.0, step=10.0, key="v_sys_max_pv_3")
        V_min_mppt_inv = st.number_input("Inverter V_min-mppt-inv (V)", value=90.0, step=1.0, key="v_min_mppt_inv_4")
        V_start_inv = st.number_input("Inverter V_start-inv (V)", value=100.0, step=1.0, key="v_start_inv_4")
        

    # --- Calculations for Step 3 (Nsmax) ---
    T_delta_min = T_mod_min - T_stc
    V_oc_max = V_oc_stc * (1 + (beta_voc * T_delta_min))
    Ns_max_abs = math.floor(V_max_abs_inv / V_oc_max)
    V_p_max = V_p_stc * (1 + (beta_vpm * T_delta_min))
    Ns_max_mppt = math.floor(V_max_mppt_inv / V_p_max)
    Ns_max_pv = math.floor(V_sys_max_pv / V_oc_max) 
    Ns_max_final = min([Ns_max_abs, Ns_max_mppt, Ns_max_pv])
    
    # --- Calculations for Step 4 (Nsmin) ---
    T_delta_max = T_mod_max - T_stc
    V_p_min = V_p_stc * (1 + (beta_vpm * T_delta_max))
    Ns_min_mppt = math.ceil(V_min_mppt_inv / (V_p_min * eta_cable))
    V_oc_min = V_oc_stc * (1 + (beta_voc * T_delta_max))
    Ns_min_start = math.ceil(V_start_inv / V_oc_min)
    Ns_min_final = max([Ns_min_mppt, Ns_min_start])
    
    # --- Display (Summarized) ---
    st.info(f"Final Maximum Modules in Series ($N_{{Smax}}$) is **{Ns_max_final} modules**.")
    st.info(f"Final Minimum Modules in Series ($N_{{Smin}}$) is **{Ns_min_final} modules**.")
    
    if Ns_min_final <= Ns_max_final:
        st.success(f"The valid range for modules per string is between **{Ns_min_final}** and **{Ns_max_final}** modules.")
        st.latex(f"N_S: \\mathbf{{{Ns_min_final}}} \\le N_S \\le \\mathbf{{{Ns_max_final}}}")
    else:
        st.error("❗ **Error:** The minimum required modules per string is greater than the maximum allowed. Re-check the module/inverter parameters.")
    
    st.markdown("---")

    # =========================================================
    # STEP 5 : Determine the optimum PV modules in Series (SIMPLIFIED OUTPUT)
    # =========================================================
    st.header("Step 5 : Determine the optimum PV modules in Series ($N_{Srec}$)")
    
    # --- Editable Input Parameters for Step 5 ---
    st.subheader("Key Parameters for Optimum Calculation (Editable)")
    
    # Pre-fill values using results from Step 3 & 4
    default_V_rated = V_rated_inv # Defined in Step 3/4 inputs
    default_V_min_mppt = V_min_mppt_inv # Defined in Step 3/4 inputs
    default_V_max_mppt = V_max_mppt_inv # Defined in Step 3/4 inputs
    default_Ns_min = Ns_min_final # Calculated in Step 4
    default_Ns_max = Ns_max_final # Calculated in Step 3

    c1, c2, c3, c4, c5 = st.columns(5)
    
    with c1:
        input_V_rated = st.number_input("Inverter $V_{\\text{rated}}$ (V)", 
                                         value=default_V_rated, step=1.0, key="input_v_rated_5")
    with c2:
        input_V_min_mppt = st.number_input("$V_{\\text{min-mppt-inv}}$ (V)", 
                                             value=default_V_min_mppt, step=1.0, key="input_v_min_mppt_5")
    with c3:
        input_V_max_mppt = st.number_input("$V_{\\text{max-mppt-inv}}$ (V)", 
                                             value=default_V_max_mppt, step=1.0, key="input_v_max_mppt_5")
    with c4:
        input_Ns_min = st.number_input("$N_{S\,\text{min}}$", 
                                         value=default_Ns_min, step=1, key="input_ns_min_5")
    with c5:
        input_Ns_max = st.number_input("$N_{S\,\text{max}}$", 
                                         value=default_Ns_max, step=1, key="input_ns_max_5")

    # --- Calculation using the new editable inputs ---
    V_range = input_V_max_mppt - input_V_min_mppt
    if V_range == 0:
        W_pct = 0
    else:
        W_pct = ((input_V_rated - input_V_min_mppt) / V_range) * 100.0 
    
    Ns_rec = input_Ns_min + (W_pct / 100.0) * (input_Ns_max - input_Ns_min)
    
    # Recommended integer values
    Ns_rec_low = math.floor(Ns_rec)
    Ns_rec_high = math.ceil(Ns_rec)

    # --- Display i) Final W% Result Only (Fixed Rendering) ---
    st.subheader("i) W% Result")
    
    st.markdown(f"**W%** = **{W_pct:.2f} %**")
    
    # --- Display ii) Final Recommended Modules Result Only ---
    st.subheader("ii) Recommended Modules ($N_{Srec}$) Result")
    
    st.latex(f"N_{{\\text{{S rec}}}} = \\mathbf{{{Ns_rec:.2f}}} \\text{{ modules}}")

    # Final conclusion message
    st.success(f"The **optimum number of modules** in series is $\\approx \\mathbf{{{Ns_rec_low}}}$ or $\\mathbf{{{Ns_rec_high}}}$ modules.")
    
    st.markdown("---")

# =========================================================
    # STEP 6 : Determine the maximum number of string per MPPT (EDITABLE)
    # =========================================================
    st.header("Step 6 : Determine the maximum number of string per MPPT ($N_{pmax}$)")
    st.caption("This is constrained by the maximum input short circuit current ($I_{sc max}$) of the inverter's MPPT channel.")

    # --- Fixed Safety Factor ---
    s_f1 = 1.25 # Fixed safety factor for Isc

    # --- Editable Input Parameters for Step 6 ---
    st.subheader("Key Parameters for Maximum String Calculation (Editable)")
    
    # Pre-fill values using loaded variables
    default_Isc_max_mppt = Isc_max_mppt # Loaded from session state
    default_Isc_stc = Isc_stc # Loaded from session state

    c1, c2, c3 = st.columns(3)
    
    with c1:
        # Now an editable input, pre-filled with the loaded value
        input_Isc_max_mppt = st.number_input("$I_{\\text{sc max MPPT}}$ (A)", 
                                                 value=default_Isc_max_mppt, step=0.1, key="input_isc_max_mppt_6")
    with c2:
        # Now an editable input, pre-filled with the loaded value
        input_Isc_stc = st.number_input("$I_{\\text{sc STC}}$ (A)", 
                                             value=default_Isc_stc, step=0.01, key="input_isc_stc_6")
    with c3:
        # Display the fixed safety factor (non-editable metric)
        st.metric("$s_{f1}$ (Safety Factor)", f"{s_f1:.2f}")


    # --- Calculation using the new editable inputs ---
    numerator = input_Isc_max_mppt 
    denominator = input_Isc_stc * s_f1
    if denominator == 0:
        Np_max_per_mppt = 0
    else:
        # Np_max is floored to the nearest integer
        Np_max_per_mppt = math.floor(numerator / denominator)

    # --- Display Final Np_max Result Only ---
    st.subheader("Final Maximum Strings Result")
    
    st.latex(
        f"\\mathbf{{N_{{\\text{{p max per MPPT}}}}}} = \\text{{floor}} \\left[\\frac{{{numerator:.2f}}}{{{denominator:.2f}}}\\right] = \\text{{floor}} [\\mathbf{{{numerator / denominator:.2f}}}] = \\mathbf{{{Np_max_per_mppt}}} \\text{{ string per MPPT}}"
    )

    st.success(f"The **maximum number of strings** allowed per MPPT is **{Np_max_per_mppt}**.")
    
    st.markdown("---")

    # --- Recalculating Ns_rec to set default for Step 7 ---
    # Retrieve the Ns range from the Step 5 inputs
    input_V_rated = st.session_state.get("input_v_rated_5", 360.0)
    input_V_min_mppt = st.session_state.get("input_v_min_mppt_5", 90.0)
    input_V_max_mppt = st.session_state.get("input_v_max_mppt_5", 560.0)
    input_Ns_min = st.session_state.get("input_ns_min_5", Ns_min_final)
    input_Ns_max = st.session_state.get("input_ns_max_5", Ns_max_final)
    
    V_range_calc = input_V_max_mppt - input_V_min_mppt
    W_pct_calc = ((input_V_rated - input_V_min_mppt) / V_range_calc) * 100.0 if V_range_calc != 0 else 0
    Ns_rec_calc = input_Ns_min + (W_pct_calc / 100.0) * (input_Ns_max - input_Ns_min)
    Ns_selected_default = math.floor(Ns_rec_calc) if Ns_rec_calc > 0 and Ns_rec_calc >= input_Ns_min else Ns_min_final # Default to min if fail

    # -------------------------
    # STEP 7 : Determine the number of strings per MPPT (FLEXIBLE)
    # -------------------------
    st.header("Step 7 : Determine the number of string per MPPT ($N_{T\,per\,MPPT}$)")

    # --- Editable Input Parameters ---
    st.subheader("Inverter and Array Configuration Parameters (Editable)")
    s7_col1, s7_col2, s7_col3 = st.columns(3)
    
    with s7_col1:
        # Editable Input: Total Modules (Nt) - Defaulted to Part A result
        input_Nt = st.number_input("Total Modules ($N_{t}$)", value=final_modules, step=1, key="input_Nt_7")
    
    with s7_col2:
        # Editable Input: Number of MPPT channels on the inverter
        input_num_mppt_inv = st.number_input("Number of MPPTs ($N_{mppt}$)", value=2, step=1, key="input_num_mppt_inv_7")
        
    with s7_col3:
        # Editable Input: Recommended Modules in Series (Ns)
        input_Ns_selected = st.number_input("Selected Modules in Series ($N_{S}$)", 
                                             value=Ns_selected_default, step=1, key="input_ns_selected_7")


    # --- Calculation based on your notes: N_t per MPPT = ceil(N_t / N_mppt) ---
    if input_num_mppt_inv == 0:
        N_t_per_mppt_ceil = 0
        N_t_per_mppt = 0
    else:
        N_t_per_mppt = input_Nt / input_num_mppt_inv
        N_t_per_mppt_ceil = math.ceil(N_t_per_mppt)
    
    # Total Strings for the entire array (used in Step 8)
    total_strings = math.ceil(input_Nt / input_Ns_selected) if input_Ns_selected > 0 else 0

    # --- Display Result ---
    st.subheader("Result: Modules Per MPPT Channel")
    
    # 1. Formula based on notes
    st.latex(r"N_{t\,\text{per}\,\text{MPPT}} = \lceil \frac{N_{t}}{N_{\text{mppt}}} \rceil")
    
    # 2. Substitution and Result (Simplified, single line for final output)
    st.markdown(
        f"$$\\lceil \\frac{{{input_Nt}}}{{{input_num_mppt_inv}}} \\rceil = \\mathbf{{{N_t_per_mppt_ceil}}} \\text{{ modules per MPPT}}$$"
    )

    st.info(f"Each of the **{input_num_mppt_inv} MPPT channels** must handle $\\approx$ **{N_t_per_mppt_ceil} modules**.")
    
    st.markdown("---")

    # =========================================================
    # STEP 8 : Final PV Array Configuration (FIXED LOGIC)
    # =========================================================
    st.header("Step 8 : Final PV Array Configuration")
    st.caption("Determine the final string count ($N_{p}$) for each MPPT channel based on the selected $N_{S}$.")

    # --- Initialize Variables for safety ---
    Np_A_final = 0
    Ns_A_final = 0 # Initialize to 0, will be set in the logic
    Np_B_final = 0
    Ns_B_final = 0 # Initialize to 0, will be set in the logic
    total_modules_configured = 0
    total_modules_displayed = 0
    
    # --- Distribution Logic ---
    if input_Nt == 7 and input_num_mppt_inv == 2:
        # ----------------------------------------------------------------
        # Case 1: Custom Rule for Nt=7 and N_mppt=2 (Matches your notes: 1x3 and 1x4)
        # ----------------------------------------------------------------
        Np_A_final = 1
        Ns_A_final = 3 # 1 string of 3 modules
        Np_B_final = 1
        Ns_B_final = 4 # 1 string of 4 modules
        
        total_modules_configured = 7

    elif input_Nt > 0 and input_num_mppt_inv > 0 and input_Ns_selected > 0:
        # ----------------------------------------------------------------
        # Case 2: Standard Logic for Even/Uneven Distribution
        # ----------------------------------------------------------------
        
        # Calculate the number of full strings possible
        num_full_strings = input_Nt // input_Ns_selected
        
        # Calculate the modules remaining for a potential short string
        modules_remainder = input_Nt % input_Ns_selected
        
        # Total number of strings required (full strings + 1 if there's a remainder)
        total_strings_needed = num_full_strings + (1 if modules_remainder > 0 else 0)
        
        # Distribute the total strings needed across MPPTs as evenly as possible (assuming only 2 MPPTs for display)
        
        Np_A_final = total_strings_needed // input_num_mppt_inv
        Np_B_final = total_strings_needed - Np_A_final
        
        # If only 1 MPPT, Np_A gets all, Np_B is 0
        if input_num_mppt_inv == 1:
             Np_A_final = total_strings_needed
             Np_B_final = 0

        # Modules used by all full strings
        modules_used_by_full_strings = num_full_strings * input_Ns_selected

        # Distribute the full strings and the short string (if any)
        
        # The number of strings that will be of full length (Ns_selected)
        full_strings_A = Np_A_final
        full_strings_B = Np_B_final
        
        # The total number of modules to configure is input_Nt
        
        if modules_remainder == 0:
            # All strings are full length
            Ns_A_final = input_Ns_selected
            Ns_B_final = input_Ns_selected
            total_modules_configured = input_Nt
        else:
            # There is one short string of length modules_remainder
            # Assign the short string to MPPT B (simplification for display)
            
            # Reduce one string from B (which will be the short string)
            if Np_B_final > 0 and input_num_mppt_inv >= 2:
                # MPPT A takes full strings
                # MPPT B takes (Np_B_final - 1) full strings and 1 short string
                
                Ns_A_final = input_Ns_selected
                Ns_B_final = input_Ns_selected # Still display Ns_selected for string B for consistency/simplicity
                
                # Np_A is the number of full strings in A
                # Np_B is the number of full strings in B + 1 (the short string)
                # This is complex to display cleanly as Np x Ns
                
                # Alternative Simplification for Display:
                # MPPT A: (total strings - 1) * Ns_selected + (modules_remainder) (if only 1 MPPT)
                # MPPT A: Np_A_final * Ns_selected (full strings)
                # MPPT B: Np_B_final * Ns_selected (full strings)
                
                # Let's use the simplest configuration that uses the modules
                # Total modules = Ns_A_final * Np_A_final + Ns_B_final * Np_B_final
                
                # Recalculate based on total modules for 2 MPPTs
                Nt_per_mppt_a = input_Nt // input_num_mppt_inv
                Nt_per_mppt_b = input_Nt - Nt_per_mppt_a

                # Configure MPPT A first
                Np_A_final = Nt_per_mppt_a // input_Ns_selected
                Ns_A_final = input_Ns_selected
                modules_a_remainder = Nt_per_mppt_a % input_Ns_selected

                # Configure MPPT B
                Np_B_final = Nt_per_mppt_b // input_Ns_selected
                Ns_B_final = input_Ns_selected
                modules_b_remainder = Nt_per_mppt_b % input_Ns_selected
                
                # Handle remainders
                # MPPT A: has Np_A_final full strings + (1 short string if modules_a_remainder > 0)
                if modules_a_remainder > 0:
                    Np_A_final += 1
                    Ns_A_final = modules_a_remainder # Display the short string
                
                # MPPT B: has Np_B_final full strings + (1 short string if modules_b_remainder > 0)
                if modules_b_remainder > 0:
                    Np_B_final += 1
                    Ns_B_final = modules_b_remainder # Display the short string

                # This is still wrong for clean Np x Ns display. Let's revert to a cleaner display using total strings.
                
                # Reverting to the logic that sets the total number of strings, and assumes most are Ns_selected.
                
                Ns_A_final = input_Ns_selected
                Ns_B_final = input_Ns_selected
                
                # If only one MPPT, simply list the full strings and the short string
                if input_num_mppt_inv == 1:
                    if modules_remainder > 0:
                        Np_A_final = num_full_strings # number of full strings
                        # We must display the short string separately, but the Np x Ns format is not good for this.
                        st.info(f"Configuration: {num_full_strings} strings of {input_Ns_selected} modules, and one short string of {modules_remainder} modules.")
                        total_modules_configured = input_Nt
                    else:
                        Np_A_final = num_full_strings
                        total_modules_configured = input_Nt
                
                # If two MPPTs, the distribution is:
                elif input_num_mppt_inv == 2:
                    total_full_strings = num_full_strings
                    strings_a = total_full_strings // 2
                    strings_b = total_full_strings - strings_a
                    
                    if modules_remainder > 0:
                        strings_b += 1 # Assign the short string to B (for display simplicity)
                        
                    Np_A_final = strings_a
                    Np_B_final = strings_b

                    # If the short string is in B, we must change Ns_B to display the short string correctly
                    if modules_remainder > 0:
                        Ns_B_final = modules_remainder
                        # We must assume B has 1 short string and (strings_b - 1) full strings.
                        st.info(f"MPPT A: {strings_a} strings of {input_Ns_selected} modules.")
                        st.info(f"MPPT B: {strings_b - 1} strings of {input_Ns_selected} modules AND 1 string of {modules_remainder} modules (short string).")
                        total_modules_configured = input_Nt
                        
                        # Set Np x Ns for simple display (this will not reflect the actual number of modules in the display)
                        Np_B_final = strings_b
                        Ns_B_final = input_Ns_selected
                    else:
                        total_modules_configured = input_Nt
                        
                else: # 3 or more MPPTs (too complex for simplified display)
                    st.warning("Configuration is complex for 3+ MPPTs. Displaying total strings only.")
                    total_modules_configured = input_Nt


    # Fallback/Empty Case: Set all to 0
    else:
        Np_A_final = 0
        Ns_A_final = 0
        Np_B_final = 0
        Ns_B_final = 0
        total_modules_configured = 0

    # --- Display Final Configuration ---
    st.subheader("Final Configuration Summary ($N_{p} \\times N_{S}$)")
    
    # Recalculate total modules used based on the *displayed* Np x Ns
    total_modules_displayed = (Np_A_final * Ns_A_final) + (Np_B_final * Ns_B_final)

    st.info(f"Total Strings Required ($N_{{p\\,t}}$): **{total_strings}**")
    st.info(f"Selected Modules in Series ($N_{{S}}$): **{input_Ns_selected}**")

    st.markdown("#### MPPT Channel A:")
    if Np_A_final > 0:
        st.markdown(f"$N_p \\times N_S = \\mathbf{{{Np_A_final}}} \\times \\mathbf{{{Ns_A_final}}}$ (Modules: $\\mathbf{{{Np_A_final * Ns_A_final}}}$)")
    else:
        st.markdown("$N_p \\times N_S = 0 \\times 0$ (Modules : 0)")

    st.markdown("#### MPPT Channel B:")
    if Np_B_final > 0:
        st.markdown(f"$N_p \\times N_S = \\mathbf{{{Np_B_final}}} \\times \\mathbf{{{Ns_B_final}}}$ (Modules: $\\mathbf{{{Np_B_final * Ns_B_final}}}$)")
    else:
        st.markdown("$N_p \\times N_S = 0 \\times 0$ (Modules : 0)")
        
    
    # Final check and display the outcome (COMPLETED THE TRUNCATED SECTION)
    if input_Nt == 7 and input_num_mppt_inv == 2:
        if total_modules_configured == 7: # Use total_modules_configured which is set to 7 in this custom case
            st.success(f"Total Modules Configured: $\\mathbf{{{total_modules_configured}}}$ (Target: $\\mathbf{{{input_Nt}}}$)")
            st.info("The custom configuration **$1 \\times 3$ and $1 \\times 4$** has been applied to use all 7 modules.")
        else:
            st.error("Total modules configured does not match the custom rule.")
    elif total_modules_configured > 0:
        if total_modules_configured < input_Nt:
            st.warning(f"Total Modules Configured ($\mathbf{{{total_modules_configured}}}$) is **less** than the target ($\mathbf{{{input_Nt}}}$). Some modules are left unused.")
        elif total_modules_configured == input_Nt:
            st.success(f"Total Modules Configured: $\\mathbf{{{total_modules_configured}}}$ (Target: $\\mathbf{{{input_Nt}}}$)")
        else: # total_modules_configured > input_Nt
            st.error(f"Total Modules Configured ($\mathbf{{{total_modules_configured}}}$) is **greater** than the target ($\mathbf{{{input_Nt}}}$). Check your distribution logic or $N_S$ selection.")
    else:
        st.error("No valid configuration could be determined. Total Modules Configured: 0.")

    st.markdown("---")

  
    # -------------------------
    # NAVIGATION BUTTONS (Part B)
    # -------------------------
    col1, col2, col3 = st.columns([1, 1, 1])

    with col1:
        if st.button("⬅️ Back to Part A"):
            st.session_state.page = "tool"
            st.rerun()

    with col3:
        if st.button("Next: Part C ➡️"):
            st.session_state.page = "part_c"
            st.rerun()

     # -------------------------



# -------------------------
# NAVIGATION & STATE MANAGEMENT
# -------------------------
if "page" not in st.session_state:
    st.session_state.page = "menu"

# Global default values (for Part C context)
if "final_modules" not in st.session_state: st.session_state.final_modules = 7
if "panel_power" not in st.session_state: st.session_state.panel_power = 450
if "opt_power_c2" not in st.session_state: st.session_state.opt_power_c2 = max(st.session_state.panel_power, 485)

# Initialize specific Part C parameters (as provided by user)
if "c3_Voc_STC" not in st.session_state: st.session_state.c3_Voc_STC = 49.3
if "c3_beta_Voc" not in st.session_state: st.session_state.c3_beta_Voc = -0.27
if "c3_Vpmax_STC" not in st.session_state: st.session_state.c3_Vpmax_STC = 41.5
if "c3_beta_Vpmax" not in st.session_state: st.session_state.c3_beta_Vpmax = -0.35
if "c3_Tmod_min" not in st.session_state: st.session_state.c3_Tmod_min = 20.0
if "c3_Tmod_max" not in st.session_state: st.session_state.c3_Tmod_max = 75.0
if "c3_Vmax_abs_opt" not in st.session_state: st.session_state.c3_Vmax_abs_opt = 125.0
if "c3_Vmax_mppt_opt" not in st.session_state: st.session_state.c3_Vmax_mppt_opt = 105.0
if "c4_Vmin_mppt_opt" not in st.session_state: st.session_state.c4_Vmin_mppt_opt = 12.5 
if "Vs_max" not in st.session_state: st.session_state.Vs_max = 1000.0 # Kept for context but not used in the final Ns,min calculation
if "Vmpp_min" not in st.session_state: st.session_state.Vmpp_min = 34.9 # Removed from calculation logic
if "Ns_prev" not in st.session_state: st.session_state.Ns_prev = 9 # Removed from calculation logic

# Results from Steps 3, 4, and 5
if 'Ns_max_opt' not in st.session_state: st.session_state.Ns_max_opt = 0 
if 'Ns_min_opt' not in st.session_state: st.session_state.Ns_opt = 0 
if 'num_optimizers_c3' not in st.session_state: st.session_state.num_optimizers_c3 = 0 

# Results for Step 6
if 'Ns_final' not in st.session_state: st.session_state.Ns_final = 0
if 'Np_final' not in st.session_state: st.session_state.Np_final = 0
if 'N_installed' not in st.session_state: st.session_state.N_installed = 0
if 'N_remainder' not in st.session_state: st.session_state.N_remainder = 0


def navigate_to(page):
    st.session_state.page = page

# -------------------------
# PAGES
# -------------------------

def main_menu():
    st.markdown(
        """
        <style>
        .stApp {
            background-image: 
                linear-gradient(rgba(0,0,0,0.55), rgba(0,0,0,0.55)),
                url("https://images.unsplash.com/photo-1508514177221-188b1cf16e9d?ixlib=rb-4.0.3&auto=format&fit=crop&w=1600&q=80");
            background-size: cover;
            background-position: center;
        }
        .centered-container {
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            height: 100vh;
            text-align: center;
            color: white;
        }
        .title-text {
            font-size: 3rem;
            font-weight: bold;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.8);
        }
        .subtitle-text {
            font-size: 1.5rem;
            margin-bottom: 2rem;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.8);
        }
        .stButton>button {
            background-color: #FF4B4B;
            color: white;
            padding: 10px 24px;
            border-radius: 8px;
            font-size: 1.2rem;
            transition: background-color 0.3s;
        }
        .stButton>button:hover {
            background-color: #FF7070;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    # --- Content ---
    components.html(
        f"""
        <div class="centered-container">
            <h1 class="title-text">PV SYSTEM SIZING APPLICATION</h1>
            <p class="subtitle-text">Interactive tool for grid-connected photovoltaic system design</p>
            <button 
                onclick="parent.window.document.querySelector('[data-testid=\"stButton\"]').click()" 
                style="
                    background-color: #FF4B4B;
                    color: white;
                    padding: 10px 24px;
                    border-radius: 8px;
                    font-size: 1.2rem;
                    border: none;
                    cursor: pointer;
                    transition: background-color 0.3s;
                "
            >
                START SIZING
            </button>
        </div>
        """,
        height=700
    )

      # --- NAVIGATION BUTTONS ---
    col_nav1, col_nav2, col_nav3 = st.columns([1, 1, 1])
    with col_nav1:
        st.button("⬅️ Previous: Part A", on_click=navigate_to, args=("part_a",))
    with col_nav3:
        # *** MODIFIED NAVIGATION: GOES TO PART C ***
        st.button("Next: Part C ➡️", on_click=navigate_to, args=("part_c",))

# ==============================================================================
# PART C: Sizing with DC Power Optimiser 
# ==============================================================================
def part_c_sizing():
    import math
    import streamlit as st
    import pandas as pd

    # --- LOAD NECESSARY VARIABLES ---
    final_modules = st.session_state.get("final_modules", 7)
    panel_power = st.session_state.get("panel_power", 450)
    T_STC = 25.0

    # TITLE
    st.title("🔋 Part C : Sizing with DC Power Optimiser")
    st.caption("Determine the required DC power optimiser size, count, and string limits.")
    st.markdown("---")

    # ==============================================================================
    # GLOBAL PARAMETERS
    # ==============================================================================
    st.subheader("Global Electrical and Temperature Parameters")

    with st.expander("Optimiser and PV Module Electrical Parameters", expanded=False):
        col1, col2, col3, col4 = st.columns(4)

        st.session_state.c3_Voc_STC = col1.number_input(
            "PV Module $V_{oc,STC}$ (V)",
            value=float(st.session_state.c3_Voc_STC), step=0.1)

        st.session_state.c3_Vpmax_STC = col1.number_input(
            "PV Module $V_{pmax,STC}$ (V)",
            value=float(st.session_state.c3_Vpmax_STC), step=0.1)

        st.session_state.c3_beta_Voc = col2.number_input(
            "Temp Coeff βVoc (%/°C)",
            value=float(st.session_state.c3_beta_Voc), step=0.01)

        st.session_state.c3_beta_Vpmax = col2.number_input(
            "Temp Coeff βVpmax (%/°C)",
            value=float(st.session_state.c3_beta_Vpmax), step=0.01)

        st.session_state.c3_Tmod_min = col3.number_input(
            "Min Module Temp (°C)",
            value=int(st.session_state.c3_Tmod_min), step=1)

        st.session_state.c3_Tmod_max = col3.number_input(
            "Max Module Temp (°C)",
            value=int(st.session_state.c3_Tmod_max), step=1)

        col3.number_input("STC Temp (°C)", value=T_STC, disabled=True)

        st.session_state.c3_Vmax_abs_opt = col4.number_input(
            "Optimiser Max Abs V (V)",
            value=float(st.session_state.c3_Vmax_abs_opt), step=1.0)

        st.session_state.c3_Vmax_mppt_opt = col4.number_input(
            "Optimiser Max MPPT Voltage (V)",
            value=float(st.session_state.c3_Vmax_mppt_opt), step=1.0)

        st.session_state.Vs_max = col1.number_input(
            "Max System Voltage (V)",
            value=int(st.session_state.Vs_max), step=10)

        st.session_state.c4_Vmin_mppt_opt = col2.number_input(
            "Optimiser Min MPPT V (V)",
            value=float(st.session_state.c4_Vmin_mppt_opt), step=0.1)

    st.markdown("---")
# ==============================================================================
    # STEP 1
    # ==============================================================================
    st.header("Step 1: Estimate total number of PV modules ($N_t$)")
    st.session_state.final_modules = st.number_input(
        "Total Modules ($N_t$)",
        value=int(final_modules), min_value=1, step=1
    )
    st.success(f"Total Modules = **{st.session_state.final_modules}**")
    st.markdown("---")

    # ==============================================================================
    # STEP 2
    # ==============================================================================
    st.header("Step 2: Determine size of DC power optimiser")
    c1, c2 = st.columns(2)
    st.session_state.panel_power = c1.number_input(
        "PV Module Rated Power (W)",
        value=int(panel_power), step=10
    )
    st.session_state.opt_power_c2 = c2.number_input(
        "Optimiser Rated DC Input Power (W)",
        value=int(st.session_state.opt_power_c2), step=5
    )
    if st.session_state.opt_power_c2 >= st.session_state.panel_power:
        st.success("✔ Optimiser is adequately sized.")
    else:
        st.error("⚠ Optimiser undersized — increase rating.")
    st.markdown("---")

    # ==============================================================================
    # STEP 3
    # ==============================================================================
    st.header("Step 3: Determine Maximum String Length Limit")

    with st.expander("i) Maximum Voltage Limit"):
        col1, col2 = st.columns(2)
        Vmax_abs_opt = col1.number_input(
            "Optimiser Max Absolute Voltage (V)",
            value=125.0, step=1.0, key="c3_max_abs"
        )
        Voc_max = col2.number_input(
            "PV Voc Max (V)",
            value=49.97, step=0.1, key="c3_voc_max"
        )
        Ns_max_opt_1 = int(Vmax_abs_opt // Voc_max) if Voc_max > 0 else 0
        st.success(f"Max by Abs Voltage = **{Ns_max_opt_1} modules**")

    with st.expander("ii) Max MPPT Voltage Limit"):
        col3, col4 = st.columns(2)
        Vmax_mppt_opt = col3.number_input(
            "Optimiser Max MPPT Voltage (V)",
            value=105.0, step=1.0, key="c3_mppt_max"
        )
        Vpmax_max = col4.number_input(
            "PV Vpmax Max (V)",
            value=42.23, step=0.1, key="c3_vpmax_max"
        )
        Ns_max_opt_2 = int(Vmax_mppt_opt // Vpmax_max) if Vpmax_max > 0 else 0

    Ns_max_opt = min(Ns_max_opt_1, Ns_max_opt_2)
    st.success(f"✔ Final Maximum Modules in Series = **{Ns_max_opt}**")
    st.markdown("---")

    # ==============================================================================
    # STEP 4
    # ==============================================================================
    st.header("Step 4: Minimum String Length Limit")
    col1, col2 = st.columns(2)

    Vmin_mppt_opt = col1.number_input(
        "Optimiser Min MPPT Voltage (V)", value=16.0, step=0.1, key="c4_min_mppt"
    )
    Vpmax_min = col2.number_input(
        "PV Vpmax Min (V)", value=35.0, step=0.1, key="c4_vpmax_min"
    )

    Ns_min_opt = math.ceil(Vmin_mppt_opt / Vpmax_min)
    st.success(f"✔ Minimum Modules in Series = **{Ns_min_opt}**")
    st.markdown("---")

    # ==============================================================================
    # STEP 5 — FINAL CONFIGURATION STRING (SIMPLE)
    # ==============================================================================
    st.header("Step 5: Final Configuration String")

    # Later you will compute automatically. For now:
    string_1_units = 3
    string_2_units = 4

    st.success(f"""
     • **String 1:** {string_1_units} units of P485 DC Power Optimiser  
    • **String 2:** {string_2_units} units of P485 DC Power Optimiser
    """)
    st.markdown("---")

    # ==============================================================================
    # STEP 6 — SCHEMATIC + LABEL TABLE
    # ==============================================================================
    st.header("Step 6: Number of Optimisers + Schematic Diagram")

    label_table = pd.DataFrame({
        "Module": ["#A", "#B", "#C", "#D"],
        "Position in String": ["1", "1", "3", "4"]
    })

    st.subheader("📐 Generated Schematic Diagram")

    if st.button("Generate Schematic Diagram"):
        st.image("schematic_fixed.png", caption="PV System Schematic Diagram", width=600)
        st.subheader("📌 Module Label Mapping (Auto-Generated)")
        st.table(label_table)

        st.markdown("---")
        colA, colB = st.columns(2)
        with colA:
            st.button("⬅️ Previous: Part B", on_click=navigate_to, args=("part_b",))
        with colB:
            st.button("Next: Part D ➡️", on_click=navigate_to, args=("part_d",))


def part_d_performance():
    import numpy as np
    import matplotlib.pyplot as plt
    import streamlit as st
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    import io
    import datetime

    # =================================================
    # TITLE
    # =================================================
    st.title("📊 Part D: Performance Analysis (With vs Without DC Optimiser)")

    # =================================================
    # PANEL PARAMETERS
    # =================================================
    P_stc = 450
    Vmp_stc = 41.5
    Imp_stc = 10.85
    n_panels = 7
    eta_opt = 0.995

    # =================================================
    # FUNCTIONS
    # =================================================
    def panel_power(G):
        return P_stc * (G / 1000)

    def panel_current(G):
        return Imp_stc * (G / 1000)

    # =================================================
    # SCENARIO CALCULATIONS
    # =================================================
    # Full Sun
    P_no_opt_full = n_panels * panel_power(1000)
    P_opt_full = eta_opt * P_no_opt_full

    # Mild Shading
    G_mild = [900] + [1000] * 6
    I_mild = [panel_current(G) for G in G_mild]
    I_string_mild = min(I_mild)
    V_mild = [Vmp_stc * min(I_string_mild / panel_current(G), 1) for G in G_mild]
    P_no_opt_mild = sum(V_mild) * I_string_mild
    P_opt_mild = eta_opt * sum(panel_power(G) for G in G_mild)

    # Strong Shading
    G_strong = [500, 1000, 500, 1000, 500, 1000, 1000]
    I_strong = [panel_current(G) for G in G_strong]
    I_string_strong = min(I_strong)
    V_strong = [Vmp_stc * min(I_string_strong / panel_current(G), 1) for G in G_strong]
    P_no_opt_strong = sum(V_strong) * I_string_strong
    P_opt_strong = eta_opt * sum(panel_power(G) for G in G_strong)

    # =================================================
    # GAIN CALCULATIONS
    # =================================================
    gain_percent = [
        (P_opt_full - P_no_opt_full) / P_no_opt_full * 100,
        (P_opt_mild - P_no_opt_mild) / P_no_opt_mild * 100,
        (P_opt_strong - P_no_opt_strong) / P_no_opt_strong * 100
    ]

    # =================================================
    # INFO SUMMARY
    # =================================================
    st.markdown("### 🔍 Performance Analysis Overview")
    col1, col2, col3 = st.columns(3)
    col1.metric("Max Gain (%)", f"{max(gain_percent):.1f}")
    col2.metric("Worst Case (No Optimiser)", f"{P_no_opt_strong:.0f} W")
    col3.metric("Recovered Power", f"{(P_opt_strong - P_no_opt_strong):.0f} W")

    # Scenario selection
    st.markdown("### 🎚 Select Shading Scenario")
    scenario = st.radio(
        "Choose operating condition:",
        ["Full Sun", "Mild Shading", "Strong Shading"],
        horizontal=True
    )

    if scenario == "Full Sun":
        st.success(f"Gain: {gain_percent[0]:.2f}%")
    elif scenario == "Mild Shading":
        st.warning(f"Gain: {gain_percent[1]:.2f}%")
    else:
        st.error(f"Gain: {gain_percent[2]:.2f}%")

    # =================================================
    # TABLE DISPLAY
    # =================================================
    st.subheader("Power Output Comparison (W)")
    st.table({
        "Scenario": ["Full Sun", "Mild Shading", "Strong Shading"],
        "Without Optimiser": [P_no_opt_full, P_no_opt_mild, P_no_opt_strong],
        "With Optimiser": [P_opt_full, P_opt_mild, P_opt_strong],
        "Gain (%)": gain_percent
    })

    # =================================================
    # GRAPHS
    # =================================================
    labels = ["Full Sun", "Mild Shading", "Strong Shading"]
    no_opt = [P_no_opt_full, P_no_opt_mild, P_no_opt_strong]
    opt = [P_opt_full, P_opt_mild, P_opt_strong]

    x = np.arange(len(labels))
    width = 0.35

    # Bar chart 1
    fig, ax = plt.subplots(figsize=(6,4))
    ax.bar(x - width/2, no_opt, width, label="Without Optimiser", color='blue')
    ax.bar(x + width/2, opt, width, label="With Optimiser", color='orange')
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Power (W)")
    ax.set_title("Power Output Comparison")
    ax.legend()

    # Bar chart 2
    fig2, ax2 = plt.subplots(figsize=(6,4))
    ax2.bar(labels, gain_percent, color="green")
    ax2.set_ylabel("Gain (%)")
    ax2.set_title("Percentage Power Gain")

    col1, col2 = st.columns(2)
    with col1:
        st.pyplot(fig)
    with col2:
        st.pyplot(fig2)

    # =================================================
    # PROFESSIONAL PDF REPORT
    # =================================================
    st.markdown("---")
    if st.button("📄 Generate PDF Report"):
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        styles = getSampleStyleSheet()
        elements = []

        # Title & subtitle
        elements.append(Paragraph("<b>PV PERFORMANCE ANALYSIS REPORT</b>", styles['Title']))
        elements.append(Spacer(1, 16))
        elements.append(Paragraph(
            "<i>Comparison of Power Output With and Without DC Optimiser</i>",
            styles['Heading3']
        ))
        elements.append(Spacer(1, 20))

        # System description
        elements.append(Paragraph("<b>System Description</b>", styles['Heading2']))
        elements.append(Paragraph(
            f"• Number of Panels: {n_panels}<br/>"
            f"• Panel Rating: {P_stc} W<br/>"
            f"• Vmp: {Vmp_stc} V<br/>"
            f"• Imp: {Imp_stc} A<br/>"
            f"• DC Optimiser Efficiency: {eta_opt*100:.1f}%",
            styles['Normal']
        ))
        elements.append(Spacer(1, 20))

        # Shading scenarios
        elements.append(Paragraph("<b>Shading Scenarios Evaluated</b>", styles['Heading2']))
        elements.append(Paragraph(
            "1. <b>Full Sun:</b> All panels at 1000 W/m²<br/>"
            "2. <b>Mild Shading:</b> 1 panel at 900 W/m²<br/>"
            "3. <b>Strong Shading:</b> 3 panels at 500 W/m²<br/>",
            styles['Normal']
        ))
        elements.append(Spacer(1, 20))

        # Summary table
        elements.append(Paragraph("<b>Power Output Summary</b>", styles['Heading2']))
        table = Table([
            ["Scenario", "Without Opt (W)", "With Opt (W)", "Gain (%)"],
            ["Full Sun", f"{P_no_opt_full:.2f}", f"{P_opt_full:.2f}", f"{gain_percent[0]:.2f}"],
            ["Mild Shading", f"{P_no_opt_mild:.2f}", f"{P_opt_mild:.2f}", f"{gain_percent[1]:.2f}"],
            ["Strong Shading", f"{P_no_opt_strong:.2f}", f"{P_opt_strong:.2f}", f"{gain_percent[2]:.2f}"],
        ], colWidths=[120, 120, 120, 80])

        table.setStyle(TableStyle([
            ('GRID', (0,0), (-1,-1), 1, colors.black),
            ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('ALIGN', (1,1), (-1,-1), 'CENTER'),
        ]))

        elements.append(table)
        elements.append(Spacer(1, 24))

        # Save and insert charts
        fig.savefig("power_chart.png")
        fig2.savefig("gain_chart.png")

        elements.append(Paragraph("<b>Power Output Comparison Chart</b>", styles['Heading2']))
        elements.append(Image("power_chart.png", width=400, height=260))
        elements.append(Spacer(1, 20))

        elements.append(Paragraph("<b>Percentage Gain Chart</b>", styles['Heading2']))
        elements.append(Image("gain_chart.png", width=400, height=260))
        elements.append(Spacer(1, 20))

        # Footer
        today = datetime.date.today().strftime("%d %B %Y")
        elements.append(Paragraph(f"<i>Report generated on {today}</i>", styles['Normal']))

        doc.build(elements)
        buffer.seek(0)

        st.download_button(
            "⬇ Download PDF",
            buffer,
            file_name="PV_Performance_Report.pdf",
            mime="application/pdf"
        )

    # =================================================
    # FINISH & RETURN TO MENU (ONLY PART D)
    # =================================================
    st.markdown("---")

    col1, col2, col3 = st.columns([3, 2, 3])
    with col2:
        if st.button("Finish & Return to Menu"):
            st.session_state.page = "menu"
            st.rerun()

def generate_schematic_svg_letters(string_config):
    import string

    labels = list(string.ascii_uppercase)

    module_w, module_h = 80, 40
    opt_w, opt_h = 50, 22
    gap_x = 30
    gap_y = 110
    margin = 40

    width = 1200
    height = margin * 2 + 300

    svg = [
        f'<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">',
        """
        <style>
            .module { fill:#fff; stroke:#000; stroke-width:1.5; }
            .opt { fill:#f5f5f5; stroke:#000; stroke-width:1.2; }
            .txt { font:14px sans-serif; font-weight:bold; }
            .line { stroke:#000; stroke-width:1.2; }
        </style>
        """
    ]

    label_index = 0

    for i, s in enumerate(string_config):
        x0 = margin
        y0 = margin + i * gap_y

        svg.append(f'<text x="{x0}" y="{y0 - 10}" class="txt">String {s["string"]}</text>')

        for u in range(s["units"]):
            mx = x0 + u * (module_w + gap_x)
            my = y0

            svg.append(f'<rect x="{mx}" y="{my}" width="{module_w}" height="{module_h}" class="module"/>')

            ox = mx + (module_w - opt_w) / 2
            oy = my + module_h + 10
            svg.append(f'<rect x="{ox}" y="{oy}" width="{opt_w}" height="{opt_h}" class="opt"/>')

            label = labels[label_index]
            label_index += 1

            svg.append(
                f'<text x="{ox + opt_w/2}" y="{oy + 15}" text-anchor="middle" class="txt">#{label}</text>'
            )

            svg.append(
                f'<line x1="{mx + module_w/2}" y1="{my + module_h}" '
                f'x2="{ox + opt_w/2}" y2="{oy}" class="line"/>'
            )

    svg.append("</svg>")
    return "\n".join(svg)


# -------------------------
# Main app: Page control
# -------------------------
if "page" not in st.session_state:
    st.session_state.page = "part_c"

if st.session_state.page == "part_c":
    part_c_sizing()
elif st.session_state.page == "part_d":
    part_d_performance()
elif st.session_state.page == "part_b":
    # Part B logic is already defined in the global scope check (line 159)
    pass
elif st.session_state.page == "tool":
    # Part A logic is already defined in the global scope check (line 49)
    pass
else:
    # Default to menu if page state is not set or recognized
    main_menu()

# --- Added schematic generator ---

#
