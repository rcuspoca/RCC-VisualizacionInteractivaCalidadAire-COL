"""
Sección 'Validación estadística': prueba t (Welch) de la Tarea 3, Parte 1.
Compara el PM10 de dos autoridades ambientales (CVC vs CORPOCALDAS).
No depende de los filtros: usa todos los datos, igual que en la Tarea 3.
"""
import plotly.express as px
import streamlit as st
from scipy.stats import ttest_ind

import utils
from utils import fnum

pm = utils.pm10_completo()
cvc = pm.loc[pm["Autoridad Ambiental"] == "CVC", "Promedio"].dropna()
cal = pm.loc[pm["Autoridad Ambiental"] == "CORPOCALDAS", "Promedio"].dropna()

# Prueba t de Welch (no asume que ambos grupos varían igual) — nivel de significancia 0,05
t, p = ttest_ind(cvc, cal, equal_var=False)
ALFA = 0.05
significativa = p < ALFA
dif = cvc.mean() - cal.mean()

utils.page_header(
    "Validación estadística",
    "¿La diferencia de PM10 entre dos autoridades ambientales es real o pudo ser casualidad?",
    "✅",
)
utils.callout("Esta sección usa <b>todos los datos de PM10</b> y no cambia con los filtros: "
              "replica la prueba estadística de la Tarea 3 (Parte 1).", "blue")
st.write("")

c1, c2, c3 = st.columns(3)
c1.metric("CVC · PM10 promedio", f"{fnum(cvc.mean(), 1)} µg/m³", f"{len(cvc)} registros", delta_color="off")
c2.metric("CORPOCALDAS · PM10 promedio", f"{fnum(cal.mean(), 1)} µg/m³", f"{len(cal)} registros", delta_color="off")
c3.metric("Diferencia", f"{fnum(dif, 1)} µg/m³", f"{fnum(dif / cal.mean() * 100, 0)} % más en CVC", delta_color="inverse")

st.write("")
izq, der = st.columns([3, 2])
with izq:
    with st.container(border=True):
        d = pm[pm["Autoridad Ambiental"].isin(["CVC", "CORPOCALDAS"])]
        fig = px.box(d, x="Autoridad Ambiental", y="Promedio", color="Autoridad Ambiental",
                     points="all", color_discrete_map={"CVC": utils.AZUL, "CORPOCALDAS": utils.TEAL},
                     title="PM10 anual medido por cada autoridad")
        fig.update_yaxes(title="Concentración promedio anual (µg/m³)")
        fig.update_xaxes(title="")
        fig.update_layout(showlegend=False)
        fig.update_traces(marker=dict(opacity=.45, size=5), jitter=.5)
        st.plotly_chart(utils.style_fig(fig, 430), width="stretch")
with der:
    veredicto = ("La diferencia es <b>real</b>, no producto del azar." if significativa
                 else "No hay evidencia suficiente de que la diferencia sea real.")
    utils.card(
        "🧾 Resultado en palabras simples",
        f"<p>Las estaciones de la <b>CVC</b> registran en promedio {fnum(cvc.mean(), 1)} µg/m³ de PM10 "
        f"y las de <b>CORPOCALDAS</b> {fnum(cal.mean(), 1)} µg/m³.</p>"
        f"<p>Si ambas zonas tuvieran en realidad el mismo nivel de contaminación, ver una diferencia "
        f"tan grande por pura casualidad sería <b>prácticamente imposible</b>. {veredicto}</p>",
        utils.AZUL if significativa else utils.NARANJA,
    )

col_a, col_b = st.columns(2)
with col_a:
    utils.card(
        "✔️ Qué sí podemos decir",
        "<ul><li>El aire medido por la CVC tiene, en promedio, <b>más partículas PM10</b> que el medido por CORPOCALDAS.</li>"
        "<li>Esa diferencia es lo bastante grande y consistente como para no atribuirla a la suerte.</li></ul>",
        utils.TEAL,
    )
with col_b:
    utils.card(
        "⚠️ Qué NO podemos decir",
        "<ul><li>Que la autoridad ambiental <b>sea la causa</b> de la diferencia: influyen el clima, la geografía, "
        "la industria y el tráfico de cada zona.</li>"
        "<li>Que se esté superando o cumpliendo la norma: la prueba compara dos grupos entre sí, no contra el límite legal.</li></ul>",
        utils.NARANJA,
    )

with st.expander("🔬 Ver detalle técnico de la prueba (para quien lo necesite)"):
    st.markdown(
        f"""
- **Prueba:** t de Student para muestras independientes, versión de Welch (no supone que ambos grupos varíen igual).
- **Hipótesis nula (H0):** el promedio anual de PM10 es igual en CVC y CORPOCALDAS.
- **Hipótesis alternativa (H1):** los promedios son distintos.
- **Nivel de significancia:** α = 0,05.
- **Estadístico t:** {fnum(t, 4)}  ·  **p-valor:** {p:.2e}  ·  **Decisión:** {"se rechaza H0" if significativa else "no se rechaza H0"}.
- **Tamaños de muestra:** CVC = {len(cvc)}, CORPOCALDAS = {len(cal)}.
"""
    )
