import streamlit as st
import plotly.graph_objects as go

st.set_page_config(
    page_title="Lap & Over — IPL",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Dark theme colors (from screenshot) ─────────────────────────────────────
# BG:        #1a1a2e  (deep navy)
# Panel:     #16213e  (slightly lighter navy)
# Surface:   #0f3460  (card inner surfaces)
# Border:    #2a2a4a
# Text:      #e0e0e0
# Muted:     #8888aa
# Accent:    #e94560  (used for logo/live dot)
# Blue:      #4a9eff
# Orange:    #ff6b35

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600&family=DM+Mono:wght@400;500&display=swap');

html, body, [class*="css"], [data-testid="stAppViewContainer"], .main {
    font-family: 'DM Sans', sans-serif;
    background-color: #1a1a2e !important;
    color: #e0e0e0;
}
.block-container { padding: 1rem 1.5rem !important; max-width: 100% !important; }

/* kill streamlit default white backgrounds */
[data-testid="stVerticalBlock"] > div { background: transparent !important; }
section[data-testid="stSidebar"] { background: #16213e !important; }

/* Top bar */
.topbar {
    display: flex;
    align-items: center;
    gap: 12px;
    background: #16213e;
    border: 0.5px solid #2a2a4a;
    border-radius: 12px;
    padding: 10px 16px;
    margin-bottom: 12px;
}
.topbar-logo { font-size: 20px; font-weight: 600; color: #ff6b35; letter-spacing: -0.5px; }
.topbar-sub { font-size: 13px; color: #8888aa; }
.live-badge {
    display: inline-flex; align-items: center; gap: 5px;
    background: #2a1a1a; color: #ff6b35;
    font-size: 11px; font-weight: 500;
    padding: 4px 10px; border-radius: 20px;
    border: 0.5px solid #ff6b3540;
}
.live-dot {
    width: 7px; height: 7px; background: #ff6b35;
    border-radius: 50%; display: inline-block;
    animation: pulse 1.2s ease-in-out infinite;
}
@keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.3} }

/* Panel */
.panel {
    background: #16213e;
    border: 0.5px solid #2a2a4a;
    border-radius: 12px;
    padding: 14px;
}

/* Section label */
.sec-label {
    font-size: 10px; font-weight: 600; letter-spacing: 0.8px;
    text-transform: uppercase; color: #8888aa; margin-bottom: 10px;
}

/* Match title */
.match-title {
    font-size: 20px; font-weight: 600; color: #e0e0e0; margin-bottom: 12px;
}

/* Score block */
.score-block {
    background: #0f1b35; border-radius: 8px; padding: 12px 14px; margin-bottom: 10px;
    border: 0.5px solid #2a2a4a;
}
.score-row {
    display: flex; justify-content: space-between; align-items: center; padding: 5px 0;
}
.team-name { font-size: 14px; font-weight: 500; color: #e0e0e0; }
.team-name.batting { color: #4a9eff; }
.team-score { font-size: 22px; font-weight: 600; color: #e0e0e0; }
.team-score.batting { color: #4a9eff; }
.team-overs { font-size: 10px; color: #8888aa; text-align: right; margin-top: 2px; }
.score-divider { border: none; border-top: 0.5px solid #2a2a4a; margin: 6px 0; }

/* Mini cards */
.mini-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 7px; margin-bottom: 10px; }
.mini-card {
    background: #0f1b35; border-radius: 8px; padding: 9px 11px;
    border: 0.5px solid #2a2a4a;
}
.mini-label { font-size: 10px; color: #8888aa; margin-bottom: 4px; }
.mini-val { font-size: 14px; font-weight: 600; color: #e0e0e0; }
.mini-sub { font-size: 11px; color: #8888aa; font-family: 'DM Mono', monospace; }

/* Over bar */
.over-bar {
    background: #0f1b35; border-radius: 8px; padding: 9px 11px; margin-bottom: 10px;
    border: 0.5px solid #2a2a4a;
}
.over-label { font-size: 10px; color: #8888aa; margin-bottom: 7px; }
.balls-row { display: flex; gap: 6px; align-items: center; }
.ball {
    width: 26px; height: 26px; border-radius: 50%;
    display: inline-flex; align-items: center; justify-content: center;
    font-size: 11px; font-weight: 700;
}
.ball-dot  { background: #2a2a4a; color: #8888aa; }
.ball-run1 { background: #1a3a5c; color: #4a9eff; }
.ball-run4 { background: #1a3a2a; color: #4ecca3; }
.ball-run6 { background: #3a1a3a; color: #cc88ff; }
.ball-wkt  { background: #3a1a1a; color: #ff6b6b; }
.ball-curr { background: transparent; border: 1.5px dashed #2a2a4a; color: #2a2a4a; }

/* Fixtures */
.fixture-row { font-size: 11px; color: #8888aa; padding: 4px 0; }

/* Win probability */
.prob-title { font-size: 13px; font-weight: 500; color: #e0e0e0; }
.prob-tag {
    font-size: 10px; padding: 3px 9px; border-radius: 8px;
    display: inline-block; font-weight: 500;
}
.tag-ml  { background: #1a2a4a; color: #4a9eff; border: 0.5px solid #4a9eff40; }
.tag-dl  { background: #2a1a4a; color: #aa88ff; border: 0.5px solid #aa88ff40; }
.win-bar-row { display: flex; align-items: center; gap: 7px; margin: 7px 0 4px; }
.win-bar-outer {
    flex: 1; height: 9px; background: #0f1b35;
    border-radius: 5px; overflow: hidden; display: flex;
    border: 0.5px solid #2a2a4a;
}
.seg-rr  { background: #4a9eff; height: 100%; border-radius: 5px 0 0 5px; }
.seg-srh { background: #ff6b35; height: 100%; border-radius: 0 5px 5px 0; }
.win-lbl { font-size: 10px; min-width: 24px; font-weight: 600; }
.agree-box {
    background: #0f1b35; border-radius: 8px; padding: 9px 11px; margin-top: 10px;
    font-size: 12px; color: #e0e0e0; border: 0.5px solid #2a2a4a;
}

/* Event predictions */
.event-row {
    display: flex; justify-content: space-between; align-items: center;
    padding: 8px 0; border-bottom: 0.5px solid #2a2a4a;
}
.event-row:last-child { border-bottom: none; }
.event-desc { font-size: 13px; color: #e0e0e0; font-weight: 500; }
.event-sub  { font-size: 10px; color: #8888aa; margin-bottom: 4px; }
.event-pct  { font-size: 14px; font-weight: 700; }
.pct-high { color: #4ecca3; }
.pct-mid  { color: #ffb347; }
.pct-low  { color: #ff6b6b; }
.pct-bar  { height: 3px; border-radius: 2px; background: #2a2a4a; margin-top: 4px; }
.pct-fill { height: 100%; border-radius: 2px; }

.group-label {
    font-size: 10px; font-weight: 600; letter-spacing: 0.5px;
    text-transform: uppercase; color: #8888aa;
    margin: 10px 0 4px;
}
.panel-divider { border: none; border-top: 0.5px solid #2a2a4a; margin: 10px 0; }

.batting-ctx {
    background: #0f1b35; border-radius: 8px; padding: 7px 10px;
    font-size: 11px; color: #8888aa; margin-bottom: 10px;
    border: 0.5px solid #2a2a4a;
}
</style>
""", unsafe_allow_html=True)

# ── Top bar ──────────────────────────────────────────────────────────────────
st.markdown("""
<div class="topbar">
  <span class="topbar-logo">🏏 IPL</span>
  <span class="topbar-sub">Lap &amp; Over</span>
  <div style="flex:1"></div>
  <span class="live-badge"><span class="live-dot"></span> Live · Eliminator</span>
</div>
""", unsafe_allow_html=True)

# ── Three columns ─────────────────────────────────────────────────────────────
left, mid, right = st.columns([1, 1, 1], gap="small")

# ─── LEFT: Live match ─────────────────────────────────────────────────────────
with left:
    st.markdown("""
    <div class="panel">
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
        <span class="sec-label" style="margin-bottom:0">Current match</span>
        <span class="live-badge" style="font-size:10px; padding:3px 8px;">
          <span class="live-dot"></span> 18.4 ov
        </span>
      </div>

      <div class="match-title">RR vs SRH</div>

      <div class="score-block">
        <div class="score-row">
          <span class="team-name">RR</span>
          <div style="text-align:right">
            <span class="team-score">243/8</span>
            <div class="team-overs">20 ov (complete)</div>
          </div>
        </div>
        <hr class="score-divider">
        <div class="score-row">
          <span class="team-name batting">SRH ▶</span>
          <div style="text-align:right">
            <span class="team-score batting">196/6</span>
            <div class="team-overs">19.2 ov · need 48 off 4b</div>
          </div>
        </div>
      </div>

      <div class="mini-grid">
        <div class="mini-card">
          <div class="mini-label">On strike</div>
          <div class="mini-val">Shivang</div>
          <div class="mini-sub">14 (14)</div>
        </div>
        <div class="mini-card">
          <div class="mini-label">Bowler</div>
          <div class="mini-val">Archer</div>
          <div class="mini-sub">3–43 · 3.1 ov</div>
        </div>
      </div>

      <div class="over-bar">
        <div class="over-label">This over — 19th</div>
        <div class="balls-row">
          <span class="ball ball-run4">4</span>
          <span class="ball ball-dot">•</span>
          <span class="ball ball-run1">1</span>
          <span class="ball ball-wkt">W</span>
          <span class="ball ball-run1">1</span>
          <span class="ball ball-curr">·</span>
        </div>
      </div>

      <div class="sec-label" style="margin-top:10px;">Upcoming fixtures</div>
      <div class="fixture-row">May 29 &nbsp;·&nbsp; MI vs CSK &nbsp;·&nbsp; 7:30 PM</div>
      <div class="fixture-row">May 30 &nbsp;·&nbsp; KKR vs DC &nbsp;·&nbsp; 3:30 PM</div>
      <div class="fixture-row">May 31 &nbsp;·&nbsp; PBKS vs LSG &nbsp;·&nbsp; 7:30 PM</div>
    </div>
    """, unsafe_allow_html=True)

# ─── MIDDLE: Win probability ──────────────────────────────────────────────────
x_vals = list(range(21))
rr_prob_ml = [50,54,57,55,59,62,64,61,65,68,72,74,70,76,80,82,85,88,91,93,92]
rr_prob_dl = [50,52,55,53,58,60,63,60,64,67,70,72,68,74,78,80,84,87,90,91,89]

def make_prob_chart(rr_vals, color_rr):
    fig = go.Figure()
    # fill under curve
    rgba_fill = color_rr.replace("rgb(", "rgba(").replace(")", ",0.15)")
    fig.add_trace(go.Scatter(
        x=x_vals, y=rr_vals, mode="lines",
        line=dict(color=color_rr, width=2),
        fill="tozeroy", fillcolor=rgba_fill,
        name="RR"
    ))
    # innings divider
    fig.add_shape(type="line", x0=10, x1=10, y0=0, y1=100,
                  line=dict(color="#4a4a6a", width=1, dash="dot"))
    fig.update_layout(
        height=120, margin=dict(l=0, r=0, t=4, b=24),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[0, 100]),
    )
    fig.add_annotation(x=4,  y=-8, text="RR inn.",  showarrow=False,
                       font=dict(size=9, color="#8888aa"), yref="y", xanchor="center")
    fig.add_annotation(x=15, y=-8, text="SRH inn.", showarrow=False,
                       font=dict(size=9, color="#8888aa"), yref="y", xanchor="center")
    return fig

with mid:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown('<div class="sec-label">Win probability</div>', unsafe_allow_html=True)

    # Classical ML
    st.markdown("""
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
      <span class="prob-title">Classical ML</span>
      <span class="prob-tag tag-ml">XGBoost</span>
    </div>
    <div class="win-bar-row">
      <span class="win-lbl" style="color:#4a9eff;">RR</span>
      <div class="win-bar-outer">
        <div class="seg-rr" style="width:92%"></div>
        <div class="seg-srh" style="width:8%"></div>
      </div>
      <span class="win-lbl" style="color:#ff6b35;">SRH</span>
    </div>
    <div style="display:flex; justify-content:space-between; font-size:11px; margin-bottom:2px;">
      <span style="color:#4a9eff; font-weight:600;">RR 92%</span>
      <span style="color:#ff6b35;">SRH 8%</span>
    </div>
    """, unsafe_allow_html=True)
    st.plotly_chart(
        make_prob_chart(rr_prob_ml, "rgb(74,158,255)"),
        use_container_width=True, config={"displayModeBar": False}, key="chart_ml"
    )

    st.markdown('<hr class="panel-divider">', unsafe_allow_html=True)

    # Deep Learning
    st.markdown("""
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
      <span class="prob-title">Deep learning</span>
      <span class="prob-tag tag-dl">LSTM</span>
    </div>
    <div class="win-bar-row">
      <span class="win-lbl" style="color:#4a9eff;">RR</span>
      <div class="win-bar-outer">
        <div class="seg-rr" style="width:89%"></div>
        <div class="seg-srh" style="width:11%"></div>
      </div>
      <span class="win-lbl" style="color:#ff6b35;">SRH</span>
    </div>
    <div style="display:flex; justify-content:space-between; font-size:11px; margin-bottom:2px;">
      <span style="color:#4a9eff; font-weight:600;">RR 89%</span>
      <span style="color:#ff6b35;">SRH 11%</span>
    </div>
    """, unsafe_allow_html=True)
    st.plotly_chart(
        make_prob_chart(rr_prob_dl, "rgb(170,136,255)"),
        use_container_width=True, config={"displayModeBar": False}, key="chart_dl"
    )

    st.markdown("""
    <div class="agree-box">
      <span style="font-size:10px; color:#8888aa; display:block; margin-bottom:3px;">Model agreement</span>
      Both models align — <span style="color:#4ecca3; font-weight:600;">high confidence</span>
    </div>
    </div>
    """, unsafe_allow_html=True)

# ─── RIGHT: Event predictions ─────────────────────────────────────────────────
with right:
    st.markdown("""
    <div class="panel">
      <div class="sec-label">Match event predictions</div>
      <div class="batting-ctx">Batting: SRH · 2nd innings</div>

      <div class="group-label">Team milestones</div>

      <div class="event-row">
        <div>
          <div class="event-desc">SRH score 200+</div>
          <div class="pct-bar"><div class="pct-fill" style="width:14%; background:#ff6b6b;"></div></div>
        </div>
        <span class="event-pct pct-low">14%</span>
      </div>
      <div class="event-row">
        <div>
          <div class="event-desc">Last 2 ov: 30+ runs</div>
          <div class="pct-bar"><div class="pct-fill" style="width:8%; background:#ff6b6b;"></div></div>
        </div>
        <span class="event-pct pct-low">8%</span>
      </div>
      <div class="event-row">
        <div>
          <div class="event-desc">RR wins by 50+ runs</div>
          <div class="pct-bar"><div class="pct-fill" style="width:61%; background:#4ecca3;"></div></div>
        </div>
        <span class="event-pct pct-high">61%</span>
      </div>

      <hr class="panel-divider">
      <div class="group-label">Player milestones</div>

      <div class="event-row">
        <div>
          <div class="event-desc">Shivang: 30+ runs</div>
          <div class="event-sub">current 14 off 14</div>
          <div class="pct-bar"><div class="pct-fill" style="width:22%; background:#ffb347;"></div></div>
        </div>
        <span class="event-pct pct-mid">22%</span>
      </div>
      <div class="event-row">
        <div>
          <div class="event-desc">Archer: 4th wicket</div>
          <div class="event-sub">3–43 in 3.1 ov</div>
          <div class="pct-bar"><div class="pct-fill" style="width:44%; background:#ffb347;"></div></div>
        </div>
        <span class="event-pct pct-mid">44%</span>
      </div>
      <div class="event-row">
        <div>
          <div class="event-desc">V. Suryavanshi: 50+ runs</div>
          <div class="event-sub">next match prediction</div>
          <div class="pct-bar"><div class="pct-fill" style="width:57%; background:#4ecca3;"></div></div>
        </div>
        <span class="event-pct pct-high">57%</span>
      </div>
      <div class="event-row">
        <div>
          <div class="event-desc">Archer: POTM</div>
          <div class="event-sub">player of the match</div>
          <div class="pct-bar"><div class="pct-fill" style="width:68%; background:#4ecca3;"></div></div>
        </div>
        <span class="event-pct pct-high">68%</span>
      </div>
    </div>
    """, unsafe_allow_html=True)