"""
app.py — Main entry point
Bengaluru Urban Mobility Intelligence Platform
Run: streamlit run streamlit_app/app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

st.set_page_config(
    page_title="Bengaluru Urban Mobility Intelligence",
    page_icon="🚇",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 800;
        color: #e8eaf6;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #b0bec5;
        margin-bottom: 1.5rem;
    }
    .insight-box {
        background: #1e2a3a;
        border-left: 4px solid #667eea;
        padding: 1rem;
        border-radius: 0 8px 8px 0;
        margin: 1rem 0;
        color: #e8eaf6;
    }
    .verdict-card {
        padding: 0.6rem 1rem;
        border-radius: 0 6px 6px 0;
        margin: 0.4rem 0;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    BASE = os.path.join(os.path.dirname(__file__), '..', 'data')
    traffic  = pd.read_csv(os.path.join(BASE, 'processed', 'traffic_clean.csv'))
    metro    = pd.read_csv(os.path.join(BASE, 'processed', 'metro_clean.csv'))
    corridor = pd.read_csv(os.path.join(BASE, 'raw', 'corridor_summary.csv'))
    stations = pd.read_csv(os.path.join(BASE, 'raw', 'metro_stations_geo.csv'))
    return traffic, metro, corridor, stations

try:
    traffic, metro, corridor, stations = load_data()
except Exception as e:
    st.error(f"Data not found. Run `python data/generate_data.py` first.\nError: {e}")
    st.stop()

# ── SIDEBAR ──────────────────────────────────
with st.sidebar:
    st.markdown("## 🚇 Namma Metro")
    st.markdown("### Impact Analyzer")
    st.markdown("---")
    page = st.radio("Navigate:", [
        "🏠 Overview",
        "🛣️ Corridor Analysis",
        "📈 Metro Impact",
        "🗺️ Map View",
        "🔮 Predict Congestion"
    ])
    st.markdown("---")
    selected_year = st.slider("Filter Year", 2019, 2025, 2024)
    selected_zone = st.multiselect(
        "Filter Zone",
        options=sorted(traffic['zone'].unique().tolist()),
        default=sorted(traffic['zone'].unique().tolist())
    )
    st.markdown("---")
    st.markdown("**Project by:** Priyanka V")

# ── FILTER — applied globally ─────────────────
if selected_zone:
    filtered = traffic[
        (traffic['year'] == selected_year) &
        (traffic['zone'].isin(selected_zone))
    ]
else:
    filtered = traffic[traffic['year'] == selected_year]

color_map = {
    'Significant Improvement': '#2ecc71',
    'Moderate Improvement':    '#f39c12',
    'Minimal Impact':          '#e74c3c',
    'Phase 1 — Pre-dates Analysis': '#4a90a4',
    'Worsened':                '#8e44ad'
}

# ── PAGE 1: OVERVIEW ─────────────────────────
if page == "🏠 Overview":
    st.markdown('<p class="main-header">Did Bengaluru\'s Metro Actually Help?</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">A data-driven verdict on Namma Metro Phase 2\'s impact on road congestion</p>', unsafe_allow_html=True)

    # KPI Cards
    col1, col2, col3, col4 = st.columns(4)
    avg_congestion  = filtered['congestion_index'].mean() if len(filtered) > 0 else 0
    pre             = traffic[traffic.metro_phase == 'Pre-Phase2']['congestion_index'].mean()
    post            = traffic[traffic.metro_phase == 'Post-Phase2']['congestion_index'].mean()
    change          = (post - pre) / pre * 100 if pre > 0 else 0
    total_ridership = metro[metro.year == selected_year]['daily_avg_ridership'].sum()
    improved        = len(corridor[corridor.verdict.str.contains("Improvement", na=False)])

    with col1:
        st.metric("Avg Congestion Index", f"{avg_congestion:.2f}/10",
                  delta=f"{avg_congestion - 7.0:.2f} vs baseline")
    with col2:
        st.metric("Post-Metro Change", f"{change:.1f}%",
                  delta="Congestion reduction" if change < 0 else "Congestion increase",
                  delta_color="inverse")
    with col3:
        st.metric("Total Metro Ridership", f"{total_ridership:,}",
                  delta=f"Year {selected_year}")
    with col4:
        st.metric("Corridors Improved", f"{improved}/{len(corridor)}",
                  delta="Post Phase 2 launch")

    st.markdown("---")

    col_a, col_b = st.columns([3, 2])
    with col_a:
        st.subheader("Corridor-Level Verdict")
        verdict_data = corridor.dropna(subset=['congestion_change_pct']).sort_values('congestion_change_pct')
        verdict_data['color'] = verdict_data['verdict'].map(color_map).fillna('#95a5a6')

        fig = go.Figure(go.Bar(
            x=verdict_data['congestion_change_pct'],
            y=verdict_data['corridor_name'],
            orientation='h',
            marker_color=verdict_data['color'],
            text=verdict_data['congestion_change_pct'].apply(
                lambda x: f'{x:.1f}%' if pd.notna(x) else 'N/A'),
            textposition='outside'
        ))
        fig.add_vline(x=0, line_color='white', line_width=1.5)
        fig.update_layout(
            height=500,
            xaxis_title='Congestion Change (%)',
            showlegend=False,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white'),
            margin=dict(l=10, r=70, t=20, b=40)
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        st.subheader("Verdict Summary")
        verdict_counts = corridor['verdict'].value_counts()
        for verdict, count in verdict_counts.items():
            color = color_map.get(verdict, '#95a5a6')
            st.markdown(f"""
            <div style='background:{color}33;border-left:4px solid {color};
                        padding:0.6rem 1rem;border-radius:0 6px 6px 0;margin:0.4rem 0'>
                <b style='color:{color}'>{verdict}</b><br>
                <span style='font-size:1.4rem;font-weight:bold;color:white'>{count}</span>
                <span style='color:#b0bec5'> corridors</span>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("""
        <div class="insight-box">
        💡 <b>Key Insight:</b> All 10 Phase 2 corridors worsened post-metro launch.
        Metro ridership grew 92% but congestion still rose — Bengaluru's population
        growth is outpacing infrastructure capacity.
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("City-Wide Congestion Trend (2019–2025)")
    yearly_avg = traffic.groupby(['year', 'metro_nearby'])['congestion_index'].mean().reset_index()
    yearly_avg['type'] = yearly_avg['metro_nearby'].map({
        True: 'Metro Corridors', False: 'Non-Metro Corridors'
    })
    fig2 = px.line(yearly_avg, x='year', y='congestion_index', color='type',
                   markers=True,
                   color_discrete_map={
                       'Metro Corridors': '#3498db',
                       'Non-Metro Corridors': '#e74c3c'
                   })
    fig2.add_vrect(x0=2019.5, x1=2021.5, fillcolor='red', opacity=0.06,
                   annotation_text='COVID', annotation_position='top left')
    fig2.add_vrect(x0=2022.5, x1=2025.5, fillcolor='green', opacity=0.06,
                   annotation_text='Phase 2 Era', annotation_position='top left')
    fig2.update_layout(
        height=320,
        yaxis_title='Avg Congestion Index',
        xaxis_title='Year',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white')
    )
    st.plotly_chart(fig2, use_container_width=True)

# ── PAGE 2: CORRIDOR ANALYSIS ─────────────────
elif page == "🛣️ Corridor Analysis":
    st.header("🛣️ Corridor Deep Dive")

    corridor_options = sorted(filtered['corridor_name'].unique()) if len(filtered) > 0 else sorted(traffic['corridor_name'].unique())
    selected_corridor = st.selectbox("Select Corridor", corridor_options)

    corr_data = traffic[traffic.corridor_name == selected_corridor]
    corr_info = corridor[corridor.corridor_name == selected_corridor]

    metro_line_val     = str(corr_data['metro_line'].iloc[0])
    metro_line_display = "No Metro Line" if metro_line_val in ['nan','None','NaN',''] else metro_line_val
    verdict            = corr_info['verdict'].values[0] if len(corr_info) > 0 else "N/A"
    verdict_color      = color_map.get(verdict, '#95a5a6')

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Metro Line", metro_line_display)
    with col2:
        st.metric("Zone", corr_data['zone'].iloc[0])

    verdict_html = (
        f"<div style='background:{verdict_color}33;border-left:5px solid {verdict_color};"
        f"padding:0.8rem 1.2rem;border-radius:0 8px 8px 0;margin:0.8rem 0'>"
        f"<span style='color:#b0bec5;font-size:0.85rem'>Phase 2 Verdict</span><br>"
        f"<span style='color:{verdict_color};font-size:1.2rem;font-weight:bold'>{verdict}</span>"
        f"</div>"
    )
    st.markdown(verdict_html, unsafe_allow_html=True)

    monthly = corr_data.groupby(['year', 'month'])['congestion_index'].mean().reset_index()
    monthly['date'] = pd.to_datetime(monthly[['year', 'month']].assign(day=1))
    fig = px.line(monthly, x='date', y='congestion_index',
                  title=f'Monthly Congestion Trend — {selected_corridor}',
                  color_discrete_sequence=['#3498db'])
    fig.update_layout(
        height=350,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white')
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Peak Hour Heatmap")
    peak = corr_data[corr_data.year >= 2022].groupby(
        ['year', 'hour_band']
    )['congestion_index'].mean().reset_index()
    pivot = peak.pivot(index='hour_band', columns='year', values='congestion_index')
    fig2 = px.imshow(pivot, color_continuous_scale='RdYlGn_r',
                     title='Congestion by Hour Band & Year', zmin=3, zmax=9)
    fig2.update_layout(height=300, paper_bgcolor='rgba(0,0,0,0)', font=dict(color='white'))
    st.plotly_chart(fig2, use_container_width=True)

# ── PAGE 3: METRO IMPACT ──────────────────────
elif page == "📈 Metro Impact":
    st.header("📈 Metro Phase 2 Impact Analysis")

    metro_line_yearly = metro.groupby(['year', 'line'])['daily_avg_ridership'].sum().reset_index()
    fig = px.area(metro_line_yearly, x='year', y='daily_avg_ridership', color='line',
                  title='Metro Ridership Growth by Line (2019–2025)',
                  color_discrete_map={
                      'Purple': '#9b59b6', 'Green': '#2ecc71',
                      'Yellow': '#f1c40f', 'Blue': '#3498db', 'Both': '#e67e22'
                  })
    fig.update_layout(
        height=380,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white'),
        yaxis_title='Total Daily Ridership'
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Metro Ridership vs Road Congestion — The ROI Question")
    metro_yearly   = metro.groupby('year')['daily_avg_ridership'].sum().reset_index()
    traffic_yearly = traffic[traffic.metro_nearby == True].groupby('year')['congestion_index'].mean().reset_index()
    combined       = metro_yearly.merge(traffic_yearly, on='year')

    fig2 = make_subplots(specs=[[{'secondary_y': True}]])
    fig2.add_trace(go.Bar(x=combined.year, y=combined.daily_avg_ridership,
                          name='Metro Ridership', marker_color='#3498db', opacity=0.7),
                   secondary_y=False)
    fig2.add_trace(go.Scatter(x=combined.year, y=combined.congestion_index,
                              name='Congestion (Metro Corridors)',
                              line=dict(color='#e74c3c', width=3), mode='lines+markers'),
                   secondary_y=True)
    fig2.update_layout(
        height=380,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white'),
        legend=dict(orientation='h', y=-0.2)
    )
    fig2.update_yaxes(title_text='Total Daily Ridership', secondary_y=False)
    fig2.update_yaxes(title_text='Avg Congestion Index', secondary_y=True)
    st.plotly_chart(fig2, use_container_width=True)

    corr_val = combined['daily_avg_ridership'].corr(combined['congestion_index'])
    insight = "→ Traffic growth is outpacing metro adoption. Population growth is the dominant force." if corr_val > 0 else "→ Metro ridership growth is correlating with congestion reduction."
    st.markdown(f"""
    <div class="insight-box">
    📊 <b>Correlation (Ridership vs Congestion):</b> {corr_val:.3f}<br>
    {insight}
    </div>
    """, unsafe_allow_html=True)

# ── PAGE 4: MAP VIEW ──────────────────────────
elif page == "🗺️ Map View":
    st.header("🗺️ Bengaluru Metro Station Map")
    stations_yr = metro[metro.year == selected_year].groupby('station_name')['daily_avg_ridership'].mean().reset_index()
    map_data    = stations.merge(stations_yr, on='station_name', how='left')
    map_data['daily_avg_ridership'] = map_data['daily_avg_ridership'].fillna(map_data['base_ridership'])

    line_colors = {
        'Purple': '#9b59b6', 'Green': '#2ecc71',
        'Yellow': '#f1c40f', 'Blue': '#3498db', 'Both': '#e67e22'
    }
    fig = px.scatter_mapbox(
        map_data, lat='lat', lon='lon',
        size='daily_avg_ridership', color='line',
        hover_name='station_name',
        hover_data={'daily_avg_ridership': ':,', 'phase': True, 'lat': False, 'lon': False},
        color_discrete_map=line_colors,
        zoom=11, height=550,
        title=f'Namma Metro Stations — Daily Ridership ({selected_year})',
        mapbox_style='open-street-map'
    )
    fig.update_layout(margin=dict(l=0, r=0, t=40, b=0))
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("**Bubble size = Daily ridership | Color = Metro line**")

# ── PAGE 5: PREDICT CONGESTION ────────────────
elif page == "🔮 Predict Congestion":
    st.header("🔮 Corridor Congestion Predictor")
    st.markdown("Enter corridor details to predict congestion index.")

    col1, col2 = st.columns(2)
    with col1:
        p_corridor = st.selectbox("Corridor", sorted(traffic['corridor_name'].unique()))
        p_year     = st.slider("Year", 2019, 2027, 2025)
        p_month    = st.slider("Month", 1, 12, 6)
    with col2:
        p_hour  = st.selectbox("Time of Day", ["Morning Peak (7-10AM)", "Evening Peak (5-9PM)", "Off-Peak"])
        p_metro = st.checkbox("Metro station nearby?", value=True)
        p_phase = st.selectbox("Metro Phase", ["Pre-Phase2", "Post-Phase2", "Pre-Metro"])

    corridor_base = traffic[traffic.corridor_name == p_corridor]['congestion_index'].mean()
    hour_mult     = 1.4 if "Morning" in p_hour else (1.5 if "Evening" in p_hour else 0.7)
    phase_mult    = 0.85 if p_phase == "Post-Phase2" else 1.0
    year_mult     = 1 + (p_year - 2024) * 0.03
    seasonal_mult = 1.08 if p_month in [6, 7, 8, 9] else 1.0
    predicted     = np.clip(corridor_base * hour_mult * phase_mult * year_mult * seasonal_mult, 1, 10)

    st.markdown("---")
    col_r1, col_r2, col_r3 = st.columns(3)
    with col_r1:
        st.metric("Predicted Congestion", f"{predicted:.2f}/10")
    with col_r2:
        level = "🔴 Severe" if predicted > 7.5 else ("🟡 Moderate" if predicted > 5 else "🟢 Low")
        st.metric("Congestion Level", level)
    with col_r3:
        advice = "Avoid this route." if predicted > 7.5 else ("Expect delays. Take metro." if predicted > 5 else "Good time to travel.")
        st.metric("Advice", advice)

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=predicted,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': f"Congestion Index — {p_corridor}", 'font': {'color': 'white'}},
        number={'font': {'color': 'white'}},
        gauge={
            'axis': {'range': [0, 10], 'tickcolor': 'white'},
            'bar': {'color': '#e74c3c' if predicted > 7 else '#f39c12' if predicted > 5 else '#2ecc71'},
            'bgcolor': 'rgba(0,0,0,0)',
            'steps': [
                {'range': [0, 4],  'color': '#1a3a2a'},
                {'range': [4, 7],  'color': '#3a3a1a'},
                {'range': [7, 10], 'color': '#3a1a1a'}
            ],
            'threshold': {'line': {'color': 'red', 'width': 4}, 'thickness': 0.75, 'value': 7.5}
        }
    ))
    fig.update_layout(
        height=300,
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white')
    )
    st.plotly_chart(fig, use_container_width=True)