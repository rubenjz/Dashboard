"""
generate_sample_data.py
------------------------------------------------------------------
Genera un dataset DE MUESTRA (sintetico) con el MISMO esquema de
columnas que el `dataset_limpio.xlsx` descrito en el Informe de
Diseno (Entregable 1) y producido por el notebook de EDA.

USO:
    Este script NO es parte del dashboard. Se ejecuta una sola vez
    para crear un archivo de datos de PRUEBA mientras no se cuenta
    con el dataset_limpio.xlsx real (387,045 filas) exportado por
    el notebook.

    Cuando tengan el archivo real, simplemente reemplacen
    `data/dataset_limpio.xlsx` por el archivo real exportado por el
    notebook. Como las columnas tienen el mismo nombre y tipo, el
    resto del dashboard (data_loader.py, charts.py, callbacks.py)
    funciona sin ningun cambio.

Las distribuciones, proporciones y correlaciones usadas aqui estan
basadas en los hallazgos reportados en el Informe 1 y el notebook:
    - Costa > Sierra > Oriente > Galapagos (en N de empresas)
    - Predominan microempresas y pequenas empresas
    - Correlacion Activo-Patrimonio ~ 0.89
    - Correlacion Ingreso_Total-Utilidad_Neta ~ 0.81
    - Correlacion Cant_Empleados vs variables financieras ~ 0.53-0.64
    - Las grandes empresas concentran ingresos, activos y el IR Causado
"""

import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)
N_ROWS = 12000  # tamano muestral reducido (vs 387,045 reales) para un dashboard agil
ANIOS = list(range(2010, 2017))

# ------------------------------------------------------------------
# 1. Catalogos geograficos y categoricos (coherentes con el geojson
#    de provincias usado en el mapa coropletico, assets/ecuador_provincias.geojson)
# ------------------------------------------------------------------
PROVINCIAS_POR_REGION = {
    "Costa": ["Esmeraldas", "Manabí", "Santo Domingo", "Los Ríos", "Guayas", "Santa Elena", "El Oro"],
    "Sierra": ["Carchi", "Imbabura", "Pichincha", "Cotopaxi", "Tungurahua", "Bolívar",
               "Chimborazo", "Cañar", "Azuay", "Loja"],
    "Oriente": ["Sucumbíos", "Napo", "Orellana", "Pastaza", "Morona Santiago", "Zamora Chinchipe"],
    "Galápagos": ["Galápagos"],
}

CIUDADES_POR_PROVINCIA = {
    "Esmeraldas": ["Esmeraldas", "Atacames"], "Manabí": ["Portoviejo", "Manta"],
    "Santo Domingo": ["Santo Domingo"], "Los Ríos": ["Babahoyo", "Quevedo"],
    "Guayas": ["Guayaquil", "Durán", "Milagro"], "Santa Elena": ["Santa Elena", "Salinas"],
    "El Oro": ["Machala", "Huaquillas"], "Carchi": ["Tulcán"], "Imbabura": ["Ibarra", "Otavalo"],
    "Pichincha": ["Quito", "Sangolquí"], "Cotopaxi": ["Latacunga"], "Tungurahua": ["Ambato"],
    "Bolívar": ["Guaranda"], "Chimborazo": ["Riobamba"], "Cañar": ["Azogues"],
    "Azuay": ["Cuenca"], "Loja": ["Loja"], "Sucumbíos": ["Nueva Loja"], "Napo": ["Tena"],
    "Orellana": ["Coca"], "Pastaza": ["Puyo"], "Morona Santiago": ["Macas"],
    "Zamora Chinchipe": ["Zamora"], "Galápagos": ["Puerto Ayora"],
}

REGION_W = {"Costa": 0.52, "Sierra": 0.40, "Oriente": 0.06, "Galápagos": 0.02}

TAMANOS = ["MICROEMPRESA", "PEQUEÑA", "MEDIANA", "GRANDE", "NO DEFINIDO"]
TAMANO_W = [0.53, 0.28, 0.12, 0.04, 0.03]

TIPOS_COMPANIA = ["Sociedad Anónima", "Compañía Limitada", "Empresa Unipersonal",
                   "Sucursal Extranjera", "Economía Mixta"]
TIPO_W = [0.40, 0.45, 0.08, 0.05, 0.02]

SECTORES = ["Comercio", "Manufactura", "Servicios", "Agricultura y Pesca", "Construcción",
            "Tecnología", "Finanzas y Seguros", "Turismo", "Transporte", "Petróleo y Minería"]
SECTOR_W = [0.22, 0.16, 0.18, 0.12, 0.09, 0.05, 0.06, 0.06, 0.04, 0.02]

NOMBRE_PREFIJOS = ["Comercial", "Industrias", "Grupo", "Corporación", "Distribuidora",
                    "Servicios", "Constructora", "Agro", "Inversiones", "Importadora"]
NOMBRE_SUFIJOS = ["del Pacífico", "Andina", "Ecuador", "S.A.", "Cía. Ltda.", "del Austro",
                   "Internacional", "& Asociados", "del Litoral", "Nacional"]

# Parametros (medias en log10 de USD) por categoria de tamano
MU_ACTIVO = {"MICROEMPRESA": 3.6, "PEQUEÑA": 4.8, "MEDIANA": 5.8, "GRANDE": 7.0, "NO DEFINIDO": 4.2}
MU_EMPLEADOS = {"MICROEMPRESA": 0.65, "PEQUEÑA": 1.0, "MEDIANA": 1.35, "GRANDE": 1.85, "NO DEFINIDO": 0.8}
MU_INGRESO = {"MICROEMPRESA": 3.9, "PEQUEÑA": 5.0, "MEDIANA": 6.0, "GRANDE": 7.2, "NO DEFINIDO": 4.4}
MARGEN_UTIL = {"MICROEMPRESA": (0.04, 0.35), "PEQUEÑA": (0.05, 0.28), "MEDIANA": (0.06, 0.18),
               "GRANDE": (0.08, 0.08), "NO DEFINIDO": (0.03, 0.40)}
TASA_EFECTIVA = {"MICROEMPRESA": (0.14, 0.14), "PEQUEÑA": (0.16, 0.12), "MEDIANA": (0.19, 0.08),
                  "GRANDE": (0.225, 0.035), "NO DEFINIDO": (0.15, 0.15)}


def generar_dataset(n=N_ROWS, anios=ANIOS, seed=42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    n_empresas = max(800, n // len(anios))

    empresas = []
    for i in range(n_empresas):
        region = rng.choice(list(REGION_W.keys()), p=list(REGION_W.values()))
        provincia = rng.choice(PROVINCIAS_POR_REGION[region])
        ciudad = rng.choice(CIUDADES_POR_PROVINCIA[provincia])
        tamano = rng.choice(TAMANOS, p=TAMANO_W)
        empresas.append({
            "Nombre": f"{rng.choice(NOMBRE_PREFIJOS)} {rng.choice(NOMBRE_SUFIJOS)} {i:04d}",
            "Tipo_Compania": rng.choice(TIPOS_COMPANIA, p=TIPO_W),
            "Region": region, "Provincia": provincia, "Ciudad": ciudad,
            "Tamano": tamano, "Sector": rng.choice(SECTORES, p=SECTOR_W),
            "size_index": rng.normal(0, 1),
        })
    df_emp = pd.DataFrame(empresas)

    filas = []
    for anio in anios:
        tmp = df_emp.copy()
        tmp["Anio"] = anio
        # leve crecimiento agregado año a año + ruido por empresa
        crecimiento = 1 + 0.045 * (anio - anios[0]) + rng.normal(0, 0.02, len(tmp))
        tmp["_crecimiento"] = crecimiento
        filas.append(tmp)
    df = pd.concat(filas, ignore_index=True)

    n = len(df)
    tamano_arr = df["Tamano"].values
    size_idx = df["size_index"].values
    crecimiento = df["_crecimiento"].values

    mu_act = np.array([MU_ACTIVO[t] for t in tamano_arr])
    mu_emp = np.array([MU_EMPLEADOS[t] for t in tamano_arr])
    mu_ing = np.array([MU_INGRESO[t] for t in tamano_arr])

    log_activo = mu_act + 0.75 * size_idx + rng.normal(0, 0.30, n)
    log_patrimonio = 0.85 * log_activo + rng.normal(0, 0.60, n) + 0.10
    log_ingreso = mu_ing + 0.72 * size_idx + rng.normal(0, 0.35, n)
    log_empleados = mu_emp + 0.38 * size_idx + rng.normal(0, 0.65, n)

    activo = (10 ** log_activo) * crecimiento
    patrimonio = (10 ** log_patrimonio) * crecimiento
    ingreso_total = (10 ** log_ingreso) * crecimiento
    cant_empleados = np.clip(np.round(10 ** log_empleados), 1, None).astype(int)

    margen_mu = np.array([MARGEN_UTIL[t][0] for t in tamano_arr])
    p_perdida = np.array([MARGEN_UTIL[t][1] for t in tamano_arr])
    es_perdida = rng.random(n) < p_perdida
    # margen positivo: lognormal con sigma alto -> rompe la correlacion con Ingreso_Total
    log_margen_pos = np.log(np.clip(margen_mu, 1e-3, None)) + rng.normal(0, 2.1, n)
    margen_pos = np.exp(log_margen_pos)
    margen_neg = -rng.uniform(0.01, 0.35, n)
    margen = np.where(es_perdida, margen_neg, margen_pos)
    utilidad_antes = ingreso_total * margen

    tasa_mu = np.array([TASA_EFECTIVA[t][0] for t in tamano_arr])
    tasa_sd = np.array([TASA_EFECTIVA[t][1] for t in tamano_arr])
    tasa_efectiva = np.clip(rng.normal(tasa_mu, tasa_sd), 0, 1)
    ir_causado = np.where(utilidad_antes > 0, utilidad_antes * tasa_efectiva, 0.0)

    ajuste_ejercicio = rng.normal(0, 0.01, n) * np.abs(utilidad_antes)
    utilidad_ejercicio = utilidad_antes - ir_causado - ajuste_ejercicio
    utilidad_neta = utilidad_ejercicio * rng.normal(0.985, 0.02, n)

    df["Cant_Empleados"] = cant_empleados
    df["Activo"] = np.round(activo, 2)
    df["Patrimonio"] = np.round(patrimonio, 2)
    df["Ingreso_Total"] = np.round(ingreso_total, 2)
    df["Utilidad_Antes_Impuestos"] = np.round(utilidad_antes, 2)
    df["Utilidad_Ejercicio"] = np.round(utilidad_ejercicio, 2)
    df["Utilidad_Neta"] = np.round(utilidad_neta, 2)
    df["IR_Causado"] = np.round(ir_causado, 2)

    columnas_finales = [
        "Anio", "Nombre", "Tipo_Compania", "Region", "Provincia", "Ciudad", "Tamano", "Sector",
        "Cant_Empleados", "Activo", "Patrimonio", "Ingreso_Total", "Utilidad_Antes_Impuestos",
        "Utilidad_Ejercicio", "Utilidad_Neta", "IR_Causado",
    ]
    return df[columnas_finales]


if __name__ == "__main__":
    df = generar_dataset()
    out_path = "data/dataset_limpio.xlsx"
    df.to_excel(out_path, index=False)
    print(f"Dataset de muestra generado: {df.shape[0]:,} filas x {df.shape[1]} columnas -> {out_path}")

    num_cols = ["Cant_Empleados", "Activo", "Patrimonio", "Ingreso_Total", "Utilidad_Neta"]
    df_log = df[num_cols][(df[num_cols] > 0).all(axis=1)].apply(lambda c: np.log1p(c))
    print("\nCorrelaciones (log) de verificación:")
    print(df_log.corr().round(2))
    print("\nDistribución por Tamano:")
    print(df["Tamano"].value_counts(normalize=True).round(3))
    print("\nDistribución por Region:")
    print(df["Region"].value_counts(normalize=True).round(3))
