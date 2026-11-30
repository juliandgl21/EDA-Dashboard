
# Análisis exploratorio de datos - Calidad del Aire en Colombia (Promedio Anual)

# Descripción del proyecto
Este proyecto presenta un dashboard interactivo desarrollado en Streamlit para comunicar los resultados del análisis exploratorio de datos (EDA) realizado sobre el conjunto de datos "Calidad del Aire en Colombia (Promedio Anual)", publicado por el IDEAM a través de la plataforma datos.gov.co. El dataset reúne información histórica proveniente de múltiples estaciones de monitoreo distribuidas en diferentes regiones del país e incluye variables relacionadas con contaminantes atmosféricos, ubicación geográfica y características de las estaciones.

El análisis se centró en la variable PM10, un contaminante asociado principalmente al polvo, las emisiones vehiculares y algunas actividades industriales. Mediante técnicas de análisis exploratorio y visualización de datos se identificaron patrones de comportamiento, diferencias entre tipos de estaciones y tendencias temporales que permiten comprender mejor la evolución de la calidad del aire en Colombia.

# Captura de pantalla del dashboard funcionando
<img width="1917" height="1137" alt="image" src="https://github.com/user-attachments/assets/2a70dfd4-6068-41a4-a21a-73b67ea42bd4" />

# Link directo al dashboard publicado en Streamlit Community Cloud
https://programaciont4.streamlit.app/

# Hallazgos principales del EDA
- Para la variable PM10, la mayoría de las mediciones se encuentra entre 0 y 100 ug/m3. Los registros que superan este valor representan una proporción menor del conjunto de datos y podrían estar asociados a eventos puntuales de contaminación o condiciones ambientales específicas, por lo que requieren un análisis más detallado.
- Para el tipo de estación Fija se observa un incremento leve hasta el año 2016 alcanzando el máximo valor y desde allí disminuye gradualmente, para el caso de la estación Indicativa no se observa una tendencia clara debido a que se observan diferentes regiones donde el promedio fluctua aumentando y/o disminuyendo con respecto al valor anterior, se resalta una caída considerable en el año 2017 y desde el año 2021 en adelante una disminución gradual.
- Los resultados indican que las mediciones registradas por las estaciones fijas y las estaciones indicativas presentan diferencias que difícilmente se deben al azar. Esto sugiere que el tipo de estación puede influir en los valores observados de calidad del aire.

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

# Repositorio GitHub:
https://github.com/juliandgl21/eda-dashboard

Julián David García Lopera

Curso: Programación para el análisis de datos

Universidad Nacional Abierta y a Distancia

30/11/26
