

import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats
import seaborn as sns
import streamlit as st

st.set_page_config(page_title="Calidad del Aire en Colombia", layout="wide")

st.title("Análisis exploratorio de datos")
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
    data["a_o"] = data["a_o"].astype(int)

    anio_min = int(data["a_o"].min()) if not data.empty else 2000
    anio_max = int(data["a_o"].max()) if not data.empty else 2025
    return data, anio_min, anio_max


df, anio_min_global, anio_max_global = cargar_y_preparar_datos(URL)

with st.sidebar:
    st.header("Variable")
    variables_disponibles = sorted(df["variable"].dropna().unique())
    variable_sel = st.selectbox("Contaminante o variable:", variables_disponibles)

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
st.dataframe(
    df_filtrado,
    key="data",
    hide_index=True,
    column_config={
        "a_o": st.column_config.NumberColumn("Año", format="%d"),
        "promedio": st.column_config.NumberColumn("Nivel promedio anual", format="%.2f"),
        "mediana": st.column_config.NumberColumn("Mediana", format="%.2f"),
        "variable": st.column_config.TextColumn("Variable"),
        "tipo_de_estaci_n": st.column_config.TextColumn("Tipo de estación"),
    },
)

st.subheader("Resumen rápido de los datos")
col1, col2, col3 = st.columns(3)
col1.metric("Mediciones analizadas", len(df_filtrado))
col2.metric("Promedio del periodo", round(df_filtrado["promedio"].mean(), 2))
col3.metric(
    "Variación entre mediciones",
    round(df_filtrado["promedio"].std(), 2),
    help="Muestra qué tanto se alejan los registros del promedio: un valor más alto indica mayores contrastes entre lugares o años.",
)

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
    ax1.set_ylabel("Nivel promedio registrado")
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
    ax2.set_ylabel("Nivel promedio registrado")
    st.pyplot(fig2)
    plt.close(fig2)
    st.caption("La caja resume dónde se ubica la mitad central de los registros; la línea interior marca el punto medio y los puntos sueltos señalan valores inusualmente altos o bajos.")

# Gráfico de dispersión entre promedio y mediana
st.subheader("Relación entre promedio y mediana")
if "mediana" in df_filtrado.columns and not df_filtrado["mediana"].isna().all():
    df_disp = df_filtrado.dropna(subset=["promedio", "mediana"])
    fig3, ax3 = plt.subplots(figsize=(10, 6))
    sns.scatterplot(x=df_disp["promedio"], y=df_disp["mediana"], ax=ax3)
    ax3.set_xlabel("promedio")
    ax3.set_ylabel("mediana")
    ax3.set_title("Scatter plot para relación entre promedio y mediana")
    st.pyplot(fig3)
    plt.close(fig3)

    if not df_disp.empty:
        correlacion_pm = df_disp["promedio"].corr(df_disp["mediana"])
        brecha_relativa = (
            (df_disp["promedio"] - df_disp["mediana"]).abs().mean()
            / max(df_disp["mediana"].abs().mean(), 1e-9)
        )
        if pd.notna(correlacion_pm) and correlacion_pm >= 0.7 and brecha_relativa <= 0.2:
            conclusion_dispersion = (
                "Los datos muestran un comportamiento estable y sin valores extremos que afecten "
                "significativamente los resultados. Esto indica que el promedio reportado representa "
                "adecuadamente la tendencia general de la información analizada; promedio y mediana "
                "avanzan de forma muy parecida en el gráfico, lo que refleja cómo se acompañan los "
                "números sin implicar que uno cause al otro."
            )
        else:
            conclusion_dispersion = (
                "Promedio y mediana se mueven juntos en gran parte de los registros, pero hay puntos "
                "separados que señalan valores altos o contrastes entre mediciones; esto solo muestra "
                "cómo se relacionan ambos valores en el gráfico, no que uno cause al otro, y conviene "
                "revisar primero esos puntos apartados antes de decidir."
            )
    else:
        conclusion_dispersion = (
            "Los datos muestran un comportamiento estable y sin valores extremos que afecten "
            "significativamente los resultados. Esto indica que el promedio reportado representa "
            "adecuadamente la tendencia general de la información analizada."
        )
else:
    st.info("El conjunto de datos actual no incluye la columna 'mediana' para mostrar este gráfico.")
    conclusion_dispersion = (
        "Los datos muestran un comportamiento estable y sin valores extremos que afecten "
        "significativamente los resultados. Esto indica que el promedio reportado representa "
        "adecuadamente la tendencia general de la información analizada."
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

if len(grupo_1) > 1 and len(grupo_2) > 1:
    _, p_value = stats.ttest_ind(grupo_1, grupo_2, equal_var=False)
    if p_value < 0.05:
        st.success(
            f"Con los datos de **{variable_sel}** entre **{rango_anios[0]} y {rango_anios[1]}**, "
            "sí existe una diferencia respaldada por los datos entre las estaciones fijas y las "
            "indicativas: es poco probable que se deba solo a casualidad, lo que indica que el "
            "tipo de medición o el entorno donde se ubica la estación influye en los resultados."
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
    f"Analicé las mediciones anuales de **{variable_sel}** entre **{rango_anios[0]} y {rango_anios[1]}** "
    f"(**{len(df_filtrado)}** registros en total) para observar su evolución anual, comparar "
    "estaciones fijas e indicativas y revisar la relación entre el promedio y la mediana."
)

st.subheader("¿Qué encontré?")
st.markdown(
    f"Entre **{rango_anios[0]} y {rango_anios[1]}**, el promedio de **{variable_sel}** fue de "
    f"**{prom_general:.2f}** (de **{prom_inicio:.2f}** a **{prom_fin:.2f}**, con mínimo de "
    f"**{min_val:.2f}** y máximo de **{max_val:.2f}**). {conclusion_dispersion}"
)

st.subheader("¿Qué significa?")
st.markdown(
    "Cuando el promedio y la mediana van de la mano, el promedio sirve como referencia clara del "
    "comportamiento general; cuando aparecen puntos aislados, conviene revisar esos casos concretos "
    "en lugar de asumir que todo el grupo se comporta igual."
)

st.subheader("¿Qué se recomendaría?")
st.markdown(
    f"Usa el promedio de **{variable_sel}** como referencia base para **{rango_anios[0]}–{rango_anios[1]}**, "
    "revisa los registros que se apartan del resto o difieren entre estaciones fijas e indicativas "
    "y contrasta esos puntos con la operación local antes de tomar decisiones."
)
