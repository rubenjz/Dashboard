"""
filters.py
------------------------------------------------------------------
Barra de filtros persistente que actua de forma global (filtrado
cruzado) sobre todas las visualizaciones del dashboard. Implementa
exactamente los filtros descritos en la seccion "Filtros para la
interaccion del usuario" del Informe de Diseño:

    - Rango de anios (slider 2010-2016)
    - Region (seleccion multiple)
    - Provincia / Ciudad (jerarquicos, dependientes de Region)
    - Tamano de empresa (checkbox multiple)
    - Buscador de empresa por nombre (texto libre)
    - Rango de Ingreso Total (range slider)
    - Boton "Limpiar filtros"
"""

import dash_bootstrap_components as dbc
from dash import dcc, html

from data.data_loader import ORDEN_TAMANO


def construir_barra_filtros(df, bounds: dict) -> dbc.Card:
    regiones = sorted(df["Region"].unique())
    tamanos_presentes = [t for t in ORDEN_TAMANO if t in set(df["Tamano"].unique())]

    return dbc.Card(
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    html.Label("Rango de años", className="filtro-label"),
                    dcc.RangeSlider(
                        id="filtro-anios",
                        min=bounds["anio_min"], max=bounds["anio_max"],
                        step=1, value=[bounds["anio_min"], bounds["anio_max"]],
                        marks={a: str(a) for a in range(bounds["anio_min"], bounds["anio_max"] + 1)},
                        tooltip={"placement": "bottom", "always_visible": False},
                    ),
                ], md=4),

                dbc.Col([
                    html.Label("Región", className="filtro-label"),
                    dcc.Dropdown(
                        id="filtro-region",
                        options=[{"label": r, "value": r} for r in regiones],
                        value=[], multi=True, placeholder="Todas las regiones",
                    ),
                ], md=2),

                dbc.Col([
                    html.Label("Provincia", className="filtro-label"),
                    dcc.Dropdown(id="filtro-provincia", options=[], value=[], multi=True,
                                 placeholder="Todas las provincias"),
                ], md=2),

                dbc.Col([
                    html.Label("Ciudad", className="filtro-label"),
                    dcc.Dropdown(id="filtro-ciudad", options=[], value=[], multi=True,
                                 placeholder="Todas las ciudades"),
                ], md=2),

                dbc.Col([
                    html.Label("Buscar empresa", className="filtro-label"),
                    dcc.Input(id="filtro-busqueda", type="text", placeholder="Nombre de la empresa...",
                              debounce=True, className="form-control"),
                ], md=2),
            ], className="g-3"),

            dbc.Row([
                dbc.Col([
                    html.Label("Tamaño de empresa", className="filtro-label"),
                    dcc.Checklist(
                        id="filtro-tamano",
                        options=[{"label": " " + t.title(), "value": t} for t in tamanos_presentes],
                        value=tamanos_presentes, inline=True, className="filtro-checklist",
                    ),
                ], md=5),

                dbc.Col([
                    html.Label("Rango de Ingreso Total (USD)", className="filtro-label"),
                    dcc.RangeSlider(
                        id="filtro-ingreso",
                        min=0, max=bounds["ingreso_max"], step=bounds["ingreso_max"] / 100,
                        value=[0, bounds["ingreso_max"]],
                        tooltip={"placement": "bottom", "always_visible": False},
                        marks=None,
                    ),
                ], md=5),

                dbc.Col([
                    html.Label("\u00A0", className="filtro-label"),  # espaciador para alinear el boton
                    dbc.Button("Limpiar filtros", id="btn-limpiar-filtros", color="secondary",
                               outline=True, className="w-100"),
                ], md=2),
            ], className="g-3 mt-2"),
        ]),
        className="filtros-card",
    )
