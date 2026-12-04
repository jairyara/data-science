"""Prototipo académico Bike Sharing. Guía 6, pasos 06–21."""

# Paso 06: Crear app.py: importaciones, rutas y configuración
from pathlib import Path
from datetime import date
import json
import joblib
import numpy as np
import pandas as pd
import streamlit as st
RAIZ = Path(__file__).resolve().parent
OUT = RAIZ / "outputs"
st.set_page_config(page_title="Bike Sharing", layout="wide")

# Paso 07: Agregar una función para leer metadatos JSON
@st.cache_data
def leer_metadatos():
    with open(OUT / "clase_03_metadatos.json",
              encoding="utf-8") as f:
        reg = json.load(f)
    with open(OUT / "clase_04_metadatos.json",
              encoding="utf-8") as f:
        cla = json.load(f)
    return reg, cla

# Paso 08: Agregar la carga de los modelos entrenados
@st.cache_resource
def leer_modelos():
    regresor = joblib.load(
        OUT / "clase_03_modelo_regresion.joblib")
    clasificador = joblib.load(
        OUT / "clase_04_modelo_clasificacion.joblib")
    return regresor, clasificador

# Paso 09: Agregar la carga de CSV y reporte de evaluación
@st.cache_data
def leer_resultados():
    reg = pd.read_csv(OUT / "clase_05_metricas_regresion.csv")
    cla = pd.read_csv(OUT / "clase_05_metricas_clasificacion.csv")
    pred = pd.read_csv(OUT / "clase_05_predicciones_test.csv")
    with open(OUT / "clase_05_evaluacion.json",
              encoding="utf-8") as f:
        reporte = json.load(f)
    return reg, cla, pred, reporte

# Paso 10: Recuperar recursos y validar consistencia
try:
    meta_reg, meta_cla = leer_metadatos()
    modelo_reg, modelo_cla = leer_modelos()
    metricas_reg, metricas_cla, pred_test, reporte = leer_resultados()
except (OSError, ValueError, KeyError) as error:
    st.error(f"No se pueden cargar los archivos: {error}")
    st.stop()
predictores = meta_reg["predictores"]
if predictores != meta_cla["predictores"]:
    st.error("Los modelos tienen distintos predictores.")
    st.stop()
obligatorias = {"dteday", "hr", "real", "pred_reg",
                "real_alta", "pred_alta", "prob_alta"}
if not obligatorias.issubset(pred_test.columns):
    st.error("Faltan columnas de la evaluación de clase 5.")
    st.stop()

# Paso 11: Crear la cabecera y las dos pestañas
st.title("Bike Sharing | Evaluación y predicción")
st.caption("Prototipo académico - datos históricos 2011-2012")
tab_hist, tab_sim = st.tabs(
    ["Resultados de evaluación", "Simulador de demanda"])

# Paso 12: Mostrar las métricas de regresión
with tab_hist:
    st.subheader("Desempeño del regresor sobre test")
    fila_reg = metricas_reg.loc[
        metricas_reg["modelo"] == "Final"].iloc[0]
    c1, c2, c3 = st.columns(3)
    c1.metric("MAE (bicicletas)", f"{fila_reg['MAE']:.2f}")
    c2.metric("RMSE (bicicletas)", f"{fila_reg['RMSE']:.2f}")
    c3.metric("R²", f"{fila_reg['R2']:.3f}")

# Paso 13: Mostrar las métricas de clasificación
with tab_hist:
    st.subheader("Desempeño del clasificador sobre test")
    fila_cla = metricas_cla.loc[
        metricas_cla["modelo"] == "Final"].iloc[0]
    c1, c2, c3 = st.columns(3)
    c1.metric("Precision alta", f"{fila_cla['precision']:.1%}")
    c2.metric("Recall alta", f"{fila_cla['recall']:.1%}")
    c3.metric("F1 alta", f"{fila_cla['f1']:.1%}")

# Paso 14: Graficar demanda real frente a predicha
with tab_hist:
    st.subheader("Demanda real frente a predicción")
    n = st.slider("Observaciones a visualizar", 1,
                  len(pred_test), min(168, len(pred_test)))
    graf = pred_test.head(n).copy()
    graf["instante"] = (pd.to_datetime(graf["dteday"])
                         + pd.to_timedelta(graf["hr"], unit="h"))
    st.line_chart(graf.set_index("instante")[["real", "pred_reg"]])

# Paso 15: Construir la matriz de confusión histórica
with tab_hist:
    st.subheader("Matriz de confusión")
    matriz = pd.crosstab(
        pred_test["real_alta"], pred_test["pred_alta"]
    ).reindex(index=[0, 1], columns=[0, 1], fill_value=0)
    matriz.index = ["Real baja", "Real alta"]
    matriz.columns = ["Predicha baja", "Predicha alta"]
    st.dataframe(matriz)
    st.caption("Filas = realidad; columnas = predicción")

# Paso 16: Permitir descargar el reporte de prueba
with tab_hist:
    st.download_button(
        "Descargar predicciones históricas (CSV)",
        pred_test.to_csv(index=False).encode("utf-8-sig"),
        file_name="resultados_bike_sharing_test.csv",
        mime="text/csv"
    )

# Paso 17: Crear un formulario para una hora y su clima
with tab_sim:
    st.subheader("Explorar un escenario histórico")
    with st.form("escenario"):
        fecha = st.date_input("Fecha del escenario",
            value=date(2012, 7, 15),
            min_value=date(2011, 1, 1),
            max_value=date(2012, 12, 31))
        hora = st.slider("Hora", 0, 23, 8)
        festivo = st.checkbox("¿Es festivo?", value=False)
        clima = st.selectbox("Estado del tiempo", [1, 2, 3, 4],
            format_func=lambda x: {
                1: "1: despejado", 2: "2: neblina/nublado",
                3: "3: lluvia/nieve ligera",
                4: "4: clima severo"}[x])
        temp = st.slider("Temperatura normalizada", 0., 1., 0.5)
        hum = st.slider("Humedad normalizada", 0., 1., 0.5)
        viento = st.slider("Viento normalizado", 0., 1., 0.2)
        enviado = st.form_submit_button("Calcular predicción")

# Paso 18: Transformar el formulario en predictores del modelo
if enviado:
    dia = (fecha.weekday() + 1) % 7  # UCI: domingo=0
    laboral = int(dia in [1, 2, 3, 4, 5] and not festivo)
    datos = {
        "mnth": fecha.month, "weekday": dia,
        "holiday": int(festivo), "workingday": laboral,
        "weathersit": clima, "temp": temp, "hum": hum,
        "windspeed": viento,
        "hr_sin": np.sin(2 * np.pi * hora / 24),
        "hr_cos": np.cos(2 * np.pi * hora / 24)
    }
    fila = pd.DataFrame([datos])[predictores]

# Paso 19: Consultar ambos modelos sin entrenarlos
if enviado:
    estimacion = float(modelo_reg.predict(fila)[0])
    categoria = int(modelo_cla.predict(fila)[0])
    clases = list(modelo_cla.classes_)
    indice_alta = clases.index(1)
    prob_alta = float(
        modelo_cla.predict_proba(fila)[0, indice_alta])
    umbral = float(meta_cla["umbral_alta"])

# Paso 20: Mostrar cantidad, categoría y probabilidad
if enviado:
    with tab_sim:
        a, b, c = st.columns(3)
        a.metric("Bicicletas estimadas",
                 str(max(0, round(estimacion))))
        b.metric("Categoría", "Alta" if categoria else "Baja")
        c.metric("Probabilidad de alta", f"{prob_alta:.1%}")
        st.caption(f"Salida numérica original: {estimacion:.2f}. "
                   f"Alta real se definió como cnt > {umbral:.2f}.")
        st.dataframe(fila)

# Paso 21: Explicar alcances y límites del simulador
with tab_sim:
    st.info("Simulación educativa: el clima debe ingresarse "
            "manualmente. No es un servicio de pronóstico "
            "meteorológico ni una recomendación operativa validada.")
