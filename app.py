"""
Aplicación Web Interactiva (Streamlit) — Inside Airbnb NYC
Sistema Predictivo de Dynamic Pricing y Segmentación Premium
Proyecto Final — Electiva Técnica III (Ciencia de Datos)
Autores: Jair Yara & Catherinne Gutiérrez
"""

from pathlib import Path
import json
import joblib
import numpy as np
import pandas as pd
import streamlit as st

# Configuración de rutas y página
RAIZ = Path(__file__).resolve().parent
OUT = RAIZ / "outputs"

st.set_page_config(
    page_title="Inside Airbnb NYC | Dynamic Pricing & ML",
    page_icon="🗽",
    layout="wide",
)

# Puntos de interés geográfico de referencia en NYC (Latitud, Longitud)
NYC_LANDMARKS = {
    "times_square": (40.7580, -73.9855),
    "financial_district": (40.7075, -74.0090),
    "central_park": (40.785091, -73.968285),
    "brooklyn_bridge": (40.7061, -73.9969),
}


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Distancia geodésica en kilómetros (fórmula de Haversine)."""
    r = 6371.0
    dlat = np.radians(lat2 - lat1)
    dlon = np.radians(lon2 - lon1)
    a = (
        np.sin(dlat / 2.0) ** 2
        + np.cos(np.radians(lat1)) * np.cos(np.radians(lat2)) * np.sin(dlon / 2.0) ** 2
    )
    return float(r * 2.0 * np.arctan2(np.sqrt(a), np.sqrt(1.0 - a)))


# --- Carga con caché (cero reentrenamiento en inferencia) ---
@st.cache_data
def leer_metadatos():
    with open(OUT / "airbnb_03_metadatos.json", encoding="utf-8") as f:
        meta_reg = json.load(f)
    with open(OUT / "airbnb_04_metadatos.json", encoding="utf-8") as f:
        meta_cla = json.load(f)
    with open(OUT / "catalogo_barrios_nyc.json", encoding="utf-8") as f:
        catalogo = json.load(f)
    return meta_reg, meta_cla, catalogo


@st.cache_resource
def leer_modelos():
    regresor = joblib.load(OUT / "airbnb_03_modelo_regresion.joblib")
    clasificador = joblib.load(OUT / "airbnb_04_modelo_clasificacion.joblib")
    return regresor, clasificador


@st.cache_data
def leer_resultados():
    met_reg = pd.read_csv(OUT / "airbnb_05_metricas_regresion.csv")
    met_cla = pd.read_csv(OUT / "airbnb_05_metricas_clasificacion.csv")
    comp_reg = pd.read_csv(OUT / "airbnb_03_comparacion.csv")
    comp_cla = pd.read_csv(OUT / "airbnb_04_comparacion.csv")
    pred_test = pd.read_csv(OUT / "airbnb_05_predicciones_test.csv")
    shap_imp = pd.read_csv(OUT / "airbnb_05_shap_importancia.csv")
    shap_am = pd.read_csv(OUT / "airbnb_05_shap_amenities.csv")
    with open(OUT / "airbnb_05_evaluacion.json", encoding="utf-8") as f:
        reporte = json.load(f)
    with open(OUT / "airbnb_05_negocio_resumen.json", encoding="utf-8") as f:
        negocio = json.load(f)
    return met_reg, met_cla, comp_reg, comp_cla, pred_test, shap_imp, shap_am, reporte, negocio


# --- Validación de recursos ---
try:
    meta_reg, meta_cla, catalogo_barrios = leer_metadatos()
    modelo_reg, modelo_cla = leer_modelos()
    (
        metricas_reg,
        metricas_cla,
        comp_reg,
        comp_cla,
        pred_test,
        shap_imp,
        shap_am,
        reporte,
        negocio,
    ) = leer_resultados()
except (OSError, ValueError, KeyError) as err:
    st.error(
        f"No se pudieron cargar los artefactos de outputs/: {err}. "
        "Ejecute primero los notebooks 01 al 05 en orden."
    )
    st.stop()

predictores = meta_reg["predictores"]
if predictores != meta_cla["predictores"]:
    st.error("Inconsistencia detectada: el regresor y el clasificador tienen distintos predictores.")
    st.stop()

obligatorias = {"real", "pred_reg", "real_alta", "pred_alta", "prob_alta"}
if not obligatorias.issubset(pred_test.columns):
    st.error("Faltan columnas requeridas en airbnb_05_predicciones_test.csv.")
    st.stop()

umbral_alta = float(meta_cla["umbral_alta"])
medae_test = float(metricas_reg.loc[metricas_reg["modelo"] == "Final", "MedAE"].iloc[0])
amenity_cols = [c for c in predictores if c.startswith("has_") and c != "has_reviews"]


# --- Cabecera ---
st.title("🗽 Inside Airbnb NYC | Inteligencia de Mercado y Dynamic Pricing")
st.caption(
    f"Proyecto Final · Electiva Técnica III (Ciencia de Datos) · Autores: Jair Yara & Catherinne Gutiérrez · "
    f"Regresor: {meta_reg['modelo']} | Clasificador: {meta_cla['modelo']}"
)

tab_eval, tab_sim, tab_neg = st.tabs([
    "📊 Resultados de Evaluación (Test)",
    "🔮 Simulador de Precios y Segmento",
    "💡 Preguntas de Negocio & SHAP",
])


# ==============================================================================
# PESTAÑA 1: RESULTADOS DE EVALUACIÓN SOBRE TEST
# ==============================================================================
with tab_eval:
    st.subheader(f"Desempeño del Regresor sobre Conjunto de Prueba ({len(pred_test):,} propiedades no vistas)")
    fila_reg = metricas_reg.loc[metricas_reg["modelo"] == "Final"].iloc[0]
    base_reg = metricas_reg.loc[metricas_reg["modelo"] != "Final"].iloc[0]

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric(
        "MAE ($USD)",
        f"${fila_reg['MAE']:.2f}",
        delta=f"-{(1 - fila_reg['MAE']/base_reg['MAE'])*100:.1f}% vs base",
        delta_color="normal",
    )
    c2.metric(
        "MedAE ($USD)",
        f"${fila_reg['MedAE']:.2f}",
        delta=f"-{(1 - fila_reg['MedAE']/base_reg['MedAE'])*100:.1f}% vs base",
    )
    c3.metric("RMSE ($USD)", f"${fila_reg['RMSE']:.2f}")
    c4.metric("R² (escala USD)", f"{fila_reg['R2']:.3f}")
    c5.metric("R² (escala log)", f"{fila_reg['R2_log']:.3f}")

    if "criterios_charter" in negocio:
        with st.expander("🎯 Verificación frente a los criterios de éxito del Project Charter", expanded=True):
            cc1, cc2 = st.columns([1.1, 1.0])
            with cc1:
                st.dataframe(pd.DataFrame(negocio["criterios_charter"]), width="stretch", hide_index=True)
            with cc2:
                st.dataframe(pd.DataFrame(negocio["error_por_segmento"]), width="stretch", hide_index=True)
            st.caption(
                f"La meta de MAE < $45 no se alcanza de forma global porque el segmento de lujo (> $500/noche) "
                f"concentra gran parte del error. En propiedades ≤ $500/noche (~90% del mercado) el MAE es "
                f"**${negocio['mae_hasta_500']:.2f}**, por debajo de la meta."
            )

    st.divider()
    st.subheader(f"Desempeño del Clasificador sobre Test (Tarifa Alta > ${umbral_alta:.2f} USD/noche)")
    fila_cla = metricas_cla.loc[metricas_cla["modelo"] == "Final"].iloc[0]

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Accuracy", f"{fila_cla['accuracy']:.1%}")
    k2.metric("Precision (Alta)", f"{fila_cla['precision']:.1%}")
    k3.metric("Recall (Alta)", f"{fila_cla['recall']:.1%}")
    k4.metric("F1-Score (Alta)", f"{fila_cla['f1']:.1%}")
    k5.metric("ROC-AUC", f"{fila_cla['roc_auc']:.4f}")

    st.divider()
    col_izq, col_der = st.columns([1.4, 1.0])

    with col_izq:
        st.subheader("Tarifa Real frente a Predicción en Test")
        f_col1, f_col2 = st.columns(2)
        distritos_disp = ["Todos"] + sorted(pred_test["neighbourhood_group_cleansed"].unique().tolist())
        dist_sel = f_col1.selectbox("Filtrar por distrito", distritos_disp)
        tipos_disp = ["Todos"] + sorted(pred_test["room_type"].unique().tolist())
        tipo_sel = f_col2.selectbox("Filtrar por tipología", tipos_disp)

        vista = pred_test.copy()
        if dist_sel != "Todos":
            vista = vista[vista["neighbourhood_group_cleansed"] == dist_sel]
        if tipo_sel != "Todos":
            vista = vista[vista["room_type"] == tipo_sel]

        max_obs = max(1, len(vista))
        n_obs = st.slider(
            "Propiedades a visualizar (ordenadas por tarifa real)",
            min_value=min(10, max_obs),
            max_value=max_obs,
            value=min(150, max_obs),
        )
        graf = vista.sort_values("real").head(n_obs).reset_index(drop=True)
        st.line_chart(graf[["real", "pred_reg"]].rename(columns={"real": "Precio Real ($USD)", "pred_reg": "Predicción ($USD)"}))

    with col_der:
        st.subheader("Matriz de Confusión (Test)")
        matriz = pd.crosstab(
            pred_test["real_alta"], pred_test["pred_alta"]
        ).reindex(index=[0, 1], columns=[0, 1], fill_value=0)
        matriz.index = ["Real Estándar (0)", "Real Tarifa Alta (1)"]
        matriz.columns = ["Pred. Estándar (0)", "Pred. Tarifa Alta (1)"]
        st.dataframe(matriz, width="stretch")
        st.caption(
            "Filas = realidad del mercado; columnas = predicción del clasificador. "
            f"Umbral P75 calculado sin fuga sobre entrenamiento: ${umbral_alta:.2f} USD."
        )

        st.subheader("Error Mediano (MedAE) por Distrito")
        err_boro = (
            pred_test.assign(err_abs=pred_test["error_usd"].abs())
            .groupby("neighbourhood_group_cleansed")["err_abs"]
            .median()
            .sort_values(ascending=False)
            .rename("MedAE ($USD)")
        )
        st.bar_chart(err_boro)

    with st.expander(f"📋 Ver tablas comparativas de los {len(comp_reg)} modelos de regresión y {len(comp_cla)} de clasificación evaluados en validación"):
        t1, t2 = st.columns(2)
        with t1:
            st.markdown("**Regresión (Validación interna)**")
            st.dataframe(comp_reg.round(4), width="stretch", hide_index=True)
        with t2:
            st.markdown("**Clasificación Tarifa Alta (Validación interna)**")
            st.dataframe(comp_cla.round(4), width="stretch", hide_index=True)

    st.download_button(
        "⬇️ Descargar predicciones completas sobre Test (CSV)",
        pred_test.to_csv(index=False).encode("utf-8-sig"),
        file_name="resultados_airbnb_nyc_test.csv",
        mime="text/csv",
    )


# ==============================================================================
# PESTAÑA 2: SIMULADOR INTERACTIVO DE PRECIOS Y SEGMENTO PREMIUM
# ==============================================================================
with tab_sim:
    st.subheader("Simulador de Tarifa Óptima por Noche y Probabilidad de Segmento Premium")
    st.markdown(
        "Seleccione primero la ubicación real en NYC y luego configure las características físicas, "
        "condiciones de estancia y comodidades para consultar ambos modelos entrenados."
    )

    # Selección reactiva de Distrito -> Barrio fuera del form para actualización inmediata
    loc1, loc2, loc3 = st.columns([1.2, 1.5, 1.3])
    distritos_orden = ["Manhattan", "Brooklyn", "Queens", "Bronx", "Staten Island"]
    borough = loc1.selectbox("Distrito (Borough)", distritos_orden, index=0)
    barrios_boro = sorted(catalogo_barrios[borough].keys())
    default_idx = barrios_boro.index("Midtown") if "Midtown" in barrios_boro else (
        barrios_boro.index("Williamsburg") if "Williamsburg" in barrios_boro else 0
    )
    barrio = loc2.selectbox("Barrio (Neighbourhood)", barrios_boro, index=default_idx)
    info_barrio = catalogo_barrios[borough][barrio]
    lat_sel, lon_sel = info_barrio["lat"], info_barrio["lon"]
    dist_ts = haversine_km(lat_sel, lon_sel, *NYC_LANDMARKS["times_square"])
    loc3.info(
        f"**Referencia {barrio}:** mediana `${info_barrio['mediana_usd']:.0f}` USD/noche "
        f"({info_barrio['n']} listados) · **{dist_ts:.1f} km** a Times Square"
    )

    with st.form("simulador_airbnb"):
        col_a, col_b, col_c = st.columns(3)

        with col_a:
            st.markdown("#### 🏠 Tipología e Infraestructura")
            room_type = st.selectbox(
                "Tipología de alojamiento",
                ["Entire Home/Apt", "Private Room", "Hotel Room", "Shared Room"],
                index=0,
            )
            prop_type = st.selectbox(
                "Tipo de inmueble",
                [
                    "Entire rental unit",
                    "Entire condo",
                    "Entire home",
                    "Entire townhouse",
                    "Private room in rental unit",
                    "Private room in home",
                    "Private room in townhouse",
                    "Room in hotel",
                    "Other",
                ],
                index=0,
            )
            accommodates = st.slider("Capacidad (huéspedes)", 1, 12, 4)
            bedrooms = st.slider("Habitaciones", 0, 6, 2)
            beds = st.slider("Camas", 1, 10, 2)
            bathrooms = st.slider("Baños", 0.5, 5.0, 1.5, step=0.5)

        with col_b:
            st.markdown("#### 📅 Regulación y Reputación")
            minimum_nights = st.number_input(
                "Estancia mínima (noches)", min_value=1, max_value=365, value=30, step=1,
                help="En NYC la Local Law 18 restringe estancias menores a 30 noches; el valor típico del mercado es 30.",
            )
            availability_365 = st.slider("Disponibilidad anual (días/año)", 0, 365, 200)
            superhost = st.checkbox("¿Anfitrión es Superhost?", value=True)
            verificado = st.checkbox("¿Identidad del anfitrión verificada?", value=True)
            host_listings = st.number_input(
                "Listados administrados por el anfitrión", min_value=1, max_value=200, value=2, step=1
            )
            num_reviews = st.slider("Número total de reseñas", 0, 300, 45)
            rating = st.slider("Calificación promedio (1.0 - 5.0)", 3.0, 5.0, 4.85, step=0.05)

        with col_c:
            st.markdown("#### ✨ Comodidades (*Amenities*)")
            etiquetas_am = {
                c: c.replace("has_", "").replace("_", " ").replace("-", " ").title()
                for c in amenity_cols
            }
            default_am = [
                c
                for c in [
                    "has_wifi",
                    "has_air_conditioning",
                    "has_kitchen",
                    "has_tv",
                    "has_dedicated_workspace",
                    "has_hair_dryer",
                    "has_iron",
                    "has_refrigerator",
                    "has_self_check-in",
                    "has_smoke_alarm",
                    "has_carbon_monoxide_alarm",
                ]
                if c in amenity_cols
            ]
            seleccion_am = st.multiselect(
                "Seleccione las comodidades disponibles en la propiedad:",
                options=amenity_cols,
                default=default_am,
                format_func=lambda c: etiquetas_am[c],
            )
            extra_am = st.slider(
                "Comodidades adicionales menores (menaje, ropa de cama, etc.)", 0, 40, 12
            )

        enviado = st.form_submit_button("🚀 Calcular Tarifa Óptima y Probabilidad Premium", type="primary")

    if enviado:
        dists = {
            f"dist_{k}_km": haversine_km(lat_sel, lon_sel, l_lat, l_lon)
            for k, (l_lat, l_lon) in NYC_LANDMARKS.items()
        }
        datos = {
            "accommodates": int(accommodates),
            "bedrooms_num": float(bedrooms),
            "beds_num": float(beds),
            "bathrooms_num": float(bathrooms),
            "minimum_nights": int(minimum_nights),
            "is_short_term": int(minimum_nights < 30),
            "availability_365": int(availability_365),
            "availability_ratio_365": min(availability_365, 365) / 365.0,
            "number_of_reviews": int(num_reviews),
            "reviews_per_month_clean": round(num_reviews / 24.0, 2) if num_reviews > 0 else 0.0,
            "review_scores_rating_clean": float(rating),
            "has_reviews": int(num_reviews > 0),
            "host_is_superhost": int(superhost),
            "host_identity_verified": int(verificado),
            "calculated_host_listings_count": float(host_listings),
            "latitude": float(lat_sel),
            "longitude": float(lon_sel),
            **dists,
            "min_dist_to_landmark_km": min(dists.values()),
            "accommodates_per_bedroom": accommodates / max(bedrooms, 1),
            "beds_per_bedroom": beds / max(bedrooms, 1),
            "bathrooms_per_accommodates": bathrooms / max(accommodates, 1),
            "neighbourhood_group_cleansed": borough,
            "room_type": room_type,
            "property_type_grouped": prop_type,
        }
        for col in amenity_cols:
            datos[col] = int(col in seleccion_am)
        datos["total_amenities_count"] = int(len(seleccion_am) + extra_am)

        fila = pd.DataFrame([datos])[predictores]

        estimacion = float(np.clip(modelo_reg.predict(fila)[0], 10.0, 2000.0))
        categoria = int(modelo_cla.predict(fila)[0])
        clases = list(modelo_cla.classes_)
        prob_alta = float(modelo_cla.predict_proba(fila)[0, clases.index(1)])
        diff_barrio = estimacion - info_barrio["mediana_usd"]

        st.markdown("### 🎯 Resultado de la Predicción")
        m1, m2, m3 = st.columns(3)
        m1.metric(
            "Tarifa Óptima Estimada",
            f"${estimacion:,.2f} USD / noche",
            delta=f"{diff_barrio:+.2f} USD vs mediana de {barrio}",
        )
        m2.metric(
            "Segmento de Mercado",
            "Tarifa Alta (Premium)" if categoria == 1 else "Tarifa Estándar",
        )
        m3.metric("Probabilidad de Tarifa Alta", f"{prob_alta:.1%}")
        st.progress(min(max(prob_alta, 0.0), 1.0))

        if minimum_nights < 30:
            st.warning(
                "⚖️ **Nota regulatoria (Local Law 18 de NYC):** Las estancias menores a 30 noches "
                "requieren registro oficial activo en Nueva York. Aunque capturan tarifas más altas, "
                "verifique el cumplimiento legal antes de publicar."
            )

        st.caption(
            f"Segmento Tarifa Alta definido como precio > ${umbral_alta:.2f} USD/noche (P75 del bloque fit). "
            f"Rango competitivo sugerido (±MedAE): **${max(10, estimacion - medae_test):,.0f} – ${estimacion + medae_test:,.0f} USD/noche**."
        )

        with st.expander("🔍 Ver vector completo de 55 predictores enviados a los modelos"):
            st.dataframe(fila, width="stretch")

    st.info(
        "ℹ️ **Alcance y límites:** Prototipo académico basado en un corte transversal de Inside Airbnb NYC "
        "(junio 2026). No incorpora estacionalidad mensual ni atributos visuales/fotográficos; las variaciones "
        "entre escenarios reflejan asociaciones estadísticas aprendidas, no causalidad directa."
    )


# ==============================================================================
# PESTAÑA 3: PREGUNTAS DE NEGOCIO & EXPLICABILIDAD SHAP
# ==============================================================================
with tab_neg:
    st.subheader("Explicabilidad Global con SHAP (Top 15 Palancas del Precio)")
    s1, s2 = st.columns([1.3, 1.0])
    with s1:
        top15 = shap_imp.head(15).set_index("variable")["impacto_medio_tarifa_%"]
        st.bar_chart(top15)
        st.caption("Impacto porcentual medio absoluto |SHAP| sobre la tarifa por noche en propiedades de prueba.")
    with s2:
        st.markdown("**Impacto Marginal Real de Comodidades (Amenities ROI vía SHAP)**")
        st.dataframe(shap_am.head(10), width="stretch", hide_index=True)

    st.divider()
    st.subheader("Respuestas Sustentadas a las 5 Preguntas de Negocio (Project Charter V0.1)")

    with st.expander("1️⃣ ¿Cuál es el precio base óptimo según capacidad, habitaciones y tipología?", expanded=True):
        st.markdown(
            "La **tipología (`room_type`)** y la **capacidad (`accommodates`)** son las palancas internas "
            "dominantes tanto en el análisis exploratorio como en SHAP. El regresor final estima la tarifa "
            f"base con un error absoluto mediano de **${medae_test:.2f} USD/noche** sobre propiedades no vistas."
        )
        st.dataframe(pd.DataFrame(negocio["tipologia"]), width="stretch", hide_index=True)

    with st.expander("2️⃣ ¿Qué comodidades (amenities) generan el mayor incremento marginal real?"):
        top_am = shap_am.sort_values("prima_marginal_shap_%", ascending=False).head(7)
        lista_am = ", ".join(
            f"{nombre} (+{prima:.2f}%)" for nombre, prima in zip(top_am["comodidad"], top_am["prima_marginal_shap_%"])
        )
        st.markdown(
            "Al controlar por distrito, tamaño y tipología mediante **SHAP** (*ceteris paribus*), "
            f"las comodidades con mayor prima marginal neta son: **{lista_am}**. "
            "El **Wifi** está en más del 98% de los listados: indispensable como estándar básico, "
            "pero sin poder diferenciador. Ver la tabla de recomendaciones de inversión más abajo."
        )

    with st.expander("3️⃣ ¿Cómo influye la proximidad geográfica a hitos turísticos de Manhattan?"):
        st.markdown(
            "La distancia a **Times Square** ($r = -0.36$ con `log_price`) y las coordenadas espaciales "
            "figuran en el Top 5 global de SHAP. Las propiedades a **menos de 2 km de Times Square** "
            "superan más del doble de la tarifa mediana frente a las ubicadas a más de 10 km."
        )
        st.dataframe(pd.DataFrame(negocio["distancia_ts"]), width="stretch", hide_index=True)

    with st.expander("4️⃣ ¿Existen patrones diferenciados entre los 5 distritos (boroughs)?"):
        st.markdown(
            "**Manhattan** (44.0% de oferta) y **Brooklyn** (33.8%) concentran casi el 78% del mercado y "
            "presentan las mayores tarifas y dispersión. La mediana en Manhattan es **2.24× superior** a la de El Bronx."
        )
        st.dataframe(pd.DataFrame(negocio["distritos"]), width="stretch", hide_index=True)

    with st.expander("5️⃣ ¿Qué impacto tienen Superhost, reseñas y regulación operativa en la tarifa?"):
        st.markdown(
            "Ser **Superhost** no implica cobrar tarifas más altas (`$171.43` vs `$174.41` mediana), sino "
            "sostener mayor **volumen de reseñas, frecuencia mensual de reservas y ocupación**. En contraste, "
            "la regulación **Local Law 18** (`minimum_nights < 30`) sí genera una brecha tarifaria sustancial "
            "confirmada en el Top de importancia SHAP. El **tiempo de respuesta del anfitrión** no pudo "
            "evaluarse: la columna `host_response_time` viene 100% vacía en este corte de Inside Airbnb."
        )
        st.dataframe(pd.DataFrame(negocio["superhost"]), width="stretch", hide_index=True)

    if "recomendaciones_distrito" in negocio:
        st.divider()
        st.subheader("💼 Recomendaciones Accionables para Anfitriones")
        pos = pd.DataFrame(negocio["posicion_precio"]).set_index("posicion")["% propiedades"]
        r1, r2, r3 = st.columns(3)
        r1.metric("Subvaloradas (> 25% bajo el mercado)", f"{pos.get('Subvalorada', 0):.1f}%")
        r2.metric("Alineadas (±25%)", f"{pos.get('Alineada', 0):.1f}%")
        r3.metric("Sobrevaloradas (> 25% sobre el mercado)", f"{pos.get('Sobrevalorada', 0):.1f}%")
        st.caption(
            "Posición de la tarifa publicada frente al precio estimado por el modelo en el conjunto de prueba. "
            "La brecha también refleja atributos no observados (estado, fotos): es una alerta para revisión, no un veredicto."
        )
        st.markdown("**Por distrito:** banda de referencia P25–P75 y proporción de oferta mal posicionada.")
        st.dataframe(pd.DataFrame(negocio["recomendaciones_distrito"]), width="stretch", hide_index=True)
        st.markdown("**Por comodidades:** prima marginal SHAP frente a su prevalencia en el mercado.")
        st.dataframe(pd.DataFrame(negocio["recomendaciones_comodidades"]), width="stretch", hide_index=True)
