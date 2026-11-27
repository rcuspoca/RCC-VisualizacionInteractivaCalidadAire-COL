"""
Sección 'Hallazgos' (Componente 2): narrativa para audiencia no técnica.
Responde, en orden: ¿Qué analicé? ¿Qué encontré? ¿Qué significa? ¿Qué se recomendaría?
Las cifras se calculan desde los datos, así el texto nunca se desactualiza.
No depende de los filtros: resume las conclusiones de la Tarea 3 (PM10, todos los datos).
"""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from scipy.stats import ttest_ind
import streamlit as st

import utils
from utils import fnum

pm = utils.pm10_completo()

# ---- Cifras que alimentan la narrativa -------------------------------------------
anual = pm.groupby("Año")["Promedio"].mean()
a0, a1 = int(anual.index.min()), int(anual.index.max())
v0, v1 = anual.iloc[0], anual.iloc[-1]
baja = (v0 - v1) / v0 * 100

comp = (pm.groupby(["Periodo", "Nivel"], observed=True).size().unstack(fill_value=0)
          .reindex(index=utils.PERIODOS, columns=utils.NIVELES, fill_value=0))
pct = comp.div(comp.sum(axis=1), axis=0) * 100
bajo_ini, bajo_fin = pct.loc["2011-2015", "Bajo"], pct.loc["2021-2025", "Bajo"]
alto_ini, alto_fin = pct.loc["2011-2015", "Alto"], pct.loc["2021-2025", "Alto"]

cvc = pm.loc[pm["Autoridad Ambiental"] == "CVC", "Promedio"].dropna()
cal = pm.loc[pm["Autoridad Ambiental"] == "CORPOCALDAS", "Promedio"].dropna()
pocas = (pm["Representatividad Temporal"] < 75).mean() * 100

utils.page_header(
    "Hallazgos: ¿cómo está el aire que respiramos en Colombia?",
    "Un resumen para quien toma decisiones: sin tecnicismos y con recomendaciones concretas.",
    "💡",
)
utils.callout("Esta página resume <b>todos los datos de PM10</b> (2011-2025) y no cambia con los "
              "filtros del panel izquierdo.", "blue")
st.write("")

# ---- 1. ¿Qué analicé? -------------------------------------------------------------
utils.card(
    "1 · ¿Qué analicé?",
    f"<p>Revisé la base oficial de calidad del aire del IDEAM (sistema SISAIRE): el promedio anual de lo que miden "
    f"las estaciones de monitoreo de todo el país. Me concentré en el <b>PM10</b>, que son partículas tan pequeñas "
    f"(menores a 10 micras, más finas que un cabello) que entran a los pulmones. En total son "
    f"<b>{fnum(len(pm), 0)}</b> mediciones anuales de <b>{pm['ID Estacion'].nunique()}</b> estaciones en "
    f"<b>{pm['Nombre del Departamento'].nunique()}</b> departamentos, entre {a0} y {a1}.</p>",
    utils.AZUL,
)

# ---- 2. ¿Qué encontré? ---------------------------------------------------------------
utils.card(
    "2 · ¿Qué encontré?",
    f"<ul>"
    f"<li><b>El aire medido ha mejorado.</b> El promedio de PM10 bajó de {fnum(v0)} a {fnum(v1)} µg/m³ entre "
    f"{a0} y {a1}, una reducción cercana al {fnum(baja, 0)} %.</li>"
    f"<li><b>Cada vez hay más estaciones con aire limpio.</b> Las mediciones en nivel bajo pasaron de "
    f"{fnum(bajo_ini, 0)} % a {fnum(bajo_fin, 0)} %, y las de nivel alto cayeron de {fnum(alto_ini, 0)} % a {fnum(alto_fin, 0)} %.</li>"
    f"<li><b>Hay grandes diferencias entre regiones.</b> Las estaciones de la CVC promedian {fnum(cvc.mean())} µg/m³ "
    f"y las de CORPOCALDAS {fnum(cal.mean())} µg/m³; la diferencia es real y no casualidad.</li>"
    f"<li><b>Algunos datos son frágiles.</b> Cerca de {fnum(pocas, 0)} % de los promedios se calculó con menos de "
    f"tres cuartas partes del año medido.</li></ul>",
    utils.TEAL,
)

# ---- Dos visualizaciones con lenguaje no técnico -------------------------------------
g1, g2 = st.columns(2)
with g1:
    with st.container(border=True):
        t_df = anual.reset_index()
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=t_df["Año"], y=t_df["Promedio"], mode="lines+markers",
                                 name="Contaminación promedio", fill="tozeroy",
                                 line=dict(color=utils.TEAL, width=3), fillcolor="rgba(14,159,142,.12)"))
        fig.add_hline(y=utils.LIMITE_PM10_COLOMBIA, line_dash="dash", line_color=utils.ROJO,
                      annotation_text="Límite legal en Colombia (50)")
        fig.add_hline(y=utils.GUIA_PM10_OMS, line_dash="dot", line_color=utils.AZUL,
                      annotation_text="Recomendación de la OMS (15)", annotation_position="bottom right")
        fig.update_layout(title="El aire medido es más limpio hoy que hace una década")
        fig.update_xaxes(title="Año", dtick=2)
        fig.update_yaxes(title="Partículas finas en el aire (µg/m³)", range=[0, 60])
        st.plotly_chart(utils.style_fig(fig, 400), width="stretch")
with g2:
    with st.container(border=True):
        p_long = pct.reset_index().melt(id_vars="Periodo", var_name="Nivel", value_name="Porcentaje")
        fig = px.bar(p_long, x="Periodo", y="Porcentaje", color="Nivel", text=p_long["Porcentaje"].round(0).astype(int).astype(str) + "%",
                     category_orders={"Nivel": utils.NIVELES, "Periodo": utils.PERIODOS},
                     color_discrete_map=utils.COLOR_NIVEL,
                     title="Cada vez más mediciones con aire limpio")
        fig.update_xaxes(title="Periodo")
        fig.update_yaxes(title="% de las mediciones")
        fig.update_layout(barmode="stack", legend_title_text="")
        st.plotly_chart(utils.style_fig(fig, 400), width="stretch")

with st.container(border=True):
    comp_df = pd.DataFrame({"Autoridad": ["CVC", "CORPOCALDAS"], "PM10": [cvc.mean(), cal.mean()]})
    fig = px.bar(comp_df, x="PM10", y="Autoridad", orientation="h", text=comp_df["PM10"].round(1),
                 color="Autoridad", color_discrete_map={"CVC": utils.AZUL, "CORPOCALDAS": utils.TEAL},
                 title="Dos regiones, dos realidades: contaminación promedio por autoridad ambiental")
    fig.add_vline(x=utils.LIMITE_PM10_COLOMBIA, line_dash="dash", line_color=utils.ROJO,
                  annotation_text="Límite legal (50)")
    fig.update_layout(showlegend=False)
    fig.update_xaxes(title="Partículas finas en el aire (µg/m³)", range=[0, 60])
    fig.update_yaxes(title="")
    st.plotly_chart(utils.style_fig(fig, 280), width="stretch")

# ---- 3. ¿Qué significa? --------------------------------------------------------------------
utils.card(
    "3 · ¿Qué significa?",
    "<ul>"
    "<li><b>Buenas noticias, con cautela.</b> Hoy respiramos menos partículas que en 2011, y el promedio está por "
    "debajo del límite legal. Pero a partir de 2017 se sumaron muchas estaciones nuevas, así que parte de la mejora "
    "puede venir de <i>dónde</i> se mide y no solo de un aire más limpio.</li>"
    "<li><b>Cumplir la ley no es lo mismo que proteger la salud.</b> Ningún año alcanza la recomendación de la "
    "Organización Mundial de la Salud (15 µg/m³).</li>"
    "<li><b>Un promedio nacional esconde problemas locales.</b> Una ciudad puede tener aire muy cargado aunque el "
    "promedio del país se vea bien; por eso la diferencia entre CVC y CORPOCALDAS importa.</li>"
    "<li><b>Con datos incompletos es difícil decidir bien.</b> Un promedio calculado con pocos meses de medición es "
    "menos confiable.</li></ul>",
    utils.NARANJA,
)

# ---- 4. ¿Qué se recomendaría? ---------------------------------------------------------------
utils.card(
    "4 · ¿Qué se recomendaría?",
    "<ol>"
    "<li><b>Priorizar las zonas con más contaminación.</b> Enfocar planes de acción en las autoridades y estaciones "
    "del nivel «Alto», como las de la CVC, en lugar de repartir esfuerzos de manera uniforme.</li>"
    "<li><b>Medir siempre en los mismos puntos.</b> Mantener un grupo fijo de estaciones con registro continuo para "
    "saber con certeza si el aire mejora o solo cambió la red de monitoreo.</li>"
    "<li><b>Mejorar la calidad de la medición.</b> Reducir los equipos con poca cobertura anual y revisar los "
    "datos repetidos o inusuales antes de usarlos para decidir.</li>"
    "<li><b>Fijar una meta más exigente.</b> Usar la guía de la OMS (15 µg/m³) como horizonte de largo plazo "
    "además del límite legal.</li>"
    "<li><b>Completar el panorama.</b> Repetir este análisis con PM2.5 (partículas aún más finas) y por "
    "región, para decisiones más precisas.</li></ol>",
    "#8B5CF6",
)

with st.expander("ℹ️ Notas y límites del análisis"):
    st.markdown(
        "- Los promedios provienen de las estaciones disponibles cada año; la cantidad de estaciones cambia en el tiempo.\n"
        "- El año 2025 puede estar incompleto por rezago en la carga de datos.\n"
        "- El límite de 50 µg/m³ corresponde a la Resolución 2254 de 2017 y la guía de 15 µg/m³ a la OMS (2021); "
        "conviene verificarlos en las fuentes oficiales antes de citarlos.\n"
        "- Una diferencia entre regiones no demuestra por sí sola cuál es su causa."
    )
