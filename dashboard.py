import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from data_loader import load_all_data
from forecasting_model import generate_forecast

# -----------------------------------------------------------------------------
# 1. Page Configuration & Custom CSS
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="UIDAI Mobility Pulse",
    page_icon="🇮🇳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium "Government Tech" Theme
st.markdown("""
<style>
    /* Global Font & Background */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
    
    html, body, [class*="css"]  {
        font-family: 'Inter', sans-serif;
    }
    /* Remove hardcoded .stApp background to allow dark mode */
    
    /* Header Styling */
    .hero-container {
        display: flex;
        align-items: center;
        background: linear-gradient(135deg, #1a237e 0%, #0d47a1 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 4px 20px rgba(0,0,0,0.1);
    }
    .hero-text h1 {
        color: white !important;
        margin: 0;
        font-size: 2.5rem;
        font-weight: 800;
    }
    .hero-text p {
        color: #e3f2fd;
        font-size: 1.1rem;
        opacity: 0.9;
        margin-top: 0.5rem;
    }

    /* Metric Cards - Adaptive */
    div[data-testid="stMetric"] {
        background-color: var(--secondary-background-color);
        padding: 20px;
        border-radius: 12px;
        border-top: 5px solid #ff9900; /* Aadhaar Orange */
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
    }
    
    /* Footer - Adaptive */
    .footer {
        position: fixed;
        left: 0;
        bottom: 0;
        width: 100%;
        background-color: var(--secondary-background-color);
        color: var(--text-color);
        text-align: center;
        padding: 10px;
        border-top: 1px solid rgba(255,255,255,0.1);
        font-size: 0.8rem;
        z-index: 1000;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 2. Data Loading & Helper Functions
# -----------------------------------------------------------------------------
@st.cache_data
def get_data():
    enrolment, demographic, biometric = load_all_data()
    
    # Text Normalization
    for df in [enrolment, demographic, biometric]:
        # Create normalized columns for joining/filtering, but use original for display where possible
        df['state_norm'] = df['state'].astype(str).str.lower().str.strip()
        df['district_norm'] = df['district'].astype(str).str.lower().str.strip().str.replace('−', '-').str.replace('?', '-')
        
    return enrolment, demographic, biometric

def get_full_series(df, state, district=None, col_name='demo_age_17_'):
    """
    Extracts time series for a State OR District using normalized matching.
    """
    state_norm = str(state).lower().strip()
    
    if district:
        dist_norm = str(district).lower().strip().replace('−', '-').replace('?', '-')
        subset = df[
            (df['state_norm'] == state_norm) & 
            (df['district_norm'] == dist_norm)
        ].copy()
    else:
        # State-level aggregation
        subset = df[df['state_norm'] == state_norm].copy()
    
    daily = subset.groupby('date')[col_name].sum()
    
    if not daily.empty:
        full_range = pd.date_range(start=daily.index.min(), end=daily.index.max(), freq='D')
        daily = daily.reindex(full_range, fill_value=0)
    
    return daily

def plot_forecast(series, title_suffix):
    if len(series) > 14:
        forecast = generate_forecast(series, days=30)
        if forecast is not None:
            history_df = pd.DataFrame({'Volume': series, 'Type': 'Historical'})
            forecast_df = pd.DataFrame({'Volume': forecast, 'Type': 'Forecast'})
            combined_df = pd.concat([history_df, forecast_df])
            
            fig = px.line(combined_df, y='Volume', color='Type', 
                          title=f"Predictive Administrative Load: {title_suffix}",
                          color_discrete_map={'Historical': '#90a4ae', 'Forecast': '#d32f2f'})
            fig.update_layout(
                xaxis_title="Date", 
                yaxis_title="Daily Transactions", 
                # template="plotly_white",  <-- Removed to support Dark Mode
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            return fig, True
    return None, False

# -----------------------------------------------------------------------------
# 3. Main Dashboard Logic
# -----------------------------------------------------------------------------
def main():
    # Hero Header with Logo
    c_logo, c_text = st.columns([1, 5])
    with c_logo:
        st.image("https://upload.wikimedia.org/wikipedia/en/c/cf/Aadhaar_Logo.svg", width=120)
    with c_text:
        st.markdown("""
        <div style="padding-top: 10px;">
            <h1 style="color:#1a237e; margin-bottom:0;">UIDAI Mobility Pulse</h1>
            <p style="color:#555; font-size:1.1rem;">National Demographic Shift & Service Demand Analytics Dashboard</p>
        </div>
        """, unsafe_allow_html=True)
    st.markdown("---")

    with st.spinner("Initializing secure environment..."):
        enrolment, demographic, biometric = get_data()

    # Sidebar
    st.sidebar.markdown("### 📊 Analytics Module")
    view_mode = st.sidebar.radio(
        "Select Operation:",
        ["District Analysis (Deep Dive)", "Regional Comparison (Benchmarking)"]
    )
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### ⚠️ Disclaimer")
    st.sidebar.caption("This framework identifies *indicative* mobility signals based on administrative updates. It does not measure individual migration events.")
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🛠️ Settings")
    st.sidebar.checkbox("Show Raw Data", value=False)
    st.sidebar.info("v1.0.0 | UIDAI Hackathon 2026")

    # ==========================
    # MODULE 1: DISTRICT DEEP DIVE
    # ==========================
    if view_mode == "District Analysis (Deep Dive)":
        st.subheader("📍 Single District Intelligence")
        
        # Region Selection from DEMOGRAPHIC Dataset (to ensure data availability)
        r1, r2 = st.columns(2)
        with r1:
            all_states = sorted(demographic['state'].unique().tolist())
            sel_state = st.selectbox("Step 1: Select State", all_states, key='dd_state')
        with r2:
            districts = sorted(demographic[demographic['state'] == sel_state]['district'].unique().tolist())
            sel_dist = st.selectbox("Step 2: Select District", districts, key='dd_dist')
            
        # Data & Metrics
        demo_series = get_full_series(demographic, sel_state, sel_dist)
        
        # Safe Enrolment Lookup (Handle missing keys gracefully)
        enrol_sub = enrolment[
            (enrolment['state_norm'] == str(sel_state).lower().strip()) & 
            (enrolment['district_norm'] == str(sel_dist).lower().strip().replace('?', '-').replace('−', '-'))
        ]
        
        total_churn = demo_series.sum()
        total_base = enrol_sub['age_18_greater'].sum() if not enrol_sub.empty else 0
        
        mii_score = total_churn / (total_base + 1)
        
        # KPI Row
        k1, k2, k3 = st.columns(3)
        with k1: st.metric("Adult Population Base", f"{total_base:,.0f}", delta="Residents")
        with k2: st.metric("Annual Updates (Mobility)", f"{total_churn:,.0f}", delta_color="off")
        with k3: st.metric("Mobility Index (MII)", f"{mii_score:.4f}", help="Updates per Enrolment. >1.25 implies High Churn.")

        # Visuals
        st.markdown("### 📈 Activity Trends")
        if not demo_series.empty and total_churn > 0:
            fig = px.area(demo_series, x=demo_series.index, y=demo_series.values)
            fig.update_layout(
                title=dict(text=f"Update Volume Timeline: {sel_dist}"),
                xaxis_title="Timeline",
                yaxis_title="Updates",
                # template="plotly_white", <-- Removed
                plot_bgcolor="rgba(0,0,0,0)",
                hovermode="x unified",
                autosize=True,
                margin=dict(l=20, r=20, t=50, b=20)
            )
            fig.update_traces(line_color="#1a237e", fillcolor="rgba(26, 35, 126, 0.1)")
            st.plotly_chart(fig, use_container_width=True, key=f"plot_{sel_dist}")
            # Forecast Section
            with st.expander("📈 Time-Series Forecast (Holt-Winters)", expanded=True):
                fig_fc, success = plot_forecast(demo_series, sel_dist)
                if success:
                    st.plotly_chart(fig_fc, use_container_width=True, key=f"fc_{sel_dist}")
                    st.caption("Forecast uses Holt-Winters Exponential Smoothing (Trend + Seasonality). Transparent & Interpretable.")
                else:
                    st.warning("Insufficient data for forecasting.")
        else:
             st.warning(f"No Demographic Update signals found for '{sel_dist}'. This region may have data inconsistencies or zero activity.")

    # ==========================
    # MODULE 2: COMPARATIVE ANALYSIS
    # ==========================
    elif view_mode == "Regional Comparison (Benchmarking)":
        st.subheader("⚖️ Region-to-Region Comparison")
        st.caption("Compare the demographic flux between any two districts or states.")
        
        comp_type = st.radio("Comparison Scope:", ["Compare Districts", "Compare States"], horizontal=True)
        st.markdown("---")
        
        c_left, c_right = st.columns(2)
        
        if comp_type == "Compare Districts":
            # District A (Source from Demographic)
            with c_left:
                st.markdown("#### 🅰️ Region A")
                s_a = st.selectbox("State A", sorted(demographic['state'].unique()), key='cmp_s_a')
                dist_list_a = sorted(demographic[demographic['state'] == s_a]['district'].unique())
                d_a = st.selectbox("District A", dist_list_a, key='cmp_d_a')
                series_A = get_full_series(demographic, s_a, d_a)
                label_A = f"{d_a}, {s_a}"
                
            # District B
            with c_right:
                st.markdown("#### 🅱️ Region B")
                s_b = st.selectbox("State B", sorted(demographic['state'].unique()), key='cmp_s_b', index=list(sorted(demographic['state'].unique())).index(s_a) if s_a in demographic['state'].unique() else 0)
                dist_list_b = sorted(demographic[demographic['state'] == s_b]['district'].unique())
                d_b = st.selectbox("District B", dist_list_b, key='cmp_d_b')
                series_B = get_full_series(demographic, s_b, d_b)
                label_B = f"{d_b}, {s_b}"
                
        else:
            # State A
            with c_left:
                st.markdown("#### 🅰️ State A")
                s_a = st.selectbox("Select State A", sorted(demographic['state'].unique()), key='cmp_st_a')
                series_A = get_full_series(demographic, s_a)
                label_A = s_a
            # State B
            with c_right:
                st.markdown("#### 🅱️ State B")
                s_b = st.selectbox("Select State B", sorted(demographic['state'].unique()), key='cmp_st_b', index=1)
                series_B = get_full_series(demographic, s_b)
                label_B = s_b

        # --- Visualizations ---
        # Robust Check: Allow one to be empty if user is exploring
        has_data_A = not series_A.empty and series_A.sum() > 0
        has_data_B = not series_B.empty and series_B.sum() > 0

        if has_data_A or has_data_B:
            total_A = series_A.sum() if has_data_A else 0
            total_B = series_B.sum() if has_data_B else 0
            
            # 1. Headline Metrics
            st.markdown("#### 📊 Performance Delta")
            m1, m2, m3 = st.columns(3)
            with m1: st.metric(f"Volume: {label_A}", f"{total_A:,.0f}")
            with m2: st.metric(f"Volume: {label_B}", f"{total_B:,.0f}")
            with m3: st.metric("Delta (A vs B)", f"{total_A - total_B:,.0f}", delta_color="normal")
            
            # 2. Side-by-Side Bar Chart
            st.markdown("#### 🧱 Volume Comparison")
            df_bar = pd.DataFrame({
                'Region': [label_A, label_B],
                'Total Volume': [total_A, total_B]
            })
            fig_bar = px.bar(df_bar, x='Region', y='Total Volume', color='Region', 
                             color_discrete_sequence=['#1a237e', '#ff9900'], text='Total Volume')
            fig_bar = px.bar(df_bar, x='Region', y='Total Volume', color='Region', 
                             color_discrete_sequence=['#1a237e', '#ff9900'], text='Total Volume')
            fig_bar.update_layout(bargap=0.5) # Removed template="plotly_white"
            st.plotly_chart(fig_bar, use_container_width=True, key="bar_comp")

            # 3. Timeline Comparison
            st.markdown("#### 📈 Timeline Overlap")
            
            frames = []
            if has_data_A:
                frames.append(pd.DataFrame({'Date': series_A.index, 'Volume': series_A.values, 'Region': label_A}))
            if has_data_B:
                frames.append(pd.DataFrame({'Date': series_B.index, 'Volume': series_B.values, 'Region': label_B}))
            
            if frames:
                df_comp = pd.concat(frames)
                fig_line = px.line(df_comp, x='Date', y='Volume', color='Region',
                                   color_discrete_map={label_A: '#1a237e', label_B: '#ff9900'})
                fig_line.update_layout(
                    xaxis_title="Date", 
                    yaxis_title="Daily Transactions", 
                    # template="plotly_white", <-- Removed
                    hovermode="x unified"
                )
                st.plotly_chart(fig_line, use_container_width=True, key="line_comp")
        else:
            st.info("Data unavailable for selected regions. Please try distincts with higher activity.")

    # Footer
    st.markdown("""
    <div class="footer">
        <p>UIDAI Data Hackathon 2026 | Developed showing Indicative Mobility Trends | 🚀 Team AlphaByte</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
