"""Sección 'Exploración de datos': métricas clave y tabla filtrable."""
import streamlit as st

import utils

ctx = utils.get_ctx()
df, var, u = ctx["df"], ctx["variable"], ctx["unit"]

utils.page_header(
    "Exploración de datos",
    f"Cifras clave y tabla de registros de <b>{var}</b> según los filtros activos.",
    "🔎",
)
if df.empty:
    utils.no_data_stop()

# ---- Métricas clave (cambian con los filtros) -------------------------------
prom = df["Promedio"]
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Registros", f"{len(df):,}".replace(",", "."),
          help="Cantidad de promedios anuales (una fila = una estación en un año).")
c2.metric(f"Media ({u})", utils.fnum(prom.mean(), 2),
          help="Valor típico: suma de los promedios dividida entre su cantidad.")
c3.metric(f"Desviación estándar ({u})", utils.fnum(prom.std(), 2),
          help="Qué tanto se alejan, en promedio, los valores de la media. "
               "Más alta = más diferencias entre estaciones.")
c4.metric(f"Mediana ({u})", utils.fnum(prom.median(), 2),
          help="Valor del medio: la mitad de los registros está por debajo.")
c5.metric("Estaciones distintas", df["ID Estacion"].nunique())

st.write("")

# ---- Tabla filtrable --------------------------------------------------------
with st.container(border=True):
    st.markdown("#### 📋 Tabla de registros")
    busqueda = st.text_input(
        "Buscar por estación, municipio o departamento",
        placeholder="Ej.: Medellín, Cali, Boyacá…",
    )
    tabla = df
    if busqueda:
        b = busqueda.lower()
        m = (tabla["Estación"].str.lower().str.contains(b, na=False)
             | tabla["Nombre del Municipio"].str.lower().str.contains(b, na=False)
             | tabla["Nombre del Departamento"].str.lower().str.contains(b, na=False))
        tabla = tabla[m]

    cols = ["Año", "Autoridad Ambiental", "Estación", "Nombre del Departamento",
            "Nombre del Municipio", "Tipo de Estación", "Promedio", "Mediana", "Máximo",
            "No. de datos", "Representatividad Temporal", "Nivel"]
    st.dataframe(
        tabla[cols].sort_values(["Año", "Autoridad Ambiental"], ascending=[False, True]),
        width="stretch", hide_index=True, height=420,
        column_config={
            "Año": st.column_config.NumberColumn(format="%d"),
            "Promedio": st.column_config.NumberColumn(f"Promedio ({u})", format="%.2f"),
            "Mediana": st.column_config.NumberColumn(f"Mediana ({u})", format="%.2f"),
            "Máximo": st.column_config.NumberColumn(f"Máximo ({u})", format="%.1f"),
            "No. de datos": st.column_config.NumberColumn("Datos válidos"),
            "Representatividad Temporal": st.column_config.ProgressColumn(
                "Cobertura del año (%)", min_value=0, max_value=100, format="%d%%"),
        },
    )
    cA, cB = st.columns([3, 1])
    cA.caption(f"Mostrando {len(tabla):,} de {len(df):,} registros filtrados.".replace(",", "."))
    cB.download_button("⬇️ Descargar CSV", tabla.to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"calidad_aire_{var}.csv", mime="text/csv",
                       width="stretch")

# ---- Resumen por autoridad ---------------------------------------------------
st.write("")
with st.container(border=True):
    st.markdown("#### 🏛️ ¿Cómo se comparan las autoridades ambientales?")
    res = (df.groupby("Autoridad Ambiental")
             .agg(Registros=("Promedio", "count"), Media=("Promedio", "mean"),
                  Desviación=("Promedio", "std"), Máximo=("Promedio", "max"))
             .reset_index().sort_values("Media", ascending=False))
    st.dataframe(
        res, width="stretch", hide_index=True,
        column_config={
            "Media": st.column_config.NumberColumn(f"Media ({u})", format="%.2f"),
            "Desviación": st.column_config.NumberColumn(f"Desv. estándar ({u})", format="%.2f"),
            "Máximo": st.column_config.NumberColumn(f"Máximo ({u})", format="%.1f"),
        },
    )
    utils.callout(
        "<b>Cómo leerlo:</b> una media alta indica estaciones con más contaminación "
        "promedio. Ten presente la columna <i>Registros</i>: una autoridad con pocos "
        "registros pesa menos en la conclusión.")
