#Tarea 4 - Comunicación de resultados mediante dashboard interactivo.
# Código para generar un dashboard en streamlite
# Contruido por Rocio Cuspoca Caro
"""
app.py — Punto de entrada del dashboard (se ejecuta con: streamlit run app.py)

Configura la página, aplica el estilo, define la navegación multipágina y dibuja
el sidebar de filtros. Cada sección vive en un archivo dentro de la carpeta views/.
"""
import streamlit as st
import utils

# Configuración del diseño de la área del título del dashboard
st.set_page_config(
    page_title="Análisis Exploratorio y Visualización Interactiva de la Calidad de Aire en Colombia (Promedio Anual) - Autora Rocio Cuspoca Caro",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)
try:
    utils.inject_css()
except FileNotFoundError:
    st.warning(
        "No se encontró el archivo de estilos. "
        "Se utilizará el diseño predeterminado."
    )
except Exception:
    st.warning(
        "No fue posible aplicar los estilos personalizados."
    )
    # Sección: Opciones o Paneles a visualizar en la pantalla principal
try:
    paginas = [
        st.Page("views/inicio.py", title="Inicio", icon=":material/home:", default=True),
        st.Page("views/exploracion.py", title="Exploración de datos", icon=":material/table_view:"),
        st.Page("views/visualizaciones.py", title="Visualizaciones", icon=":material/bar_chart:"),
        st.Page("views/validacion.py", title="Validación estadística", icon=":material/fact_check:"),
        st.Page("views/hallazgos.py", title="Hallazgos", icon=":material/lightbulb:"),
    ]
    pg = st.navigation(paginas)
except Exception:
    st.error(
        "No fue posible configurar la navegación del dashboard. "
        "Verifique que los archivos de las páginas existan."
    )

    #Sección: Slider con filtros interactivos
try:
    utils.render_sidebar()   # filtros visibles en todas las páginas
except Exception:
    st.error(
        "No fue posible cargar los filtros de consulta. "
        "Verifique la configuración de los filtros."
    )
pg.run()
