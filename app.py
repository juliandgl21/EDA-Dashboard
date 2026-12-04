

import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats
import seaborn as sns
import streamlit as st
import unicodedata

st.set_page_config(page_title="Calidad del Aire en Colombia", layout="wide")

st.title("Análisis exploratorio de datos")
st.caption(
    "Fuente: IDEAM - Datos Abiertos Colombia (datos.gov.co)"
)
st.caption("Calidad del Aire en Colombia (Promedio Anual)")

URL = "https://www.datos.gov.co/api/v3/views/kekd-7v7h/query.csv?$limit=50000"
COLS_METADATOS = [":id", ":version", ":created_at", ":updated_at"]


@st.cache_data(ttl=3600)
def cargar_y_preparar_datos(url: str):
    data = pd.read_csv(url)
    cols_a_borrar = [c for c in COLS_METADATOS if c in data.columns]
    if cols_a_borrar:
        data = data.drop(columns=cols_a_borrar)

    data["a_o"] = pd.to_numeric(data["a_o"], errors="coerce")
    data["promedio"] = pd.to_numeric(data["promedio"], errors="coerce")
    if "mediana" in data.columns:
        data["mediana"] = pd.to_numeric(data["mediana"], errors="coerce")

    data = data.dropna(subset=["variable", "a_o", "promedio"])

    duplicados = data.duplicated().sum()

    data = data.drop_duplicates()

    # Normalizar nombres de departamentos
    if "nombre_del_departamento" in data.columns:
        data["nombre_del_departamento"] = (
            data["nombre_del_departamento"]
            .astype(str)
            .str.upper()
            .apply(
                lambda x: unicodedata.normalize("NFKD", x)
                .encode("ascii", errors="ignore")
                .decode("utf-8")
            )
        )

    data["a_o"] = data["a_o"].astype(int)

    anio_min = int(data["a_o"].min()) if not data.empty else 2000
    anio_max = int(data["a_o"].max()) if not data.empty else 2025
    return data, anio_min, anio_max, duplicados

df, anio_min_global, anio_max_global, duplicados = cargar_y_preparar_datos(URL)

st.sidebar.info(
        f"Se eliminaron {duplicados:,} registros duplicados identificados durante la preparación de datos."
    )

with st.sidebar:
    st.header("Variable")
    variables_disponibles = sorted(df["variable"].dropna().unique())
    indice_pm10 = variables_disponibles.index("PM10")
    variable_sel = st.selectbox("Contaminante o variable:", variables_disponibles, index=indice_pm10)

    unidad = df.loc[df["variable"] == variable_sel, "unidades"].dropna().unique()[0]

    st.header("Año")
    if anio_min_global < anio_max_global:
        rango_anios = st.slider(
            "Rango de años",
            min_value=anio_min_global,
            max_value=anio_max_global,
            value=(anio_min_global, anio_max_global),
            step=1,
        )
    else:
        rango_anios = (anio_min_global, anio_max_global)
        st.write(f"Año disponible: **{anio_min_global}**")

df_filtrado = df[
    (df["variable"] == variable_sel)
    & (df["a_o"] >= rango_anios[0])
    & (df["a_o"] <= rango_anios[1])
].copy()

if df_filtrado.empty:
    st.warning("No hay registros para la combinación de variable y rango de años seleccionada.")
    st.stop()

# 1. Exploración de datos
st.header("Exploración de datos")

tabla_mostrar = df_filtrado.rename(
    columns={
        "a_o": "Año",
        "estaci_n": "Estación",
        "tipo_de_estaci_n": "Tipo de estación",
        "promedio": f"Promedio ({unidad})",
        "mediana": f"Mediana ({unidad})",
        "autoridad_ambiental": "Autoridad ambiental",
        "nombre_del_departamento": "Departamento",
        "municipio": "Municipio"
    }
)

st.dataframe(tabla_mostrar, hide_index=True)

st.subheader("Resumen rápido de los datos")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Mediciones analizadas", len(df_filtrado))
col2.metric(
    "Promedio del periodo", 
    f"{df_filtrado['promedio'].mean():.2f} {unidad}"
    )
col3.metric(
    "Variabilidad observada",
    f"{df_filtrado['promedio'].std():.2f} {unidad}",
    help="Muestra qué tanto se alejan los registros del promedio: un valor más alto indica mayores contrastes entre lugares o años.",
)
col4.metric("Duplicados eliminados", f"{duplicados:,}")

# 2. Visualizaciones clave en lenguaje no técnico
st.header("Visualizaciones")
col_viz1, col_viz2 = st.columns(2)

with col_viz1:
    st.subheader("Cambios año a año")
    fig1, ax1 = plt.subplots(figsize=(6, 4))
    sns.lineplot(
        data=df_filtrado,
        x="a_o",
        y="promedio",
        hue="tipo_de_estaci_n",
        marker="o",
        ax=ax1,
    )
    ax1.set_title("Cómo ha cambiado el aire año a año por tipo de estación")
    ax1.set_xlabel("Año de medición")
    ax1.set_ylabel(f"Nivel promedio registrado ({unidad})")
    ax1.legend(title="Tipo de estación")
    st.pyplot(fig1)
    plt.close(fig1)
    st.caption("Permite ver si los niveles suben, bajan o se mantienen estables a lo largo de los años.")

with col_viz2:
    st.subheader("Comparación por tipo de estación")
    fig2, ax2 = plt.subplots(figsize=(6, 4))
    sns.boxplot(
        data=df_filtrado,
        x="tipo_de_estaci_n",
        y="promedio",
        ax=ax2,
    )
    ax2.set_title("Comparación de niveles y casos extremos según la estación")
    ax2.set_xlabel("Tipo de estación")
    ax2.set_ylabel(f"Nivel promedio registrado ({unidad})")
    st.pyplot(fig2)
    plt.close(fig2)
    st.caption("La caja resume dónde se ubica la mitad central de los registros; la línea interior marca el punto medio y los puntos sueltos señalan valores inusualmente altos o bajos.")

st.subheader("Comparación territorial")

top_regiones = (
    df_filtrado
    .dropna(subset=["nombre_del_departamento"])
    .groupby("nombre_del_departamento")["promedio"]
    .mean()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

fig3, ax3 = plt.subplots(figsize=(10,5))

sns.barplot(
    data=top_regiones,
    y="nombre_del_departamento",
    x="promedio",
    ax=ax3
)

ax3.set_ylabel("Departamento")

st.pyplot(fig3)
st.caption(
    "Permite identificar los territorios con mayores niveles promedio durante el período analizado."
)

top_departamento = top_regiones.iloc[0]["nombre_del_departamento"]
top_valor = top_regiones.iloc[0]["promedio"]

st.markdown(
    f"El departamento con el promedio más alto fue "
    f"**{top_departamento}**, con aproximadamente "
    f"**{top_valor:.2f} {unidad}**."
)

# 3. Validación estadística en lenguaje no técnico
st.header("Validación estadística")
st.write(
    "Para saber si los cambios entre tipos de estaciones reflejan una diferencia real o "
    "solo una coincidencia de los datos, revisamos qué tan probable es que ocurran por azar."
)

grupo_1 = (
    df_filtrado.loc[df_filtrado["tipo_de_estaci_n"] == "Fija", "promedio"]
    .dropna()
    .to_numpy()
)
grupo_2 = (
    df_filtrado.loc[df_filtrado["tipo_de_estaci_n"] == "Indicativa", "promedio"]
    .dropna()
    .to_numpy()
)

prom_fija = grupo_1.mean()
prom_ind = grupo_2.mean()

if len(grupo_1) > 1 and len(grupo_2) > 1:
    _, p_value = stats.ttest_ind(grupo_1, grupo_2, equal_var=False)
    if p_value < 0.05:
        st.success(
            f"Para {variable_sel}, las estaciones fijas registran un promedio de "
            f"{prom_fija:.2f} {unidad}, mientras que las estaciones indicativas "
            f"registran un promedio de {prom_ind:.2f} {unidad}. "
            "La diferencia observada entre ambos grupos es suficientemente consistente "
            "como para considerar que difícilmente se debe únicamente al azar."
        )
    else:
        st.info(
            f"Con los datos de **{variable_sel}** entre **{rango_anios[0]} y {rango_anios[1]}**, "
            "no se aprecia una diferencia clara y consistente entre las estaciones fijas y las "
            "indicativas; las variaciones observadas podrían responder a fluctuaciones habituales."
        )
else:
    st.warning(
        "En este rango de filtros no hay suficientes registros tanto en estaciones fijas como "
        "en indicativas para comparar ambos grupos con confiabilidad."
    )

# 4. Hallazgos en orden solicitado y lenguaje no técnico
st.header("Hallazgos")

prom_general = df_filtrado["promedio"].mean()
min_val = df_filtrado["promedio"].min()
max_val = df_filtrado["promedio"].max()
prom_inicio = df_filtrado[df_filtrado["a_o"] == rango_anios[0]]["promedio"].mean()
prom_fin = df_filtrado[df_filtrado["a_o"] == rango_anios[1]]["promedio"].mean()

st.subheader("¿Qué analicé?")
st.markdown(
    f"Analicé las mediciones anuales de {variable_sel} entre "
    f"{rango_anios[0]} y {rango_anios[1]}. Antes del análisis fueron eliminados "
    f"{duplicados:,} registros duplicados para evitar que los resultados estuvieran "
    "sesgados por observaciones repetidas."
)

st.subheader("¿Qué encontré?")
st.markdown(
    f"El promedio general fue de **{prom_general:.2f} {unidad}** y los valores "
    f"oscilaron entre **{min_val:.2f}** y **{max_val:.2f} {unidad}**. "
    f"Además, las estaciones fijas registraron un promedio de "
    f"**{prom_fija:.2f} {unidad}**, mientras que las indicativas registraron "
    f"**{prom_ind:.2f} {unidad}**. También se observaron diferencias entre departamentos."
)

st.subheader("¿Qué significa?")
st.markdown(
    "Los resultados muestran que los niveles observados no son iguales en todos "
    "los años, tipos de estación y territorios. Por ello, las decisiones de monitoreo "
    "ambiental deben considerar las características de cada región y no basarse "
    "únicamente en un valor general para todo el país."
)

st.subheader("¿Qué se recomendaría?")
st.markdown(
    "Se recomienda priorizar el seguimiento de las zonas con mayores niveles "
    "registrados, complementar el análisis con variables ambientales y realizar "
    "un monitoreo continuo que permita identificar cambios relevantes en el tiempo."
)
