"""
kpis.py
------------------------------------------------------------------
Tarjetas de indicadores clave (KPIs) mostradas justo debajo de la
barra de filtros. Se recalculan en cada callback segun los filtros
activos.
"""

import dash_bootstrap_components as dbc
from dash import html


def _formato_compacto(valor: float) -> str:
    """Formatea numeros grandes como 1.2B / 345.6M / 12.3K para que las tarjetas sean legibles."""
    valor = float(valor)
    signo = "-" if valor < 0 else ""
    valor = abs(valor)
    if valor >= 1e9:
        return f"{signo}${valor / 1e9:,.2f}B"
    if valor >= 1e6:
        return f"{signo}${valor / 1e6:,.1f}M"
    if valor >= 1e3:
        return f"{signo}${valor / 1e3:,.1f}K"
    return f"{signo}${valor:,.0f}"


def _tarjeta_kpi(titulo: str, valor: str, color: str, icono: str) -> dbc.Card:
    return dbc.Card(
        dbc.CardBody([
            html.Div(icono, className="kpi-icono"),
            html.H4(valor, className="kpi-valor"),
            html.P(titulo, className="kpi-titulo"),
        ]),
        className="kpi-card",
        style={"borderLeft": f"4px solid {color}"},
    )


def construir_fila_kpis(kpis: dict) -> dbc.Row:
    """Construye la fila de 5 tarjetas KPI a partir del dict de data_loader.compute_kpis()."""
    tarjetas = [
        _tarjeta_kpi("Empresas", f"{kpis['n_empresas']:,}", "#3498db", "🏢"),
        _tarjeta_kpi("Ingreso Total", _formato_compacto(kpis["ingreso_total"]), "#2ecc71", "💰"),
        _tarjeta_kpi("Activo Total", _formato_compacto(kpis["activo_total"]), "#9b59b6", "🏦"),
        _tarjeta_kpi("Utilidad Neta", _formato_compacto(kpis["utilidad_neta_total"]), "#e74c3c", "📈"),
        _tarjeta_kpi("Empleados", f"{kpis['empleados_total']:,}", "#f39c12", "👥"),
    ]
    return dbc.Row([dbc.Col(t, md=True) for t in tarjetas], className="g-3 kpi-row")
