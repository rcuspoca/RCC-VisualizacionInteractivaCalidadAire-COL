
"""
Sección 'Visualizaciones': los gráficos de la Parte 3 de la Tarea 3, ahora
interactivos (Plotly) y conectados a los filtros del sidebar.
Cada pestaña = un gráfico + una lectura en lenguaje sencillo.
"""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

import utils
from utils import fnum

ctx = utils.get_ctx()
df, var, u = ctx["df"], ctx["variable"], ctx["unit"]
es_pm10 = var == "PM10"

utils.page_header(
    "Visualizaciones",
    f"Gráficos de <b>{var}</b> que se actualizan con los filtros del panel izquierdo.",
    "📊",
)
if df.empty:
    utils.no_data_stop()

pestanas = st.tabs([
    "① Registros por año", "② Distribución", "③ Por periodo", "④ Relación de datos",
    "⑤ Datos por nivel", "⑥ Escalamiento", "⑦ Tendencia", "⑧ Periodo × nivel",
])


def lectura(que_muestra: str, tarea3: str):
    """Dos recuadros: lectura con los filtros actuales + conclusión."""
    utils.callout(f"<b>Qué muestra con tus filtros:</b> {que_muestra}")
    utils.callout(f"<b>Para quién toma decisiones:</b> {tarea3}", "blue")


# ① Barras: frecuencia de registros por año ---------------------------------
with pestanas[0]:
    frec = df.groupby("Año").size().reset_index(name="Registros")
    fig = px.bar(frec, x="Año", y="Registros", text="Registros",
                 color_discrete_sequence=[utils.TEAL],
                 title=f"¿Cuántas mediciones de {var} hay cada año?")
    fig.update_traces(textposition="outside")
    fig.update_xaxes(type="category", title="Año de medición")
    fig.update_yaxes(title="Cantidad de registros")
    st.plotly_chart(utils.style_fig(fig), width="stretch")
    top = frec.loc[frec["Registros"].idxmax()]
    lectura(
        f"el año con más registros es {int(top['Año'])} ({int(top['Registros'])}). "
        "Este gráfico mide cuánta información hay, <b>no</b> cuánta contaminación.",
        "los registros crecieron hasta 2020 (máximo ≈ 534) y desde 2023 bajaron cerca de 47 %. "
        "Cambió la cobertura del monitoreo, por eso se deben comparar años con cautela.",
    )

# ② Boxplot: distribución y atípicos ----------------------------------------
with pestanas[1]:
    q1, q2, q3 = df["Promedio"].quantile([.25, .5, .75])
    iqr = q3 - q1
    lim_sup = q3 + 1.5 * iqr
    n_atip = int((df["Promedio"] > lim_sup).sum() + (df["Promedio"] < q1 - 1.5 * iqr).sum())
    fig = px.box(df, x="Promedio", points="outliers", color_discrete_sequence=[utils.AZUL],
                 hover_data=["Estación", "Año", "Autoridad Ambiental"],
                 title=f"Distribución de las concentraciones de {var} y valores fuera de lo común")
    fig.update_xaxes(title=f"Concentración promedio anual ({u})")
    if es_pm10:
        fig.add_vline(x=utils.LIMITE_PM10_COLOMBIA, line_dash="dash", line_color=utils.ROJO,
                      annotation_text="Límite anual Colombia (50)", annotation_position="top")
    st.plotly_chart(utils.style_fig(fig, 360), width="stretch")
    lectura(
        f"la mitad de los registros está entre {fnum(q1)} y {fnum(q3)} {u}, con mediana de "
        f"{fnum(q2)} {u}. Hay {n_atip} valores muy alejados del resto (puntos sueltos a la derecha). "
        "Pueden ser episodios reales de contaminación y no necesariamente errores.",
       "Aunque la mitad de las mediciones se mantiene en niveles aceptables (entre 27 y 45 µg/m³, debajo del límite de 50)," 
        "se detectaron 170 picos críticos por encima de 72 µg/m³. El problema no está en todo el territorio, "
        "sino concentrado en unas pocas estaciones específicas donde se deben focalizar los controles."   
        "(Nota: µg/m³ significa microgramos por metro cúbico; es la medida de peso de partículas de polvo" 
        "suspendidas en un cubo de aire de 1 metro por lado)",
    )

# ③ Pie: proporción por periodo ----------------------------------------------
with pestanas[2]:
    por = df["Periodo"].value_counts().reindex(utils.PERIODOS).fillna(0).reset_index()
    por.columns = ["Periodo", "Registros"]
    fig = px.pie(por, names="Periodo", values="Registros", hole=0.5,
                 color="Periodo", color_discrete_map=utils.COLOR_PERIODO,
                 title=f"¿En qué periodo se concentran los registros de {var}?")
    fig.update_traces(textinfo="percent+label", sort=False)
    st.plotly_chart(utils.style_fig(fig, 420), width="stretch")
    mayor = por.loc[por["Registros"].idxmax(), "Periodo"]
    lectura(
        f"el periodo con más registros es {mayor}. Muestra cómo se reparte la información "
        "histórica, no si el aire mejoró o empeoró.",
        "2016-2020 concentra el 38,7 % de los registros y 2011-2015 el 28,5 %. "
        "El gráfico circular sirve con pocas categorías, pero no sirve para ver tendencias.",
    )

# ④ plotly_chart: Relación entre variables ---------------------------------------------
with pestanas[3]:
    st.markdown("### 🔗 Correlaciones")
    st.markdown(
        "¿Qué variables se mueven juntas? Explora el mapa de calor, las asociaciones "
        "más fuertes y por qué asociación no significa causalidad."
    )

    alcance = st.radio(
        "Datos a analizar en correlaciones",
        [
            "Solo la variable y los filtros del panel izquierdo",
            "Toda la base (como en la Tarea 3)",
        ],
        horizontal=True,
        key="alcance_correlaciones",
    )
    base_corr = utils.load_data() if alcance.startswith("Toda") else df

    if base_corr.empty:
        st.info("No hay datos disponibles para calcular correlaciones con esta selección.")
    else:
        cols_corr = {
            "Año": "Año",
            "Tiempo de exposición (horas)": "Tiempo de exposición",
            "No. de datos": "Cantidad de datos",
            "Representatividad Temporal": "Cobertura del año",
            "Excedencias limite actual": "Veces sobre el límite",
            "Porcentaje excedencias limite actual": "% sobre el límite",
            "Días de excedencias": "Días sobre el límite",
        }
        disponibles = [c for c in cols_corr if c in base_corr.columns]
        num_corr = (
            base_corr[disponibles]
            .apply(pd.to_numeric, errors="coerce")
            .rename(columns=cols_corr)
        )
        constantes = [c for c in num_corr.columns if num_corr[c].nunique(dropna=True) < 2]
        num_corr = num_corr.drop(columns=constantes)

        if num_corr.shape[1] < 2:
            st.info(
                "Con estos filtros no hay suficientes variables numéricas con variación "
                "para calcular correlaciones. Amplía la selección."
            )
        else:
            if constantes:
                utils.callout(
                    "Se omitieron por no variar con esta selección: <b>"
                    + ", ".join(constantes)
                    + "</b>.",
                    "warn",
                )

            corr = num_corr.corr(method="pearson")
            mask = np.triu(np.ones(corr.shape, dtype=bool))
            vis = corr.mask(mask)

            with st.container(border=True):
                fig = px.imshow(
                    vis,
                    text_auto=".2f",
                    color_continuous_scale="RdBu_r",
                    zmin=-1,
                    zmax=1,
                    aspect="auto",
                    title="Mapa de calor: qué tanto se mueven juntas las variables",
                )
                fig.update_xaxes(tickangle=-35)
                fig.update_layout(coloraxis_colorbar=dict(title="Correlación"))
                st.plotly_chart(utils.style_fig(fig, 480), width="stretch")
                utils.callout(
                    "<b>Cómo leerlo:</b> el valor va de −1 a +1. "
                    "<b>Cerca de +1 (rojo):</b> cuando una variable sube, la otra también. "
                    "<b>Cerca de −1 (azul):</b> cuando una sube, la otra baja. "
                    "<b>Cerca de 0 (blanco):</b> no hay una relación lineal clara."
                )

            pares = corr.where(~mask).stack().reset_index()
            pares.columns = ["Variable 1", "Variable 2", "Correlación"]
            pares["Fuerza"] = pd.cut(
                pares["Correlación"].abs(),
                [-0.01, 0.4, 0.7, 1.0],
                labels=["Débil", "Moderada", "Fuerte"],
            )
            pares["Sentido"] = np.where(
                pares["Correlación"] >= 0, "Positiva", "Negativa"
            )
            pares = pares.reindex(
                pares["Correlación"].abs().sort_values(ascending=False).index
            ).reset_index(drop=True)

            izq, der = st.columns([3, 2])
            with izq:
                with st.container(border=True):
                    st.markdown("#### 🏅 Las 10 asociaciones más fuertes")
                    st.dataframe(
                        pares.head(10),
                        hide_index=True,
                        width="stretch",
                        column_config={
                            "Correlación": st.column_config.NumberColumn(format="%.3f")
                        },
                    )

            with der:
                top = pares.iloc[0]
                if {
                    top["Variable 1"],
                    top["Variable 2"],
                } == {"Veces sobre el límite", "Días sobre el límite"}:
                    explicacion = (
                        "Las estaciones que registran más superaciones del límite "
                        "también tienden a presentar más días con superación."
                    )
                else:
                    explicacion = "Ambas variables tienden a subir o bajar juntas."
                utils.card(
                    "📌 Lo más importante, en palabras simples",
                    f"<p>La relación más marcada es entre <b>{top['Variable 1']}</b> y "
                    f"<b>{top['Variable 2']}</b> (correlación {fnum(top['Correlación'], 2)}, "
                    f"{str(top['Fuerza']).lower()} y {top['Sentido'].lower()}).</p>"
                    f"<p>{explicacion}</p>",
                    utils.AZUL,
                )

            with st.container(border=True):
                st.markdown("#### 🔍 Mira una relación de cerca")
                c1, c2 = st.columns(2)
                nombres = list(num_corr.columns)
                vx = c1.selectbox(
                    "Variable en el eje horizontal",
                    nombres,
                    index=nombres.index(top["Variable 1"])
                    if top["Variable 1"] in nombres
                    else 0,
                    key="correlacion_x",
                )
                vy = c2.selectbox(
                    "Variable en el eje vertical",
                    nombres,
                    index=nombres.index(top["Variable 2"])
                    if top["Variable 2"] in nombres
                    else 1,
                    key="correlacion_y",
                )
                if vx == vy:
                    st.info("Elige dos variables distintas.")
                else:
                    d = num_corr[[vx, vy]].dropna()
                    r = d[vx].corr(d[vy])
                    fig = px.scatter(
                        d,
                        x=vx,
                        y=vy,
                        opacity=0.45,
                        color_discrete_sequence=[utils.TEAL],
                        title=f"{vx} vs {vy} · correlación {fnum(r, 2)}",
                    )
                    if len(d) > 2 and d[vx].nunique() > 1:
                        pendiente, intercepto = np.polyfit(d[vx], d[vy], 1)
                        xs = np.array([d[vx].min(), d[vx].max()])
                        fig.add_scatter(
                            x=xs,
                            y=intercepto + pendiente * xs,
                            mode="lines",
                            name="Tendencia",
                            line=dict(color=utils.ROJO, width=3),
                        )
                    st.plotly_chart(utils.style_fig(fig, 420), width="stretch")

            a, b = st.columns(2)
            with a:
                utils.card(
                    "✔️ Lo que sí muestra",
                    "<ul>"
                    "<li>Que las variables <b>tienden a moverse juntas</b> (asociación).</li>"
                    "<li>Con toda la base, las veces sobre el límite y los días sobre el límite "
                    "presentan una correlación aproximada de <b>0,85</b>.</li>"
                    "<li>Tiempo de exposición y cantidad de datos presentan una relación "
                    "negativa marcada, asociada a la forma de medición.</li>"
                    "<li>Algunas variables pueden <b>repetir información</b>, por lo que "
                    "conviene evaluar si es necesario incluir ambas en un modelo.</li>"
                    "</ul>",
                    utils.TEAL,
                )
            with b:
                utils.card(
                    "⚠️ Lo que NO demuestra",
                    "<ul>"
                    "<li>Que una variable <b>cause</b> a la otra. La correlación es simétrica "
                    "y no indica dirección.</li>"
                    "<li>Que una asociación observada represente por sí sola un efecto "
                    "sobre el nivel de contaminación.</li>"
                    "<li>Que la relación sea necesariamente lineal o se mantenga igual "
                    "en todos los grupos y periodos.</li>"
                    "</ul>",
                    utils.NARANJA,
                )
            utils.callout(
                "<b>Para quien toma decisiones:</b> Los resultados muestran que algunas variables "
                "presentan comportamientos relacionados y que, en particular, "
                "un mayor tiempo de exposición está asociado con una menor cantidad de datos registrados.  "
                "Por ello, se recomienda revisar la integridad y disponibilidad de los registros antes de comparar resultados "
                "o utilizarlos para tomar decisiones. Esto permitirá reducir el riesgo de interpretar información incompleta o duplicada.",
                "blue",
            )

# ⑤ Violín: nº de datos por nivel ---------------------------------------------
with pestanas[4]:
    fig = px.violin(df, x="Nivel", y="No. de datos", color="Nivel", box=True,
                    category_orders={"Nivel": utils.NIVELES},
                    color_discrete_map=utils.COLOR_NIVEL,
                    title="¿Cuántos datos respaldan cada promedio según su nivel de contaminación?")
    fig.update_xaxes(title=f"Nivel de concentración de {var} (Bajo / Medio / Alto)")
    fig.update_yaxes(title="Datos válidos en el año (horas)")
    fig.update_layout(showlegend=False)
    st.plotly_chart(utils.style_fig(fig), width="stretch")
    med = df.groupby("Nivel", observed=True)["No. de datos"].median()
    texto_med = ", ".join(f"{k}: {fnum(v, 0)}" for k, v in med.items())
    lectura(
        f"mediana de datos por nivel → {texto_med}. Hay estaciones con medición casi continua "
        "(≈ 8.760 horas al año) y otras con muy pocos datos.",
        "los tres niveles tienen una forma casi idéntica: el volumen de datos no depende de cuán "
        "contaminado esté el aire, pero algunos promedios anuales se calculan con muy poca información.",
    )

# ⑥ Histogramas antes/después de estandarizar -----------------------------------
with pestanas[5]:
    base = df[["Promedio", "No. de datos"]].dropna()
    if len(base) < 3:
        st.info("Se necesitan más registros para este gráfico.")
    else:
        z = (base - base.mean()) / base.std(ddof=0)   # igual que StandardScaler
        fig = make_subplots(rows=2, cols=2, vertical_spacing=0.16, subplot_titles=(
            f"Concentración ({u}) · original", "Concentración · estandarizada",
            "Datos válidos · original", "Datos válidos · estandarizados"))
        for (r_, c_), serie, col in [((1, 1), base["Promedio"], utils.AZUL),
                                     ((1, 2), z["Promedio"], utils.TEAL),
                                     ((2, 1), base["No. de datos"], utils.AZUL),
                                     ((2, 2), z["No. de datos"], utils.TEAL)]:
            fig.add_trace(go.Histogram(x=serie, nbinsx=30, marker_color=col,
                                       showlegend=False), row=r_, col=c_)
        fig.update_layout(title="Misma forma, distinta escala: antes y después de estandarizar")
        st.plotly_chart(utils.style_fig(fig, 560), width="stretch")
        lectura(
             "Ajustar las variables a una escala común permite comparar medidas muy distintas"
            "(como concentración de contaminantes y cantidad de datos válidos) sobre una misma referencia, "
            "pero no apaga ni corrige los picos extremos ni el desbalance de los datos. ",
            "Si se van a construir modelos o priorizar acciones sin que unos pocos valores altos "
            "distorsionen el análisis, el equipo técnico debe aplicar ajustes de escala resistentes "
            "a valores extremos o escalas logarítmicas (que comprimen los picos muy altos para ver mejor "
            "el comportamiento general).",           
        )

       

# ⑦ Tendencia temporal -----------------------------------------------------------
with pestanas[6]:
    tend = df.groupby("Año").agg(Promedio=("Promedio", "mean"), Registros=("Promedio", "count")).reset_index()
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=tend["Año"], y=tend["Registros"], name="Registros (eje derecho)",
                         marker_color="#E2E8F0"), secondary_y=True)
    fig.add_trace(go.Scatter(x=tend["Año"], y=tend["Promedio"], name=f"Promedio de {var}",
                             mode="lines+markers", line=dict(color=utils.AZUL, width=3)),
                  secondary_y=False)
    if len(tend) > 2:
        b, a = np.polyfit(tend["Año"], tend["Promedio"], 1)
        fig.add_trace(go.Scatter(x=tend["Año"], y=a + b * tend["Año"], name="Tendencia",
                                 mode="lines", line=dict(color=utils.ROJO, dash="dash")),
                      secondary_y=False)
    if es_pm10:
        fig.add_hline(y=utils.LIMITE_PM10_COLOMBIA, line_dash="dot", line_color=utils.NARANJA,
                      annotation_text="Límite Colombia (50)", secondary_y=False)
        fig.add_hline(y=utils.GUIA_PM10_OMS, line_dash="dot", line_color=utils.TEAL,
                      annotation_text="Guía OMS (15)", secondary_y=False)
    fig.update_layout(title=f"¿Cómo ha cambiado {var} a lo largo de los años?")
    fig.update_yaxes(title_text=f"Promedio anual ({u})", secondary_y=False)
    fig.update_yaxes(title_text="Cantidad de registros", secondary_y=True, showgrid=False)
    fig.update_xaxes(title="Año", dtick=1)
    st.plotly_chart(utils.style_fig(fig, 470), width="stretch")
    if len(tend) >= 2:
        p0, p1 = tend.iloc[0], tend.iloc[-1]
        cambio = (p1["Promedio"] - p0["Promedio"]) / p0["Promedio"] * 100
        lectura(
            f"entre {int(p0['Año'])} y {int(p1['Año'])} el promedio pasó de {fnum(p0['Promedio'])} a "
            f"{fnum(p1['Promedio'])} {u} ({'+' if cambio > 0 else ''}{fnum(cambio)} %). "
            "Las barras grises muestran cuántas mediciones hay detrás de cada año.",
            "PM10 baja de ≈ 42,7 (2011) a ≈ 26,7 µg/m³ (2025), cerca de −37 %. El salto de 2017 coincide "
            "con más estaciones, así que parte del descenso puede deberse a cambios en la red y no solo a mejor aire.",            
        )       
    else:
        st.info("Selecciona al menos dos años para ver la tendencia.")

# ⑧ Combinado: periodo × nivel ----------------------------------------------------
with pestanas[7]:
    comb = (df.groupby(["Periodo", "Nivel"], observed=True)
              .agg(Promedio=("Promedio", "mean"), Registros=("Promedio", "count")).reset_index())
    fig = px.bar(comb, x="Periodo", y="Promedio", color="Nivel", barmode="group",
                 text=comb["Promedio"].round(1), hover_data=["Registros"],
                 category_orders={"Periodo": utils.PERIODOS, "Nivel": utils.NIVELES},
                 color_discrete_map=utils.COLOR_NIVEL,
                 title=f"Concentración de {var} por periodo y nivel")
    fig.update_traces(textposition="outside")
    fig.update_yaxes(title=f"Promedio ({u})")
    fig.update_xaxes(title="Periodo de medición")
    st.plotly_chart(utils.style_fig(fig), width="stretch")

    comp = (df.groupby(["Periodo", "Nivel"], observed=True).size().unstack(fill_value=0)
              .reindex(index=utils.PERIODOS, columns=utils.NIVELES, fill_value=0))
    pct = comp.div(comp.sum(axis=1).replace(0, np.nan), axis=0) * 100
    st.markdown("**Participación de cada nivel dentro del periodo (% de registros)**")
    st.dataframe(pct.round(1).astype(str) + " %", width="stretch")
    lectura(
        "la altura de cada barra casi no cambia entre periodos; lo que sí cambia es <b>cuántos registros "
        "caen en cada nivel</b> (tabla de abajo).",
        "los promedios de cada nivel son estables (Bajo ≈ 20-22, Medio ≈ 34-37, Alto ≈ 57-59 µg/m³), pero "
        "el nivel Bajo pasa de 13 % a 42 % de los registros y el Alto cae de 39 % a 11 %.",
    )
