# 🌿 Análisis Exploratorio y Visualización Interactiva de Contaminantes Atmosféricos y Variables Meteorológicas

Análisis Exploratorio y Visualización Interactiva de Contaminantes Atmosféricos y Variables Meteorológicas
Datos: IDEAM · SISAIRE · Datos Abiertos Colombia. Foco: material particulado PM10.

El proyecto consiste en realizar un análisis exploratorio de la calidad del aire en Colombia, con el propósito de conocer el comportamiento de los principales contaminantes atmosféricos y algunas variables meteorológicas registradas en diferentes estaciones de monitoreo del país. A través de técnicas de análisis de datos y visualizaciones interactivas desarrolladas con Python y Streamlit, se busca identificar patrones, variaciones y diferencias en los registros anuales, facilitando la interpretación de la información para personas interesadas en el seguimiento de las condiciones ambientales.

Para el desarrollo del análisis se utilizó el conjunto de datos “Calidad del Aire en Colombia (Promedio Anual)”, consolidado por el Instituto de Hidrología, Meteorología y Estudios Ambientales (IDEAM), a través del Subsistema de Información sobre Calidad del Aire (SISAIRE). Esta base de datos contiene registros reportados por las estaciones de monitoreo ambiental del país, incluyendo información sobre contaminantes como PM10, PM2.5, dióxido de azufre (SO₂), dióxido de nitrógeno (NO₂), ozono (O₃) y monóxido de carbono (CO), además de variables meteorológicas.

Se seleccionó este dataset por su carácter oficial y su cobertura de diferentes estaciones, municipios, departamentos y periodos de tiempo, lo que permite explorar el comportamiento de la calidad del aire desde una perspectiva nacional. Además, sus variables facilitan la comparación de mediciones, la identificación de posibles diferencias entre registros y la generación de información visual que puede contribuir a comprender la situación ambiental y apoyar la toma de decisiones.

- Captura Pantalla Dashboard:
<img width="1499" height="763" alt="image" src="https://github.com/user-attachments/assets/b713cf61-00ee-4784-bc81-fe4b4bfaf09f" />
- Link: https://rcc-visualizacioninteractivacalidadaire-col-gjdjhrnzy4uuvbuift.streamlit.app/
- Hallazgos:
- Configuración GitHub:
  Ingresar a Crear un nuevo repositorio.
  Por ejemplo:
   Nombre: dashboard-calidad-aire-version2
   Descripción: Nueva versión del dashboard de calidad del aire en Colombia.
   Visibilidad: Public.
   Desabilitar el repositorio con README.
- Alistamiento carga del código en GitHub:
  El código fue desarrollado en Visual Studio Code, se usaron las siguientes instrucciones publicación de forma local y subida del código fuente a GitHub:
  Desde consola Terminal, ejecutar streamlit run app.py, a nivel local desde un navegador colocar esta Local URL: http://localhost:8501, en este punto observamos que se             despliega el dashboard a nivel local.
   Desde consola Terminal ejecutar:
     git  init --> Respuesta: Reinitialized existing Git repository in D:/Carpeta/dashboard-calidad-aire-version2/.git/
     git add .
     git config --global --add safe.directory D:/Carpeta/NombreProyectoVisualStudio
     git commit -m "Primera version: Hacer una descripción"
     git branch -M main
     git push -u origin main
Con las anteriores ejecuciones el código fuente queda cargado en el repositorio de GitHub.
- Publicación en Streamlit Community Cloud
  Ingresar a Streamlit Community Cloud
  Crear nueva aplicación
  Seleccionar el nombre del repositorio donde se cargó el código fuente del dashboard
  Seleccionar Branch: main
  Seleccionar Main fila path: app.py
  Guardar y automática se generó la URL donde queda publicado el dashboard.
- Datos Estudiante
  Rocio Cuspoca Caro, Programación para el Análisis de Datos (203238834), UNAD, 07/12/2026.
## Estructura

```
app.py                  # entrada: navegación multipágina + sidebar de filtros
utils.py                # carga/limpieza de datos, filtros, estilos
views/
  inicio.py             # título, cifras generales, guía
  exploracion.py        # métricas (media, desv. estándar, conteo) + tabla filtrable
  visualizaciones.py    # 8 gráficos de la Parte 3 (interactivos)
  validacion.py         # prueba t (Welch) CVC vs CORPOCALDAS en lenguaje claro
  hallazgos.py          # narrativa: ¿qué analicé / encontré / significa / recomiendo?
data/DS-Calidad_del_Aire_en_Colombia.csv
.streamlit/config.toml  # tema (colores)
requirements.txt
```

## Ejecutar en local

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Publicar (GitHub + Streamlit Community Cloud)

1. Crea un repositorio **público** en github.com y sube TODO el contenido de esta carpeta
   (el CSV pesa ~9 MB, cabe sin problema).
2. Entra a https://share.streamlit.io e inicia sesión con GitHub.
3. **Create app** → elige tu repositorio, rama `main` y archivo principal `app.py`.
4. **Deploy**. En 2-3 minutos tendrás una URL pública `https://<tu-app>.streamlit.app`.
