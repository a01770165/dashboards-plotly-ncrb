# Dashboards y Plotly — NCRB

**Integrantes:** Gerardo (A01770165) y Emilio Ramírez (A01770136).

Análisis de registros de delitos en India entre 2017 y 2022. El dataset contiene 5,920 filas y 25 categorías de delitos, con información por estado y distrito.

## Archivos
- `Dashboards_Plotly_NCRB.ipynb`: notebook con diez visualizaciones de Plotly.
- `app.py`: aplicación interactiva con Dash, diez gráficas y filtros por estado y periodo.
- `requirements.txt`: dependencias de Python.
- CSV de NCRB: fuente de datos.

## Ejecución
Desde la carpeta del repositorio, en la terminal:

```bash
python -m pip install -r requirements.txt
python app.py
```

Abrir http://127.0.0.1:8050/ en el navegador.

## Visualizaciones
Evolución anual, ranking de estados, categorías de delitos, evolución cibernética, grupos de delitos, treemap, histograma, dispersión, distribución por año e índice de cambio. Las gráficas de corte anual utilizan el último año seleccionado y el índice toma como base el primer año seleccionado. Las sumas de categorías pueden incluir registros superpuestos; no son tasas de criminalidad ni necesariamente incidentes únicos.

## Fuente
[NCRB Crime 2017–2022 with 25 Crime Categories](https://www.kaggle.com/datasets/arjunsinghgangwar/ncrb-crime-20172022-with-25-crime-categories).
