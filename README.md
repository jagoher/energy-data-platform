# ⚡ Energy Data Platform

Proyecto de ingeniería de datos para la ingesta, transformación, orquestación y visualización de datos energéticos de España utilizando la API pública de REData.

## 📌 Objetivo

Construir una plataforma end-to-end capaz de:

* Extraer datos energéticos desde la API de REData.
* Almacenar datos RAW en PostgreSQL.
* Transformar los datos mediante dbt.
* Orquestar procesos con Apache Airflow.
* Visualizar resultados en Metabase.
* Gestionar el proyecto mediante Git y GitHub.

---

## 🏗 Arquitectura

```text
REData API
    ↓
Python ETL
    ↓
PostgreSQL (RAW)
    ↓
dbt (Staging + Marts)
    ↓
Apache Airflow
    ↓
Metabase Dashboard
```

---

## 🛠 Tecnologías utilizadas

* Python
* PostgreSQL
* Docker & Docker Compose
* dbt Core
* Apache Airflow
* Metabase
* Git / GitHub

---

## 📂 Estructura del proyecto

```text
compose-demo/
│
├── api_energy_load.py
├── crear_tablas_energia.py
├── docker-compose.yml
├── requirements.txt
│
├── dags/
│   ├── pipeline_energia.py
│   └── pipeline_dbt.py
│
├── dbt/
│   └── demo_dbt/
│       ├── models/
│       │   ├── staging/
│       │   └── marts/
│       └── dbt_project.yml
│
└── anexos/
```

---

## 📊 Modelo de datos

### RAW

#### raw.raw_generacion

Datos de generación eléctrica por tecnología.

#### raw.raw_demanda

Datos de demanda eléctrica.

---

### MARTS

#### marts.mart_demanda_diaria

Agregación diaria de demanda eléctrica.

Columnas principales:

* fecha
* demanda_total_mw
* demanda_media_mw

#### marts.mart_mix_energetico_diario

Agregación diaria por tecnología energética.

Columnas principales:

* fecha
* tipo_energia
* total_mwh
* renovable

---

## 🔄 Pipeline Airflow

DAG principal:

```text
pipeline_energia
```

Flujo:

```text
api_energy_load
      ↓
dbt_run
      ↓
dbt_test
      ↓
notify_success
```

---

## 📈 Dashboard Metabase

Dashboard:

```text
Dashboard Energía España
```

Visualizaciones:

* Evolución de la demanda eléctrica diaria.
* Mix energético por tecnología.

---

## 🚀 Ejecución

### Levantar servicios

```bash
docker compose up -d
```

### Ejecutar carga manual

```bash
docker compose run --rm app python api_energy_load.py
```

### Ejecutar dbt

```bash
docker compose run --rm app dbt run
```

### Acceder a herramientas

| Herramienta | URL                   |
| ----------- | --------------------- |
| Airflow     | http://localhost:8082 |
| Metabase    | http://localhost:3000 |
| CloudBeaver | http://localhost:8081 |

---

## 🔐 Variables de entorno

Crear un archivo `.env` basado en `.env.example`.

Ejemplo:

```env
DB_HOST=postgresdb
DB_PORT=5432
DB_NAME=basedatos
DB_USER=adminjon
DB_PASSWORD=tu_password
```

---

## 📌 Funcionalidades implementadas

* Ingesta incremental desde REData.
* Almacenamiento RAW en PostgreSQL.
* Transformaciones con dbt.
* Validaciones mediante dbt test.
* Orquestación con Airflow.
* Visualización con Metabase.
* Control de versiones con Git y GitHub.

---

## 👨‍💻 Autor

Jon Gorritxo

GitHub: https://github.com/jagoher
