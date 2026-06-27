"""
app.py
------------------------------------------------------------------
Punto de entrada del dashboard "Ranking Empresarial de Ecuador
(2010-2016)", construido con Plotly + Dash (ver seccion "Librerías y
herramientas" del Informe de Diseño - Entregable 1).

COMO EJECUTAR:
    pip install -r requirements.txt
    python app.py
    -> abrir http://127.0.0.1:8050 en el navegador

ESTRUCTURA DEL PROYECTO:
    app.py                      <- este archivo (entry point)
    data/
        data_loader.py          <- carga, tipado y filtrado del dataset
        dataset_limpio.xlsx     <- datos (ver nota mas abajo)
        ecuador_provincias.geojson
    components/
        filters.py              <- barra de filtros
        kpis.py                  <- tarjetas de indicadores
        charts.py                <- las 8 figuras de Plotly
    layout.py                    <- ensamblado visual de la pagina
    callbacks.py                 <- interactividad / filtrado cruzado
    generate_sample_data.py      <- generador del dataset de muestra

NOTA SOBRE LOS DATOS:
    Este primer borrador usa un dataset DE MUESTRA (sintetico, ver
    generate_sample_data.py) que respeta el mismo esquema de 16
    columnas del dataset_limpio.xlsx real exportado por el notebook
    de EDA del Entregable 1. Para usar los datos reales (387,045
    filas), reemplacen `data/dataset_limpio.xlsx` por el archivo
    real -- el resto del codigo no necesita ningun cambio porque
    los nombres y tipos de columna son identicos.
"""

import dash
import dash_bootstrap_components as dbc

from data.data_loader import load_data, load_geojson, get_filter_bounds, compute_kpis
from layout import construir_layout
from callbacks import registrar_callbacks

# ------------------------------------------------------------------
# 1. Carga de datos (una sola vez, al iniciar la app)
# ------------------------------------------------------------------
df = load_data()
geojson = load_geojson()
bounds = get_filter_bounds(df)
kpis_iniciales = compute_kpis(df)

# ------------------------------------------------------------------
# 2. Creacion de la app Dash
# ------------------------------------------------------------------
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    title="Dashboard Ranking Empresarial Ecuador",
    suppress_callback_exceptions=False,
)

app.layout = construir_layout(df, bounds, kpis_iniciales)

# ------------------------------------------------------------------
# 3. Registro de callbacks (filtrado cruzado e interactividad)
# ------------------------------------------------------------------
registrar_callbacks(app, df, geojson, bounds)


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=8050)
