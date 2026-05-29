import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

conexion = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    database=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    port=os.getenv("DB_PORT")
)

cursor = conexion.cursor()

cursor.execute("CREATE SCHEMA IF NOT EXISTS raw")
cursor.execute("CREATE SCHEMA IF NOT EXISTS staging")
cursor.execute("CREATE SCHEMA IF NOT EXISTS marts")

cursor.execute("DROP TABLE IF EXISTS raw.raw_generacion CASCADE")
cursor.execute("DROP TABLE IF EXISTS raw.raw_demanda CASCADE")

cursor.execute("""
CREATE TABLE raw.raw_generacion (
    id SERIAL PRIMARY KEY,
    fecha DATE,
    fecha_hora TIMESTAMP,
    categoria VARCHAR(100),
    tipo_energia VARCHAR(150),
    valor_mwh NUMERIC(14,3),
    porcentaje NUMERIC(10,4),
    renovable BOOLEAN,
    raw_json JSONB,
    fecha_carga TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

cursor.execute("""
CREATE TABLE raw.raw_demanda (
    id SERIAL PRIMARY KEY,
    fecha DATE,
    fecha_hora TIMESTAMP,
    tipo_demanda VARCHAR(150),
    valor_mw NUMERIC(14,3),
    raw_json JSONB,
    fecha_carga TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

conexion.commit()

print("Schemas y tablas RAW de energía creadas correctamente")

cursor.close()
conexion.close()
