"""
layout.py
------------------------------------------------------------------
Estructura visual completa del dashboard. Organiza los 8 patrones
de grafica del Informe de Diseño en 4 pestañas tematicas para que
la navegacion sea clara:

    1. Resumen y Evolución   -> lineas temporales, dona, top N
    2. Geográfico            -> mapa coropletico, top N por provincia
    3. Análisis Financiero   -> boxplot, heatmap, scatter
    4. Composición           -> treemap, dona por sector

Los componentes interactivos reciben los `id` que luego usa
callbacks.py para registrar las actualizaciones.
"""

import dash_bootstrap_components as dbc
from dash import dcc, html

from components.filters import construir_barra_filtros
from components.kpis import construir_fila_kpis


def _tarjeta_grafico(grafico: dcc.Graph) -> dbc.Card:
    """Envuelve cada dcc.Graph en una tarjeta con sombra/borde para look consistente."""
    return dbc.Card(dbc.CardBody(grafico), className="grafico-card")


def construir_layout(df, bounds: dict, kpis_iniciales: dict) -> html.Div:
    return html.Div([
        # --- Encabezado ---
        dbc.NavbarSimple(
            brand="📊 Ranking Empresarial de Ecuador (2010-2016)",
            brand_style={"fontWeight": "700", "fontSize": "1.3rem"},
            color="#1a2540", dark=True, fluid=True, className="mb-3",
        ),

        dbc.Container([
            # --- Barra de filtros ---
            construir_barra_filtros(df, bounds),

            # --- KPIs (se recalculan en cada callback) ---
            html.Div(construir_fila_kpis(kpis_iniciales), id="kpi-container", className="mt-3"),

            # --- Pestañas con las visualizaciones ---
            dbc.Tabs([
                dbc.Tab(label="Resumen y Evolución", tab_id="tab-resumen", children=[
                    dbc.Row([
                        dbc.Col(_tarjeta_grafico(dcc.Graph(id="graph-evolucion")), md=12),
                    ], className="g-3 mt-3"),
                    dbc.Row([
                        dbc.Col(_tarjeta_grafico(dcc.Graph(id="graph-dona-tipo")), md=5),
                        dbc.Col(_tarjeta_grafico(dcc.Graph(id="graph-top-sector")), md=7),
                    ], className="g-3 mt-1"),
                ]),

                dbc.Tab(label="Geográfico", tab_id="tab-geografico", children=[
                    dbc.Row([
                        dbc.Col([
                            html.Label("Métrica del mapa", className="filtro-label mt-3"),
                            dcc.RadioItems(
                                id="filtro-mapa-metrica",
                                options=[
                                    {"label": " N° de empresas", "value": "n_empresas"},
                                    {"label": " N° de empleados", "value": "empleados"},
                                    {"label": " Ingreso Total", "value": "ingreso"},
                                ],
                                value="n_empresas", inline=True, className="filtro-checklist",
                            ),
                        ], md=12),
                    ]),
                    dbc.Row([
                        dbc.Col(_tarjeta_grafico(dcc.Graph(id="graph-mapa")), md=7),
                        dbc.Col(_tarjeta_grafico(dcc.Graph(id="graph-top-provincia")), md=5),
                    ], className="g-3 mt-1"),
                ]),

                dbc.Tab(label="Análisis Financiero", tab_id="tab-financiero", children=[
                    dbc.Row([
                        dbc.Col(_tarjeta_grafico(dcc.Graph(id="graph-boxplot")), md=6),
                        dbc.Col(_tarjeta_grafico(dcc.Graph(id="graph-heatmap")), md=6),
                    ], className="g-3 mt-3"),
                    dbc.Row([
                        dbc.Col(_tarjeta_grafico(dcc.Graph(id="graph-scatter")), md=12),
                    ], className="g-3 mt-1"),
                ]),

                dbc.Tab(label="Composición", tab_id="tab-composicion", children=[
                    dbc.Row([
                        dbc.Col(_tarjeta_grafico(dcc.Graph(id="graph-treemap")), md=7),
                        dbc.Col(_tarjeta_grafico(dcc.Graph(id="graph-dona-sector")), md=5),
                    ], className="g-3 mt-3"),
                ]),
            ], id="tabs-principales", active_tab="tab-resumen", className="mt-3"),

            html.Footer(
                "Dashboard - Análisis y visualización de grandes volúmenes de datos · "
                "Ana Guamán, Rubén Jiménez, Steven Neira",
                className="text-muted small text-center my-4",
            ),
        ], fluid=True),
    ])
