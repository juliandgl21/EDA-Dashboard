
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import numpy as np

st.set_page_config(page_title="EDA Dashboard", layout="wide")
#Título descriptivo del análisis
st.title("Análisis exploratorio de datos")
#Títuto del dataset elegido en Tarea 3
st.title("Calidad del Aire en Colombia (Promedio Anual)")



# Carga de datos
url = "https://www.datos.gov.co/api/v3/views/kekd-7v7h/query.csv?$limit=50000"
df = pd.read_csv(url)
df = df.drop(columns=[":id", ":version", ":created_at", ":updated_at"])



# Sidebar - Filtros
# Variable categórica (st.selectbox o st.multiselect)
with st.sidebar:
    st.header('Variable')
    categoria = st.selectbox('variable:',
                             df['variable'].unique())

# Variable numérica (st.slider)    
with st.sidebar: 
    st.header("Año")
    categoria1 = st.slider("Año",
                           df["a_o"].min(),
                           df["a_o"].max(),
                           (df["a_o"].min(),df["a_o"].max()))
    df_filtrado = df[
        (df['variable'] == categoria) &
        (df["a_o"] >= categoria1[0]) &
        (df["a_o"] <= categoria1[1])
    ]



#Sección "Exploración de datos"
st.header("Exploración de datos")
#Tabla filtrable (st.dataframe)
tabla = st.dataframe(
    df_filtrado,
    key="data",
    on_select="rerun",
    selection_mode=["multi-row", "multi-column", "multi-cell"],
)
# Métricas clave (st.metric) - "promedio"
st.subheader("Métricas clave para el promedio")
col1, col2, col3 = st.columns(3)
col1.metric('Conteo de registros', len(df_filtrado))
col2.metric('Media', round(df_filtrado["promedio"].mean(),2))
col3.metric("Desviación estándar", round(df_filtrado["promedio"].std(),2))



#Sección "Visualizaciones"
st.header("Visualizaciones")
st.subheader("Histograma")
fig, ax = plt.subplots()
sns.histplot(df_filtrado['promedio'], ax=ax)
st.pyplot(fig)

st.subheader("Tendencia temporal de la variable promedio para cada tipo de estación")
fig, ax = plt.subplots()
sns.lineplot(df_filtrado,
             y="promedio",
             x="a_o",
             hue="tipo_de_estaci_n")
st.pyplot(fig)

st.subheader("Distribución del promedio por tipo de estación")
fig, ax = plt.subplots()
sns.violinplot(df_filtrado,
               x="tipo_de_estaci_n",
               y="promedio")
st.pyplot(fig)

#Sección "Validación estadística"
st.header("Validación estadística")
Grupo_1 = df_filtrado[df_filtrado["tipo_de_estaci_n"] == "Fija"]
Grupo_1 = np.array(Grupo_1["promedio"])
Grupo_2 = df_filtrado[df_filtrado["tipo_de_estaci_n"] == "Indicativa"]
Grupo_2 = np.array(Grupo_2["promedio"])

t_stat, p_value = stats.ttest_ind(Grupo_1, Grupo_2)

if p_value < 0.05:
    st.markdown("""Los resultados indican que las mediciones registradas 
    por las estaciones fijas y las estaciones indicativas presentan diferencias 
    que difícilmente se deben al azar. Esto sugiere que el tipo de estación puede 
    influir en los valores observados de calidad del aire.""")
else:
    st.markdown("""Los resultados indican que las mediciones registradas 
    por las estaciones fijas y las estaciones indicativas no presentan diferencias 
    considerables. Esto sugiere que el tipo de estación no necesariamente puede 
    influir en los valores observados de calidad del aire.""")



#Sección "Hallazgos o Acerca del análisis"
st.header("Hallazgos")
st.subheader("¿Qué analicé?")
st.markdown("""Se analizó el conjunto de datos de Calidad del Aire en Colombia (Promedio Anual), publicado por el IDEAM, el cual reúne información histórica de múltiples estaciones de monitoreo distribuidas en diferentes regiones del país. El análisis se centró en el contaminante PM10, un tipo de material particulado presente en el aire que puede afectar la salud de la población cuando se encuentra en concentraciones elevadas.""")
st.subheader("¿Qué encontré?")
st.markdown("""La mayor parte de las mediciones registradas se concentra en niveles bajos y moderados de PM10. Sin embargo, también se identificaron algunos registros considerablemente más altos que el resto de los datos. Además, al comparar los resultados por tipo de estación, se observó que las estaciones fijas presentan un comportamiento relativamente estable a lo largo de los años, mientras que las estaciones indicativas muestran mayores variaciones entre periodos.""")
st.subheader("¿Qué significa?")
st.markdown("""Las diferencias observadas entre estaciones muestran que la calidad del aire no se comporta de la misma manera en todas las regiones y entornos monitoreados. Algunos sectores presentan concentraciones más elevadas de material particulado, lo que podría estar asociado con condiciones locales como el tránsito vehicular, actividades industriales o factores ambientales. Esta información permite identificar zonas que pueden requerir mayor vigilancia y seguimiento por parte de las autoridades ambientales.""")
st.subheader("¿Qué se recomendaría?")
st.markdown("""Se recomienda fortalecer el monitoreo en los lugares y periodos donde se observan las mayores concentraciones de PM10, priorizando acciones preventivas y de control de la contaminación. Asimismo, sería conveniente complementar el análisis con información sobre tráfico, actividad industrial y condiciones climáticas para comprender mejor las posibles causas de los cambios observados y apoyar la toma de decisiones orientadas a proteger la calidad del aire y la salud de la población.""")
