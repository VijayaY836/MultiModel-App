import base64
import html
from pathlib import Path

import streamlit as st
from main import ask, MODELS, PRICES


@st.cache_data
def teddy_data_uri():
    """Read teddy.png from the root and return a base64 data URI (or '' if missing)."""
    path = Path(__file__).parent / "teddy.png"
    if not path.exists():
        return ""
    encoded = base64.b64encode(path.read_bytes()).decode()
    return f"data:image/png;base64,{encoded}"

# Slots reserved for future models — shown as placeholders in the UI
COMING_SOON = []

# Vibrant gradient assigned to each model card (cycled in order).
# Deep, saturated stops so gradient text stays legible on a light background.
GRADIENTS = [
    ("#E5484D", "#F76808"),   # sunset
    ("#7C3AED", "#2563EB"),   # electric violet → blue
    ("#0891B2", "#059669"),   # teal → emerald
    ("#DB2777", "#F59E0B"),   # magenta → amber
    ("#16A34A", "#0D9488"),   # green → teal
    ("#BE185D", "#E11D48"),   # rose fire
]

st.set_page_config(
    page_title="Multi-Model Comparison Tool",
    page_icon="⚡",
    layout="wide",
)

# ── global styles ─────────────────────────────────────────────────
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;600;700&family=Inter:wght@400;500;600&display=swap');

/* soft animated light background */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(-45deg, #f6f7fb, #eef2ff, #fdf2f8, #ecfeff);
    background-size: 400% 400%;
    animation: gradientShift 22s ease infinite;
}
@keyframes gradientShift {
    0%   { background-position: 0% 50%; }
    50%  { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}
[data-testid="stHeader"] { background: transparent; }

/* centered translucent teddy watermark behind everything */
[data-testid="stAppViewContainer"]::before {
    content: "";
    position: fixed;
    inset: 0;
    background-image: var(--teddy);
    background-repeat: no-repeat;
    background-position: center 42%;
    background-size: min(560px, 60vw);
    opacity: 0.50;
    pointer-events: none;
    z-index: 0;
}
/* keep the actual content above the watermark */
.block-container { position: relative; z-index: 1; }

/* typography */
html, body, [class*="css"] { font-family: 'Inter', sans-serif; color: #1f2433; }

/* hero */
.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 3.4rem;
    font-weight: 700;
    line-height: 1.05;
    margin: 0.2rem 0 0.4rem 0;
    background: linear-gradient(90deg, #E5484D, #F76808, #7C3AED, #2563EB, #E5484D);
    background-size: 300% auto;
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: shimmer 6s linear infinite;
}
@keyframes shimmer { to { background-position: 300% center; } }
.hero-sub {
    font-size: 1.05rem;
    color: #5b617a;
    margin-bottom: 1.6rem;
    max-width: 720px;
}

/* constrain & center the main column */
.block-container { max-width: 1180px; padding-top: 2.5rem; }

/* bordered input panel */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,0.75) !important;
    border: 1px solid rgba(124,58,237,0.15) !important;
    border-radius: 22px !important;
    box-shadow: 0 10px 40px rgba(80,60,160,0.10);
    backdrop-filter: blur(10px);
}

/* inputs */
.stTextArea textarea, .stMultiSelect div[data-baseweb="select"] > div {
    background: #ffffff !important;
    border: 1px solid rgba(31,36,51,0.18) !important;
    border-radius: 14px !important;
}
/* the typed text itself — solid dark, visible caret */
.stTextArea textarea {
    color: #1f2433 !important;
    caret-color: #7C3AED !important;
    font-size: 1.02rem !important;
}
.stTextArea textarea::placeholder { color: rgba(31,36,51,0.40) !important; }
.stTextArea textarea:focus {
    border-color: #7C3AED !important;
    box-shadow: 0 0 0 3px rgba(124,58,237,0.18) !important;
}

/* selected-model chips in the multiselect */
.stMultiSelect [data-baseweb="tag"] {
    background: linear-gradient(90deg, #7C3AED, #DB2777) !important;
    border: none !important;
    color: #FFFFFF !important;
    border-radius: 999px !important;
    font-weight: 600 !important;
}
.stMultiSelect [data-baseweb="tag"] span { color: #FFFFFF !important; }

label, .stMarkdown p { color: #3a3f52 !important; }
label { font-weight: 600 !important; font-size: 0.95rem !important; }

/* section heading */
.section-head {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 1.5rem;
    margin: 1.8rem 0 0.4rem 0;
    color: #1f2433;
}

/* summary badges */
.badge-row { display: flex; gap: 0.8rem; flex-wrap: wrap; margin-bottom: 1.2rem; }
.badge {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.9rem;
    font-weight: 600;
    padding: 0.55rem 1.1rem;
    border-radius: 14px;
    background: #ffffff;
    border: 1px solid rgba(31,36,51,0.12);
    box-shadow: 0 4px 14px rgba(80,60,160,0.06);
    color: #1f2433;
}
.badge b { color: #7C3AED; }

/* glowing primary button */
.stButton > button {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 600;
    font-size: 1.05rem;
    border: none;
    border-radius: 14px;
    padding: 0.7rem 2.2rem;
    color: white;
    background: linear-gradient(90deg, #7C3AED, #DB2777, #F76808);
    background-size: 200% auto;
    transition: all 0.3s ease;
    box-shadow: 0 8px 24px rgba(124,58,237,0.35);
}
.stButton > button:hover:not(:disabled) {
    background-position: right center;
    transform: translateY(-2px) scale(1.02);
    box-shadow: 0 12px 32px rgba(219,39,119,0.40);
}
.stButton > button:disabled { opacity: 0.45; }

/* result cards */
.result-card {
    border-radius: 20px;
    padding: 1.4rem 1.4rem 1.1rem 1.4rem;
    height: 100%;
    background: #ffffff;
    border: 1px solid rgba(31,36,51,0.10);
    box-shadow: 0 12px 36px rgba(80,60,160,0.12);
    transition: transform 0.25s ease, box-shadow 0.25s ease;
}
.result-card:hover {
    transform: translateY(-6px);
    box-shadow: 0 18px 48px rgba(80,60,160,0.18);
}
.card-name {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 1.25rem;
    margin-bottom: 0.9rem;
}
.card-answer {
    font-size: 0.97rem;
    line-height: 1.5;
    color: #2b3047;
    min-height: 90px;
    margin-bottom: 1rem;
}
.card-error {
    font-size: 0.9rem;
    color: #B91C1C;
    background: rgba(220,38,38,0.08);
    border: 1px solid rgba(220,38,38,0.25);
    border-radius: 10px;
    padding: 0.7rem;
    min-height: 90px;
}
.pill-row { display: flex; gap: 0.5rem; flex-wrap: wrap; }
.pill {
    font-size: 0.78rem;
    font-weight: 600;
    padding: 0.3rem 0.7rem;
    border-radius: 999px;
    background: #f3f1fb;
    border: 1px solid rgba(124,58,237,0.18);
    color: #4a3f6b;
}
</style>
""",
    unsafe_allow_html=True,
)

# inject the teddy image as a CSS variable used by the watermark rule above
_teddy = teddy_data_uri()
if _teddy:
    st.markdown(
        f"<style>:root {{ --teddy: url('{_teddy}'); }}</style>",
        unsafe_allow_html=True,
    )

# ── hero ──────────────────────────────────────────────────────────
st.markdown('<div class="hero-title">⚡ Multi-Model Comparison Tool</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-sub">Fire one question at every model through OpenRouter and watch the '
    'answers, speed, and cost land side by side. Prices are illustrative — free models cost $0.00.</div>',
    unsafe_allow_html=True,
)

# ── inputs ────────────────────────────────────────────────────────
with st.container(border=True):
    question = st.text_area(
        "💭 Your question",
        placeholder="e.g. What is the capital of France?",
        height=100,
    )

    pick_col, btn_col = st.columns([3, 1])
    with pick_col:
        selected = st.multiselect(
            "🤖 Models to compare",
            options=list(MODELS.keys()),
            default=list(MODELS.keys()),
            format_func=lambda mid: MODELS[mid],
        )
    with btn_col:
        st.markdown("<div style='height:1.9rem'></div>", unsafe_allow_html=True)  # align with picker
        run = st.button(
            "🚀 Compare",
            type="primary",
            use_container_width=True,
            disabled=not question or not selected or st.session_state.get("running", False),
        )

    if not question:
        st.warning("Please enter a question before comparing.")

# ── run ───────────────────────────────────────────────────────────
if run:
    st.session_state["running"] = True
    results = []
    with st.spinner("Querying models…"):
        for model_id in selected:
            name = MODELS[model_id]
            try:
                result = ask(name, model_id, question)
            except Exception as exc:
                result = {"name": name, "error": str(exc)}
            results.append(result)

    st.session_state["running"] = False
    st.session_state["results"] = results


def render_card(r, gradient):
    """Build one vibrant result card as HTML."""
    c1, c2 = gradient
    name_style = f"color: {c1};"
    bar = f'<div style="height:4px;border-radius:4px;margin-bottom:1rem;background:linear-gradient(90deg,{c1},{c2});"></div>'

    if "error" in r:
        body = f'<div class="card-error">⚠️ {html.escape(r["error"])}</div>'
        pills = ""
    else:
        body = f'<div class="card-answer">{html.escape(r["answer"])}</div>'
        pills = (
            '<div class="pill-row">'
            f'<span class="pill">⏱ {r["latency"]:.2f}s</span>'
            f'<span class="pill">🔤 {r["tokens_in"]}→{r["tokens_out"]}</span>'
            f'<span class="pill">💲 ${r["cost"]:.6f}</span>'
            '</div>'
        )

    return (
        '<div class="result-card">'
        + bar
        + f'<div class="card-name" style="{name_style}">{html.escape(r["name"])}</div>'
        + body
        + pills
        + '</div>'
    )


# ── results ───────────────────────────────────────────────────────
if "results" not in st.session_state:
    st.info("Enter a question and click **Compare models** to see results.")
else:
    results = st.session_state["results"]
    st.markdown('<div class="section-head">📊 Results</div>', unsafe_allow_html=True)

    # summary badges — fastest & cheapest among successful answers
    ok = [r for r in results if "error" not in r]
    if ok:
        fastest = min(ok, key=lambda r: r["latency"])
        cheapest = min(ok, key=lambda r: r["cost"])
        st.markdown(
            '<div class="badge-row">'
            f'<span class="badge">⚡ Fastest: <b>{html.escape(fastest["name"])}</b> '
            f'({fastest["latency"]:.2f}s)</span>'
            f'<span class="badge">💰 Cheapest: <b>{html.escape(cheapest["name"])}</b> '
            f'(${cheapest["cost"]:.6f})</span>'
            f'<span class="badge">✅ {len(ok)}/{len(results)} models responded</span>'
            '</div>',
            unsafe_allow_html=True,
        )

    # cards in rows of up to 4 so layout stays balanced
    per_row = min(len(results), 4)
    for start in range(0, len(results), per_row):
        chunk = results[start:start + per_row]
        cols = st.columns(per_row)
        for j, r in enumerate(chunk):
            with cols[j]:
                st.markdown(
                    render_card(r, GRADIENTS[(start + j) % len(GRADIENTS)]),
                    unsafe_allow_html=True,
                )

# ── coming-soon slots ─────────────────────────────────────────────
if COMING_SOON:
    st.divider()
    cols = st.columns(len(COMING_SOON))
    for col, name in zip(cols, COMING_SOON):
        with col:
            st.markdown(f"**{name}**")
            st.caption("Coming Up")
