# Dashboard — Ranking Empresarial de Ecuador (2010-2016)

Primer borrador funcional del dashboard interactivo construido con **Plotly + Dash**,
siguiendo el diseño definido en el Informe de Diseño (Entregable 1).

**Integrantes:** Ana Guamán, Rubén Jiménez, Steven Neira

---

## 1. Cómo ejecutarlo

```bash
pip install -r requirements.txt
python app.py
```

Luego abrir en el navegador: **http://127.0.0.1:8050**

---

## 2. ⚠️ Nota importante sobre los datos (leer antes de presentar)

Este borrador usa un **dataset de muestra (sintético)** generado por
`generate_sample_data.py`, **no** el `dataset_limpio.xlsx` real de 387,045 filas
que exporta el notebook de EDA del Entregable 1.

El dataset de muestra:
- Tiene **exactamente las mismas 16 columnas, nombres y tipos** que el dataset real.
- Respeta las proporciones documentadas en el Informe 1 (predominio de microempresas,
  concentración en Costa/Sierra, etc.) y aproxima las correlaciones del EDA
  (Activo–Patrimonio ≈ 0.89, Ingreso–Utilidad Neta ≈ 0.81, Empleados vs.
  variables financieras ≈ 0.5–0.6).

**Para usar los datos reales:** reemplacen el archivo `data/dataset_limpio.xlsx`
por el archivo real exportado por el notebook. No hay que tocar ninguna otra
parte del código — `data_loader.py` lee el archivo por nombre de columna, así
que el dashboard funcionará igual con los datos reales.

```bash
# Ejemplo: copiar el dataset real generado por el notebook
cp /ruta/al/dataset_limpio_real.xlsx data/dataset_limpio.xlsx
```

Si el dataset real es muy grande (387K filas) y el dashboard se siente lento,
considerar:
- Subir un muestreo aleatorio para desarrollo (`df.sample(50000)`).
- Activar cache de Dash (`flask-caching`) sobre `filter_dataframe`.

---

## 3. Estructura del proyecto

```
.
├── app.py                       # Entry point: crea la app, carga datos, registra callbacks
├── layout.py                    # Ensamblado visual (header, filtros, KPIs, pestañas)
├── callbacks.py                 # Toda la interactividad / filtrado cruzado
├── generate_sample_data.py      # Generador del dataset de muestra (no es parte del dashboard)
├── requirements.txt
├── data/
│   ├── data_loader.py           # Carga, tipado, filtrado y cálculo de KPIs
│   ├── dataset_limpio.xlsx      # Datos (sample -> reemplazar por el real)
│   └── ecuador_provincias.geojson
├── components/
│   ├── filters.py                # Barra de filtros persistente
│   ├── kpis.py                    # Tarjetas de indicadores clave
│   └── charts.py                  # Las 8 figuras de Plotly
└── assets/
    └── style.css                  # Estilos (Dash lo carga automáticamente)
```

---

## 4. Qué se implementó (cobertura vs. Informe de Diseño)

| Elemento del Informe 1 | Estado |
|---|---|
| Línea temporal (evolución Ingreso/Activo/Utilidad) | ✅ |
| Treemap (participación por tamaño) | ✅ |
| Mapa coroplético por provincia | ✅ (con selector: empresas / empleados / ingreso) |
| Boxplot Ingreso Total por Tamaño | ✅ |
| Heatmap de correlación financiera | ✅ |
| Scatter Activo vs Ingreso Total | ✅ |
| Top N (barras horizontales) | ✅ (Sector y Provincia) |
| Dona de composición | ✅ (Tipo de Compañía y Sector) |
| Filtro: rango de años | ✅ |
| Filtro: región | ✅ |
| Filtro: provincia / ciudad (drill-down dependiente) | ✅ |
| Filtro: tamaño de empresa | ✅ |
| Filtro: buscador por nombre | ✅ |
| Filtro: rango de Ingreso Total | ✅ |
| Botón "Limpiar filtros" | ✅ |
| Filtrado cruzado (todos los filtros combinables) | ✅ |
| KPIs agregados | ✅ |
| Paleta de colores consistente por Tamaño | ✅ |

**Pendiente para la versión final (no incluido en este borrador):**
- Conectar el dataset real (387,045 filas) en lugar del de muestra.
- Exportación de datos filtrados (botón de descarga CSV/Excel).
- Tooltips más ricos / drill-down en el mapa hacia cantón.
- Ajuste fino de colores/tipografía definitiva (Arial/Roboto/Open Sans — pendiente de decisión final según el Informe).
- Despliegue en la nube (Render / Railway / PythonAnywhere) para obtener un enlace público.

Esto cubre aproximadamente el **50-75%** del producto final solicitado para esta entrega.

---

## 5. Cómo está organizada la interactividad

- **Un solo callback principal** (`callbacks.py::actualizar_dashboard`) recibe
  todos los filtros activos, filtra el DataFrame **una sola vez** y recalcula
  las 10 figuras + los KPIs. Esto evita filtrar el dataset repetidamente por
  cada gráfico.
- **Dos callbacks de dropdowns dependientes** implementan el drill-down
  geográfico: Provincia depende de la Región elegida, y Ciudad depende de la
  Provincia elegida.
- **Un callback del botón "Limpiar filtros"** restablece todos los controles
  a su estado por defecto.

---

## 6. Próximos pasos sugeridos antes de la presentación final

1. Reemplazar `data/dataset_limpio.xlsx` por el dataset real.
2. Revisar que los rangos de los sliders (`get_filter_bounds`) tengan sentido
   con los valores reales (actualmente usan el percentil 99 para evitar que
   un solo outlier extremo "aplaste" el slider).
3. Decidir tipografía definitiva y aplicarla en `assets/style.css`.
4. Si se desea un enlace público, desplegar en un servicio gratuito como
   Render.com o Railway.app (ambos soportan apps Dash/Flask sin costo para
   un proyecto académico).
