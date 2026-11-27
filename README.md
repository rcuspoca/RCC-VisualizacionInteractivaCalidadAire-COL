# 🌿 Dashboard · Calidad del aire en Colombia (promedio anual)

Extensión comunicativa del EDA de la Tarea 3 (Programación para el análisis de datos).
Datos: IDEAM · SISAIRE · Datos Abiertos Colombia. Foco: material particulado PM10.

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
