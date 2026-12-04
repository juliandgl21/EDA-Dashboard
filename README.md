
# Análisis exploratorio de datos - Calidad del Aire en Colombia (Promedio Anual)

# Descripción del proyecto
Este proyecto presenta un dashboard interactivo desarrollado en Streamlit para comunicar los resultados del análisis exploratorio de datos (EDA) realizado sobre el conjunto de datos "Calidad del Aire en Colombia (Promedio Anual)", publicado por el IDEAM a través de la plataforma datos.gov.co. El conjunto de datos reúne información histórica proveniente de múltiples estaciones de monitoreo distribuidas en diferentes regiones del país e incluye variables relacionadas con contaminantes atmosféricos, ubicación geográfica y características de las estaciones.

La aplicación consulta la información directamente desde la API oficial de datos.gov.co, incorpora procesos de preparación de datos como eliminación de registros duplicados y normalización de nombres geográficos, y permite explorar diferentes variables mediante filtros interactivos de año y contaminante.

Aunque el dashboard permite analizar múltiples variables, los hallazgos principales de este proyecto se centran en la variable PM10 debido a su relevancia ambiental y a los resultados obtenidos durante el análisis exploratorio.

# Fuente de datos
La aplicación obtiene la información directamente desde la API oficial del conjunto de datos "Calidad del Aire en Colombia (Promedio Anual)" publicado por el IDEAM en datos.gov.co.

API utilizada:
https://www.datos.gov.co/api/v3/views/kekd-7v7h/query.csv?$limit=50000

El archivo CSV incluido en el repositorio se conserva únicamente como referencia y respaldo del proyecto.

# Captura de pantalla del dashboard funcionando
<img width="1896" height="985" alt="image" src="https://github.com/user-attachments/assets/9a01fdfa-961e-44ea-a7a8-e022caecf355" />

# Link directo al dashboard publicado en Streamlit Community Cloud
https://programaciont4.streamlit.app/

# Hallazgos principales del EDA
- Para la variable PM10, la mayoría de las mediciones se encuentra entre 0 y 100 ug/m3. Los registros que superan este valor representan una proporción menor del conjunto de datos y podrían estar asociados a eventos puntuales de contaminación o condiciones ambientales específicas, por lo que requieren un análisis más detallado.
- Para el tipo de estación Fija se observa un incremento leve hasta el año 2016 alcanzando el máximo valor y desde allí disminuye gradualmente, para el caso de la estación Indicativa no se observa una tendencia clara debido a que se observan diferentes regiones donde el promedio fluctua aumentando y/o disminuyendo con respecto al valor anterior, se resalta una caída considerable en el año 2017 y desde el año 2021 en adelante una disminución gradual.
- Los resultados muestran diferencias entre los promedios registrados por las estaciones fijas y las estaciones indicativas. Para PM10 se observaron valores promedio distintos entre ambos grupos y la validación estadística indica que esta diferencia difícilmente se explica únicamente por el azar. El análisis identifica una diferencia observada, sin atribuir una causa específica a dicha variación.
- Antes del análisis fueron eliminados 13.938 registros duplicados y se normalizaron los nombres de los departamentos para garantizar una representación consistente de la información territorial y evitar sesgos en las métricas y visualizaciones.

# Instrucciones de instalación y ejecución local
- Clonar el repositorio: git clone https://github.com/juliandgl21/eda-dashboard.git
- Ingresar al directorio del proyecto: cd eda-dashboard
- Instalar las dependencias: pip install -r requirements.txt
- Verificar que los archivos del proyecto estén disponibles:
    - Calidad_del_Aire_en_Colombia_Promedio_Anual.csv
    - README.md
    - app.py
    - requirements.txt
- Ejecutar la aplicación: streamlit run app.py
- Abrir el navegador en: http://localhost:8501
Nota: La aplicación requiere conexión a internet debido a que consulta los datos directamente desde la API pública de datos.gov.co cada vez que se ejecuta.

# Repositorio GitHub:
https://github.com/juliandgl21/eda-dashboard

Julián David García Lopera

Curso: Programación para el análisis de datos

Universidad Nacional Abierta y a Distancia

30/11/26
