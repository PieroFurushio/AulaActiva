"""Utilidades compartidas de la app AulaActiva · Bloque 7.

La aplicación es de solo lectura: consume `resultados/*.csv`, `*.json` y `*.png`
producidos por el notebook analítico. No consulta MongoDB ni recalcula modelos.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "resultados"

# Paleta oscura por defecto: azul noche profundo, superficies azul pizarra y
# acentos azul/cian. Las constantes también alimentan las figuras Plotly.
NAVY = "#EAF1FA"
TEAL = "#5B8DEF"
MINT = "#38BDF8"
AMBER = "#F7B955"
CORAL = "#F07575"
VIOLET = "#9B8CFF"
SLATE = "#9FB0C8"
LIGHT = "#07111F"
BORDER = "#263B5A"

LINE_COLORS = {
    "Datos y Analítica": TEAL,
    "Gestión y Liderazgo": AMBER,
    "Idiomas y Comunicación": VIOLET,
}

SIDEBAR_ITEMS = [
    ("home", "Resumen ejecutivo", "🏠", "app.py"),
    ("cartera", "Cartera y churn", "👥", "pages/1_Cartera.py"),
    ("demanda", "Demanda", "📈", "pages/2_Demanda.py"),
    ("optimizacion", "Optimización", "🎯", "pages/3_Optimizacion.py"),
    ("operaciones", "Operaciones y gobierno", "🛡️", "pages/4_Operaciones.py"),
    ("asistente", "Asistente", "🤖", "pages/5_Asistente.py"),
]

PLOTLY_CONFIG = {"displayModeBar": False, "responsive": True}


def line_color(name: str) -> str:
    """Color estable por línea académica."""
    return LINE_COLORS.get(name, TEAL)


def fmt_num(value: float | int | None, decimals: int = 0) -> str:
    """Número con separador de miles y coma decimal (es-PE)."""
    if value is None or pd.isna(value):
        return "—"
    text = f"{float(value):,.{decimals}f}"
    return text.replace(",", "X").replace(".", ",").replace("X", " ")


def fmt_int(value: float | int | None) -> str:
    return fmt_num(value, 0)


def fmt_pct(value: float | None, decimals: int = 1) -> str:
    """Convierte una proporción (0,892) en '89,2 %'."""
    if value is None or pd.isna(value):
        return "—"
    return f"{fmt_num(float(value) * 100, decimals)} %"


def fmt_s(value: float | None, decimals: int = 0) -> str:
    return f"S/ {fmt_num(value, decimals)}"


def fmt_s_signed(value: float | None, decimals: int = 0) -> str:
    """Monto con signo delante de S/ (más legible que 'S/ -316')."""
    if value is None or pd.isna(value):
        return "—"
    sign = "+" if float(value) >= 0 else "−"
    return f"{sign}S/ {fmt_num(abs(float(value)), decimals)}"


@st.cache_data(show_spinner=False)
def load_csv(name: str) -> pd.DataFrame:
    """Lee un CSV de resultados/ con tolerancia a BOM y archivos vacíos."""
    path = DATA / name
    if not path.exists():
        return pd.DataFrame()
    for encoding in ("utf-8-sig", "utf-8", "latin-1"):
        try:
            df = pd.read_csv(path, encoding=encoding)
        except UnicodeDecodeError:
            continue
        except pd.errors.EmptyDataError:
            return pd.DataFrame()
        df.columns = [str(c).replace("\ufeff", "").strip() for c in df.columns]
        return df
    return pd.read_csv(path, encoding="latin-1")


@st.cache_data(show_spinner=False)
def load_json(name: str = "resumen_resultados.json") -> dict[str, Any]:
    path = DATA / name
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def data_file(name: str) -> Path:
    return DATA / name


def check_data() -> None:
    """Detiene la app con un mensaje accionable si falta la evidencia."""
    if not DATA.exists():
        st.error(
            "No se encontró la carpeta `resultados/`. Ejecuta el notebook completo "
            "y copia la carpeta junto a `app.py` antes de iniciar Streamlit."
        )
        st.stop()
    required = ["resumen_resultados.json", "cartera_nov_con_riesgo.csv"]
    missing = [name for name in required if not data_file(name).exists()]
    if missing:
        st.error(
            "Faltan archivos de evidencia: " + ", ".join(f"`{m}`" for m in missing) +
            ". Vuelve a ejecutar el notebook para regenerarlos."
        )
        st.stop()


def setup_page(title: str, icon: str = "🎓") -> None:
    """El router configura Streamlit una sola vez; cada página aplica el tema."""
    inject_css()


def register_navigation(home):
    """Registra explícitamente páginas existentes, incluso si están en la raíz."""
    pages = {}
    missing = []
    for key, label, icon, path in SIDEBAR_ITEMS:
        if key == "home":
            pages[key] = st.Page(home, title=label, icon=icon, default=True)
            continue
        preferred = ROOT / path
        alternative = ROOT / Path(path).name
        actual = preferred if preferred.is_file() else alternative
        if not actual.is_file():
            missing.append(path)
            continue
        pages[key] = st.Page(
            actual.relative_to(ROOT).as_posix(), title=label, icon=icon,
            url_path=Path(path).stem.split("_", 1)[-1],
        )
    st.session_state["_aa_registered_pages"] = pages
    st.session_state["_aa_missing_pages"] = missing
    return st.navigation(list(pages.values()), position="hidden")


def inject_css() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        :root {
            --aa-navy: #EAF1FA;
            --aa-blue: #5B8DEF;
            --aa-blue-dark: #3D6FD0;
            --aa-cyan: #38BDF8;
            --aa-amber: #F7B955;
            --aa-coral: #F07575;
            --aa-slate: #9FB0C8;
            --aa-bg: #07111F;
            --aa-surface: #0F1E35;
            --aa-surface-2: #162743;
            --aa-border: #263B5A;
            --aa-hero-1: #071426;
            --aa-hero-2: #0D2342;
            --aa-hero-3: #14365F;
        }

        html, body, [class*="css"] {
            font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;
            color: var(--aa-navy);
        }
        html { color-scheme: dark; }
        html, body { background: var(--aa-bg); }
        body { background: var(--aa-bg); }
        ::selection { background: rgba(91,141,239,.38); color: #FFFFFF; }
        ::-webkit-scrollbar { width: 10px; height: 10px; }
        ::-webkit-scrollbar-track { background: #07111F; }
        ::-webkit-scrollbar-thumb {
            background: #29415F;
            border-radius: 999px;
            border: 2px solid #07111F;
        }
        ::-webkit-scrollbar-thumb:hover { background: #3A5A82; }
        [data-testid="stApp"],
        [data-testid="stAppViewContainer"] {
            background-color: var(--aa-bg) !important;
            background-image:
                radial-gradient(1100px 620px at 10% -8%, rgba(56,189,248,.16), transparent 62%),
                radial-gradient(900px 560px at 96% 2%, rgba(91,141,239,.18), transparent 64%),
                radial-gradient(900px 700px at 52% 112%, rgba(124,108,255,.12), transparent 62%),
                linear-gradient(150deg, #07111F 0%, #0B1930 44%, #0A1528 100%) !important;
            background-attachment: fixed !important;
            background-size: cover !important;
        }
        [data-testid="stHeader"] {
            background: rgba(7,17,31,.74) !important;
            border-bottom: 1px solid rgba(91,141,239,.12);
            backdrop-filter: blur(12px);
        }
        .block-container {
            padding-top: 1.25rem;
            padding-bottom: 3.2rem;
            max-width: 1400px;
        }
        h1, h2, h3, h4 { color: var(--aa-navy); letter-spacing: -0.025em; }
        h1 { font-weight: 800; }
        h2 { font-weight: 750; margin-top: 1.2rem; }
        h3 { font-weight: 700; }
        a { color: var(--aa-blue); }

        .aa-hero {
            position: relative;
            overflow: hidden;
            background:
                radial-gradient(circle at 92% 8%, rgba(56,189,248,.24), transparent 32%),
                radial-gradient(circle at 76% 112%, rgba(47,111,237,.30), transparent 34%),
                linear-gradient(120deg, var(--aa-hero-1) 0%, var(--aa-hero-2) 52%, var(--aa-hero-3) 100%);
            color: #F8FAFC;
            border-radius: 20px;
            padding: 30px 34px 26px 34px;
            margin-bottom: 20px;
            box-shadow: 0 18px 44px rgba(0,0,0,.32);
        }
        .aa-hero:after {
            content: "";
            position: absolute;
            right: -90px;
            top: -110px;
            width: 280px;
            height: 280px;
            border-radius: 50%;
            border: 1px solid rgba(255,255,255,.09);
            box-shadow: 0 0 0 34px rgba(255,255,255,.025), 0 0 0 68px rgba(255,255,255,.018);
            pointer-events: none;
        }
        .aa-hero h1 {
            color: #FFFFFF;
            font-size: 2.08rem;
            line-height: 1.1;
            margin: 6px 0 8px 0;
        }
        .aa-hero p {
            color: #D9E4F0;
            font-size: .98rem;
            max-width: 1040px;
            margin: 0 0 14px 0;
            line-height: 1.55;
        }
        .aa-kicker {
            color: #7DD3FC;
            font-size: .74rem;
            font-weight: 800;
            letter-spacing: .15em;
            text-transform: uppercase;
        }
        .aa-badges { display: flex; flex-wrap: wrap; gap: 8px; }
        .aa-badge {
            background: rgba(255,255,255,.06);
            border: 1px solid rgba(255,255,255,.13);
            color: #CFDDEC;
            border-radius: 999px;
            padding: 4px 11px;
            font-size: .74rem;
            font-weight: 600;
            white-space: nowrap;
        }
        .aa-badge strong { color: #FFFFFF; }

        [data-testid="stMetric"] {
            background: linear-gradient(180deg, #12243F 0%, var(--aa-surface) 100%);
            border: 1px solid rgba(91,141,239,.18);
            border-radius: 15px;
            padding: 14px 16px 12px 16px;
            box-shadow: 0 7px 20px rgba(0,0,0,.24);
            min-height: 104px;
            transition: transform .15s ease, box-shadow .15s ease, border-color .15s ease;
        }
        [data-testid="stMetric"]:hover {
            transform: translateY(-1px);
            border-color: rgba(91,141,239,.38);
            box-shadow: 0 12px 26px rgba(0,0,0,.30);
        }
        [data-testid="stMetricLabel"] {
            color: var(--aa-slate);
            font-size: .74rem;
            font-weight: 650;
            line-height: 1.25;
        }
        [data-testid="stMetricValue"] {
            color: var(--aa-navy);
            font-size: 1.58rem;
            font-weight: 800;
            line-height: 1.15;
        }
        [data-testid="stMetricDelta"] { font-size: .72rem; }

        .aa-callout {
            border-radius: 14px;
            padding: 15px 18px;
            margin: 10px 0 16px 0;
            font-size: .88rem;
            line-height: 1.55;
            border: 1px solid var(--aa-border);
            background: var(--aa-surface);
        }
        .aa-callout strong { display: inline-block; margin-bottom: 3px; color: var(--aa-navy); }
        .aa-callout.info { border-left: 5px solid var(--aa-blue); background: #122A4B; }
        .aa-callout.warn { border-left: 5px solid var(--aa-amber); background: #322817; }
        .aa-callout.risk { border-left: 5px solid var(--aa-coral); background: #341D26; }
        .aa-callout.ok   { border-left: 5px solid var(--aa-cyan); background: #0F2C3B; }

        .aa-decision {
            background: linear-gradient(180deg, #12243F 0%, var(--aa-surface) 100%);
            border: 1px solid rgba(91,141,239,.18);
            border-top: 4px solid var(--aa-blue);
            border-radius: 15px;
            padding: 17px 18px 15px 18px;
            height: 100%;
            box-shadow: 0 8px 22px rgba(0,0,0,.24);
        }
        .aa-decision h4 { margin: 7px 0 7px 0; font-size: .98rem; line-height: 1.3; }
        .aa-decision p { color: var(--aa-slate); font-size: .82rem; line-height: 1.5; margin: 0; }
        .aa-decision-num {
            color: var(--aa-blue);
            font-size: .68rem;
            font-weight: 800;
            letter-spacing: .08em;
            text-transform: uppercase;
        }
        .aa-mini {
            background: var(--aa-surface);
            border: 1px solid var(--aa-border);
            border-radius: 13px;
            padding: 12px 14px;
            min-height: 82px;
            box-shadow: 0 6px 16px rgba(0,0,0,.20);
        }
        .aa-mini span {
            display: block;
            color: var(--aa-slate);
            font-size: .68rem;
            font-weight: 700;
            letter-spacing: .06em;
            text-transform: uppercase;
            margin-bottom: 5px;
        }
        .aa-mini strong { color: var(--aa-navy); font-size: 1.05rem; }

        .aa-brand {
            font-weight: 800;
            font-size: 1.12rem;
            color: var(--aa-navy);
            letter-spacing: -0.02em;
            line-height: 1.2;
            padding: 12px 13px;
            border: 1px solid rgba(91,141,239,.20);
            border-radius: 13px;
            background:
                radial-gradient(circle at 100% 0%, rgba(56,189,248,.13), transparent 58%),
                linear-gradient(145deg, rgba(91,141,239,.14), rgba(15,30,53,.72));
            box-shadow: 0 10px 24px rgba(0,0,0,.18);
        }
        .aa-brand span { color: #7DD3FC; }

        .aa-footer {
            margin-top: 34px;
            padding-top: 14px;
            border-top: 1px solid var(--aa-border);
            color: #8190A3;
            font-size: .72rem;
            line-height: 1.55;
        }
        .aa-page-link {
            display: flex;
            align-items: center;
            gap: 8px;
            min-height: 54px;
            padding: 11px 13px;
            border: 1px solid rgba(91,141,239,.24);
            border-radius: 11px;
            background: linear-gradient(180deg, #12243F 0%, var(--aa-surface) 100%);
            color: var(--aa-navy) !important;
            font-weight: 650;
            text-decoration: none !important;
            transition: transform .15s ease, border-color .15s ease, background .15s ease;
        }
        .aa-page-link:hover {
            transform: translateY(-1px);
            border-color: rgba(56,189,248,.55);
            background: linear-gradient(180deg, #173055 0%, #122743 100%);
        }
        .aa-page-link span { font-size: 1.05rem; line-height: 1; }

        [data-testid="stSidebar"] {
            background:
                radial-gradient(440px 300px at 0% 0%, rgba(56,189,248,.18), transparent 70%),
                radial-gradient(360px 260px at 100% 16%, rgba(91,141,239,.15), transparent 72%),
                linear-gradient(180deg, #08182E 0%, #0D2948 48%, #081426 100%) !important;
            border-right: 1px solid rgba(91,141,239,.30);
            box-shadow: 14px 0 38px rgba(0,0,0,.30);
        }
        [data-testid="stSidebar"]::before {
            content: "";
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 3px;
            background: linear-gradient(90deg, #38BDF8 0%, #5B8DEF 52%, #9B8CFF 100%);
            z-index: 2;
            pointer-events: none;
        }
        [data-testid="stSidebar"] .block-container { padding-top: 1rem; }
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] h4,
        [data-testid="stSidebar"] strong,
        [data-testid="stSidebar"] .stMarkdown { color: #EAF2FB; }
        [data-testid="stSidebar"] .stCaption,
        [data-testid="stSidebar"] small { color: #A8BCD5 !important; }
        [data-testid="stSidebar"] hr { border-color: rgba(255,255,255,.11); }
        [data-testid="stSidebar"] .stButton button {
            background: rgba(255,255,255,.07);
            border: 1px solid rgba(255,255,255,.14);
            color: #FFFFFF;
        }
        [data-testid="stSidebarUserContent"] { padding-top: .55rem; }
        [data-testid="stSidebar"] [data-testid="stPageLink"] a {
            padding: 9px 11px;
            border: 1px solid transparent;
            border-radius: 10px;
            color: #C9D8EA !important;
            font-size: .89rem;
            font-weight: 600;
            text-decoration: none !important;
        }
        [data-testid="stSidebar"] [data-testid="stPageLink"] a:hover {
            background: rgba(91,141,239,.14);
            border-color: rgba(91,141,239,.22);
            color: #FFFFFF !important;
        }
        [data-testid="stSidebar"] [data-testid="stPageLink"] a[aria-current="page"] {
            background: linear-gradient(90deg, rgba(91,141,239,.34), rgba(56,189,248,.10));
            border-color: rgba(91,141,239,.50);
            box-shadow: inset 3px 0 0 #38BDF8;
            color: #FFFFFF !important;
            font-weight: 700;
        }
        .aa-side-label {
            color: #7DD3FC;
            font-size: .66rem;
            font-weight: 800;
            letter-spacing: .14em;
            text-transform: uppercase;
            margin: 2px 2px 6px 2px;
        }
        .stTabs [data-baseweb="tab-list"] { gap: 6px; }
        .stTabs [data-baseweb="tab"] {
            background: var(--aa-surface-2);
            border-radius: 10px;
            padding: 7px 14px;
            font-weight: 600;
            color: var(--aa-navy);
        }
        .stTabs [aria-selected="true"] { background: var(--aa-blue) !important; color: #FFFFFF !important; }
        div[data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; }
        div[data-testid="stDataFrame"] [role="grid"] { background: var(--aa-surface); color: var(--aa-navy); }
        div[data-testid="stDataFrame"] [role="columnheader"] {
            background: var(--aa-surface-2);
            color: var(--aa-slate);
        }
        .stDownloadButton button, .stButton button { border-radius: 10px; font-weight: 650; }
        .stButton button[kind="primary"], .stDownloadButton button {
            background: var(--aa-blue);
            color: #FFFFFF;
        }
        .stButton button[kind="primary"]:hover, .stDownloadButton button:hover { background: var(--aa-blue-dark); }
        .stAlert { border-radius: 12px; background: var(--aa-surface); color: var(--aa-navy); }
        .stAlert p, .stAlert li { color: var(--aa-navy); }
        .stExpander { border: 1px solid var(--aa-border); border-radius: 12px; background: var(--aa-surface); }
        .stExpander summary, .stExpander summary span { color: var(--aa-navy); }
        .stCodeBlock, pre {
            background: #0D1727 !important;
            border: 1px solid var(--aa-border) !important;
            border-radius: 12px !important;
        }
        code {
            color: #BFD5F4;
            background: #17243A;
            border-radius: 5px;
            padding: 1px 5px;
        }
        [data-testid="stMetricLabel"] { color: var(--aa-slate); }
        [data-testid="stMetricValue"] { color: var(--aa-navy); }
        [data-testid="stCaptionContainer"] { color: var(--aa-slate); }

        /* Las figuras del notebook vienen con fondo blanco. Se invierten solo
           para mostrarlas sobre la superficie oscura; los datos no cambian. */
        [data-testid="stImage"] {
            background: var(--aa-surface);
            border: 1px solid var(--aa-border);
            border-radius: 14px;
            padding: 8px;
            box-shadow: 0 8px 22px rgba(0,0,0,.22);
        }
        [data-testid="stImage"] img {
            border-radius: 10px;
            filter: invert(0.88) hue-rotate(180deg) saturate(1.05);
        }
        [data-testid="stImage"] [data-testid="stCaptionContainer"] {
            padding: 6px 6px 2px 6px;
            color: var(--aa-slate);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def sidebar(current: str = "home") -> None:
    with st.sidebar:
        st.markdown(
            '<div class="aa-brand">Aula<span>Activa</span><br>'
            '<span style="font-size:.67rem;color:#AFC2D6;font-weight:600;">'
            'Inteligencia de retención y capacidad</span></div>',
            unsafe_allow_html=True,
        )
        st.markdown('<div class="aa-side-label">Navegación</div>', unsafe_allow_html=True)
        registered = st.session_state.get("_aa_registered_pages", {})
        for key, label, icon, path in SIDEBAR_ITEMS:
            if key in registered:
                st.page_link(registered[key], label=label, icon=icon, use_container_width=True)
            else:
                st.caption(f"{icon} {label} · archivo no disponible")
        missing = st.session_state.get("_aa_missing_pages", [])
        if missing:
            st.warning("Sube al repositorio los archivos faltantes: " + ", ".join(missing))
        st.divider()
        st.markdown("**Evidencia**")
        st.caption("`resultados/` · CSV, JSON y PNG")
        st.caption("Corte de cartera: 01 nov 2026")
        st.caption("Semana 14 · Ciclo 2026-II")
        st.divider()
        st.markdown("**Modelo de churn**")
        st.caption("XGBoost · umbral 0,08")
        st.caption("Particiones disjuntas · sin fuga temporal")
        st.divider()
        if st.button("Actualizar datos", use_container_width=True, help="Limpia la caché de lectura de resultados/."):
            st.cache_data.clear()
            st.rerun()
        st.caption("Solo lectura. No consulta Mongo ni datos personales en vivo.")


def hero(kicker: str, title: str, subtitle: str, badges: list[str] | None = None) -> None:
    badge_html = ""
    if badges:
        badge_html = '<div class="aa-badges">' + "".join(
            f'<span class="aa-badge">{badge}</span>' for badge in badges
        ) + "</div>"
    st.markdown(
        f"""
        <div class="aa-hero">
            <div class="aa-kicker">{kicker}</div>
            <h1>{title}</h1>
            <p>{subtitle}</p>
            {badge_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def callout(title: str, body: str, tone: str = "info") -> None:
    st.markdown(
        f'<div class="aa-callout {tone}"><strong>{title}</strong><br>{body}</div>',
        unsafe_allow_html=True,
    )


def mini_card(title: str, value: str) -> str:
    return f'<div class="aa-mini"><span>{title}</span><strong>{value}</strong></div>'


def metric_row(items: list[dict[str, Any]]) -> None:
    """Fila de métricas; cada item admite label, value, delta, help y delta_color."""
    cols = st.columns(len(items), gap="medium")
    for col, item in zip(cols, items):
        col.metric(
            item["label"],
            item["value"],
            item.get("delta"),
            help=item.get("help"),
            delta_color=item.get("delta_color", "normal"),
        )


def style_fig(fig, height: int = 360, legend: bool = True):
    """Aplica el estilo visual común a las figuras Plotly."""
    fig.update_layout(
        template="plotly_dark",
        height=height,
        margin=dict(l=12, r=12, t=52, b=18),
        font=dict(family="Inter, Segoe UI, sans-serif", size=12, color=NAVY),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hoverlabel=dict(bgcolor="#18263C", font_color="#E8EEF7", font_size=12, font_family="Inter, Segoe UI"),
        showlegend=legend,
    )
    if legend:
        fig.update_layout(
            legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title_text="")
        )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor=BORDER)
    fig.update_yaxes(gridcolor="#1F2D42", zeroline=False, linecolor=BORDER)
    return fig


def safe_page_link(path: str, label: str, icon: str = "") -> None:
    """Navegación interna nativa, sin URLs HTML ni recarga de sesión."""
    key = next((key for key, _, _, source in SIDEBAR_ITEMS if Path(source).name == Path(path).name), None)
    page = st.session_state.get("_aa_registered_pages", {}).get(key)
    if page is None:
        st.caption(f"{icon} {label} · archivo no disponible")
        return
    st.page_link(page, label=label, icon=icon or None, use_container_width=True)


def section(title: str, subtitle: str | None = None) -> None:
    st.markdown(f"### {title}")
    if subtitle:
        st.caption(subtitle)


def footer() -> None:
    st.markdown(
        '<div class="aa-footer">AulaActiva · Bloque 7 · App de evidencia analítica. '
        'Los resultados provienen de <code>resultados/resumen_resultados.json</code> y los CSV del notebook. '
        'Las cifras económicas son simulaciones, no mejoras causales demostradas. '
        'El asistente es determinista y de solo lectura; no es un LLM en producción.</div>',
        unsafe_allow_html=True,
    )


def empty_file_warning(name: str) -> None:
    st.warning(
        f"`{name}` no tiene filas en esta corrida. No se muestran cifras inventadas; "
        "revisa el notebook o el registro de controles."
    )
