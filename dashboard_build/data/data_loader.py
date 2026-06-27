"""
data_loader.py
------------------------------------------------------------------
Carga y prepara los datos para el dashboard "Ranking Empresarial de
Ecuador (2010-2016)".

Este modulo es el UNICO lugar donde se lee el archivo de datos desde
disco. El resto de la aplicacion (charts.py, callbacks.py) siempre
trabaja sobre el DataFrame ya cargado y filtrado.

Para usar el dataset REAL (el que exporta el notebook de EDA al
final del Entregable 1), basta reemplazar el archivo en
`data/dataset_limpio.xlsx` por el archivo real. Como las columnas
tienen el mismo nombre/tipo, no es necesario tocar ningun otro
archivo del proyecto.
"""

from pathlib import Path
import json

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "dataset_limpio.xlsx"
GEOJSON_PATH = BASE_DIR / "ecuador_provincias.geojson"

# Columnas esperadas (16 variables seleccionadas, ver Informe de Diseño - Entregable 1)
COLUMNAS_ESPERADAS = [
    "Anio", "Nombre", "Tipo_Compania", "Region", "Provincia", "Ciudad", "Tamano", "Sector",
    "Cant_Empleados", "Activo", "Patrimonio", "Ingreso_Total", "Utilidad_Antes_Impuestos",
    "Utilidad_Ejercicio", "Utilidad_Neta", "IR_Causado",
]

# Orden "natural" de la categoria Tamano, usado para ordenar ejes y leyendas
ORDEN_TAMANO = ["MICROEMPRESA", "PEQUEÑA", "MEDIANA", "GRANDE", "NO DEFINIDO"]

# Paleta categorica fija por Tamano (consistencia visual en todo el dashboard,
# ver seccion "Seleccion de paletas de colores" del Informe de Diseño)
COLOR_TAMANO = {
    "MICROEMPRESA": "#2ecc71",
    "PEQUEÑA": "#3498db",
    "MEDIANA": "#f39c12",
    "GRANDE": "#e74c3c",
    "NO DEFINIDO": "#95a5a6",
}


def load_data(path: Path = DATA_PATH) -> pd.DataFrame:
    """Lee el dataset limpio y aplica tipados/validaciones minimas.

    No vuelve a limpiar el dataset (eso ya se hizo en el notebook de
    EDA del Entregable 1) - solo garantiza los tipos correctos para
    que los componentes de Dash/Plotly funcionen sin sorpresas.
    """
    df = pd.read_excel(path)

    faltantes = [c for c in COLUMNAS_ESPERADAS if c not in df.columns]
    if faltantes:
        raise ValueError(
            f"El archivo {path.name} no contiene las columnas esperadas: {faltantes}. "
            "Verifica que sea el dataset_limpio.xlsx exportado por el notebook de EDA."
        )

    df = df[COLUMNAS_ESPERADAS].copy()

    df["Anio"] = df["Anio"].astype(int)
    df["Tamano"] = df["Tamano"].astype(str).str.upper().str.strip()
    for col in ["Region", "Provincia", "Ciudad", "Tipo_Compania", "Sector", "Nombre"]:
        df[col] = df[col].astype(str).str.strip()

    num_cols = ["Cant_Empleados", "Activo", "Patrimonio", "Ingreso_Total",
                "Utilidad_Antes_Impuestos", "Utilidad_Ejercicio", "Utilidad_Neta", "IR_Causado"]
    for col in num_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    return df


def load_geojson(path: Path = GEOJSON_PATH) -> dict:
    """Carga el geojson de provincias usado en el mapa coropletico."""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_filter_bounds(df: pd.DataFrame) -> dict:
    """Calcula los rangos (min/max) usados para inicializar los sliders de filtros."""
    return {
        "anio_min": int(df["Anio"].min()),
        "anio_max": int(df["Anio"].max()),
        "ingreso_max": float(df["Ingreso_Total"].quantile(0.99)),  # p99 para que el slider sea usable
        "activo_max": float(df["Activo"].quantile(0.99)),
    }


def filter_dataframe(
    df: pd.DataFrame,
    anios: tuple[int, int] | None = None,
    regiones: list[str] | None = None,
    provincias: list[str] | None = None,
    ciudades: list[str] | None = None,
    tamanos: list[str] | None = None,
    busqueda_nombre: str | None = None,
    ingreso_rango: tuple[float, float] | None = None,
) -> pd.DataFrame:
    """Aplica todos los filtros de la barra superior sobre el DataFrame.

    Todos los filtros son combinables entre si (AND logico), tal como
    se especifica en la seccion "Filtros para la interaccion del
    usuario" del Informe de Diseño.
    """
    out = df

    if anios:
        out = out[(out["Anio"] >= anios[0]) & (out["Anio"] <= anios[1])]
    if regiones:
        out = out[out["Region"].isin(regiones)]
    if provincias:
        out = out[out["Provincia"].isin(provincias)]
    if ciudades:
        out = out[out["Ciudad"].isin(ciudades)]
    if tamanos:
        out = out[out["Tamano"].isin(tamanos)]
    if busqueda_nombre:
        out = out[out["Nombre"].str.contains(busqueda_nombre, case=False, na=False)]
    if ingreso_rango:
        out = out[(out["Ingreso_Total"] >= ingreso_rango[0]) & (out["Ingreso_Total"] <= ingreso_rango[1])]

    return out


def compute_kpis(df: pd.DataFrame) -> dict:
    """Calcula los KPIs principales mostrados en la franja superior del dashboard."""
    if df.empty:
        return {"n_empresas": 0, "ingreso_total": 0, "activo_total": 0,
                "utilidad_neta_total": 0, "empleados_total": 0}

    return {
        "n_empresas": df["Nombre"].nunique(),
        "ingreso_total": df["Ingreso_Total"].sum(),
        "activo_total": df["Activo"].sum(),
        "utilidad_neta_total": df["Utilidad_Neta"].sum(),
        "empleados_total": int(df["Cant_Empleados"].sum()),
    }
