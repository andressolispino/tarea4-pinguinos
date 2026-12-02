"""Dashboard de ejemplo para la Tarea 4: pingüinos del archipiélago Palmer.

Estructura (según la guía de la Tarea 4):
  1. Título
  2. Sidebar con filtros (categórico + numérico)
  3. Exploración de datos (métricas y tabla filtrable)
  4. Visualizaciones (gráficos de la Tarea 3, reactivos a los filtros)
  5. Validación estadística (prueba t y chi-cuadrado en lenguaje claro)
  6. Hallazgos (narrativa para audiencia no técnica)
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st
from scipy import stats

# ---------------------------------------------------------------------------
# Configuración general
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Pingüinos de Palmer · Dashboard", layout="wide")

RUTA_DATOS = Path(__file__).parent / "penguins.csv"
COLORES = {"Adelie": "#F28D01", "Chinstrap": "#6950AC", "Gentoo": "#00A8B5"}
COLORES_SEXO = {"Hembra": "#7A8792", "Macho": "#0D6DA7"}
ETIQUETAS = {
    "species": "Especie",
    "island": "Isla",
    "bill_length_mm": "Largo del pico (mm)",
    "bill_depth_mm": "Profundidad del pico (mm)",
    "flipper_length_mm": "Largo de la aleta (mm)",
    "body_mass_g": "Masa corporal (g)",
    "sex": "Sexo",
    "year": "Año",
}


@st.cache_data
def cargar_datos() -> pd.DataFrame:
    """Lee el CSV, elimina los 11 registros incompletos y traduce el sexo."""
    datos = pd.read_csv(RUTA_DATOS).dropna()
    datos["sex"] = datos["sex"].map({"male": "Macho", "female": "Hembra"})
    datos["year"] = datos["year"].astype(int)
    return datos


def miles(valor):
    """Formatea un número con punto de miles: 4207 -> '4.207'."""
    return f"{valor:,.0f}".replace(",", ".")


def dar_formato(ax, titulo, eje_x, eje_y):
    """Aplica el mismo estilo a todos los gráficos."""
    ax.set_title(titulo, fontsize=12, loc="left")
    ax.set_xlabel(eje_x)
    ax.set_ylabel(eje_y)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.3)


df = cargar_datos()

# ---------------------------------------------------------------------------
# 2. Sidebar con filtros
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("Filtros")
    especies = st.multiselect(
        "Especie", options=sorted(df["species"].unique()), default=sorted(df["species"].unique())
    )
    isla = st.selectbox("Isla", options=["Todas"] + sorted(df["island"].unique()))
    masa_min, masa_max = int(df["body_mass_g"].min()), int(df["body_mass_g"].max())
    rango_masa = st.slider(
        "Masa corporal (g)", min_value=masa_min, max_value=masa_max, value=(masa_min, masa_max), step=50
    )
    st.divider()
    st.caption(
        "Datos: Horst, Hill y Gorman (2020), paquete *palmerpenguins*. "
        "Registros de Palmer Station LTER, Antártida, 2007-2009."
    )

filtro = df["species"].isin(especies) & df["body_mass_g"].between(*rango_masa)
if isla != "Todas":
    filtro &= df["island"] == isla
dff = df[filtro]

# ---------------------------------------------------------------------------
# 1. Título
# ---------------------------------------------------------------------------
st.title("Características morfológicas de los pingüinos del archipiélago Palmer")
st.caption(
    f"Mostrando {len(dff)} de {len(df)} pingüinos · Especies: {', '.join(especies) or 'ninguna'} · "
    f"Isla: {isla} · Masa: {miles(rango_masa[0])} a {miles(rango_masa[1])} g"
)

if dff.empty:
    st.warning("No hay registros con los filtros seleccionados. Amplíe el rango de masa o elija más especies.")
    st.stop()

# ---------------------------------------------------------------------------
# 3a. Métricas clave (se muestran arriba para que siempre estén visibles)
# ---------------------------------------------------------------------------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Registros", f"{len(dff)}")
c2.metric(
    "Masa corporal media",
    f"{miles(dff['body_mass_g'].mean())} g",
    delta=(
        f"{'+' if dff['body_mass_g'].mean() >= df['body_mass_g'].mean() else '-'}"
        f"{miles(abs(dff['body_mass_g'].mean() - df['body_mass_g'].mean()))} g frente al total"
        if len(dff) < len(df)
        else None
    ),
    delta_color="off",
)
c3.metric("Desviación estándar de la masa", f"{miles(dff['body_mass_g'].std())} g" if len(dff) > 1 else "—")
c4.metric("Largo medio de la aleta", f"{dff['flipper_length_mm'].mean():.1f} mm".replace(".", ","))

tab_exp, tab_vis, tab_val, tab_hal = st.tabs(
    ["Exploración de datos", "Visualizaciones", "Validación estadística", "Hallazgos"]
)

# ---------------------------------------------------------------------------
# 3b. Exploración de datos
# ---------------------------------------------------------------------------
with tab_exp:
    st.subheader("Tabla de datos filtrados")
    st.dataframe(dff.rename(columns=ETIQUETAS), width="stretch", hide_index=True, height=300)

    st.subheader("Resumen por especie")
    resumen = (
        dff.groupby("species")
        .agg(
            registros=("body_mass_g", "size"),
            masa_media_g=("body_mass_g", "mean"),
            masa_desv_g=("body_mass_g", "std"),
            aleta_media_mm=("flipper_length_mm", "mean"),
        )
        .round(1)
        .rename_axis("Especie")
        .rename(
            columns={
                "registros": "Registros",
                "masa_media_g": "Masa media (g)",
                "masa_desv_g": "Desv. estándar (g)",
                "aleta_media_mm": "Aleta media (mm)",
            }
        )
    )
    st.dataframe(resumen, width="stretch")

# ---------------------------------------------------------------------------
# 4. Visualizaciones (gráficos de la Tarea 3, actualizados con los filtros)
# ---------------------------------------------------------------------------
with tab_vis:
    col_a, col_b = st.columns(2)

    with col_a:
        fig, ax = plt.subplots(figsize=(6, 4))
        conteo = dff["species"].value_counts()
        ax.bar(conteo.index, conteo.values, color=[COLORES[e] for e in conteo.index])
        dar_formato(ax, "Número de pingüinos por especie", "Especie", "Número de pingüinos")
        st.pyplot(fig)
        st.caption("Cada barra es la cantidad de pingüinos de una especie con los filtros actuales.")

    with col_b:
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.boxplot(data=dff, x="species", y="body_mass_g", hue="sex", palette=COLORES_SEXO, ax=ax)
        dar_formato(ax, "Distribución de la masa corporal por especie y sexo", "Especie", "Masa corporal (g)")
        ax.legend(title="Sexo", frameon=False)
        st.pyplot(fig)
        st.caption("La línea central de cada caja es la mediana; la caja contiene la mitad central de los datos.")

    col_c, col_d = st.columns(2)

    with col_c:
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.scatterplot(
            data=dff, x="flipper_length_mm", y="body_mass_g", hue="species", palette=COLORES, ax=ax
        )
        dar_formato(ax, "Relación entre largo de la aleta y masa corporal", "Largo de la aleta (mm)", "Masa corporal (g)")
        ax.legend(title="Especie", frameon=False)
        st.pyplot(fig)
        st.caption("Cada punto es un pingüino. Si los puntos suben hacia la derecha, ambas medidas crecen juntas.")

    with col_d:
        fig, ax = plt.subplots(figsize=(6, 4))
        promedio_anual = dff.groupby(["year", "species"], as_index=False)["body_mass_g"].mean()
        sns.lineplot(
            data=promedio_anual, x="year", y="body_mass_g", hue="species", palette=COLORES, marker="o", ax=ax
        )
        dar_formato(ax, "Masa corporal promedio por año y especie", "Año", "Masa corporal promedio (g)")
        ax.set_xticks(sorted(dff["year"].unique()))
        ax.legend(title="Especie", frameon=False)
        st.pyplot(fig)
        st.caption("Muestra si el peso promedio de cada especie cambió entre 2007 y 2009.")

# ---------------------------------------------------------------------------
# 5. Validación estadística
# ---------------------------------------------------------------------------
with tab_val:
    st.subheader("Comparación de la masa corporal entre machos y hembras (prueba t)")
    machos = dff.loc[dff["sex"] == "Macho", "body_mass_g"]
    hembras = dff.loc[dff["sex"] == "Hembra", "body_mass_g"]

    if len(machos) < 2 or len(hembras) < 2:
        st.info("Con los filtros actuales no hay suficientes machos y hembras para hacer la comparación.")
    else:
        t, p = stats.ttest_ind(machos, hembras)
        diferencia = machos.mean() - hembras.mean()
        if p < 0.05:
            st.success(
                f"Los machos pesan en promedio {miles(abs(diferencia))} g {'más' if diferencia > 0 else 'menos'} "
                "que las hembras. Esta diferencia es demasiado grande para ser casualidad."
            )
        else:
            st.info(
                "Con estos datos no podemos afirmar que machos y hembras tengan un peso distinto: "
                f"la diferencia observada ({miles(abs(diferencia))} g) podría deberse al azar."
            )
        with st.expander("Detalle técnico"):
            st.markdown(
                f"""
- **H0:** no hay diferencia en la masa corporal media entre machos y hembras.
- **H1:** sí hay diferencia.
- Machos: n = {len(machos)}, media = {machos.mean():.0f} g · Hembras: n = {len(hembras)}, media = {hembras.mean():.0f} g
- Prueba t para muestras independientes (`scipy.stats.ttest_ind`): t = {t:.2f}, p-value = {p:.2e}
- Con alpha = 0,05 **{'se rechaza' if p < 0.05 else 'no se rechaza'} H0**.
"""
            )

    st.subheader("Asociación entre especie e isla (chi-cuadrado)")
    tabla = pd.crosstab(dff["species"], dff["island"]).rename_axis(index="Especie", columns="Isla")
    if tabla.shape[0] < 2 or tabla.shape[1] < 2:
        st.info("Para esta prueba se necesitan al menos dos especies y dos islas en los datos filtrados.")
    else:
        chi2, p_chi, gl, _ = stats.chi2_contingency(tabla)
        if p_chi < 0.05:
            st.success(
                "Las especies no se reparten igual entre las islas: cada isla alberga una combinación distinta."
            )
        else:
            st.info("Con estos datos no se observa relación entre la especie y la isla.")
        with st.expander("Detalle técnico"):
            st.dataframe(tabla, width="stretch")
            st.markdown(f"Chi-cuadrado = {chi2:.1f}, grados de libertad = {gl}, p-value = {p_chi:.2e}")

# ---------------------------------------------------------------------------
# 6. Hallazgos (narrativa para audiencia no técnica, con el conjunto completo)
# ---------------------------------------------------------------------------
with tab_hal:
    st.caption(f"Los hallazgos se refieren al conjunto completo de datos ({len(df)} pingüinos), sin filtros.")
    texto, graficos = st.columns([3, 2])

    with texto:
        st.markdown(
            """
#### ¿Qué analicé?
Revisé las medidas de 333 pingüinos de tres especies (Adelie, Chinstrap y Gentoo) que viven en tres islas
del archipiélago Palmer, en la Antártida, registradas entre 2007 y 2009. De cada pingüino se midió el pico,
la aleta y el peso, y se anotó su sexo.

#### ¿Qué encontré?
- Los Gentoo son claramente los más grandes: pesan en promedio 5,1 kg, frente a cerca de 3,7 kg de las
  otras dos especies.
- En las tres especies los machos pesan más que las hembras, en promedio unos 680 gramos. Esta diferencia
  es demasiado grande para ser casualidad.
- Los pingüinos con aletas más largas tienden a pesar más.
- Cada isla alberga una combinación distinta de especies: los Gentoo solo se registraron en Biscoe y los
  Chinstrap solo en Dream.

#### ¿Qué significa?
Hablar del «peso promedio de un pingüino» de la zona, sin separar por especie y sexo, da una cifra
engañosa, porque mezcla grupos muy distintos. Además, las diferencias entre islas reflejan sobre todo qué
especies viven en cada una.

#### ¿Qué se recomendaría?
Hacer el seguimiento del peso por separado para cada especie y sexo, y usar el largo de la aleta como una
referencia rápida del tamaño cuando no sea posible pesar al animal. También conviene ampliar el registro a
más años para detectar cambios en el tiempo.
"""
        )

    with graficos:
        fig, ax = plt.subplots(figsize=(5, 3.4))
        peso = df.groupby("species")["body_mass_g"].mean().div(1000).sort_values()
        ax.barh(peso.index, peso.values, color=[COLORES[e] for e in peso.index])
        for i, v in enumerate(peso.values):
            ax.text(v + 0.05, i, f"{v:.1f} kg".replace(".", ","), va="center")
        dar_formato(ax, "Peso promedio de cada especie", "Peso promedio (kg)", "")
        ax.set_xlim(0, 6)
        ax.grid(False)
        st.pyplot(fig)

        fig, ax = plt.subplots(figsize=(5, 3.4))
        sexo = df.groupby(["species", "sex"], as_index=False)["body_mass_g"].mean()
        sexo["body_mass_g"] = sexo["body_mass_g"] / 1000
        sns.barplot(data=sexo, x="species", y="body_mass_g", hue="sex", palette=COLORES_SEXO, ax=ax)
        dar_formato(ax, "Peso promedio de hembras y machos", "", "Peso promedio (kg)")
        ax.legend(title="", frameon=False)
        st.pyplot(fig)

st.divider()
st.caption(
    "Ejemplo de referencia para la Tarea 4 · Programación para el análisis de datos · UNAD · "
    "PhD (C). Andrés Felipe Solis Pino · Diciembre de 2026"
)
plt.close("all")
