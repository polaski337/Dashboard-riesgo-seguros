# Dashboard de Riesgo y Siniestros de Seguros

Aplicacion web interactiva desarrollada con Streamlit para analizar informacion historica de polizas, primas, deducibles, siniestros y posibles reportes de fraude en seguros.

La aplicacion permite identificar patrones de riesgo, frecuencia de siniestros, severidad de perdidas y comportamiento de reclamaciones para apoyar procesos de suscripcion, tarificacion y gestion de siniestros.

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
├── app.py
├── insurance_claims.csv
├── requirements.txt
├── README.md
└── notebooks/
    └── EDA.ipynb
```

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

## Funcionalidades

- Vista previa del dataset.
- Conteo de registros y columnas.
- Filtros interactivos por region, tipo de poliza, fraude y edad del cliente.
- Metricas resumidas de polizas, frecuencia de siniestros, ratio de perdida y fraude reportado.
- Histograma Plotly de montos reclamados.
- Grafico de dispersion Plotly entre prima y monto reclamado.
- Analisis complementario de severidad de perdidas.
- Comparacion de montos reclamados por indicador de fraude.

## Despliegue en Render

Build Command:

```bash
pip install --upgrade pip && pip install -r requirements.txt
```

Start Command:

```bash
streamlit run app.py --server.port $PORT --server.address 0.0.0.0
```

Una vez desplegada, la aplicacion estara disponible en una URL con el formato:

```text
https://<APP_NAME>.onrender.com/
```

## Git y GitHub

Ejemplos de commits sugeridos:

```bash
git add .
git commit -m "Inicializacion del proyecto"

git add .
git commit -m "Se agrega analisis exploratorio de siniestros"

git add .
git commit -m "Se agrega dashboard de riesgo"

git add .
git commit -m "Version final lista para Render"
```

## Dataset

El archivo `insurance_claims.csv` contiene datos simulados de polizas y reclamaciones con variables como edad del cliente, region, tipo de poliza, prima, deducible, antiguedad del vehiculo, kilometraje anual, cantidad de siniestros, monto reclamado e indicador de fraude.

## Validacion final

- `app.py` funciona como aplicacion Streamlit.
- `requirements.txt` contiene las dependencias obligatorias sin versiones.
- `README.md` documenta instalacion, ejecucion y despliegue.
- `notebooks/EDA.ipynb` contiene el analisis exploratorio.
- El proyecto queda listo para despliegue en Render.
