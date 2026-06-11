import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(page_title="Lap & Over — F1", layout="wide", page_icon="🏎️")

st.markdown("""
<style>
    body { background-color: #0d0d0d; }
    .block-container { padding: 1rem 2rem; }
    .stMetric { background: #1a1a1a; border-radius: 8px; padding: 0.5rem; }
    .section-header {
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 2px;
        text-transform: uppercase;
        color: #888;
        margin-bottom: 8px;
    }
    .live-badge {
        background: #e10600;
        color: white;
        font-size: 11px;
        font-weight: 700;
        padding: 2px 10px;
        border-radius: 20px;
        letter-spacing: 1px;
    }
</style>
""", unsafe_allow_html=True)

col_title, col_badge = st.columns([6, 1])
with col_title:
    st.markdown("## 🏎️ Lap & Over · F1")
with col_badge:
    st.markdown('<span class="live-badge">● LIVE · LAP 47/57</span>', unsafe_allow_html=True)

st.divider()

leaderboard = pd.DataFrame({
    "Pos": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
    "Driver": ["Verstappen", "Norris", "Leclerc", "Piastri", "Hamilton",
               "Russell", "Sainz", "Alonso", "Perez", "Stroll"],
    "Gap": ["Leader", "+4.2s", "+8.7s", "+12.1s", "+15.4s",
            "+19.8s", "+24.3s", "+31.1s", "+38.6s", "+45.2s"],
    "Tyre": ["M", "M", "H", "M", "H", "S", "M", "H", "S", "H"],
    "Age": [12, 12, 18, 11, 17, 8, 13, 20, 9, 21],
    "Pits": [1, 1, 1, 1, 1, 2, 1, 1, 2, 1],
})

laps = list(range(1, 48))
drivers_prob = {
    "Verstappen": [40 + i*0.3 + (i%5)*0.5 for i in laps],
    "Norris":     [25 - i*0.1 + (i%7)*0.4 for i in laps],
    "Leclerc":    [15 + i*0.05 + (i%4)*0.3 for i in laps],
    "Piastri":    [10 - i*0.05 + (i%6)*0.2 for i in laps],
    "Hamilton":   [8  - i*0.1  + (i%3)*0.3 for i in laps],
}
for lap_idx in range(len(laps)):
    total = sum(drivers_prob[d][lap_idx] for d in drivers_prob)
    for d in drivers_prob:
        drivers_prob[d][lap_idx] = round(drivers_prob[d][lap_idx] / total * 100, 1)

tyre_data = pd.DataFrame({
    "Driver":     ["Verstappen", "Norris", "Leclerc", "Piastri", "Hamilton"],
    "Compound":   ["Medium", "Medium", "Hard", "Medium", "Hard"],
    "Age (laps)": [12, 12, 18, 11, 17],
    "Deg (s/lap)":[0.08, 0.09, 0.05, 0.10, 0.06],
})

lap_time_tyre = pd.DataFrame({
    "Tyre Age": list(range(1, 22)),
    "Lap Time (s)": [90.2 + i*0.07 + (i//5)*0.1 for i in range(21)],
})

COLORS = {
    "Verstappen": "#1E90FF",
    "Norris":     "#FF8C00",
    "Leclerc":    "#DC143C",
    "Piastri":    "#FF8C00",
    "Hamilton":   "#00BFFF",
}

col1, col2, col3 = st.columns([1.2, 2, 1.2])

with col1:
    st.markdown('<div class="section-header">Live Leaderboard</div>', unsafe_allow_html=True)
    st.dataframe(
        leaderboard,
        hide_index=True,
        use_container_width=True,
        height=380,
        column_config={
            "Pos":    st.column_config.NumberColumn(width="small"),
            "Driver": st.column_config.TextColumn(width="medium"),
            "Gap":    st.column_config.TextColumn(width="medium"),
            "Tyre":   st.column_config.TextColumn(width="small"),
            "Age":    st.column_config.NumberColumn("Age", width="small"),
            "Pits":   st.column_config.NumberColumn("Pits", width="small"),
        }
    )

with col2:
    st.markdown('<div class="section-header">Win Probability · Per Lap</div>', unsafe_allow_html=True)
    fig = go.Figure()
    for driver, probs in drivers_prob.items():
        fig.add_trace(go.Scatter(
            x=laps, y=probs,
            name=driver,
            mode='lines',
            line=dict(color=COLORS[driver], width=2),
            hovertemplate=f"<b>{driver}</b><br>Lap %{{x}}<br>%{{y:.1f}}%<extra></extra>"
        ))
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(20,20,20,0.8)',
        font=dict(color='#ccc', size=11),
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='left', x=0),
        margin=dict(l=0, r=0, t=30, b=0),
        xaxis=dict(title="Lap", gridcolor='#2a2a2a', color='#888'),
        yaxis=dict(title="Win Probability %", gridcolor='#2a2a2a', color='#888'),
        height=320,
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="section-header">Estimated Finish Position</div>', unsafe_allow_html=True)
    finish_cols = st.columns(5)
    finish_preds = {
        "Verstappen": ("P1", 78),
        "Norris":     ("P2", 61),
        "Leclerc":    ("P3", 44),
        "Piastri":    ("P4", 38),
        "Hamilton":   ("P5", 29),
    }
    for i, (driver, (pos, conf)) in enumerate(finish_preds.items()):
        with finish_cols[i]:
            st.metric(label=driver, value=pos, delta=f"{conf}% conf")

with col3:
    st.markdown('<div class="section-header">Tyre Status · Top 5</div>', unsafe_allow_html=True)
    st.dataframe(
        tyre_data,
        hide_index=True,
        use_container_width=True,
        height=220,
    )
    st.markdown('<div class="section-header">Lap Time vs Tyre Age</div>', unsafe_allow_html=True)
    fig2 = go.Figure()
    fig2.add_trace(go.Bar(
        x=lap_time_tyre["Tyre Age"],
        y=lap_time_tyre["Lap Time (s)"],
        marker_color='#e10600',
        hovertemplate="Age %{x} laps<br>%{y:.2f}s<extra></extra>"
    ))
    fig2.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(20,20,20,0.8)',
        font=dict(color='#ccc', size=10),
        margin=dict(l=0, r=0, t=10, b=0),
        xaxis=dict(title="Tyre Age (laps)", gridcolor='#2a2a2a', color='#888'),
        yaxis=dict(title="Lap Time (s)", gridcolor='#2a2a2a', color='#888'),
        height=220,
    )
    st.plotly_chart(fig2, use_container_width=True)