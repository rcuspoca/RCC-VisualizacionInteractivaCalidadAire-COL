# 🌿 Análisis Exploratorio y Visualización Interactiva de Contaminantes Atmosféricos y Variables Meteorológicas

Análisis Exploratorio y Visualización Interactiva de Contaminantes Atmosféricos y Variables Meteorológicas
Datos: IDEAM · SISAIRE · Datos Abiertos Colombia. Foco: material particulado PM10.

El proyecto consiste en realizar un análisis exploratorio de la calidad del aire en Colombia, con el propósito de conocer el comportamiento de los principales contaminantes atmosféricos y algunas variables meteorológicas registradas en diferentes estaciones de monitoreo del país. A través de técnicas de análisis de datos y visualizaciones interactivas desarrolladas con Python y Streamlit, se busca identificar patrones, variaciones y diferencias en los registros anuales, facilitando la interpretación de la información para personas interesadas en el seguimiento de las condiciones ambientales.

Para el desarrollo del análisis se utilizó el conjunto de datos “Calidad del Aire en Colombia (Promedio Anual)”, consolidado por el Instituto de Hidrología, Meteorología y Estudios Ambientales (IDEAM), a través del Subsistema de Información sobre Calidad del Aire (SISAIRE). Esta base de datos contiene registros reportados por las estaciones de monitoreo ambiental del país, incluyendo información sobre contaminantes como PM10, PM2.5, dióxido de azufre (SO₂), dióxido de nitrógeno (NO₂), ozono (O₃) y monóxido de carbono (CO), además de variables meteorológicas.

Se seleccionó este dataset por su carácter oficial y su cobertura de diferentes estaciones, municipios, departamentos y periodos de tiempo, lo que permite explorar el comportamiento de la calidad del aire desde una perspectiva nacional. Además, sus variables facilitan la comparación de mediciones, la identificación de posibles diferencias entre registros y la generación de información visual que puede contribuir a comprender la situación ambiental y apoyar la toma de decisiones.

## Captura Pantalla Dashboard:
<img width="1499" height="763" alt="image" src="https://github.com/user-attachments/assets/b713cf61-00ee-4784-bc81-fe4b4bfaf09f" />

## Link: https://rcc-visualizacioninteractivacalidadaire-col-gjdjhrnzy4uuvbuift.streamlit.app/
  
## Hallazgos del EDA de la Tarea 3, con las cifras de tu análisis sobre PM10 (5.706 registros, 2011-2025):
    1. El PM10 bajó de forma sostenida. El promedio anual pasó de unos 42,7 µg/m³ en 2011 a 26,7 µg/m³ en 2025, una reducción cercana al 37,5 %. Todos los años están por debajo del límite colombiano (50 µg/m³), pero ninguno alcanza la guía de la OMS (15 µg/m³).
    2. Hay diferencias reales entre autoridades ambientales. La prueba t (Welch) comparó CVC (268 registros, 42,47 µg/m³) con CORPOCALDAS (140 registros, 25,54 µg/m³). Dio t = 11,76 y un p-value prácticamente cero, así que se rechaza la hipótesis nula. La diferencia es estadísticamente significativa, pero no demuestra la causa ni el incumplimiento de la norma.
    3. La mejora puede deberse en parte a cambios en la red de monitoreo. El quiebre de 2017 coincide con el salto de registros (de 354 a 454). Además, el nivel Bajo pasó de 13 % a 42 % de las mediciones y el Alto cayó de 39 % a 11 %, mientras los promedios dentro de cada nivel casi no cambiaron (Bajo ≈ 20-22, Medio ≈ 34-37, Alto ≈ 57-59 µg/m³). Hay que validar la tendencia con estaciones presentes en todos los años.
    4. La distribución es asimétrica y tiene valores atípicos. El 50 % central está entre 27 y 45 µg/m³ (mediana 34,68) y hay 170 valores atípicos sobre 72 µg/m³. En toda la base, las variables con mayor variabilidad relativa son las excedencias (CV de 524 %), el porcentaje de excedencias (424 %) y los días de excedencias (400 %). Estos atípicos no deben eliminarse sin revisar, porque pueden ser episodios reales de contaminación.
    5. La calidad de los datos es heterogénea. La base tiene 148 nulos en representatividad temporal y 2 en tipo de estación. Algunas estaciones miden casi todo el año (≈ 8.760 horas) y otras tienen muy pocos datos, y ese volumen no depende del nivel de contaminación. Además, la correlación entre excedencias y días de excedencias es fuerte (r = 0,85), pero es asociación y no causalidad, y hay una franja de ~30 días repetidos que conviene revisar con la fuente.

## Configuración GitHub:
  Ingresar a Crear un nuevo repositorio.
  Por ejemplo:
   Nombre: dashboard-calidad-aire-version2
   Descripción: Nueva versión del dashboard de calidad del aire en Colombia.
   Visibilidad: Public.
   Desabilitar el repositorio con README.
## Alistamiento carga del código en GitHub:

## Ejecutar en local
  El código fue desarrollado en Visual Studio Code, se usaron las siguientes instrucciones publicación de forma local y subida del código fuente a GitHub:
  Desde consola Terminal, ejecutar 
  pip install -r requirements.txt
  streamlit run app.py, 
  A nivel local desde un navegador colocar esta URL local: http://localhost:8501, en este punto observamos que se despliega el dashboard a nivel local.

## Publicar en GitHub
  Desde consola Terminal ejecutar:
     git  init --> Respuesta: Reinitialized existing Git repository in D:/Carpeta/dashboard-calidad-aire-version2/.git/
     git add .
     git config --global --add safe.directory D:/Carpeta/NombreProyectoVisualStudio
     git commit -m "Primera version: Hacer una descripción"
     git branch -M main
     git push -u origin main
Con las anteriores ejecuciones el código fuente queda cargado en el repositorio de GitHub

## Publicación en Streamlit Community Cloud
  Ingresar a Streamlit Community Cloud
  Crear nueva aplicación
  Seleccionar el nombre del repositorio donde se cargó el código fuente del dashboard
  Seleccionar Branch: main
  Seleccionar Main fila path: app.py
  Guardar y automática se generó la URL donde queda publicado el dashboard.
- Datos Estudiante
  ## Rocio Cuspoca Caro, Programación para el Análisis de Datos (203238834), UNAD, 07/12/2026.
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
## Publicar (GitHub + Streamlit Community Cloud)

1. Crea un repositorio **público** en github.com y sube TODO el contenido de esta carpeta
   (el CSV pesa ~9 MB, cabe sin problema).
2. Entra a https://share.streamlit.io e inicia sesión con GitHub.
3. **Create app** → elige tu repositorio, rama `main` y archivo principal `app.py`.
4. **Deploy**. En 2-3 minutos tendrás una URL pública `https://<tu-app>.streamlit.app`.
