# Características morfológicas de los pingüinos del archipiélago Palmer

Dashboard interactivo en Streamlit · Ejemplo de referencia para la Tarea 4 del curso Programación para el análisis de datos (UNAD).

## Descripción

Este proyecto presenta, en un dashboard interactivo, los resultados de un análisis exploratorio de datos (EDA) sobre 333 pingüinos de tres especies (Adelie, Chinstrap y Gentoo) registrados entre 2007 y 2009 en tres islas del archipiélago Palmer, en la Antártida. Para cada pingüino se dispone de cuatro medidas corporales (largo y profundidad del pico, largo de la aleta y masa corporal), además de su especie, isla, sexo y año de registro.

El análisis busca identificar qué variables diferencian a los grupos de pingüinos y comunicar esos hallazgos a una audiencia no técnica. Se eligió este dataset porque es público, pequeño, limpio y combina variables categóricas, numéricas y temporales, lo que permite aplicar todas las etapas del EDA.

El dashboard permite filtrar por especie, isla y rango de masa corporal, y muestra métricas, una tabla de datos, cuatro gráficos, dos pruebas estadísticas explicadas en lenguaje claro y una sección de hallazgos.

## Captura del dashboard

![Captura del dashboard](captura_dashboard.png)

## Dashboard publicado

https://usuario-nombre-app.streamlit.app *(reemplazar por la URL que entrega Streamlit Community Cloud)*

## Hallazgos principales

1. Los Gentoo son la especie más grande: pesan en promedio 5,1 kg, frente a cerca de 3,7 kg de Adelie y Chinstrap.
2. En las tres especies los machos pesan más que las hembras (en promedio, 683 g más; prueba t, p < 0,001).
3. El largo de la aleta y la masa corporal están fuertemente asociados (r = 0,87).
4. La especie y la isla están asociadas (chi-cuadrado, p < 0,001): los Gentoo solo aparecen en Biscoe y los Chinstrap solo en Dream.

## Instalación y ejecución local

1. Instalar Python 3.10 o superior desde https://www.python.org (en Windows, marcar la opción *Add Python to PATH*).
2. Descargar o clonar este repositorio y abrir una terminal en la carpeta del proyecto.
3. Instalar las librerías:

   ```
   pip install -r requirements.txt
   ```

4. Ejecutar la aplicación:

   ```
   streamlit run app.py
   ```

5. Abrir en el navegador la dirección http://localhost:8501 (normalmente se abre sola).

## Estructura del repositorio

```
app.py                 Código del dashboard
penguins.csv           Datos (344 registros, 8 variables)
requirements.txt       Librerías necesarias
README.md              Este documento
captura_dashboard.png  Captura de pantalla
```

## Fuente de los datos

Horst, A. M., Hill, A. P., & Gorman, K. B. (2020). *palmerpenguins: Palmer Archipelago (Antarctica) penguin data* (R package version 0.1.0). https://doi.org/10.5281/zenodo.3960218

Gorman, K. B., Williams, T. D., & Fraser, W. R. (2014). Ecological sexual dimorphism and environmental variability within a community of Antarctic penguins (genus *Pygoscelis*). *PLoS ONE, 9*(3), e90081. https://doi.org/10.1371/journal.pone.0090081

## Autor

PhD (C). Andrés Felipe Solis Pino · Programación para el análisis de datos · Universidad Nacional Abierta y a Distancia (UNAD) · Diciembre de 2026
