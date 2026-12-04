# Bike Sharing · Proyecto académico

Incluye seis notebooks, datos, modelos entrenados, resultados, capturas y una aplicación Streamlit.

## Preparar el equipo

Se utilizó **Python 3.13.2**. Instalar Python 3.13 y descomprimir el proyecto. Abrir una terminal en la carpeta que contiene `app.py` y `requirements.txt`.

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

Cada equipo debe crear su propio entorno virtual; no copiar el de otro equipo. Si ya existe, no es necesario recrearlo. `requirements.txt` incluye las dependencias de la aplicación y los notebooks.

## Ver la aplicación

En Windows:

```text
.\.venv\Scripts\python.exe -m streamlit run app.py
```

En macOS o Linux:

```sh
.venv/bin/python -m streamlit run app.py
```

Abrir la dirección que muestra la consola, normalmente `http://localhost:8501`. Mantener la terminal abierta; detener con **Ctrl+C**. No ejecutar con `py app.py`: la aplicación necesita Streamlit.

No hace falta entrenar nuevamente para abrir la aplicación. La pestaña de evaluación muestra resultados históricos; el simulador permite ingresar fecha, hora y clima para obtener predicciones.

## Ejecutar los notebooks

En Windows:

```text
.\.venv\Scripts\python.exe -m jupyter lab
```

En macOS o Linux, usar `.venv/bin/python -m jupyter lab`.

Abrir los notebooks en orden, del 01 al 06. En cada uno, reiniciar el kernel y ejecutar todas las celdas. También pueden abrirse en VS Code seleccionando el intérprete de `.venv` como kernel. Trabajar desde la raíz del proyecto, pues las rutas de datos son relativas a esa carpeta.

| Notebook | Contenido |
|---|---|
| `clase_01_bike_sharing.ipynb` | Preparación y análisis exploratorio. |
| `clase_02_bike_sharing.ipynb` | Análisis estadístico, variables y división temporal. |
| `clase_03_bike_sharing.ipynb` | Modelamiento de regresión. |
| `clase_04_bike_sharing.ipynb` | Clasificación de demanda alta/baja. |
| `clase_05_bike_sharing.ipynb` | Evaluación final sobre prueba. |
| `clase_06_bike_sharing.ipynb` | Documentación de Streamlit, escenarios y reflexión. |

La ejecución genera nuevamente las salidas académicas en `outputs/`. El notebook 6 reproduce los escenarios directamente con los modelos guardados; los bloques de interfaz se ejecutan en `app.py`. Las capturas incluidas corresponden a la ejecución entregada; para obtener nuevas capturas, tomarlas desde el navegador.

## Archivos de la entrega

- `app.py`, los seis notebooks y `requirements.txt`.
- `data/hour.csv`: dataset original, sin duplicarlo en la raíz.
- `outputs/`: datos preparados, modelos, metadatos, métricas, predicciones, escenarios, capturas y reflexión.
- `dependencias_entorno.txt`: registro completo del entorno como evidencia académica; para instalar, utilizar `requirements.txt`.
- Este instructivo.

Para Teams, excluir `.venv/` y adjuntar las guías PDF por separado. Las guías no son necesarias para ejecutar el código.

## Alcance

Prototipo educativo con datos de 2011–2012 y clima ingresado manualmente. La selección utiliza validación temporal y la prueba final no se usa para ajustar los modelos. No es un servicio de pronóstico meteorológico ni una herramienta operativa validada.

Fuente: Fanaee-T, H. (2013), [Bike Sharing · UCI](https://doi.org/10.24432/C5W894). La discrepancia de etiquetas de estaciones entre las guías 1 y 2 está documentada en los notebooks.
