{
  "nbformat": 4,
  "nbformat_minor": 0,
  "metadata": {
    "colab": {
      "private_outputs": true,
      "provenance": [],
      "include_colab_link": true
    },
    "kernelspec": {
      "name": "python3",
      "display_name": "Python 3"
    },
    "language_info": {
      "name": "python"
    }
  },
  "cells": [
    {
      "cell_type": "markdown",
      "metadata": {
        "id": "view-in-github",
        "colab_type": "text"
      },
      "source": [
        "<a href=\"https://colab.research.google.com/github/AlejandroSystems/IA--Python-/blob/main/Proyecto_de_Analisis_de_Ventas_con_IA_2025.py\" target=\"_parent\"><img src=\"https://colab.research.google.com/assets/colab-badge.svg\" alt=\"Open In Colab\"/></a>"
      ]
    },
    {
      "cell_type": "markdown",
      "metadata": {
        "id": "a3e14749"
      },
      "source": [
        "Los siguientes bloques  de código python, configuran el entorno para acceder a datos en Google Cloud Storage (GCS). Primero, instala las librerías necesarias (`google-cloud-storage`, `gcsfs`, `pyarrow`, `pandas`) para interactuar con GCS y manejar formatos como Parquet. Luego, realiza la autenticación para permitir que Colab acceda a tus recursos de Google Cloud. Se definen variables para especificar el ID del proyecto, el nombre del bucket y la ruta del archivo dentro del bucket. A continuación, el código verifica la existencia del bucket y del archivo CSV en GCS, mostrando su tamaño aproximado si se encuentra. Finalmente, se demuestra cómo leer el archivo CSV directamente desde GCS en un DataFrame de pandas y se realiza una prueba de escritura y lectura de un pequeño archivo Parquet en GCS para verificar la funcionalidad de I/O en este formato."
      ]
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 1.1: Dependencias mínimas para GCS + pandas ---\n",
        "# google-cloud-storage: SDK oficial para Cloud Storage\n",
        "# gcsfs: permite a pandas leer \"gs://bucket/objeto\" directamente\n",
        "# pyarrow: soporte Parquet/Arrow en pandas\n",
        "!pip -q install google-cloud-storage gcsfs pyarrow pandas==2.2.2\n",
        "print(\"Dependencias instaladas ✅\")\n"
      ],
      "metadata": {
        "id": "af3LXoZFcjoZ"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 1.2: Autenticación interactiva ---\n",
        "from google.colab import auth\n",
        "auth.authenticate_user()\n",
        "print(\"Autenticado ✅ (Colab tiene permisos para usar tu cuenta de Google)\")\n"
      ],
      "metadata": {
        "id": "RroEqs2UctnJ"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 1.3: Variables de configuración (EDÍTALAS) ---\n",
        "PROJECT_ID  = \"my-first-project\"                 # <-- tu Project ID exacto\n",
        "BUCKET_NAME = \"sales-forecast-alejandro-2025\"    # <-- tu bucket ya creado\n",
        "DATA_PATH   = \"datasets/train.csv\"               # <-- ruta del CSV dentro del bucket\n",
        "\n",
        "GS_URI = f\"gs://{BUCKET_NAME}/{DATA_PATH}\"\n",
        "print(\"Project:\", PROJECT_ID)\n",
        "print(\"Bucket :\", BUCKET_NAME)\n",
        "print(\"Obj    :\", GS_URI)\n"
      ],
      "metadata": {
        "id": "8E0OM789dTGC"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 1.4: Comprobación de bucket y objeto ---\n",
        "from google.cloud import storage\n",
        "from google.api_core.exceptions import NotFound\n",
        "\n",
        "client = storage.Client(project=PROJECT_ID)\n",
        "\n",
        "# 1) Verificar bucket\n",
        "try:\n",
        "    bucket = client.get_bucket(BUCKET_NAME)\n",
        "    print(f\"Bucket OK: gs://{BUCKET_NAME}\")\n",
        "except NotFound:\n",
        "    raise SystemExit(\"❌ No se encontró el bucket. Revisa el nombre o el proyecto.\")\n",
        "\n",
        "# 2) Verificar objeto (CSV)\n",
        "blob = bucket.blob(DATA_PATH)\n",
        "if blob.exists(client):\n",
        "    print(f\"Archivo encontrado ✅ -> gs://{BUCKET_NAME}/{DATA_PATH}\")\n",
        "    blob.reload()  # fuerza actualización de metadatos, incluido tamaño\n",
        "    if blob.size is not None:\n",
        "        print(f\"Tamaño aproximado: {blob.size/1_048_576:.2f} MiB\")\n",
        "else:\n",
        "    raise SystemExit(\"❌ No existe el archivo especificado dentro del bucket/ruta.\")"
      ],
      "metadata": {
        "id": "-hfDvevZd5dS"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 1.5: Lectura de CSV directo desde GCS (pandas + gcsfs) ---\n",
        "import pandas as pd\n",
        "\n",
        "# Si tu CSV es grande, puedes usar nrows= para probar lectura parcial\n",
        "df = pd.read_csv(GS_URI, low_memory=False)   # añade nrows=10000 si quieres probar más rápido\n",
        "print(\"Filas, Columnas:\", df.shape)\n",
        "print(df.head(5))\n"
      ],
      "metadata": {
        "id": "g4CX7hC9fEo6"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 1.6: Prueba de escritura y lectura Parquet en GCS ---\n",
        "# Creamos una muestra mínima para verificar I/O\n",
        "sample = df.head(100).copy()\n",
        "parquet_uri = f\"gs://{BUCKET_NAME}/smoke_tests/sample.parquet\"\n",
        "\n",
        "# Guardar Parquet directamente en GCS\n",
        "sample.to_parquet(parquet_uri, index=False)\n",
        "print(\"Parquet subido a:\", parquet_uri)\n",
        "\n",
        "# Leer de vuelta (round-trip)\n",
        "roundtrip = pd.read_parquet(parquet_uri)\n",
        "print(\"Round-trip OK:\", roundtrip.shape)\n",
        "print(roundtrip.head(3))\n"
      ],
      "metadata": {
        "id": "IKbrRX9kfaBx"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "markdown",
      "source": [
        "### **Bloques de configuración - Estructura del Proyecto**"
      ],
      "metadata": {
        "id": "o8P8rgYkiDmy"
      }
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 2.1: Parámetros base del proyecto (edítalos si cambia algo) ---\n",
        "PROJECT_ID  = \"my-first-project\"                 # <-- tu Project ID exacto (o el que uses)\n",
        "BUCKET_NAME = \"sales-forecast-alejandro-2025\"    # <-- tu bucket\n",
        "REGION      = \"southamerica-east1\"               # informativo\n",
        "DATASET_URI = f\"gs://{BUCKET_NAME}/datasets/train.csv\"\n",
        "\n",
        "# Fechas y horizonte (corte fijo + horizonte de pronóstico)\n",
        "CUTOFF_DATE = \"2016-12-31\"     # entrenar <= esta fecha\n",
        "FORECAST_H  = 30               # días a predecir (puedes cambiar 7/30/90)\n",
        "\n",
        "print(\"Proyecto:\", PROJECT_ID)\n",
        "print(\"Bucket  :\", BUCKET_NAME)\n",
        "print(\"Región  :\", REGION)\n",
        "print(\"Dataset :\", DATASET_URI)\n",
        "print(\"Corte   :\", CUTOFF_DATE, \"| Horizonte:\", FORECAST_H)\n"
      ],
      "metadata": {
        "id": "yQxiP4xriMLq"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 2.2: Definir rutas canónicas (dentro de GCS) ---\n",
        "# Nota: son prefijos (carpetas lógicas). Las creaste a mano, aquí solo las referenciamos.\n",
        "\n",
        "PATHS = {\n",
        "    \"raw_csv\":        \"datasets/train.csv\",\n",
        "    \"processed_dir\":  \"features/\",\n",
        "    \"models_dir\":     \"models/\",\n",
        "    \"reports_dir\":    \"reports/\",\n",
        "    \"figures_dir\":    \"reports/figures/\",\n",
        "    \"configs_dir\":    \"configs/\",\n",
        "    # artefactos derivados\n",
        "    \"features_parquet\": \"features/train_features.parquet\",\n",
        "    \"metrics_json\":     \"reports/metrics.json\",\n",
        "    \"cv_table_csv\":     \"reports/cv_results.csv\",\n",
        "    \"forecast_parquet\": \"reports/forecast_30d.parquet\",\n",
        "}\n",
        "\n",
        "for k,v in PATHS.items():\n",
        "    print(f\"{k:18s} -> gs://{BUCKET_NAME}/{v}\")\n"
      ],
      "metadata": {
        "id": "X1jFCG1Bicey"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 2.3: Crear un config.yaml con el contrato y parámetros del pipeline ---\n",
        "import yaml\n",
        "from google.cloud import storage\n",
        "\n",
        "client = storage.Client(project=PROJECT_ID)\n",
        "bucket = client.bucket(BUCKET_NAME)\n",
        "\n",
        "CONFIG = {\n",
        "    \"project\": {\n",
        "        \"id\": PROJECT_ID,\n",
        "        \"bucket\": BUCKET_NAME,\n",
        "        \"region\": REGION\n",
        "    },\n",
        "    \"data\": {\n",
        "        \"source_csv\": f\"gs://{BUCKET_NAME}/{PATHS['raw_csv']}\",\n",
        "        \"schema\": {\n",
        "            \"date\": \"datetime64[ns]\",\n",
        "            \"store_nbr\": \"int32\",\n",
        "            \"family\": \"string\",          # luego cast a category\n",
        "            \"sales\": \"float32\",\n",
        "            \"onpromotion\": \"int16\"\n",
        "        },\n",
        "        \"series_keys\": [\"store_nbr\", \"family\"],\n",
        "        \"target\": \"sales\"\n",
        "    },\n",
        "    \"split\": {\n",
        "        \"cutoff_date\": CUTOFF_DATE,     # entrenar <= cutoff\n",
        "        \"forecast_horizon_days\": FORECAST_H\n",
        "    },\n",
        "    \"features\": {\n",
        "        \"calendar\": [\"year\",\"month\",\"weekday\",\"is_weekend\"],\n",
        "        \"lags\": [1,7,28],\n",
        "        \"rolling\": [{\"window\":7,\"fn\":\"mean\"},{\"window\":28,\"fn\":\"mean\"}],\n",
        "        \"use_onpromotion\": True,\n",
        "        \"categoricals\": [\"store_nbr\",\"family\"]   # se manejarán como category (no OHE masivo)\n",
        "    },\n",
        "    \"models\": {\n",
        "        \"baselines\": [\"naive_t1\",\"naive_t7\"],\n",
        "        \"candidates\": [\"linear\",\"random_forest\",\"lightgbm\",\"xgboost\"],\n",
        "        \"primary_metric\": \"rmse\",\n",
        "        \"metrics\": [\"mae\",\"rmse\",\"r2\"]\n",
        "    },\n",
        "    \"paths\": {k: f\"gs://{BUCKET_NAME}/{v}\" for k,v in PATHS.items()}\n",
        "}\n",
        "\n",
        "config_text = yaml.dump(CONFIG, sort_keys=False, allow_unicode=True)\n",
        "print(config_text)\n",
        "\n",
        "# Subir a GCS\n",
        "config_blob = bucket.blob(f\"{PATHS['configs_dir']}config.yaml\")\n",
        "config_blob.upload_from_string(config_text, content_type=\"text/yaml\")\n",
        "print(\"\\nSubido: gs://%s/%s\" % (BUCKET_NAME, f\"{PATHS['configs_dir']}config.yaml\"))\n"
      ],
      "metadata": {
        "id": "LjLL0z-iio2q"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 2.4: Round-trip del config (leer desde GCS) ---\n",
        "import yaml\n",
        "from google.cloud import storage\n",
        "\n",
        "# Es necesario obtener el blob nuevamente si la celda se ejecuta sola\n",
        "client = storage.Client(project=PROJECT_ID)\n",
        "bucket = client.bucket(BUCKET_NAME)\n",
        "config_blob = bucket.blob(f\"{PATHS['configs_dir']}config.yaml\")\n",
        "\n",
        "downloaded = config_blob.download_as_text()\n",
        "loaded = yaml.safe_load(downloaded)\n",
        "\n",
        "print(\"Clave principal:\", loaded[\"project\"][\"id\"])\n",
        "print(\"Fuente CSV    :\", loaded[\"data\"][\"source_csv\"])\n",
        "print(\"Corte         :\", loaded[\"split\"][\"cutoff_date\"])\n",
        "print(\"Horizon       :\", loaded[\"split\"][\"forecast_horizon_days\"])\n",
        "print(\"Métrica primaria:\", loaded[\"models\"][\"primary_metric\"])"
      ],
      "metadata": {
        "id": "83RWrmrii2BC"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 2.5 (revisado): Guardar freeze de paquetes con datetime.UTC ---\n",
        "import subprocess, datetime\n",
        "\n",
        "ts = datetime.datetime.now(datetime.UTC).strftime(\"%Y%m%d_%H%M%S\")\n",
        "freeze_txt = subprocess.check_output([\"pip\",\"freeze\"], text=True)\n",
        "\n",
        "from google.cloud import storage\n",
        "client = storage.Client(project=PROJECT_ID)\n",
        "bucket = client.bucket(BUCKET_NAME)\n",
        "\n",
        "freeze_blob = bucket.blob(f\"{PATHS['reports_dir']}env_freeze_{ts}.txt\")\n",
        "freeze_blob.upload_from_string(freeze_txt, content_type=\"text/plain\")\n",
        "print(\"Guardado freeze de pip en:\", f\"gs://{BUCKET_NAME}/{PATHS['reports_dir']}env_freeze_{ts}.txt\")\n"
      ],
      "metadata": {
        "id": "-fkggoy_i86C"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 2.6: Validación del config.yaml con Pydantic ---\n",
        "!pip -q install pydantic==2.8.2\n",
        "\n",
        "from pydantic import BaseModel, Field, ValidationError, field_validator\n",
        "from typing import List, Dict, Literal # Eliminado 'Any'\n",
        "\n",
        "# 1) Definimos el esquema esperado\n",
        "class ProjectCfg(BaseModel):\n",
        "    id: str\n",
        "    bucket: str\n",
        "    region: str\n",
        "\n",
        "class DataSchema(BaseModel):\n",
        "    date: Literal[\"datetime64[ns]\"]\n",
        "    store_nbr: Literal[\"int32\"]\n",
        "    family: Literal[\"string\"]\n",
        "    sales: Literal[\"float32\"]\n",
        "    onpromotion: Literal[\"int16\"]\n",
        "\n",
        "class DataCfg(BaseModel):\n",
        "    source_csv: str\n",
        "    schema: DataSchema\n",
        "    series_keys: List[Literal[\"store_nbr\",\"family\"]]\n",
        "    target: Literal[\"sales\"]\n",
        "\n",
        "class SplitCfg(BaseModel):\n",
        "    cutoff_date: str\n",
        "    forecast_horizon_days: int\n",
        "\n",
        "    @field_validator(\"cutoff_date\")\n",
        "    @classmethod\n",
        "    def check_date_format(cls, v):\n",
        "        # Formato YYYY-MM-DD\n",
        "        import re\n",
        "        if not re.fullmatch(r\"\\d{4}-\\d{2}-\\d{2}\", v):\n",
        "            raise ValueError(\"cutoff_date debe tener formato YYYY-MM-DD\")\n",
        "        return v\n",
        "\n",
        "    @field_validator(\"forecast_horizon_days\")\n",
        "    @classmethod\n",
        "    def check_horizon(cls, v):\n",
        "        if v <= 0 or v > 365:\n",
        "            raise ValueError(\"forecast_horizon_days debe estar entre 1 y 365\")\n",
        "        return v\n",
        "\n",
        "# Definimos el esquema para los elementos de la lista 'rolling'\n",
        "class RollingCfg(BaseModel):\n",
        "    window: int\n",
        "    fn: str # Cambiado de int a str para aceptar 'mean', etc.\n",
        "\n",
        "class FeaturesCfg(BaseModel):\n",
        "    calendar: List[Literal[\"year\",\"month\",\"weekday\",\"is_weekend\"]]\n",
        "    lags: List[int]\n",
        "    rolling: List[RollingCfg]  # Usamos la nueva clase RollingCfg\n",
        "    use_onpromotion: bool\n",
        "    categoricals: List[Literal[\"store_nbr\",\"family\"]]\n",
        "\n",
        "    @field_validator(\"lags\")\n",
        "    @classmethod\n",
        "    def check_lags(cls, v):\n",
        "        if any(x <= 0 for x in v):\n",
        "            raise ValueError(\"Todos los lags deben ser > 0\")\n",
        "        return v\n",
        "\n",
        "class ModelsCfg(BaseModel):\n",
        "    baselines: List[Literal[\"naive_t1\",\"naive_t7\"]]\n",
        "    candidates: List[Literal[\"linear\",\"random_forest\",\"lightgbm\",\"xgboost\"]]\n",
        "    primary_metric: Literal[\"mae\",\"rmse\",\"r2\"]\n",
        "    metrics: List[Literal[\"mae\",\"rmse\",\"r2\"]]\n",
        "\n",
        "class ConfigSchema(BaseModel):\n",
        "    project: ProjectCfg\n",
        "    data: DataCfg\n",
        "    split: SplitCfg\n",
        "    features: FeaturesCfg\n",
        "    models: ModelsCfg\n",
        "    paths: Dict[str, str]\n",
        "\n",
        "# 2) Descargamos y validamos el YAML ya subido\n",
        "import yaml\n",
        "config_blob = bucket.blob(f\"{PATHS['configs_dir']}config.yaml\")\n",
        "cfg_text = config_blob.download_as_text()\n",
        "cfg = yaml.safe_load(cfg_text)\n",
        "\n",
        "try:\n",
        "    # Usamos model_validate que es el método recomendado en Pydantic v2+\n",
        "    valid_cfg = ConfigSchema.model_validate(cfg)\n",
        "    print(\"✅ Config válido. Resumen:\")\n",
        "    print(\" - Proyecto:\", valid_cfg.project.id)\n",
        "    print(\" - Bucket  :\", valid_cfg.project.bucket)\n",
        "    print(\" - CSV     :\", valid_cfg.data.source_csv)\n",
        "    print(\" - Corte   :\", valid_cfg.split.cutoff_date)\n",
        "    print(\" - Horizonte:\", valid_cfg.split.forecast_horizon_days, \"días\")\n",
        "    print(\" - Métrica primaria:\", valid_cfg.models.primary_metric)\n",
        "except ValidationError as e:\n",
        "    print(\"❌ Config inválido. Detalles:\")\n",
        "    print(e)\n",
        "    raise SystemExit(\"Corrige el config.yaml según los errores anteriores.\")"
      ],
      "metadata": {
        "id": "ByYwyPDZl3AL"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 2.7: Chequeos adicionales útiles ---\n",
        "from urllib.parse import urlparse\n",
        "\n",
        "# 1) Verificar que source_csv apunte a tu bucket elegido\n",
        "u = urlparse(valid_cfg.data.source_csv)\n",
        "if u.scheme != \"gs\" or u.netloc != BUCKET_NAME:\n",
        "    raise SystemExit(f\"❌ source_csv no apunta a tu bucket: {valid_cfg.data.source_csv}\")\n",
        "\n",
        "# 2) Asegurar que las rutas de 'paths' comienzan con 'gs://<bucket>/'\n",
        "for name, path in valid_cfg.paths.items():\n",
        "    if not path.startswith(f\"gs://{BUCKET_NAME}/\"):\n",
        "        raise SystemExit(f\"❌ Path mal formado en '{name}': {path}\")\n",
        "\n",
        "print(\"Chequeos extra OK ✅\")"
      ],
      "metadata": {
        "id": "uctdkwu8osEr"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 3.1: Cargar config validado y preparar mapas de dtype ---\n",
        "import yaml, pandas as pd, numpy as np\n",
        "from google.cloud import storage\n",
        "\n",
        "# Si vienes del Bloque 2.6, 'valid_cfg' ya existe; si no, lo recargamos\n",
        "client = storage.Client(project=PROJECT_ID)\n",
        "bucket = client.bucket(BUCKET_NAME)\n",
        "cfg_blob = bucket.blob(f\"{PATHS['configs_dir']}config.yaml\")\n",
        "cfg = yaml.safe_load(cfg_blob.download_as_text())\n",
        "\n",
        "# Validación cruzada rápida (consistencia básica)\n",
        "primary = cfg[\"models\"][\"primary_metric\"]\n",
        "if primary not in cfg[\"models\"][\"metrics\"]:\n",
        "    raise SystemExit(f\"❌ primary_metric '{primary}' no está en metrics {cfg['models']['metrics']}\")\n",
        "\n",
        "# Mapear a dtypes de pandas\n",
        "schema = cfg[\"data\"][\"schema\"]\n",
        "DTYPE_MAP = {\n",
        "    \"int16\": \"int16\",\n",
        "    \"int32\": \"int32\",\n",
        "    \"float32\": \"float32\",\n",
        "    \"string\": \"string\",\n",
        "}\n",
        "pd_dtypes = {\n",
        "    \"store_nbr\": DTYPE_MAP[schema[\"store_nbr\"]],\n",
        "    \"family\":    DTYPE_MAP[schema[\"family\"]],\n",
        "    \"sales\":     DTYPE_MAP[schema[\"sales\"]],\n",
        "    \"onpromotion\": DTYPE_MAP[schema[\"onpromotion\"]],\n",
        "}\n",
        "parse_dates = [\"date\"]\n",
        "source_uri  = cfg[\"data\"][\"source_csv\"]\n",
        "\n",
        "series_keys = cfg[\"data\"][\"series_keys\"]\n",
        "target_col  = cfg[\"data\"][\"target\"]\n",
        "\n",
        "print(\"Config OK →\", source_uri)\n",
        "print(\"Dtypes    →\", pd_dtypes)\n",
        "print(\"Series    →\", series_keys, \" | Target:\", target_col)\n"
      ],
      "metadata": {
        "id": "5-r-x1UwqG7j"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 3.2: Lectura con contrato de columnas, cast y memoria ---\n",
        "usecols = [\"date\",\"store_nbr\",\"family\",\"sales\",\"onpromotion\"]\n",
        "\n",
        "# 1) Verificar cabecera sin traer datos (nrows=0)\n",
        "hdr = pd.read_csv(source_uri, nrows=0)\n",
        "missing = [c for c in usecols if c not in hdr.columns]\n",
        "if missing:\n",
        "    raise SystemExit(f\"❌ Faltan columnas requeridas: {missing}\")\n",
        "\n",
        "# 2) Cargar completo con dtypes y parseo de fechas\n",
        "df = pd.read_csv(\n",
        "    source_uri,\n",
        "    usecols=usecols,\n",
        "    dtype=pd_dtypes,\n",
        "    parse_dates=parse_dates,\n",
        "    infer_datetime_format=True,\n",
        "    na_values=[\"\", \"na\", \"NA\", \"null\", \"NULL\"],\n",
        "    low_memory=False,\n",
        ")\n",
        "\n",
        "# Normalizar categorías\n",
        "df[\"family\"] = df[\"family\"].astype(\"string\")\n",
        "\n",
        "# Reporte de memoria\n",
        "def mem_megabytes(x):\n",
        "    return x.memory_usage(deep=True).sum() / (1024**2)\n",
        "\n",
        "print(f\"Shape: {df.shape} | Memoria: {mem_megabytes(df):.2f} MiB\")\n",
        "print(df.head(3))\n"
      ],
      "metadata": {
        "id": "VFUdZ5YaqPri"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 3.3: QA básico ---\n",
        "# Orden canónico\n",
        "df = df.sort_values([\"store_nbr\",\"family\",\"date\"]).reset_index(drop=True)\n",
        "\n",
        "# Duplicados por llave (date + serie)\n",
        "dup_mask = df.duplicated(subset=[\"store_nbr\",\"family\",\"date\"], keep=False)\n",
        "dups = df.loc[dup_mask, [\"store_nbr\",\"family\",\"date\"]].copy()\n",
        "\n",
        "# Nulos críticos\n",
        "nulls = df[[\"date\",\"sales\"]].isna().sum().rename(\"n_nulls\").to_frame()\n",
        "\n",
        "# Rangos: sales >= 0 ; onpromotion >= 0 (si es conteo/flag)\n",
        "range_bad = {\n",
        "    \"sales_negatives\": int((df[\"sales\"] < 0).sum()),\n",
        "    \"onpromo_negatives\": int((df[\"onpromotion\"] < 0).sum()),\n",
        "}\n",
        "\n",
        "print(\"Duplicados:\", len(dups))\n",
        "print(\"Nulos críticos:\\n\", nulls)\n",
        "print(\"Rangos fuera:\", range_bad)\n"
      ],
      "metadata": {
        "id": "H6Gupqb9qi-a"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 3.4: Cobertura histórica y alertas ---\n",
        "# Cobertura por serie\n",
        "grp = df.groupby(series_keys, as_index=False).agg(\n",
        "    start=(\"date\",\"min\"),\n",
        "    end=(\"date\",\"max\"),\n",
        "    n_rows=(\"date\",\"size\"),\n",
        ")\n",
        "grp[\"days\"] = (grp[\"end\"] - grp[\"start\"]).dt.days + 1\n",
        "\n",
        "# Nivel de alerta según días de cobertura\n",
        "def coverage_level(days: int) -> str:\n",
        "    if days < 180:      return \"❌ bloqueado (<6m)\"\n",
        "    if days < 365:      return \"⚠️ riesgo alto (6–12m)\"\n",
        "    if days < 730:      return \"✅ recomendado (12–24m)\"\n",
        "    if days <= 1825:    return \"🟢 óptimo (24–60m)\"\n",
        "    return \"⚠️ antiguo/drift (>60m)\"\n",
        "\n",
        "grp[\"coverage_level\"] = grp[\"days\"].apply(coverage_level)\n",
        "\n",
        "# Resumen global\n",
        "levels_counts = grp[\"coverage_level\"].value_counts().to_dict()\n",
        "share_ge_12m = (grp[\"days\"] >= 365).mean()*100\n",
        "\n",
        "print(\"Cobertura por serie (primeras 5):\")\n",
        "print(grp.head())\n",
        "\n",
        "print(\"\\nResumen de niveles:\")\n",
        "for k,v in levels_counts.items():\n",
        "    print(f\" - {k}: {v} series\")\n",
        "print(f\"\\n% series con ≥12 meses: {share_ge_12m:.1f}%\")\n"
      ],
      "metadata": {
        "id": "0VHwa5a6qozy"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 3.5: Persistir QA en GCS ---\n",
        "import io, json\n",
        "from datetime import datetime, UTC\n",
        "\n",
        "ts = datetime.now(UTC).strftime(\"%Y%m%d_%H%M%S\")\n",
        "\n",
        "# 1) Duplicados\n",
        "dup_blob = bucket.blob(f\"{PATHS['reports_dir']}qa_duplicates_{ts}.csv\")\n",
        "if len(dups):\n",
        "    buf = io.StringIO()\n",
        "    dups.to_csv(buf, index=False)\n",
        "    dup_blob.upload_from_string(buf.getvalue(), content_type=\"text/csv\")\n",
        "    print(\"Subido:\", dup_blob.name)\n",
        "else:\n",
        "    print(\"Sin duplicados por llave.\")\n",
        "\n",
        "# 2) Nulos\n",
        "nulls_blob = bucket.blob(f\"{PATHS['reports_dir']}qa_nulls_{ts}.csv\")\n",
        "buf = io.StringIO()\n",
        "nulls.to_csv(buf)\n",
        "nulls_blob.upload_from_string(buf.getvalue(), content_type=\"text/csv\")\n",
        "print(\"Subido:\", nulls_blob.name)\n",
        "\n",
        "# 3) Cobertura\n",
        "cov_blob = bucket.blob(f\"{PATHS['reports_dir']}qa_coverage_{ts}.csv\")\n",
        "buf = io.StringIO()\n",
        "grp.to_csv(buf, index=False)\n",
        "cov_blob.upload_from_string(buf.getvalue(), content_type=\"text/csv\")\n",
        "print(\"Subido:\", cov_blob.name)\n",
        "\n",
        "# 4) Resumen JSON\n",
        "summary = {\n",
        "    \"rows\": int(len(df)),\n",
        "    \"n_series\": int(len(grp)),\n",
        "    \"levels_counts\": levels_counts,\n",
        "    \"pct_series_ge_12m\": round(share_ge_12m, 2),\n",
        "    \"range_violations\": range_bad,\n",
        "    \"n_duplicates\": int(len(dups)),\n",
        "}\n",
        "sum_blob = bucket.blob(f\"{PATHS['reports_dir']}qa_summary_{ts}.json\")\n",
        "sum_blob.upload_from_string(json.dumps(summary, ensure_ascii=False, indent=2), content_type=\"application/json\")\n",
        "print(\"Subido:\", sum_blob.name)\n"
      ],
      "metadata": {
        "id": "NSU3nVn-quPi"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "markdown",
      "source": [
        "**⚙️ Bloque 4.1 — Cargar dataset y variables del config.yaml**"
      ],
      "metadata": {
        "id": "rywjq8Y2sCrK"
      }
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 4.1: Cargar dataset y parámetros del config.yaml ---\n",
        "import pandas as pd, yaml\n",
        "from google.cloud import storage\n",
        "\n",
        "cfg = yaml.safe_load(bucket.blob(f\"{PATHS['configs_dir']}config.yaml\").download_as_text())\n",
        "\n",
        "CUTOFF_DATE = pd.Timestamp(cfg[\"split\"][\"cutoff_date\"])\n",
        "FORECAST_H  = cfg[\"split\"][\"forecast_horizon_days\"]\n",
        "source_uri  = cfg[\"data\"][\"source_csv\"]\n",
        "series_keys = cfg[\"data\"][\"series_keys\"]\n",
        "target_col  = cfg[\"data\"][\"target\"]\n",
        "\n",
        "# Cargar dataset pre-limpiado\n",
        "df = pd.read_csv(source_uri, parse_dates=[\"date\"], low_memory=False)\n",
        "\n",
        "print(\"Corte temporal fijo:\", CUTOFF_DATE.strftime(\"%Y-%m-%d\"))\n",
        "print(\"Horizonte de predicción:\", FORECAST_H, \"días\")\n",
        "print(\"Shape general:\", df.shape)\n",
        "print(df.head(3))\n"
      ],
      "metadata": {
        "id": "eNRAjYjrsEw8"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 4.2: División temporal con corte fijo ---\n",
        "train = df[df[\"date\"] <= CUTOFF_DATE].copy()\n",
        "test  = df[df[\"date\"] >  CUTOFF_DATE].copy()\n",
        "\n",
        "print(\"Train:\", train[\"date\"].min(), \"→\", train[\"date\"].max(), \"| Filas:\", len(train))\n",
        "print(\"Test :\", test[\"date\"].min(),  \"→\", test[\"date\"].max(),  \"| Filas:\", len(test))\n",
        "print(f\"Porcentaje test: {len(test)/len(df)*100:.2f}%\")\n"
      ],
      "metadata": {
        "id": "gmHd0ghLvkab"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 4.3: Features de calendario ---\n",
        "train[\"year\"]       = train[\"date\"].dt.year\n",
        "train[\"month\"]      = train[\"date\"].dt.month\n",
        "train[\"day\"]        = train[\"date\"].dt.day\n",
        "train[\"weekday\"]    = train[\"date\"].dt.weekday  # 0 = lunes\n",
        "train[\"is_weekend\"] = (train[\"weekday\"] >= 5).astype(\"int8\")\n",
        "\n",
        "print(train[[\"date\",\"year\",\"month\",\"weekday\",\"is_weekend\"]].head())\n"
      ],
      "metadata": {
        "id": "h109N4ekvo-a"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 4.4: Lags y rolling means ---\n",
        "import numpy as np\n",
        "\n",
        "lags = cfg[\"features\"][\"lags\"]\n",
        "rolls = cfg[\"features\"][\"rolling\"]\n",
        "\n",
        "train = train.sort_values(series_keys + [\"date\"])\n",
        "\n",
        "for lag in lags:\n",
        "    train[f\"lag_{lag}\"] = train.groupby(series_keys)[target_col].shift(lag)\n",
        "\n",
        "for r in rolls:\n",
        "    w = r[\"window\"]\n",
        "    fn = r[\"fn\"]\n",
        "    if fn == \"mean\":\n",
        "        train[f\"roll_mean_{w}\"] = (\n",
        "            train.groupby(series_keys)[target_col]\n",
        "            .shift(1)\n",
        "            .rolling(window=w, min_periods=1)\n",
        "            .mean()\n",
        "        )\n",
        "    elif fn == \"sum\":\n",
        "        train[f\"roll_sum_{w}\"] = (\n",
        "            train.groupby(series_keys)[target_col]\n",
        "            .shift(1)\n",
        "            .rolling(window=w, min_periods=1)\n",
        "            .sum()\n",
        "        )\n",
        "\n",
        "# Reporte de columnas generadas\n",
        "new_cols = [c for c in train.columns if c not in df.columns]\n",
        "print(\"Features nuevas:\", new_cols)\n",
        "print(train[new_cols + [target_col]].head(10))\n"
      ],
      "metadata": {
        "id": "1nFum92JvuWq"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 4.5: Guardar dataset entrenable (Parquet) ---\n",
        "feature_uri = f\"gs://{BUCKET_NAME}/{PATHS['features_parquet']}\"\n",
        "train.to_parquet(feature_uri, index=False)\n",
        "print(\"Train features subido a:\", feature_uri)\n",
        "\n",
        "# Validar round-trip rápido\n",
        "check = pd.read_parquet(feature_uri)\n",
        "print(\"Round-trip:\", check.shape)\n"
      ],
      "metadata": {
        "id": "p8GnRr--v6li"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 4.6: Validación de integridad de features ---\n",
        "cols_nulls = train[new_cols].isna().mean().sort_values(ascending=False)\n",
        "print(\"Porcentaje de nulos por feature:\")\n",
        "print(cols_nulls)\n",
        "\n",
        "print(\"\\nResumen final:\")\n",
        "print(\"Total columnas:\", len(train.columns))\n",
        "print(\"Periodo:\", train['date'].min(), \"→\", train['date'].max())\n",
        "print(\"Shape final:\", train.shape)\n"
      ],
      "metadata": {
        "id": "atI7U2yHwfGT"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "markdown",
      "source": [
        "* 🧩 Bloque 5.1 — Dependencias de modelado *"
      ],
      "metadata": {
        "id": "JbJB-4wb0Riq"
      }
    },
    {
      "cell_type": "code",
      "source": [
        "# Fijar versiones compatibles\n",
        "!pip -q uninstall -y umap-learn\n",
        "!pip -q install \"scikit-learn==1.5.2\" \"xgboost==2.1.1\"\n",
        "\n",
        "import sklearn, xgboost\n",
        "print(\"sklearn:\", sklearn.__version__, \"| xgboost:\", xgboost.__version__)\n"
      ],
      "metadata": {
        "id": "TyOzLivy0WDs"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 5.2: Features full-period + split temporal ---\n",
        "import pandas as pd, yaml\n",
        "from google.cloud import storage\n",
        "\n",
        "cfg = yaml.safe_load(bucket.blob(f\"{PATHS['configs_dir']}config.yaml\").download_as_text())\n",
        "CUTOFF_DATE = pd.Timestamp(cfg[\"split\"][\"cutoff_date\"])\n",
        "source_uri  = cfg[\"data\"][\"source_csv\"]\n",
        "series_keys = cfg[\"data\"][\"series_keys\"]\n",
        "target_col  = cfg[\"data\"][\"target\"]\n",
        "\n",
        "lags = cfg[\"features\"][\"lags\"]\n",
        "rolls = cfg[\"features\"][\"rolling\"]\n",
        "\n",
        "# Cargar full dataset (ya limpio del Bloque 3)\n",
        "df = pd.read_csv(source_uri, parse_dates=[\"date\"], low_memory=False)\n",
        "\n",
        "# Generar features para TODO el período\n",
        "full = df.sort_values(series_keys + [\"date\"]).copy()\n",
        "\n",
        "# Generar features de calendario para TODO el período\n",
        "full[\"year\"] = full[\"date\"].dt.year\n",
        "full[\"month\"] = full[\"date\"].dt.month\n",
        "full[\"day\"] = full[\"date\"].dt.day\n",
        "full[\"weekday\"] = full[\"date\"].dt.weekday  # 0 = lunes\n",
        "full[\"is_weekend\"] = (full[\"weekday\"] >= 5).astype(\"int8\")\n",
        "\n",
        "for lag in lags:\n",
        "    full[f\"lag_{lag}\"] = full.groupby(series_keys)[target_col].shift(lag)\n",
        "\n",
        "for r in rolls:\n",
        "    w, fn = r[\"window\"], r[\"fn\"]\n",
        "    if fn == \"mean\":\n",
        "        full[f\"roll_mean_{w}\"] = (\n",
        "            full.groupby(series_keys)[target_col]\n",
        "                .shift(1).rolling(window=w, min_periods=1).mean()\n",
        "        )\n",
        "    elif fn == \"sum\":\n",
        "        full[f\"roll_sum_{w}\"] = (\n",
        "            full.groupby(series_keys)[target_col]\n",
        "                .shift(1).rolling(window=w, min_periods=1).sum()\n",
        "        )\n",
        "\n",
        "# Split temporal\n",
        "train = full[full[\"date\"] <= CUTOFF_DATE].copy()\n",
        "test  = full[full[\"date\"] >  CUTOFF_DATE].copy()\n",
        "\n",
        "# Columnas de entrada (numéricas + categóricas)\n",
        "num_cols = [\"year\",\"month\",\"day\",\"weekday\",\"is_weekend\"] + \\\n",
        "           [c for c in full.columns if c.startswith(\"lag_\") or c.startswith(\"roll_\")]\n",
        "\n",
        "cat_cols = cfg[\"features\"][\"categoricals\"]  # [\"store_nbr\",\"family\"]\n",
        "\n",
        "# Para evitar valores faltantes en el train (primeros días por lags):\n",
        "feat_cols = num_cols + cat_cols\n",
        "train = train.dropna(subset=[c for c in feat_cols if c.startswith((\"lag_\",\"roll_\"))])\n",
        "\n",
        "X_train = train[feat_cols].copy()\n",
        "y_train = train[target_col].astype(\"float32\").copy()\n",
        "\n",
        "X_test  = test[feat_cols].copy()\n",
        "y_test  = test[target_col].astype(\"float32\").copy()\n",
        "\n",
        "print(\"X_train:\", X_train.shape, \"| y_train:\", y_train.shape)\n",
        "print(\"X_test :\", X_test.shape,  \"| y_test :\", y_test.shape)"
      ],
      "metadata": {
        "id": "l-lGFgSL26hE"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 5.3: Baselines temporales ---\n",
        "import numpy as np\n",
        "from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score\n",
        "\n",
        "def evaluate(y_true, y_pred):\n",
        "    mae  = mean_absolute_error(y_true, y_pred)\n",
        "    mse = mean_squared_error(y_true, y_pred) # Calculate MSE first\n",
        "    rmse = np.sqrt(mse) # Calculate RMSE manually\n",
        "    r2   = r2_score(y_true, y_pred)\n",
        "    return {\"MAE\": mae, \"RMSE\": rmse, \"R2\": r2}\n",
        "\n",
        "# naive_t1: predice ventas del día anterior por serie\n",
        "tmp = full.sort_values(series_keys + [\"date\"]).copy()\n",
        "tmp[\"naive_t1\"] = tmp.groupby(series_keys)[target_col].shift(1)\n",
        "pred_t1 = tmp.loc[tmp[\"date\"] > CUTOFF_DATE, \"naive_t1\"].to_numpy(dtype=\"float32\")\n",
        "base_t1 = evaluate(y_test, pred_t1)\n",
        "\n",
        "# naive_t7: predice ventas del mismo día de la semana anterior por serie\n",
        "tmp[\"naive_t7\"] = tmp.groupby(series_keys)[target_col].shift(7)\n",
        "pred_t7 = tmp.loc[tmp[\"date\"] > CUTOFF_DATE, \"naive_t7\"].to_numpy(dtype=\"float32\")\n",
        "base_t7 = evaluate(y_test, pred_t7)\n",
        "\n",
        "print(\"Baseline naive_t1:\", base_t1)\n",
        "print(\"Baseline naive_t7:\", base_t7)"
      ],
      "metadata": {
        "id": "kpMISgJA3n1E"
      },
      "execution_count": null,
      "outputs": []
    },
    {
      "cell_type": "code",
      "source": [
        "# --- Bloque 5.4 (versión equivalente y segura en RAM) ---\n",
        "from sklearn.compose import ColumnTransformer\n",
        "from sklearn.preprocessing import OneHotEncoder\n",
        "from sklearn.pipeline import Pipeline\n",
        "from sklearn.linear_model import LinearRegression\n",
        "from xgboost import XGBRegressor\n",
        "\n",
        "num_features = [c for c in feat_cols if c not in cat_cols]\n",
        "cat_features = cat_cols  # [\"store_nbr\",\"family\"]\n",
        "\n",
        "# One-Hot esparso (idéntico matemáticamente al denso, pero no ocupa RAM monstruosa)\n",
        "preprocess = ColumnTransformer(\n",
        "    transformers=[\n",
        "        (\"num\", \"passthrough\", num_features),\n",
        "        (\"cat\", OneHotEncoder(handle_unknown=\"ignore\", sparse_output=True), cat_features),\n",
        "    ],\n",
        "    remainder=\"drop\",\n",
        ")\n",
        "\n",
        "results = []\n",
        "\n",
        "# 1) Linear (acepta matrices esparsas)\n",
        "pipe_lin = Pipeline([\n",
        "    (\"prep\", preprocess),\n",
        "    (\"model\", LinearRegression())\n",
        "])\n",
        "pipe_lin.fit(X_train, y_train)\n",
        "pred_lin = pipe_lin.predict(X_test)\n",
        "res_lin  = evaluate(y_test, pred_lin)\n",
        "results.append((\"Linear\", res_lin))\n",
        "\n",
        "# 2) XGBoost (CPU, hist)\n",
        "pipe_xgb = Pipeline([\n",
        "    (\"prep\", preprocess),\n",
        "    (\"model\", XGBRegressor(\n",
        "        n_estimators=500,      # puedes bajar a 300 para acelerar pruebas\n",
        "        max_depth=8,\n",
        "        learning_rate=0.05,\n",
        "        subsample=0.8,\n",
        "        colsample_bytree=0.8,\n",
        "        tree_method=\"hist\",    # CPU; si más adelante hay GPU: \"gpu_hist\"\n",
        "        random_state=42,\n",
        "        n_jobs=-1\n",
        "    )),\n",
        "])\n",
        "pipe_xgb.fit(X_train, y_train)\n",
        "pred_xgb = pipe_xgb.predict(X_test)\n",
        "res_xgb  = evaluate(y_test, pred_xgb)\n",
        "results.append((\"XGBoost\", res_xgb))\n",
        "\n",
        "print(\"\\nResultados:\")\n",
        "for name, m in results:\n",
        "    print(f\"{name:12s} | MAE: {m['MAE']:.4f} | RMSE: {m['RMSE']:.4f} | R2: {m['R2']:.4f}\")\n"
      ],
      "metadata": {
        "id": "TN_Blht44Ncc"
      },
      "execution_count": null,
      "outputs": []
    }
  ]
}