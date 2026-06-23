# Dashboard de Riesgo y Siniestros de Seguros

Aplicacion web interactiva desarrollada con Streamlit para analizar informacion historica de polizas, primas, deducibles, siniestros y posibles reportes de fraude en seguros.

La aplicacion simula una herramienta de trabajo para un analista de riesgos de una aseguradora. Permite identificar patrones de frecuencia, severidad de perdidas, rentabilidad tecnica y posibles alertas asociadas a fraude.

Aplicacion desplegada en Render:

https://dashboard-riesgo-seguros.onrender.com

## Tecnologias

- Python
- Pandas
- Plotly
- Streamlit
- GitHub
- Render

## Estructura del proyecto

```text
project/
|-- app.py
|-- insurance_claims.csv
|-- requirements.txt
|-- README.md
`-- notebooks/
    `-- EDA.ipynb
```

## Funcionalidades

- Filtros interactivos por region, tipo de poliza, fraude, edad y ratio de perdida.
- Metricas ejecutivas de prima total, frecuencia, severidad y ratio de perdida.
- Analisis de cartera por region y tipo de poliza.
- Distribucion de frecuencia de siniestros.
- Analisis de severidad por tipo de poliza.
- Mapa de exposicion entre kilometraje anual y monto reclamado.
- Analisis de fraude reportado.
- Score de riesgo para priorizar polizas que requieren revision.
- Vista previa del dataset con registros y columnas.
- Botones obligatorios del proyecto para histograma y grafico de dispersion.

## Instalacion

### Crear entorno virtual

```bash
python -m venv insurance_risk_env
```

### Activar entorno

Windows:

```bash
insurance_risk_env\Scripts\activate
```

### Instalar dependencias

```bash
pip install -r requirements.txt
```

## Ejecutar localmente

```bash
streamlit run app.py
```

## Despliegue en Render

Build Command:

```bash
pip install --upgrade pip && pip install -r requirements.txt
```

Start Command:

```bash
streamlit run app.py --server.port $PORT --server.address 0.0.0.0
```

## Git y GitHub

Ejemplos de commits sugeridos:

```bash
git add .
git commit -m "Inicializacion del proyecto"

git add .
git commit -m "Se agrega analisis exploratorio de siniestros"

git add .
git commit -m "Se mejora dashboard de riesgo"

git add .
git commit -m "Version final lista para Render"
```

## Dataset

El archivo `insurance_claims.csv` contiene datos simulados de polizas y reclamaciones con variables como edad del cliente, region, tipo de poliza, prima, deducible, antiguedad del vehiculo, kilometraje anual, cantidad de siniestros, monto reclamado e indicador de fraude.

## Decisiones de diseno

- Se agregaron indicadores derivados como `loss_ratio`, `claim_severity` y `risk_score`.
- El dashboard se organizo en pestanas para separar cartera, siniestros, fraude y datos.
- Se mantuvieron los requisitos obligatorios del proyecto sin eliminar las mejoras visuales y analiticas.
- Se uso una paleta sobria para diferenciar siniestros normales y casos con fraude reportado.

## Validacion final

- `app.py` funciona como aplicacion Streamlit.
- `requirements.txt` contiene las dependencias obligatorias sin versiones.
- `README.md` documenta instalacion, ejecucion y despliegue.
- `notebooks/EDA.ipynb` contiene el analisis exploratorio.
- El proyecto queda listo para despliegue en Render.
