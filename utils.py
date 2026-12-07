#Tarea 4 - Comunicación de resultados mediante dashboard interactivo.
# Código para generar un dashboard en stremlite
# Organizado por Rocio Cuspoca Caro
"""
utils.py — Funciones compartidas por todas las páginas del dashboard.

Aquí vive todo lo que NO es una página: carga y limpieza de datos filtros del sidebar, estilos visuales y pequeñas ayudas de formato.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

# ----------------------------------------------------------------------------
# Constantes
# ----------------------------------------------------------------------------
DATA_PATH = Path(__file__).parent / "data" / "DS-Calidad_del_Aire_en_Colombia.csv"

UNIDADES = {
    "ugm3": "µg/m³", "deg": "grados", "perc": "%", "mmHg": "mmHg", "mm": "mm",
    "Wm2": "W/m²", "MEDh": "MED/h", "Celsius": "°C", "ms": "m/s",
}

NIVELES = ["Bajo", "Medio", "Alto"]
COLOR_NIVEL = {"Bajo": "#10B981", "Medio": "#F59E0B", "Alto": "#EF4444"}
PERIODOS = ["2011-2015", "2016-2020", "2021-2025"]
COLOR_PERIODO = {"2011-2015": "#93C5FD", "2016-2020": "#3B82F6", "2021-2025": "#1E3A8A"}

TEAL = "#0E9F8E"
AZUL = "#2563EB"
NARANJA = "#F59E0B"
ROJO = "#EF4444"
GRIS = "#94A3B8"

# Referencias para PM10 (se usan solo cuando la variable elegida es PM10)
LIMITE_PM10_COLOMBIA = 50   # µg/m³, promedio anual (Resolución 2254 de 2017)
GUIA_PM10_OMS = 15          # µg/m³, promedio anual (guía OMS 2021)


# ----------------------------------------------------------------------------
# Carga y limpieza (réplica de la preparación de datos)
# ----------------------------------------------------------------------------
@st.cache_data(show_spinner="Cargando datos de calidad del aire…")
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)

    # 1. Quitar espacios sobrantes en nombres de columnas y en textos
    df.columns = df.columns.str.strip()
    for col in df.columns:
        if pd.api.types.is_string_dtype(df[col]) or df[col].dtype == object:
            df[col] = df[col].str.strip()

    # 2. Convertir a número las columnas que podrían venir como texto
    for col in ["Año", "Promedio", "No. de datos", "Representatividad Temporal",
                "Excedencias limite actual", "Días de excedencias"]:
        df[col] = pd.to_numeric(
            df[col].astype(str).str.replace(",", "", regex=False), errors="coerce"
        )

    # 3. Eliminar registros sin año o promedio y valores negativos de concentración
    df = df.dropna(subset=["Año", "Promedio"])
    df = df[df["Promedio"] >= 0].copy()
    df["Año"] = df["Año"].astype(int)

    # 4. Variables derivadas 
    df["Periodo"] = pd.cut(df["Año"], bins=[0, 2015, 2020, 2100], labels=PERIODOS)

    # Nivel Bajo / Medio / Alto según los percentiles 25 y 75 de CADA variable
    # (para PM10 equivale a los cortes 27 y 45 µg/m³).
    p25 = df.groupby("Variable")["Promedio"].transform(lambda s: s.quantile(0.25))
    p75 = df.groupby("Variable")["Promedio"].transform(lambda s: s.quantile(0.75))
    df["Nivel"] = np.select(
        [df["Promedio"] <= p25, df["Promedio"] <= p75], ["Bajo", "Medio"], "Alto"
    )
    df["Nivel"] = pd.Categorical(df["Nivel"], categories=NIVELES, ordered=True)
    return df


def pm10_completo() -> pd.DataFrame:
    """Todos los registros de PM10 (sin filtros). Lo usan Validación y Hallazgos."""
    df = load_data()
    return df[df["Variable"] == "PM10"].copy()


# ----------------------------------------------------------------------------
# Formato
# ----------------------------------------------------------------------------
def fnum(x, dec: int = 1) -> str:
    """Número con formato latino: 1.234,5"""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "—"
    s = f"{x:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def unidad(df: pd.DataFrame) -> str:
    if df.empty:
        return ""
    return UNIDADES.get(df["Unidades"].iloc[0], df["Unidades"].iloc[0])


# ----------------------------------------------------------------------------
# Sidebar con filtros (se dibuja en TODAS las páginas desde app.py)
# ----------------------------------------------------------------------------
def render_sidebar() -> dict:
    df = load_data()

    with st.sidebar:
        st.markdown("### 🎛️ Filtros")
        st.caption("Cambian las secciones *Exploración* y *Visualizaciones*.")

        # Filtro categórico 1: variable (por defecto PM10)
        variables = sorted(df["Variable"].unique())
        variable = st.selectbox(
            "Contaminante o variable", variables,
            index=variables.index("PM10"), key="f_variable",
            help="PM10:(partículas menores a 10 micras).",
        )
        dv = df[df["Variable"] == variable]

        # Filtro categórico 2: autoridad ambiental (multiselect)
        autoridades = sorted(dv["Autoridad Ambiental"].unique())
        sel_aut = st.multiselect(
            "Autoridad ambiental", autoridades, default=autoridades,
            key=f"f_aut_{variable}",
            help="Entidad que opera las estaciones de medición.",
        )

        # Filtro categórico 3: tipo de estación
        tipos = ["Todas"] + sorted(dv["Tipo de Estación"].dropna().unique())
        tipo = st.selectbox("Tipo de estación", tipos, key=f"f_tipo_{variable}")

        # Filtro numérico 1: rango de años (slider)
        a_min, a_max = int(dv["Año"].min()), int(dv["Año"].max())
        rango = st.slider(
            "Años", a_min, a_max, (a_min, a_max), key=f"f_anio_{variable}"
        )

        # Filtro numérico 2: representatividad temporal mínima (slider)
        rep_min = st.slider(
            "Cobertura mínima de datos del año (%)", 0, 100, 0, step=5,
            key="f_rep",
            help="Porcentaje del año con mediciones válidas. Subirlo deja solo "
                 "promedios construidos con más información.",
        )

    mask = dv["Autoridad Ambiental"].isin(sel_aut)
    mask &= dv["Año"].between(rango[0], rango[1])
    if tipo != "Todas":
        mask &= dv["Tipo de Estación"] == tipo
    if rep_min > 0:
        mask &= dv["Representatividad Temporal"] >= rep_min

    ctx = {
        "variable": variable,
        "unit": unidad(dv),
        "df": dv[mask].copy(),   # datos filtrados
        "df_var": dv,            # todos los datos de la variable (sin filtrar)
        "n_total": len(dv),
    }
    st.session_state["ctx"] = ctx

    with st.sidebar:
        st.divider()
        st.metric("Registros con estos filtros", f"{len(ctx['df']):,}".replace(",", "."))
        st.caption("Fuente: IDEAM · SISAIRE · Datos Abiertos Colombia")
    return ctx


def get_ctx() -> dict:
    """Contexto con filtros. Si la página se ejecuta sola, usa PM10 sin filtros."""
    if "ctx" in st.session_state:
        return st.session_state["ctx"]
    df = load_data()
    dv = df[df["Variable"] == "PM10"]
    return {"variable": "PM10", "unit": "µg/m³", "df": dv.copy(), "df_var": dv,
            "n_total": len(dv)}


# ----------------------------------------------------------------------------
# Estilo visual
# ----------------------------------------------------------------------------
def inject_css():
    st.markdown(
        """
        <style>
        .block-container {padding-top: 1.6rem; max-width: 1250px;}
        html, body, [class*="css"] {font-family: 'Inter', 'Segoe UI', sans-serif;}

        /* Encabezado de página */
        .hero {
            background: linear-gradient(120deg, #0E9F8E 0%, #2563EB 100%);
            border-radius: 20px; padding: 26px 32px; color: #fff;
            box-shadow: 0 10px 30px rgba(37,99,235,.18); margin-bottom: 22px;
        }
        .hero h1 {color:#fff; font-size: 2rem; margin: 0 0 6px 0; padding: 0;}
        .hero p  {color: rgba(255,255,255,.92); margin: 0; font-size: 1.02rem;}

        /* Tarjetas de métricas */
        div[data-testid="stMetric"] {
            background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 16px;
            padding: 14px 18px; box-shadow: 0 2px 10px rgba(15,23,42,.05);
        }
        div[data-testid="stMetricLabel"] p {color:#64748B; font-weight:600;}
        div[data-testid="stMetricValue"] {color:#0F172A; font-size: 1.9rem;}
        div[data-testid="stMetricValue"] > div {white-space: normal;}

        /* Multiselect del sidebar compacto (con scroll interno) */
        section[data-testid="stSidebar"] div[data-baseweb="select"] > div:first-child {
            max-height: 96px; overflow-y: auto;
        }

        /* Contenedores con borde = tarjetas */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 16px; background:#FFFFFF;
            box-shadow: 0 2px 10px rgba(15,23,42,.05);
        }

        /* Tarjetas de texto de colores */
        .card {
            background:#fff; border-radius:16px; padding:20px 24px;
            border:1px solid #E2E8F0; border-left: 8px solid var(--c);
            box-shadow: 0 2px 10px rgba(15,23,42,.05); margin-bottom: 16px;
        }
        .card h3 {margin:0 0 8px 0; color: var(--c); font-size:1.25rem;}
        .card p, .card li {color:#334155; font-size:1.02rem; line-height:1.6;}
        .card ul {margin:6px 0 0 0; padding-left: 20px;}

        .callout {
            background:#F0FDFA; border:1px solid #99F6E4; border-radius:14px;
            padding:14px 18px; color:#134E4A; margin-top:10px; line-height:1.55;
        }
        .callout.warn {background:#FFFBEB; border-color:#FDE68A; color:#78350F;}
        .callout.blue {background:#EFF6FF; border-color:#BFDBFE; color:#1E3A8A;}

        .pill {
            display:inline-block; padding:3px 12px; border-radius:999px;
            font-size:.8rem; font-weight:600; background:#E0F2FE; color:#075985;
            margin-right:6px;
        }

        /* Pestañas */
        button[data-baseweb="tab"] {font-weight:600;}
        section[data-testid="stSidebar"] {background:#F8FAFC;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header(titulo: str, subtitulo: str, icono: str = ""):
    st.markdown(
        f"<div class='hero'><h1>{icono} {titulo}</h1><p>{subtitulo}</p></div>",
        unsafe_allow_html=True,
    )


def card(titulo: str, cuerpo_html: str, color: str = TEAL):
    st.markdown(
        f"<div class='card' style='--c:{color}'><h3>{titulo}</h3>{cuerpo_html}</div>",
        unsafe_allow_html=True,
    )


def callout(texto_html: str, tipo: str = ""):
    st.markdown(f"<div class='callout {tipo}'>{texto_html}</div>", unsafe_allow_html=True)


def style_fig(fig, height: int = 440):
    """Aspecto uniforme para todos los gráficos de Plotly."""
    fig.update_layout(
        template="plotly_white", height=height,
        font=dict(family="Inter, Segoe UI, sans-serif", size=13, color="#334155"),
        margin=dict(l=10, r=10, t=60, b=10),
        title=dict(font=dict(size=17, color="#0F172A")),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    )
    fig.update_xaxes(gridcolor="#EEF2F6")
    fig.update_yaxes(gridcolor="#EEF2F6")
    return fig


def no_data_stop():
    st.warning("Con los filtros actuales no hay registros. Amplía el rango de años "
               "o selecciona más autoridades ambientales en el panel izquierdo.")
    st.stop()
