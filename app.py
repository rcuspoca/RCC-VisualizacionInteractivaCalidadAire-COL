"""
app.py — Punto de entrada del dashboard (se ejecuta con: streamlit run app.py)

Configura la página, aplica el estilo, define la navegación multipágina y dibuja
el sidebar de filtros. Cada sección vive en un archivo dentro de la carpeta views/.
"""
import streamlit as st

import utils

st.set_page_config(
    page_title="Calidad del aire en Colombia",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)
utils.inject_css()

paginas = [
    st.Page("views/inicio.py", title="Inicio", icon=":material/home:", default=True),
    st.Page("views/exploracion.py", title="Exploración de datos", icon=":material/table_view:"),
    st.Page("views/visualizaciones.py", title="Visualizaciones", icon=":material/bar_chart:"),
    st.Page("views/validacion.py", title="Validación estadística", icon=":material/fact_check:"),
    st.Page("views/hallazgos.py", title="Hallazgos", icon=":material/lightbulb:"),
]
pg = st.navigation(paginas)

utils.render_sidebar()   # filtros visibles en todas las páginas
pg.run()
