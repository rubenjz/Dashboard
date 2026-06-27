"""
callbacks.py
------------------------------------------------------------------
Toda la interactividad del dashboard vive aqui:

    1. Callback principal: toma TODOS los filtros activos, filtra el
       DataFrame una sola vez y recalcula los KPIs + las 10 figuras.
    2. Callbacks de dropdowns dependientes: Provincia depende de la
       Region elegida, y Ciudad depende de la Provincia elegida
       (drill-down geografico, ver Informe de Diseño).
    3. Callback del boton "Limpiar filtros": restablece la vista por
       defecto.

Se centraliza el filtrado + recalculo de figuras en un solo callback
(en lugar de uno por grafico) para evitar filtrar el DataFrame 10
veces por cada interaccion del usuario.
"""

from dash import Input, Output, State, callback, ctx

from data.data_loader import filter_dataframe, compute_kpis
from components.kpis import construir_fila_kpis
from components import charts


def registrar_callbacks(app, df, geojson, bounds):

    # --------------------------------------------------------------
    # Dropdown dependiente: Provincia segun Region(es) seleccionada(s)
    # --------------------------------------------------------------
    @app.callback(
        Output("filtro-provincia", "options"),
        Output("filtro-provincia", "value"),
        Input("filtro-region", "value"),
        State("filtro-provincia", "value"),
    )
    def actualizar_provincias(regiones_sel, provincias_actuales):
        sub = df if not regiones_sel else df[df["Region"].isin(regiones_sel)]
        provincias_disponibles = sorted(sub["Provincia"].unique())
        opciones = [{"label": p, "value": p} for p in provincias_disponibles]
        # conservamos solo las selecciones previas que sigan siendo validas
        nuevo_valor = [p for p in (provincias_actuales or []) if p in provincias_disponibles]
        return opciones, nuevo_valor

    # --------------------------------------------------------------
    # Dropdown dependiente: Ciudad segun Provincia(s) seleccionada(s)
    # --------------------------------------------------------------
    @app.callback(
        Output("filtro-ciudad", "options"),
        Output("filtro-ciudad", "value"),
        Input("filtro-provincia", "value"),
        Input("filtro-region", "value"),
        State("filtro-ciudad", "value"),
    )
    def actualizar_ciudades(provincias_sel, regiones_sel, ciudades_actuales):
        sub = df
        if regiones_sel:
            sub = sub[sub["Region"].isin(regiones_sel)]
        if provincias_sel:
            sub = sub[sub["Provincia"].isin(provincias_sel)]
        ciudades_disponibles = sorted(sub["Ciudad"].unique())
        opciones = [{"label": c, "value": c} for c in ciudades_disponibles]
        nuevo_valor = [c for c in (ciudades_actuales or []) if c in ciudades_disponibles]
        return opciones, nuevo_valor

    # --------------------------------------------------------------
    # Boton "Limpiar filtros": restablece la vista por defecto
    # --------------------------------------------------------------
    @app.callback(
        Output("filtro-anios", "value"),
        Output("filtro-region", "value"),
        Output("filtro-tamano", "value"),
        Output("filtro-busqueda", "value"),
        Output("filtro-ingreso", "value"),
        Input("btn-limpiar-filtros", "n_clicks"),
        prevent_initial_call=True,
    )
    def limpiar_filtros(n_clicks):
        tamanos_disponibles = sorted(df["Tamano"].unique())
        return (
            [bounds["anio_min"], bounds["anio_max"]],  # anios
            [],                                         # region (vacio = todas)
            tamanos_disponibles,                         # tamano: todos marcados
            "",                                          # busqueda
            [0, bounds["ingreso_max"]],                   # ingreso
        )

    # --------------------------------------------------------------
    # Callback principal: filtra + recalcula KPIs y las 10 figuras
    # --------------------------------------------------------------
    @app.callback(
        Output("kpi-container", "children"),
        Output("graph-evolucion", "figure"),
        Output("graph-dona-tipo", "figure"),
        Output("graph-top-sector", "figure"),
        Output("graph-mapa", "figure"),
        Output("graph-top-provincia", "figure"),
        Output("graph-boxplot", "figure"),
        Output("graph-heatmap", "figure"),
        Output("graph-scatter", "figure"),
        Output("graph-treemap", "figure"),
        Output("graph-dona-sector", "figure"),
        Input("filtro-anios", "value"),
        Input("filtro-region", "value"),
        Input("filtro-provincia", "value"),
        Input("filtro-ciudad", "value"),
        Input("filtro-tamano", "value"),
        Input("filtro-busqueda", "value"),
        Input("filtro-ingreso", "value"),
        Input("filtro-mapa-metrica", "value"),
    )
    def actualizar_dashboard(anios, regiones, provincias, ciudades, tamanos,
                              busqueda, ingreso_rango, metrica_mapa):
        df_filtrado = filter_dataframe(
            df, anios=tuple(anios), regiones=regiones, provincias=provincias,
            ciudades=ciudades, tamanos=tamanos, busqueda_nombre=busqueda,
            ingreso_rango=tuple(ingreso_rango),
        )

        kpis = compute_kpis(df_filtrado)

        return (
            construir_fila_kpis(kpis),
            charts.fig_evolucion_temporal(df_filtrado),
            charts.fig_dona_composicion(df_filtrado, dimension="Tipo_Compania"),
            charts.fig_top_n(df_filtrado, dimension="Sector", metrica="Ingreso_Total", n=10),
            charts.fig_mapa_provincias(df_filtrado, geojson, metrica=metrica_mapa),
            charts.fig_top_n(df_filtrado, dimension="Provincia", metrica="Cant_Empleados", n=10),
            charts.fig_boxplot_ingreso_tamano(df_filtrado),
            charts.fig_heatmap_correlacion(df_filtrado),
            charts.fig_scatter_activo_ingreso(df_filtrado),
            charts.fig_participacion_tamano(df_filtrado),
            charts.fig_dona_composicion(df_filtrado, dimension="Sector"),
        )
