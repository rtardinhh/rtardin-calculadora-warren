"""
app.py — Calculadora de Puente Armadura Tipo Warren
Interfaz Streamlit: Portada + Calculadora completa con diagrama Plotly.
Compatible con Streamlit Cloud y Python 3.11+
"""

from __future__ import annotations

import math
from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from warren import MATERIALS, HistoryManager, WarrenTruss

# ── CONFIGURACIÓN DE PÁGINA ──────────────────────────────────────────────────

st.set_page_config(
    page_title="Puente Warren | Calculadora Estructural",
    page_icon="🌉",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── ESTILOS GLOBALES ─────────────────────────────────────────────────────────

STYLES = """
<style>
/* ── Fuentes y base ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Playfair+Display:wght@700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* ── Ocultar elementos de Streamlit ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 0 !important; }

/* ── Portada hero ── */
.hero-section {
    background: linear-gradient(135deg, #0F2744 0%, #1E3A5F 40%, #1a3356 70%, #0d2040 100%);
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 0;
    margin: -1rem -1rem 0 -1rem;
    position: relative;
    overflow: hidden;
}

.hero-section::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0; bottom: 0;
    background:
        radial-gradient(ellipse at 20% 50%, rgba(37,99,235,0.15) 0%, transparent 60%),
        radial-gradient(ellipse at 80% 20%, rgba(37,99,235,0.10) 0%, transparent 50%);
    pointer-events: none;
}

.hero-badge {
    display: inline-block;
    background: rgba(37,99,235,0.25);
    border: 1px solid rgba(37,99,235,0.5);
    color: #7FB3D3;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    padding: 6px 18px;
    border-radius: 20px;
    margin-bottom: 1.2rem;
}

.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: clamp(3rem, 7vw, 5.5rem);
    font-weight: 800;
    color: #FFFFFF;
    line-height: 1.05;
    text-align: center;
    margin: 0 0 0.3rem 0;
}

.hero-title span {
    color: #2563EB;
}

.hero-subtitle {
    font-size: 1.05rem;
    color: #7FB3D3;
    text-align: center;
    margin-bottom: 2.2rem;
    font-weight: 400;
}

.hero-divider {
    width: 80px;
    height: 3px;
    background: linear-gradient(90deg, #2563EB, #60A5FA);
    border-radius: 2px;
    margin: 0 auto 2.5rem auto;
}

/* ── Pills de características ── */
.pills-row {
    display: flex;
    gap: 14px;
    flex-wrap: wrap;
    justify-content: center;
    margin-bottom: 2.8rem;
}

.pill {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(127,179,211,0.25);
    border-radius: 12px;
    padding: 14px 22px;
    text-align: center;
    backdrop-filter: blur(10px);
    min-width: 120px;
}

.pill-label {
    color: #7FB3D3;
    font-size: 0.68rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin-bottom: 4px;
}

.pill-value {
    color: #FFFFFF;
    font-size: 0.95rem;
    font-weight: 700;
}

/* ── Botón principal ── */
.btn-enter {
    display: inline-block;
    background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%);
    color: #FFFFFF !important;
    font-family: 'Inter', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    padding: 16px 48px;
    border-radius: 10px;
    text-decoration: none !important;
    border: none;
    cursor: pointer;
    box-shadow: 0 4px 24px rgba(37,99,235,0.45);
    transition: transform 0.15s, box-shadow 0.15s;
    letter-spacing: 0.03em;
    margin-bottom: 1rem;
}

.btn-enter:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 32px rgba(37,99,235,0.6);
}

.version-tag {
    color: #2E5A8A;
    font-size: 0.75rem;
    text-align: center;
    margin-top: 0.5rem;
}

/* ── Cabecera calculadora ── */
.calc-header {
    background: linear-gradient(90deg, #0F2744 0%, #1E3A5F 100%);
    padding: 16px 28px;
    border-radius: 0 0 12px 12px;
    margin: -1rem -1rem 1.5rem -1rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.calc-header-title {
    color: #FFFFFF;
    font-size: 1.1rem;
    font-weight: 700;
    margin: 0;
}

.calc-header-sub {
    color: #7FB3D3;
    font-size: 0.78rem;
    margin: 2px 0 0 0;
}

/* ── Tarjeta de veredicto ── */
.verdict-safe   { background: #DCFCE7; border-left: 5px solid #16A34A; }
.verdict-warn   { background: #FEF3C7; border-left: 5px solid #D97706; }
.verdict-danger { background: #FEE2E2; border-left: 5px solid #DC2626; }

.verdict-card {
    border-radius: 10px;
    padding: 18px 24px;
    margin-bottom: 1rem;
}

.verdict-title {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: #64748B;
    margin: 0 0 4px 0;
}

.verdict-text {
    font-size: 1.6rem;
    font-weight: 800;
    margin: 0;
}

.verdict-sub {
    font-size: 0.82rem;
    color: #475569;
    margin: 4px 0 0 0;
}

/* ── Métricas personalizadas ── */
.metric-box {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    padding: 14px 16px;
    text-align: center;
}

.metric-label {
    font-size: 0.68rem;
    font-weight: 600;
    color: #94A3B8;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 4px;
}

.metric-value {
    font-size: 1.3rem;
    font-weight: 800;
    color: #1E293B;
}

.metric-unit {
    font-size: 0.72rem;
    color: #94A3B8;
    font-weight: 500;
}

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: #1E3A5F !important;
}

section[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

section[data-testid="stSidebar"] .stSelectbox label,
section[data-testid="stSidebar"] .stNumberInput label,
section[data-testid="stSidebar"] .stSlider label {
    color: #CBD5E1 !important;
    font-weight: 600 !important;
    font-size: 0.82rem !important;
}

section[data-testid="stSidebar"] input {
    background: #EAF0FB !important;
    color: #1E293B !important;
    border-radius: 6px !important;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: #F1F5F9;
    border-radius: 10px;
    padding: 4px;
    gap: 2px;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 7px;
    padding: 8px 18px;
    font-weight: 600;
    font-size: 0.85rem;
    color: #64748B !important;
    background: transparent;
}

.stTabs [aria-selected="true"] {
    background: #2563EB !important;
    color: #FFFFFF !important;
}

/* ── Tabla de miembros ── */
.member-table th {
    background: #1E3A5F !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
}

/* ── Sugerencia chips ── */
.sug-chip {
    display: inline-block;
    padding: 8px 14px;
    border-radius: 8px;
    font-size: 0.84rem;
    font-weight: 500;
    margin: 4px 0;
    width: 100%;
}

.sug-safe   { background: #DCFCE7; color: #166534; }
.sug-warn   { background: #FEF3C7; color: #92400E; }
.sug-danger { background: #FEE2E2; color: #991B1B; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #F1F5F9; }
::-webkit-scrollbar-thumb { background: #CBD5E1; border-radius: 3px; }
</style>
"""

st.markdown(STYLES, unsafe_allow_html=True)


# ── GESTIÓN DE ESTADO ────────────────────────────────────────────────────────

if "page" not in st.session_state:
    st.session_state.page = "home"

history_manager = HistoryManager()


# ── HELPERS ──────────────────────────────────────────────────────────────────

def go_to_calculator() -> None:
    st.session_state.page = "calculator"


def go_to_home() -> None:
    st.session_state.page = "home"


def _verdict_color(v_level: str) -> str:
    return {"safe": "#16A34A", "warn": "#D97706", "danger": "#DC2626"}.get(v_level, "#64748B")


def _verdict_icon(v_level: str) -> str:
    return {"safe": "✅", "warn": "⚠️", "danger": "🚨"}.get(v_level, "—")


# ── DIAGRAMA PLOTLY ───────────────────────────────────────────────────────────

def build_truss_figure(res: dict[str, Any], safety: dict[str, Any]) -> go.Figure:
    """Construye la figura Plotly del puente Warren con colores por tipo de esfuerzo."""

    L, H, n = res["L"], res["H"], res["panels"]
    d = L / n

    evals_map = {e["id"]: e for e in safety["member_evals"]}
    max_f     = max(abs(e["force"]) for e in safety["member_evals"]) or 1.0

    fig = go.Figure()

    def add_member(x0: float, y0: float, x1: float, y1: float, mid: str) -> None:
        e      = evals_map.get(mid, {})
        f      = abs(e.get("force", 0))
        st_    = e.get("stress_type", "")
        color  = "#16A34A" if st_ == "Tensión" else "#DC2626"
        width  = max(2, int(f / max_f * 8) + 2)
        status = e.get("status", "")
        ratio  = e.get("ratio", 0)
        hover  = (
            f"<b>{e.get('name', mid)}</b><br>"
            f"Tipo: {st_}<br>"
            f"Fuerza: {e.get('force', 0):.3f} kN<br>"
            f"σ = {e.get('sigma_MPa', 0):.2f} MPa<br>"
            f"σ_adm = {e.get('allowable_MPa', 0):.1f} MPa<br>"
            f"Ratio: {ratio:.3f}<br>"
            f"Estado: <b>{status}</b>"
        )
        fig.add_trace(go.Scatter(
            x=[x0, x1, None], y=[y0, y1, None],
            mode="lines",
            line=dict(color=color, width=width),
            hoverinfo="text",
            hovertext=hover,
            showlegend=False,
        ))

    # Cordones inferiores
    for i in range(n):
        add_member(i * d, 0, (i + 1) * d, 0, f"CI{i+1}")

    # Cordones superiores
    for i in range(n):
        add_member(i * d, H, (i + 1) * d, H, f"CS{i+1}")

    # Diagonales
    for i in range(n):
        if i % 2 == 0:
            add_member(i * d, 0, (i + 1) * d, H, f"D{i+1}")
        else:
            add_member(i * d, H, (i + 1) * d, 0, f"D{i+1}")

    # Nodos inferiores
    fig.add_trace(go.Scatter(
        x=[i * d for i in range(n + 1)],
        y=[0] * (n + 1),
        mode="markers",
        marker=dict(color="#2563EB", size=10, line=dict(color="#FFFFFF", width=2)),
        name="Nodos inferiores",
        hovertemplate="Nodo inferior<br>x = %{x:.2f} m<extra></extra>",
    ))

    # Nodos superiores
    fig.add_trace(go.Scatter(
        x=[i * d for i in range(n + 1)],
        y=[H] * (n + 1),
        mode="markers",
        marker=dict(color="#F97316", size=10, line=dict(color="#FFFFFF", width=2)),
        name="Nodos superiores",
        hovertemplate="Nodo superior<br>x = %{x:.2f} m<extra></extra>",
    ))

    # Apoyos (triángulos) en x=0 y x=L
    for xp in [0, L]:
        fig.add_shape(type="path",
            path=f"M {xp} 0 L {xp - 0.4} {-H * 0.18} L {xp + 0.4} {-H * 0.18} Z",
            fillcolor="#64748B", line_color="#334155", line_width=1)

    # Línea de tierra
    fig.add_shape(type="line",
        x0=-0.5, y0=-H * 0.18, x1=L + 0.5, y1=-H * 0.18,
        line=dict(color="#94A3B8", width=2, dash="dot"))

    # Cargas (flechas hacia abajo en nodos superiores intermedios)
    P_node = res["P_node"]
    for i in range(1, n):
        xc = i * d
        fig.add_annotation(
            x=xc, y=H + H * 0.25,
            ax=xc, ay=H + H * 0.02,
            xref="x", yref="y", axref="x", ayref="y",
            text=f"{P_node:.1f} kN",
            showarrow=True,
            arrowhead=2, arrowcolor="#F59E0B", arrowwidth=2,
            font=dict(size=9, color="#92400E"),
        )

    # Leyenda de tensión / compresión
    for color, label in [("#16A34A", "Tensión"), ("#DC2626", "Compresión")]:
        fig.add_trace(go.Scatter(
            x=[None], y=[None],
            mode="lines",
            line=dict(color=color, width=4),
            name=label,
        ))

    # Anotaciones dimensionales
    fig.add_annotation(
        x=L / 2, y=-H * 0.32,
        text=f"<b>L = {L} m</b>",
        showarrow=False,
        font=dict(size=11, color="#475569"),
    )
    fig.add_annotation(
        x=-0.6, y=H / 2,
        text=f"<b>H = {H} m</b>",
        showarrow=False,
        font=dict(size=11, color="#475569"),
        textangle=-90,
    )

    fig.update_layout(
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False,
                   range=[-1.5, L + 1.5]),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False,
                   range=[-H * 0.55, H * 1.65], scaleanchor="x", scaleratio=1),
        plot_bgcolor="#F8FAFC",
        paper_bgcolor="#F8FAFC",
        margin=dict(l=40, r=40, t=50, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02,
                    xanchor="right", x=1, font=dict(size=12)),
        hovermode="closest",
        title=dict(
            text=f"Armadura Warren — {n} paneles | L={L} m | H={H} m",
            font=dict(size=14, color="#1E293B"),
            x=0.5,
        ),
    )

    return fig


# ══════════════════════════════════════════════════════════════════════════════
#  PÁGINA: PORTADA / HOME
# ══════════════════════════════════════════════════════════════════════════════

def render_home() -> None:
    st.markdown("""
    <div class="hero-section">

        <div style="text-align:center; padding: 60px 20px; position:relative; z-index:1;">

            <!-- Badge -->
            <div class="hero-badge">Análisis Estructural · Método de Secciones</div>

            <!-- Título principal -->
            <h1 class="hero-title">Puente<br><span>Warren</span></h1>
            <div class="hero-divider"></div>
            <p class="hero-subtitle">
                Calculadora profesional de armaduras · Factor de seguridad FS = 1.67
            </p>

            <!-- Pills de características -->
            <div class="pills-row">
                <div class="pill">
                    <div class="pill-label">Método</div>
                    <div class="pill-value">Secciones</div>
                </div>
                <div class="pill">
                    <div class="pill-label">Factor FS</div>
                    <div class="pill-value">1.67</div>
                </div>
                <div class="pill">
                    <div class="pill-label">Materiales</div>
                    <div class="pill-value">A36 · A572 · Al</div>
                </div>
                <div class="pill">
                    <div class="pill-label">Paneles</div>
                    <div class="pill-value">2 — 20</div>
                </div>
                <div class="pill">
                    <div class="pill-label">Diagrama</div>
                    <div class="pill-value">Plotly</div>
                </div>
            </div>

        </div>

    </div>
    """, unsafe_allow_html=True)

    # Botón funcional de Streamlit centrado
    col_l, col_c, col_r = st.columns([2, 1.5, 2])
    with col_c:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button(
            "▶  Ingresar a la Calculadora",
            key="btn_home_enter",
            use_container_width=True,
            type="primary",
        ):
            go_to_calculator()
            st.rerun()

    st.markdown("""
    <p class="version-tag" style="color:#2E5A8A; text-align:center; margin-top:0.5rem;">
        v2.0 · Armadura Warren simétrica · Universidad UNICA
    </p>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  PÁGINA: CALCULADORA
# ══════════════════════════════════════════════════════════════════════════════

def render_calculator() -> None:

    # ── Cabecera ─────────────────────────────────────────────────────────────
    col_title, col_back = st.columns([5, 1])
    with col_title:
        st.markdown("""
        <div style="padding: 14px 0 8px 0;">
            <p style="color:#7FB3D3; font-size:0.72rem; font-weight:700;
                      letter-spacing:0.18em; text-transform:uppercase; margin:0;">
                PUENTE DE ARMADURA
            </p>
            <h2 style="color:#0F2744; font-family:'Playfair Display',serif;
                       font-size:1.8rem; margin:2px 0 0 0;">
                Calculadora Tipo Warren
            </h2>
        </div>
        """, unsafe_allow_html=True)
    with col_back:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("← Portada", key="btn_back"):
            go_to_home()
            st.rerun()

    st.markdown("<hr style='margin:0 0 1rem 0; border-color:#E2E8F0;'>",
                unsafe_allow_html=True)

    # ── Sidebar: parámetros de entrada ───────────────────────────────────────
    with st.sidebar:
        st.markdown("""
        <p style="font-size:0.7rem; font-weight:800; letter-spacing:0.18em;
                  text-transform:uppercase; color:#7FB3D3; margin-bottom:8px;">
            PARÁMETROS DE ENTRADA
        </p>
        """, unsafe_allow_html=True)

        L      = st.number_input("Longitud total L (m)",   min_value=1.0,  max_value=500.0, value=20.0,  step=0.5)
        H      = st.number_input("Altura H (m)",           min_value=0.5,  max_value=100.0, value=3.0,   step=0.1)
        panels = st.number_input("Número de paneles",      min_value=2,    max_value=20,    value=6,      step=1)
        P      = st.number_input("Carga total P (kN)",     min_value=1.0,  max_value=1e6,   value=500.0, step=10.0)
        area   = st.number_input("Área de sección (cm²)",  min_value=0.1,  max_value=5000.0, value=50.0, step=0.5)
        mat    = st.selectbox(
            "Material",
            options=list(MATERIALS.keys()),
            index=0,
        )

        st.markdown("---")
        calc_btn   = st.button("⚙️  CALCULAR", use_container_width=True, type="primary")
        clear_btn  = st.button("🗑  Limpiar historial", use_container_width=True)

        st.markdown("""
        <div style="margin-top:1.2rem; padding:12px; background:rgba(255,255,255,0.07);
                    border-radius:8px; font-size:0.76rem; color:#7FB3D3; line-height:1.7;">
            <b style="color:#CBD5E1;">Notas técnicas</b><br>
            • Armadura Warren simétrica<br>
            • Carga distribuida en nodos superiores<br>
            • FS = 1.67 (AISC)<br>
            • Paneles recomendados: 4–12<br>
            • Relación H/L ideal: 0.08–0.15
        </div>
        """, unsafe_allow_html=True)

    # ── Limpiar historial ────────────────────────────────────────────────────
    if clear_btn:
        history_manager.clear()
        st.success("Historial eliminado.")

    # ── Calcular ─────────────────────────────────────────────────────────────
    results: dict[str, Any] | None = None
    safety:  dict[str, Any] | None = None

    if calc_btn:
        with st.spinner("Calculando armadura..."):
            truss  = WarrenTruss(float(L), float(H), int(panels), float(P))
            safety = truss.evaluate_safety(material=mat, section_area_cm2=float(area))
            res    = truss.results

            sigma_max = max(e["sigma_MPa"] for e in safety["member_evals"])

            history_manager.save({
                "timestamp": res["timestamp"],
                "params": {
                    "L": L, "H": H, "panels": panels,
                    "P": P, "area_cm2": area, "material": mat,
                },
                "verdict":       safety["verdict"],
                "v_level":       safety["v_level"],
                "max_force":     res["max_force"],
                "sigma_max_MPa": round(sigma_max, 2),
                "critical":      safety["critical_members"],
                "suggestions":   safety["suggestions"],
            })

            st.session_state["last_results"] = res
            st.session_state["last_safety"]  = safety

    # Recuperar resultados previos si existen
    if "last_results" in st.session_state:
        results = st.session_state["last_results"]
        safety  = st.session_state["last_safety"]

    # ── Pestañas principales ─────────────────────────────────────────────────
    tab_summary, tab_members, tab_history, tab_diagram = st.tabs([
        "📊  Resumen",
        "📋  Tabla de Miembros",
        "🕐  Historial",
        "📐  Diagrama",
    ])

    # ────────────────────────────────────────────────────────────────────────
    #  TAB 1 — RESUMEN
    # ────────────────────────────────────────────────────────────────────────
    with tab_summary:
        if results is None or safety is None:
            st.info("Configure los parámetros en el panel lateral y presione **CALCULAR**.")
        else:
            vl  = safety["v_level"]
            ico = _verdict_icon(vl)
            col = _verdict_color(vl)
            css = f"verdict-{vl}"

            # Veredicto banner
            sigma_max = max(e["sigma_MPa"] for e in safety["member_evals"])
            st.markdown(f"""
            <div class="verdict-card {css}">
                <p class="verdict-title">ESTADO DE SEGURIDAD</p>
                <p class="verdict-text" style="color:{col};">{ico} {safety["verdict"]}</p>
                <p class="verdict-sub">
                    Material: <b>{safety["material"]}</b> &nbsp;|&nbsp;
                    σ_adm = <b>{safety["allowable_MPa"]} MPa</b> &nbsp;|&nbsp;
                    Área = <b>{safety["section_area_cm2"]} cm²</b>
                </p>
            </div>
            """, unsafe_allow_html=True)

            # Métricas
            m1, m2, m3, m4, m5 = st.columns(5)
            metrics = [
                (m1, "Ra = Rb",         f"{results['Ra']}",              "kN"),
                (m2, "Fuerza Máx.",      f"{results['max_force']}",       "kN"),
                (m3, "Tensión Máx.",     f"{sigma_max:.1f}",              "MPa"),
                (m4, "N° Miembros",      f"{results['n_members']}",       ""),
                (m5, "Áng. Diagonal",   f"{results['angle_deg']}",       "°"),
            ]
            for col_st, label, value, unit in metrics:
                with col_st:
                    st.metric(label=label, value=f"{value} {unit}".strip())

            st.markdown("---")

            # Datos geométricos
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**📐 Geometría**")
                st.metric("Longitud de panel d", f"{results['d']} m")
                st.metric("Longitud diagonal", f"{results['diag']} m")
                st.metric("Relación H/L", f"{results['H']/results['L']:.3f}")

            with c2:
                st.markdown("**⚖️ Cargas**")
                st.metric("Carga total", f"{results['P_total']} kN")
                st.metric("Carga por nodo", f"{results['P_node']} kN")
                st.metric("Paneles", f"{results['panels']}")

            st.markdown("---")

            # Sugerencias
            st.markdown("**💡 Sugerencias de Diseño**")
            for sug in safety["suggestions"]:
                chip_cls = f"sug-{vl}"
                st.markdown(
                    f'<div class="sug-chip {chip_cls}">{sug}</div>',
                    unsafe_allow_html=True,
                )

            # Advertencias específicas
            if safety["critical_members"]:
                st.error(f"🚨 **Miembros en falla:** {', '.join(safety['critical_members'])}")
            if safety["warning_members"]:
                st.warning(f"⚠️ **Miembros en límite:** {', '.join(safety['warning_members'])}")

    # ────────────────────────────────────────────────────────────────────────
    #  TAB 2 — TABLA DE MIEMBROS
    # ────────────────────────────────────────────────────────────────────────
    with tab_members:
        if results is None or safety is None:
            st.info("Realice un cálculo para ver la tabla de miembros.")
        else:
            evals = safety["member_evals"]

            df = pd.DataFrame([{
                "ID":              e["id"],
                "Nombre":          e["name"],
                "Tipo":            e["stress_type"],
                "Fuerza (kN)":     e["force"],
                "Longitud (m)":    e["length"],
                "σ (MPa)":         e["sigma_MPa"],
                "σ_adm (MPa)":     e["allowable_MPa"],
                "Ratio":           e["ratio"],
                "Estado":          e["status"],
            } for e in evals])

            # Colorear estado
            def color_estado(val: str) -> str:
                if val == "FALLA":   return "background-color:#FEE2E2; color:#991B1B; font-weight:700"
                if val == "LÍMITE":  return "background-color:#FEF3C7; color:#92400E; font-weight:700"
                return "background-color:#DCFCE7; color:#166534; font-weight:700"

            def color_ratio(val: float) -> str:
                if val > 1.0:   return "color:#DC2626; font-weight:700"
                if val > 0.85:  return "color:#D97706; font-weight:700"
                return "color:#16A34A"

            styled = (
                df.style
                .applymap(color_estado, subset=["Estado"])
                .applymap(color_ratio,  subset=["Ratio"])
                .format({
                    "Fuerza (kN)": "{:.3f}",
                    "Longitud (m)": "{:.3f}",
                    "σ (MPa)": "{:.2f}",
                    "σ_adm (MPa)": "{:.1f}",
                    "Ratio": "{:.3f}",
                })
            )

            st.dataframe(styled, use_container_width=True, height=450)

            # Resumen rápido
            n_s = sum(1 for e in evals if e["color"] == "safe")
            n_w = sum(1 for e in evals if e["color"] == "warn")
            n_d = sum(1 for e in evals if e["color"] == "danger")

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Total miembros", results["n_members"])
            c2.metric("✅ Seguros",     n_s)
            c3.metric("⚠️ Límite",      n_w)
            c4.metric("🚨 Falla",       n_d)

    # ────────────────────────────────────────────────────────────────────────
    #  TAB 3 — HISTORIAL
    # ────────────────────────────────────────────────────────────────────────
    with tab_history:
        records = history_manager.get_all()
        if not records:
            st.info("No hay cálculos guardados todavía. Realice un cálculo para comenzar.")
        else:
            st.markdown(f"**{len(records)} registro(s) en historial**")

            rows = []
            for r in records:
                p = r.get("params", {})
                rows.append({
                    "Fecha":         r.get("timestamp", ""),
                    "L (m)":         p.get("L", ""),
                    "H (m)":         p.get("H", ""),
                    "Paneles":       p.get("panels", ""),
                    "P (kN)":        p.get("P", ""),
                    "Área (cm²)":    p.get("area_cm2", ""),
                    "Material":      p.get("material", ""),
                    "Estado":        r.get("verdict", ""),
                    "F_max (kN)":    r.get("max_force", ""),
                    "σ_max (MPa)":   r.get("sigma_max_MPa", ""),
                })

            df_hist = pd.DataFrame(rows)

            def color_hist_estado(val: str) -> str:
                if val == "PELIGROSO":  return "background-color:#FEE2E2; color:#991B1B; font-weight:700"
                if val == "PRECAUCIÓN": return "background-color:#FEF3C7; color:#92400E; font-weight:700"
                return "background-color:#DCFCE7; color:#166534; font-weight:700"

            st.dataframe(
                df_hist.style.applymap(color_hist_estado, subset=["Estado"]),
                use_container_width=True,
                height=420,
            )

    # ────────────────────────────────────────────────────────────────────────
    #  TAB 4 — DIAGRAMA
    # ────────────────────────────────────────────────────────────────────────
    with tab_diagram:
        if results is None or safety is None:
            st.info("Realice un cálculo para visualizar el diagrama de la armadura.")
        else:
            st.markdown(
                "<p style='color:#64748B; font-size:0.82rem; margin-bottom:0.5rem;'>"
                "🟢 Verde = Tensión &nbsp;|&nbsp; 🔴 Rojo = Compresión &nbsp;|&nbsp; "
                "Grosor proporcional a magnitud de fuerza &nbsp;|&nbsp; "
                "Pase el cursor sobre los miembros para ver detalles"
                "</p>",
                unsafe_allow_html=True,
            )
            fig = build_truss_figure(results, safety)
            st.plotly_chart(fig, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
#  ENRUTADOR PRINCIPAL
# ══════════════════════════════════════════════════════════════════════════════

def main() -> None:
    if st.session_state.page == "home":
        render_home()
    else:
        render_calculator()


if __name__ == "__main__":
    main()
