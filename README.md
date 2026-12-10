# 🗽 Inside Airbnb NYC · Dynamic Pricing e Inteligencia de Mercado
## Proyecto Final · Electiva Técnica III (Ciencia de Datos) · X Semestre

**Integrantes:** Jair Yara · Catherinne Gutiérrez
**Metodología:** CRISP-DM · **Documento fundacional:** [Project Charter V0.1](plantilla_project_charter_v0_1.md) · [Hoja de ruta](RECOMENDACIONES_ROADMAP.md)

Sistema que estima la **tarifa óptima por noche** de un alojamiento en Nueva York (regresión), predice si pertenece al **segmento de tarifa alta** (clasificación) y explica con **SHAP** qué variables mueven el precio. Incluye seis notebooks ejecutables, los modelos entrenados y una aplicación **Streamlit** con métricas, simulador y respuestas de negocio.

---

## 1. Preparar el equipo

Se utilizó **Python 3.13**. Abrir una terminal en la carpeta que contiene `app.py` y `requirements.txt`.

En Windows (CMD o PowerShell):

```text
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

En macOS o Linux:

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

**Dataset crudo (solo para ejecutar los notebooks):** por su tamaño (15 MB), `listings.csv.gz` no se incluye en el repositorio; se adjunta por separado en la entrega. Copiarlo en:

```text
data/selected/airbnb/raw/nyc/listings.csv.gz
```

Debe usarse ese archivo (corte de junio de 2026, 30,259 filas × 90 columnas): Inside Airbnb publica un corte nuevo cada pocos meses y descargar el más reciente daría otros datos y otros resultados. La aplicación Streamlit **no** lo necesita.

`requirements.txt` fija las versiones exactas con las que se entrenaron los modelos (`outputs/*.joblib`); no es necesario instalar nada más. El entorno virtual `.venv/` **no** se incluye en la entrega: cada equipo lo crea con los comandos anteriores.

## 2. Ver la aplicación

En Windows:

```text
.\.venv\Scripts\python.exe -m streamlit run app.py
```

En macOS o Linux:

```sh
.venv/bin/python -m streamlit run app.py
```

Abrir la dirección que muestra la consola (normalmente `http://localhost:8501`). Mantener la terminal abierta y detener con **Ctrl+C**. No ejecutar con `python app.py`: la aplicación necesita Streamlit.

No hace falta reentrenar para abrir la aplicación: usa los modelos y resultados ya guardados en `outputs/`. Tiene tres pestañas:

| Pestaña | Contenido |
|---|---|
| 📊 Resultados de Evaluación (Test) | Métricas de regresión y clasificación sobre el conjunto de prueba, verificación frente a los criterios del Charter, matriz de confusión, error por distrito y comparación de modelos. |
| 🔮 Simulador de Precios y Segmento | Se elige distrito, barrio, tipología, capacidad, estancia mínima, reputación y comodidades; devuelve la tarifa estimada, el segmento y la probabilidad de tarifa alta. |
| 💡 Preguntas de Negocio & SHAP | Importancia SHAP, respuestas a las 5 preguntas de negocio y recomendaciones para anfitriones. |

## 3. Ejecutar los notebooks

```text
.\.venv\Scripts\python.exe -m jupyter lab          (Windows)
.venv/bin/python -m jupyter lab                    (macOS / Linux)
```

Abrir los notebooks de `notebooks/tercer_corte/` **en orden, del 01 al 06**. En cada uno: reiniciar el kernel y ejecutar todas las celdas. También pueden abrirse en VS Code seleccionando el intérprete de `.venv`. Las rutas se resuelven solas desde la raíz del proyecto o desde la carpeta del notebook.

| Notebook | Contenido | Tiempo aprox. |
|---|---|---|
| [`01_preparacion_y_eda_airbnb.ipynb`](notebooks/tercer_corte/01_preparacion_y_eda_airbnb.ipynb) | Preparación y análisis exploratorio: carga del dataset crudo, auditoría de calidad, limpieza, ingeniería de variables y EDA. | 10 s |
| [`02_analisis_estadistico_variables_y_split.ipynb`](notebooks/tercer_corte/02_analisis_estadistico_variables_y_split.ipynb) | Análisis estadístico, selección de variables y división estratificada train/test (80/20). | 5 s |
| [`03_modelamiento_regresion_precios.ipynb`](notebooks/tercer_corte/03_modelamiento_regresion_precios.ipynb) | Modelamiento de regresión: 6 algoritmos + XGBoost afinado con validación cruzada K-Fold, análisis de error por segmento. | **3 min** |
| [`04_modelamiento_clasificacion_tarifa_alta.ipynb`](notebooks/tercer_corte/04_modelamiento_clasificacion_tarifa_alta.ipynb) | Clasificación de tarifa alta (> P75) con 6 algoritmos y análisis del umbral. | 10 s |
| [`05_evaluacion_final_y_negocio.ipynb`](notebooks/tercer_corte/05_evaluacion_final_y_negocio.ipynb) | Evaluación final sobre prueba, criterios del Charter, SHAP global y local, subvaloración/sobreprecio, respuestas de negocio y recomendaciones. | 15 s |
| [`06_despliegue_streamlit_y_reflexion.ipynb`](notebooks/tercer_corte/06_despliegue_streamlit_y_reflexion.ipynb) | Documentación de la app Streamlit, escenarios de prueba y reflexión. | 5 s |

La ejecución regenera las salidas en `outputs/`. El conjunto de prueba se abre por primera y única vez en el notebook 05: ningún hiperparámetro ni umbral se ajustó con él.

---

## 4. Resultados sobre el conjunto de prueba (4,270 propiedades no vistas)

### Regresión: tarifa por noche (XGBoost afinado con validación cruzada)

| Criterio del Project Charter | Meta | Resultado | ¿Cumple? |
|---|---|---|---|
| Superar al baseline (mediana) | MAE < $144.78 | **$58.52** (−60%) | ✅ |
| R² en escala USD | ≥ 0.65 | **0.720** | ✅ |
| R² en escala logarítmica | ≥ 0.70 | **0.840** | ✅ |
| Error absoluto mediano (MedAE) | < $30 | **$25.82** | ✅ |
| Error absoluto medio (MAE) | < $45 | $58.52 | ❌ |

**Sobre la meta de MAE:** en las propiedades de hasta $500/noche (~90% del mercado) el MAE es **$39.32**, por debajo de la meta. El ~10% de lujo (> $500/noche) concentra cerca del 40% del error total, porque su precio depende de atributos que el dataset no registra (diseño, vista, piso, fotografías). El afinamiento con validación cruzada (notebook 03) mejoró el modelo, pero confirmó que este techo lo fija la información disponible y no la configuración del algoritmo.

### Clasificación: segmento de tarifa alta (> $297.93/noche, XGBoost)

| Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|
| 90.4% | 84.8% | 75.2% | 79.7% | 0.951 |

---

## 5. Respuestas a las preguntas de negocio (Project Charter)

El sustento completo (tablas, gráficos y SHAP) está en el **notebook 05** y en la pestaña 💡 de la app.

1. **Precio base según tipología, capacidad y habitaciones.** La tipología es la palanca principal: mediana de $221 para apartamento completo, $103 para habitación privada y $54 para habitación compartida. Dentro de cada tipología, la capacidad escala la tarifa. El modelo estima el precio base con un error mediano de $26 por noche.
2. **Comodidades con mayor incremento marginal.** Controlando ubicación, tamaño y tipología (SHAP), las de mayor prima son lavadora (+6.7%), TV (+5.8%), gimnasio (+5.2%), piscina, patio/balcón y jacuzzi (+3–4%) y aire acondicionado (+3.1%). Gimnasio, patio/balcón, parqueadero gratuito y auto check-in son **diferenciadoras** (menos de la mitad de la oferta las tiene). El Wifi (98% de presencia) es un requisito básico que no mueve el precio.
3. **Proximidad a hitos turísticos frente a atributos internos.** La micro-localización (coordenadas y distancias a Times Square y Financial District) está en el top 5 de SHAP junto con tipología y capacidad. A menos de 2 km de Times Square la tarifa mediana es más del doble que a más de 10 km. La ubicación fija el nivel de precio; la capacidad y las comodidades mueven la tarifa dentro de ese nivel.
4. **Diferencias entre distritos.** Manhattan (44% de la oferta, mediana $238) y Brooklyn (34%, mediana $151) concentran el 78% del mercado y la mayor dispersión. Queens ($120), Staten Island ($107) y Bronx ($106) son más homogéneos; Manhattan cuesta 2.24 veces más que el Bronx.
5. **Reputación y operación del anfitrión.** Ser Superhost no sube la tarifa mediana ($171 frente a $174), pero sí se asocia a mucho más volumen de reseñas y reservas: la reputación se traduce en ocupación, no en precio. La estancia mínima (Local Law 18, menos de 30 noches) sí es una de las palancas más fuertes del precio. El tiempo de respuesta no pudo evaluarse: `host_response_time` viene 100% vacía en este corte de datos.

**Recomendaciones para anfitriones:**
- Usar el rango P25–P75 de su distrito como banda de precio: Manhattan $144–$402, Brooklyn $85–$250, Queens $72–$194, Bronx $67–$163 y Staten Island $77–$162.
- Revisar si su tarifa está subvalorada: ~14% de la oferta cobra más de 25% por debajo del precio estimado de mercado, con una brecha mediana de ~$66 por noche.
- Verificar el sobreprecio: otro ~17% cobra más de 25% por encima del mercado, lo que arriesga la ocupación.
- Invertir primero en comodidades diferenciadoras antes que en las ya generalizadas.

---

## 6. Estructura de la entrega

```
data-science/
├── app.py                         # Aplicación Streamlit
├── requirements.txt               # Dependencias con versiones fijadas
├── README.md                      # Este instructivo
├── plantilla_project_charter_v0_1.md   # Project Charter V0.1 (preguntas de negocio y criterios de éxito)
├── RECOMENDACIONES_ROADMAP.md          # Hoja de ruta metodológica inicial
├── data/selected/airbnb/raw/nyc/  # Aquí va listings.csv.gz (adjunto aparte; ver sección 1)
├── notebooks/tercer_corte/        # Los 6 notebooks de la entrega final
├── outputs/                       # Modelos, metadatos, métricas, predicciones, SHAP, escenarios y reflexión
│   └── dependencias_entorno.txt   # Registro completo del entorno (evidencia; para instalar usar requirements.txt)
└── src/                           # Funciones de limpieza (cleaning.py) e ingeniería de variables (features.py)
```

**Material de cortes anteriores y de clase.** No es necesario para ejecutar la entrega final y no va en el archivo comprimido de Teams; está en el repositorio del proyecto ([github.com/jairyara/data-science](https://github.com/jairyara/data-science)):
- Segundo corte (comprensión y preparación de datos): [`notebooks/segundo_corte/`](notebooks/segundo_corte/), [`reports/segundo_corte/`](reports/segundo_corte/) y el [informe ejecutivo](reports/segundo_corte/INFORME_EJECUTIVO_SEGUNDO_CORTE.md).
- Notebooks exploratorios iniciales: `notebooks/01_…04_*.ipynb`.
- Talleres de clase: [`notebooks/bitacoras_clase/`](notebooks/bitacoras_clase/) y el proyecto de referencia Bike Sharing en [`notebooks/tercer_corte/proyecto_hecho_en_clase/`](notebooks/tercer_corte/proyecto_hecho_en_clase/).

---

## 7. Alcance y trabajo futuro

Prototipo académico sobre un **corte transversal** de Inside Airbnb NYC (junio de 2026). No incorpora estacionalidad ni atributos visuales, y las relaciones que muestra SHAP son asociaciones aprendidas, no causalidad. En el segmento de lujo (> $500/noche) la estimación es solo orientativa.

La [hoja de ruta](RECOMENDACIONES_ROADMAP.md) planteó líneas que quedaron **fuera del alcance** de esta entrega y se proponen como trabajo futuro:
- Usar `calendar.csv.gz` (precio y disponibilidad por fecha) para modelar estacionalidad y ocupación.
- Analizar el texto de `reviews.csv.gz` y de las descripciones (sentimiento, palabras clave).
- Agrupar micro-zonas turísticas con el GeoJSON de barrios.
- Probar CatBoost, optimización bayesiana (Optuna) y gráficos de dependencia parcial.

Las preguntas de la sección 4 de la hoja de ruta (ocupación, perfil del Superhost, efecto en reseñas) eran orientativas; las que responde esta entrega son las 5 del Project Charter.

**Fuente de datos:** Inside Airbnb, *New York City listings* · [insideairbnb.com/get-the-data](https://insideairbnb.com/get-the-data/) · Licencia CC BY 4.0.
