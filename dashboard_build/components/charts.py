"""
charts.py
------------------------------------------------------------------
Funciones que construyen cada figura de Plotly usada en el
dashboard. Cada funcion recibe el DataFrame YA FILTRADO (ver
data_loader.filter_dataframe) y devuelve un plotly.graph_objects.Figure
listo para renderizar en un dcc.Graph.

Los 8 patrones de grafica implementados aqui corresponden 1 a 1 con
la tabla "Patrones de graficas a incluir" del Informe de Diseño
(Entregable 1):

    1. fig_evolucion_temporal      -> Lineas temporales
    2. fig_participacion_tamano    -> Treemap (participacion por tamaño)
    3. fig_mapa_provincias         -> Mapa coropletico
    4. fig_boxplot_ingreso_tamano  -> Boxplot
    5. fig_heatmap_correlacion     -> Heatmap de correlacion
    6. fig_scatter_activo_ingreso  -> Scatter plot
    7. fig_top_n                   -> Barras horizontales (Top N)
    8. fig_dona_composicion        -> Grafico de dona
"""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from data.data_loader import ORDEN_TAMANO, COLOR_TAMANO

PLANTILLA = "plotly_white"
FUENTE = "Roboto, Arial, sans-serif"


def _figura_vacia(mensaje: str = "No hay datos para los filtros seleccionados") -> go.Figure:
    """Figura placeholder cuando un filtro deja el DataFrame vacio."""
    fig = go.Figure()
    fig.add_annotation(text=mensaje, showarrow=False, font=dict(size=14, color="#888"))
    fig.update_layout(template=PLANTILLA, xaxis_visible=False, yaxis_visible=False,
                       font_family=FUENTE, height=380)
    return fig


def _orden_presente(df: pd.DataFrame, columna: str = "Tamano") -> list[str]:
    """Devuelve ORDEN_TAMANO filtrado a las categorias presentes en df (evita huecos en leyendas)."""
    presentes = set(df[columna].unique())
    return [t for t in ORDEN_TAMANO if t in presentes]


# ------------------------------------------------------------------
# 1. Evolucion temporal de indicadores financieros
# ------------------------------------------------------------------
def fig_evolucion_temporal(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return _figura_vacia()

    agg = df.groupby("Anio").agg(
        Ingreso_Total=("Ingreso_Total", "sum"),
        Activo=("Activo", "sum"),
        Utilidad_Neta=("Utilidad_Neta", "sum"),
    ).reset_index()

    fig = go.Figure()
    series = [
        ("Ingreso_Total", "Ingreso Total", "#3498db"),
        ("Activo", "Activo Total", "#2ecc71"),
        ("Utilidad_Neta", "Utilidad Neta", "#e74c3c"),
    ]
    for col, etiqueta, color in series:
        fig.add_trace(go.Scatter(
            x=agg["Anio"], y=agg[col] / 1e6, mode="lines+markers", name=etiqueta,
            line=dict(width=3, color=color), marker=dict(size=7),
        ))

    fig.update_layout(
        title="Evolución de Indicadores Financieros Agregados",
        xaxis_title="Año", yaxis_title="Millones de USD",
        template=PLANTILLA, font_family=FUENTE, height=420,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        hovermode="x unified",
    )
    fig.update_xaxes(dtick=1)
    return fig


# ------------------------------------------------------------------
# 2. Participacion por tamaño de empresa (treemap)
# ------------------------------------------------------------------
def fig_participacion_tamano(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return _figura_vacia()

    agg = df.groupby("Tamano", as_index=False)["Ingreso_Total"].sum()
    agg = agg[agg["Ingreso_Total"] > 0]
    if agg.empty:
        return _figura_vacia()

    fig = px.treemap(
        agg, path=["Tamano"], values="Ingreso_Total", color="Tamano",
        color_discrete_map=COLOR_TAMANO,
        title="Participación del Ingreso Total por Tamaño de Empresa",
    )
    fig.update_traces(
        texttemplate="<b>%{label}</b><br>$%{value:,.0f}<br>%{percentRoot:.1%}",
        hovertemplate="<b>%{label}</b><br>Ingreso Total: $%{value:,.0f}<br>%{percentRoot:.1%} del total<extra></extra>",
    )
    fig.update_layout(template=PLANTILLA, font_family=FUENTE, height=420,
                       margin=dict(t=60, l=10, r=10, b=10))
    return fig


# ------------------------------------------------------------------
# 3. Mapa coropletico por provincia
# ------------------------------------------------------------------
def fig_mapa_provincias(df: pd.DataFrame, geojson: dict, metrica: str = "n_empresas") -> go.Figure:
    if df.empty:
        return _figura_vacia()

    if metrica == "n_empresas":
        agg = df.groupby("Provincia")["Nombre"].nunique().reset_index(name="valor")
        etiqueta_metrica = "N° de empresas"
    elif metrica == "empleados":
        agg = df.groupby("Provincia")["Cant_Empleados"].sum().reset_index(name="valor")
        etiqueta_metrica = "N° de empleados"
    else:  # ingreso
        agg = df.groupby("Provincia")["Ingreso_Total"].sum().reset_index(name="valor")
        etiqueta_metrica = "Ingreso Total (USD)"

    fig = px.choropleth(
        agg, geojson=geojson, locations="Provincia", featureidkey="properties.province",
        color="valor", color_continuous_scale="Blues",
        labels={"valor": etiqueta_metrica},
        title=f"Distribución Geográfica de Empresas por Provincia ({etiqueta_metrica})",
    )
    fig.update_geos(fitbounds="locations", visible=False)
    fig.update_layout(template=PLANTILLA, font_family=FUENTE, height=460,
                       margin=dict(t=60, l=0, r=0, b=0))
    return fig


# ------------------------------------------------------------------
# 4. Boxplot: Ingreso Total por Tamaño de Empresa
# ------------------------------------------------------------------
def fig_boxplot_ingreso_tamano(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return _figura_vacia()

    orden = _orden_presente(df)
    fig = px.box(
        df, x="Tamano", y="Ingreso_Total", color="Tamano",
        category_orders={"Tamano": orden}, color_discrete_map=COLOR_TAMANO,
        points=False,  # ocultamos outliers extremos, igual que en el EDA (showfliers=False)
        title="Distribución de Ingreso Total por Tamaño de Empresa",
    )
    fig.update_layout(template=PLANTILLA, font_family=FUENTE, height=420,
                       xaxis_title="Tamaño de Empresa", yaxis_title="Ingreso Total (USD)",
                       showlegend=False)
    return fig


# ------------------------------------------------------------------
# 5. Heatmap de correlacion financiera
# ------------------------------------------------------------------
def fig_heatmap_correlacion(df: pd.DataFrame) -> go.Figure:
    if df.empty or len(df) < 5:
        return _figura_vacia()

    num_cols = {
        "Cant_Empleados": "Empleados", "Activo": "Activo", "Patrimonio": "Patrimonio",
        "Ingreso_Total": "Ingreso Total", "Utilidad_Neta": "Utilidad Neta",
    }
    sub = df[list(num_cols.keys())]
    sub = sub[(sub > 0).all(axis=1)]  # log1p requiere valores positivos
    if len(sub) < 5:
        return _figura_vacia("No hay suficientes registros positivos para calcular correlaciones")

    sub_log = np.log1p(sub).rename(columns=num_cols)
    corr = sub_log.corr().round(2)

    fig = px.imshow(
        corr, text_auto=True, color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
        title="Matriz de Correlación Financiera (escala logarítmica)",
    )
    fig.update_layout(template=PLANTILLA, font_family=FUENTE, height=420,
                       margin=dict(t=60, l=20, r=20, b=20))
    return fig


# ------------------------------------------------------------------
# 6. Scatter: Activo vs Ingreso Total
# ------------------------------------------------------------------
def fig_scatter_activo_ingreso(df: pd.DataFrame, max_puntos: int = 3000) -> go.Figure:
    if df.empty:
        return _figura_vacia()

    sub = df[(df["Activo"] > 0) & (df["Ingreso_Total"] > 0)]
    if sub.empty:
        return _figura_vacia()
    if len(sub) > max_puntos:
        sub = sub.sample(max_puntos, random_state=42)  # muestreo para mantener la app fluida

    orden = _orden_presente(sub)
    fig = px.scatter(
        sub, x="Activo", y="Ingreso_Total", color="Tamano", category_orders={"Tamano": orden},
        color_discrete_map=COLOR_TAMANO, log_x=True, log_y=True,
        hover_data={"Nombre": True, "Provincia": True, "Sector": True},
        title="Relación Activo vs. Ingreso Total por Empresa",
    )
    fig.update_traces(marker=dict(size=6, opacity=0.6))
    fig.update_layout(template=PLANTILLA, font_family=FUENTE, height=460,
                       xaxis_title="Activo (USD, escala log)", yaxis_title="Ingreso Total (USD, escala log)")
    return fig


# ------------------------------------------------------------------
# 7. Top N (barras horizontales)
# ------------------------------------------------------------------
def fig_top_n(df: pd.DataFrame, dimension: str = "Sector", metrica: str = "Ingreso_Total", n: int = 10) -> go.Figure:
    if df.empty:
        return _figura_vacia()

    agg = df.groupby(dimension, as_index=False)[metrica].sum()
    agg = agg.sort_values(metrica, ascending=False).head(n).sort_values(metrica)

    etiquetas_metrica = {
        "Ingreso_Total": "Ingreso Total (USD)", "Activo": "Activo (USD)",
        "Utilidad_Neta": "Utilidad Neta (USD)", "Cant_Empleados": "N° de Empleados",
    }
    fig = px.bar(
        agg, x=metrica, y=dimension, orientation="h",
        title=f"Top {n} {dimension.replace('_', ' ')} por {etiquetas_metrica.get(metrica, metrica)}",
        color_discrete_sequence=["#3498db"],
    )
    fig.update_traces(marker_color="#3498db")
    fig.update_layout(template=PLANTILLA, font_family=FUENTE, height=420,
                       xaxis_title=etiquetas_metrica.get(metrica, metrica), yaxis_title="")
    return fig


# ------------------------------------------------------------------
# 8. Dona: composicion por Tipo de Compañía / Sector
# ------------------------------------------------------------------
def fig_dona_composicion(df: pd.DataFrame, dimension: str = "Tipo_Compania") -> go.Figure:
    if df.empty:
        return _figura_vacia()

    agg = df.groupby(dimension, as_index=False)["Nombre"].nunique().rename(columns={"Nombre": "n_empresas"})
    agg = agg.sort_values("n_empresas", ascending=False)

    fig = px.pie(
        agg, names=dimension, values="n_empresas", hole=0.55,
        title=f"Composición de Empresas por {dimension.replace('_', ' ')}",
    )
    fig.update_traces(textinfo="percent+label", hovertemplate="%{label}<br>%{value} empresas (%{percent})<extra></extra>")
    fig.update_layout(template=PLANTILLA, font_family=FUENTE, height=420, showlegend=False)
    return fig
