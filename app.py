import streamlit as st
import joblib
import re
import string
import time
import plotly.graph_objects as go

# ── 1. Page Configuration ─────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI vs Human Detector",
    page_icon="🧬",
    layout="centered",
)

# ── 2. CSS ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@300;400;600&family=Manrope:wght@300;400;600;800&display=swap');

html, body, [class*="css"] { font-family: 'Manrope', sans-serif; }
.stApp {
    background-color: #060810;
    background-image:
        radial-gradient(ellipse 80% 50% at 50% -10%, rgba(56,189,248,0.08) 0%, transparent 60%),
        radial-gradient(ellipse 60% 40% at 80% 100%, rgba(99,102,241,0.06) 0%, transparent 60%);
    color: #e2e8f0;
}

[data-testid="stSidebar"] { background: #0b0f1e; border-right: 1px solid #1e2d4a; }
[data-testid="stSidebar"] * { color: #94a3b8 !important; }

.hero { text-align: center; padding: 52px 24px 36px; }
.hero-eyebrow {
    font-family: 'IBM Plex Mono', monospace; font-size: 0.7rem;
    letter-spacing: 0.22em; color: #38bdf8; text-transform: uppercase; margin-bottom: 18px;
}
.hero-title {
    font-weight: 800; font-size: clamp(2rem, 5vw, 3.2rem);
    line-height: 1.1; letter-spacing: -0.03em; margin: 0 0 16px; color: #f1f5f9;
}
.hero-title span {
    background: linear-gradient(90deg, #38bdf8 0%, #818cf8 50%, #e879f9 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
.hero-sub {
    color: #94a3b8; font-size: 0.95rem; font-weight: 400;
    max-width: 480px; margin: 0 auto; line-height: 1.6;
}

.input-card {
    background: linear-gradient(145deg, #0d1424, #111827);
    border: 1px solid #1e2d4a; border-radius: 18px;
    padding: 28px 28px 22px; margin: 24px 0;
    box-shadow: 0 8px 40px rgba(0,0,0,0.4);
}
.input-label {
    font-family: 'IBM Plex Mono', monospace; font-size: 0.68rem;
    letter-spacing: 0.18em; color: #38bdf8; text-transform: uppercase; margin-bottom: 10px;
}

.stTextArea textarea {
    background: #070b14 !important; color: #cbd5e1 !important;
    border: 1px solid #1e2d4a !important; border-radius: 12px !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.83rem !important; line-height: 1.65 !important;
}
.stTextArea textarea:focus {
    border-color: #38bdf8 !important;
    box-shadow: 0 0 0 3px rgba(56,189,248,0.08) !important;
}

.stButton > button {
    width: 100%;
    background: linear-gradient(135deg, #0ea5e9, #6366f1);
    color: white !important; border: none !important; border-radius: 10px !important;
    padding: 14px 32px !important; font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.82rem !important; font-weight: 600 !important;
    letter-spacing: 0.1em !important; text-transform: uppercase !important;
    transition: all 0.25s ease !important;
    box-shadow: 0 4px 24px rgba(14,165,233,0.25) !important; margin-top: 8px !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 36px rgba(14,165,233,0.4) !important;
}

.verdict-ai {
    background: linear-gradient(135deg, #1a0533 0%, #2d1065 100%);
    border: 1px solid #7c3aed; border-radius: 16px; padding: 32px 36px;
    margin: 24px 0 16px;
    box-shadow: 0 0 60px rgba(124,58,237,0.15), inset 0 1px 0 rgba(255,255,255,0.05);
    animation: fadeSlideUp 0.4s ease;
}
.verdict-human {
    background: linear-gradient(135deg, #012a1a 0%, #064e3b 100%);
    border: 1px solid #059669; border-radius: 16px; padding: 32px 36px;
    margin: 24px 0 16px;
    box-shadow: 0 0 60px rgba(5,150,105,0.12), inset 0 1px 0 rgba(255,255,255,0.05);
    animation: fadeSlideUp 0.4s ease;
}
@keyframes fadeSlideUp {
    from { opacity: 0; transform: translateY(16px); }
    to   { opacity: 1; transform: translateY(0); }
}

.verdict-badge {
    display: inline-flex; align-items: center; gap: 10px;
    font-family: 'IBM Plex Mono', monospace; font-size: 0.68rem;
    letter-spacing: 0.2em; text-transform: uppercase;
    padding: 6px 14px; border-radius: 100px; margin-bottom: 14px;
}
.badge-ai    { background: rgba(124,58,237,0.2); color: #c4b5fd; border: 1px solid #7c3aed44; }
.badge-human { background: rgba(5,150,105,0.2);  color: #6ee7b7; border: 1px solid #05966944; }

.verdict-title {
    font-weight: 800; font-size: 1.9rem; letter-spacing: -0.02em;
    line-height: 1.15; margin: 0 0 6px;
}
.verdict-title-ai    { color: #e9d5ff; }
.verdict-title-human { color: #a7f3d0; }
.verdict-sub { font-family: 'IBM Plex Mono', monospace; font-size: 0.75rem; color: #94a3b8; margin-top: 4px; }

.stats-row { display: flex; gap: 14px; margin: 18px 0 0; }
.stat-box {
    flex: 1; background: rgba(0,0,0,0.3); border-radius: 10px;
    padding: 14px 16px; border: 1px solid #1e2d4a; text-align: center;
}
.stat-value { font-family: 'IBM Plex Mono', monospace; font-size: 1.45rem; font-weight: 600; line-height: 1; margin-bottom: 4px; }
.stat-label { font-size: 0.68rem; letter-spacing: 0.1em; text-transform: uppercase; color: #64748b; }
.stat-ai    { color: #a78bfa; }
.stat-human { color: #34d399; }
.stat-conf  { color: #38bdf8; }

.footer {
    text-align: center; padding: 32px 0 16px;
    font-family: 'IBM Plex Mono', monospace; font-size: 0.65rem;
    letter-spacing: 0.12em; color: #1e2d4a; text-transform: uppercase;
}
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: #060810; }
::-webkit-scrollbar-thumb { background: #1e2d4a; border-radius: 4px; }
</style>
""", unsafe_allow_html=True)

# ── 3. Load Artifacts ─────────────────────────────────────────────────────────
@st.cache_resource
def load_artifacts():
    try:
        model      = joblib.load("ai_detector_model.pkl")
        vectorizer = joblib.load("vectorizer.pkl")
        return model, vectorizer
    except FileNotFoundError:
        return None, None

model, vectorizer = load_artifacts()

# ── 4. Text cleaner ───────────────────────────────────────────────────────────
def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(f"[{re.escape(string.punctuation)}]", "", text)
    return text

# ── 5. Gauge chart ────────────────────────────────────────────────────────────
def make_gauge(ai_prob: float) -> go.Figure:
    color = "#7c3aed" if ai_prob >= 50 else "#059669"
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=ai_prob,
        number={"suffix": "%", "font": {"color": color, "family": "IBM Plex Mono", "size": 28}},
        gauge={
            "axis": {"range": [0, 100], "tickwidth": 0, "tickcolor": "transparent",
                     "tickfont": {"color": "#334155", "size": 9}},
            "bar": {"color": color, "thickness": 0.28},
            "bgcolor": "#0d1424", "borderwidth": 0,
            "steps": [
                {"range": [0,  40],  "color": "#0a1628"},
                {"range": [40, 60],  "color": "#101c34"},
                {"range": [60, 100], "color": "#130a2a"},
            ],
            "threshold": {"line": {"color": color, "width": 2}, "thickness": 0.75, "value": ai_prob},
        },
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        height=200, margin=dict(l=20, r=20, t=20, b=10),
        font=dict(family="IBM Plex Mono"),
    )
    return fig

# ── 6. Hero ───────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <div class="hero-eyebrow">✦ NLP · Classification · Naïve Bayes</div>
  <h1 class="hero-title">Is it <span>AI</span> or Human?</h1>
  <p class="hero-sub">
    Paste any passage below. The model analyses linguistic patterns to determine
    whether it was written by a person or generated by an AI.
  </p>
</div>
""", unsafe_allow_html=True)

# ── 7. Model guard ────────────────────────────────────────────────────────────
if model is None or vectorizer is None:
    st.error("⚠️ Model files not found. Place `ai_detector_model.pkl` and `vectorizer.pkl` in the same folder as this script.")
    st.stop()

# ── 8. Input ──────────────────────────────────────────────────────────────────
st.markdown("<div class='input-card'>", unsafe_allow_html=True)
st.markdown("<div class='input-label'>◈ Input text</div>", unsafe_allow_html=True)

examples = {
    "— load an example —": "",
    "📖 Human sample": (
        "I remember the summer I turned twelve like it was yesterday. "
        "My grandmother would sit on the porch every evening, telling stories "
        "about the village she grew up in. Those stories felt alive, messy, "
        "full of contradictions — the way real memories always are."
    ),
    "🤖 AI sample": (
        "Artificial intelligence has revolutionized numerous industries by enabling "
        "automation of complex tasks, enhancing decision-making processes, and "
        "facilitating data-driven insights. The integration of machine learning "
        "algorithms into business workflows has resulted in significant efficiency "
        "gains and cost reductions across various sectors."
    ),
}

chosen     = st.selectbox("", list(examples.keys()), label_visibility="collapsed")
user_input = st.text_area("", value=examples[chosen], height=190,
                           placeholder="Type or paste your text here…", label_visibility="collapsed")

word_count = len(user_input.split()) if user_input.strip() else 0
if word_count:
    st.caption(f"`{word_count}` words · `{len(user_input)}` characters")

analyze_btn = st.button("⚡ Analyze Text")
st.markdown("</div>", unsafe_allow_html=True)

# ── 9. Prediction ─────────────────────────────────────────────────────────────
if analyze_btn:
    if not user_input.strip():
        st.warning("Please enter some text before analyzing.")
    elif word_count < 5:
        st.warning("Please enter at least 5 words for a reliable result.")
    else:
        with st.spinner("Scanning linguistic patterns…"):
            time.sleep(0.5)
            cleaned    = clean_text(user_input)
            vec        = vectorizer.transform([cleaned])
            prediction = model.predict(vec)[0]

            try:
                proba      = model.predict_proba(vec)[0]
                ai_prob    = float(proba[1]) * 100
                human_prob = float(proba[0]) * 100
                has_proba  = True
            except AttributeError:
                has_proba  = False
                ai_prob = human_prob = 0.0

            is_ai = int(prediction) == 1

            # Verdict card
            if is_ai:
                st.markdown("""
                <div class="verdict-ai">
                  <div class="verdict-badge badge-ai">⬡ AI-Generated</div>
                  <div class="verdict-title verdict-title-ai">This text was<br>written by an AI.</div>
                  <div class="verdict-sub">Linguistic patterns match AI-generated content</div>
                </div>""", unsafe_allow_html=True)
            else:
                st.markdown("""
                <div class="verdict-human">
                  <div class="verdict-badge badge-human">◎ Human-Written</div>
                  <div class="verdict-title verdict-title-human">This text was<br>written by a human.</div>
                  <div class="verdict-sub">Linguistic patterns match human-authored content</div>
                </div>""", unsafe_allow_html=True)

            if has_proba:
                col_stats, col_gauge = st.columns([1.1, 1])

                with col_stats:
                    conf = max(ai_prob, human_prob)
                    st.markdown(f"""
                    <div class="stats-row" style="flex-direction:column;gap:10px;padding-top:8px;">
                      <div class="stat-box">
                        <div class="stat-value stat-ai">{ai_prob:.1f}%</div>
                        <div class="stat-label">AI probability</div>
                      </div>
                      <div class="stat-box">
                        <div class="stat-value stat-human">{human_prob:.1f}%</div>
                        <div class="stat-label">Human probability</div>
                      </div>
                      <div class="stat-box">
                        <div class="stat-value stat-conf">{conf:.1f}%</div>
                        <div class="stat-label">Confidence</div>
                      </div>
                    </div>""", unsafe_allow_html=True)

                with col_gauge:
                    st.markdown("<div style='padding-top:8px'>", unsafe_allow_html=True)
                    st.caption("AI probability gauge")
                    st.plotly_chart(make_gauge(ai_prob), use_container_width=True)
                    st.markdown("</div>", unsafe_allow_html=True)

                # Stacked bar
                fig_bar = go.Figure()
                fig_bar.add_trace(go.Bar(
                    x=[human_prob], y=[""], orientation="h",
                    marker=dict(color="#059669", line=dict(width=0)), name="Human",
                    text=f"Human {human_prob:.1f}%", textposition="inside",
                    insidetextanchor="start",
                    textfont=dict(color="white", family="IBM Plex Mono", size=11),
                    hovertemplate=f"Human: {human_prob:.1f}%<extra></extra>",
                ))
                fig_bar.add_trace(go.Bar(
                    x=[ai_prob], y=[""], orientation="h",
                    marker=dict(color="#7c3aed", line=dict(width=0)), name="AI",
                    text=f"AI {ai_prob:.1f}%", textposition="inside",
                    insidetextanchor="end",
                    textfont=dict(color="white", family="IBM Plex Mono", size=11),
                    hovertemplate=f"AI: {ai_prob:.1f}%<extra></extra>",
                ))
                fig_bar.update_layout(
                    barmode="stack", paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)", height=72,
                    margin=dict(l=0, r=0, t=0, b=0), showlegend=False,
                    xaxis=dict(visible=False, range=[0, 100]), yaxis=dict(visible=False),
                )
                st.plotly_chart(fig_bar, use_container_width=True)

# ── 10. Footer ────────────────────────────────────────────────────────────────
st.markdown("<div class='footer'>AI Text Detector · Naïve Bayes · TF-IDF · Streamlit</div>",
            unsafe_allow_html=True)