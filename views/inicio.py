"""Página de inicio: título del análisis, cifras generales y guía de navegación."""
import streamlit as st

import utils

df = utils.load_data()
pm = utils.pm10_completo()

utils.page_header(
    "Calidad del aire en Colombia · Promedios anuales",
    "Dashboard del análisis exploratorio (EDA) de la Tarea 3 · Datos oficiales del IDEAM "
    "a través de SISAIRE · Foco: material particulado PM10",
    "🌿",
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Registros en la base", f"{len(df):,}".replace(",", "."))
c2.metric("Registros de PM10", f"{len(pm):,}".replace(",", "."))
c3.metric("Periodo cubierto", f"{pm['Año'].min()}-{pm['Año'].max()}")
c4.metric("Departamentos con PM10", pm["Nombre del Departamento"].nunique())

st.write("")
st.subheader("¿Qué encontrarás aquí?")

col1, col2 = st.columns(2)
with col1:
    with st.container(border=True):
        st.markdown("#### 🔎 Exploración de datos")
        st.write("La tabla completa y las cifras clave (promedio, variación y cantidad "
                 "de registros) que se actualizan con los filtros.")
        st.page_link("views/exploracion.py", label="Ir a Exploración", icon=":material/arrow_forward:")
    with st.container(border=True):
        st.markdown("#### ✅ Validación estadística")
        st.write("¿La diferencia entre dos autoridades ambientales es real o casualidad? "
                 "Se explica en lenguaje claro.")
        st.page_link("views/validacion.py", label="Ir a Validación", icon=":material/arrow_forward:")
with col2:
    with st.container(border=True):
        st.markdown("#### 📊 Visualizaciones")
        st.write("Ocho gráficos interactivos del análisis, cada uno con su lectura sencilla.")
        st.page_link("views/visualizaciones.py", label="Ir a Visualizaciones", icon=":material/arrow_forward:")
    with st.container(border=True):
        st.markdown("#### 💡 Hallazgos")
        st.write("Qué analicé, qué encontré, qué significa y qué se recomienda. "
                 "Pensado para quien toma decisiones.")
        st.page_link("views/hallazgos.py", label="Ir a Hallazgos", icon=":material/arrow_forward:")

st.write("")
utils.callout(
    "<b>¿Cómo usar los filtros?</b> En el panel izquierdo puedes elegir el contaminante, "
    "las autoridades ambientales, el tipo de estación, los años y la cobertura mínima de "
    "datos. Las secciones de <i>Exploración</i> y <i>Visualizaciones</i> se actualizan al instante. "
    "<i>Validación</i> y <i>Hallazgos</i> siempre usan todos los datos de PM10, igual que la Tarea 3.",
    "blue",
)
st.caption("Fuente: IDEAM, Subsistema de Información sobre Calidad del Aire (SISAIRE), "
           "Portal de Datos Abiertos de Colombia. Referencia normativa: Resolución 2254 de 2017.")
