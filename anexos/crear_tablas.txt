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

# Eliminar tablas/vistas anteriores
cursor.execute("DROP VIEW IF EXISTS usuarios_transformados CASCADE")
cursor.execute("DROP VIEW IF EXISTS stg_usuarios CASCADE")
cursor.execute("DROP TABLE IF EXISTS raw_usuarios CASCADE")

# Tabla RAW (datos sucios)
cursor.execute("""
CREATE TABLE raw_usuarios (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100),
    edad VARCHAR(20),
    email VARCHAR(150),
    ciudad VARCHAR(100),
    salario VARCHAR(30),
    fecha_carga TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

# Tabla STAGING (datos limpios)
cursor.execute("""
CREATE TABLE stg_usuarios (
    id INT,
    nombre VARCHAR(100),
    edad INT,
    email VARCHAR(150),
    ciudad VARCHAR(100),
    salario NUMERIC(10,2),
    fecha_carga TIMESTAMP
)
""")

conexion.commit()

print("Tablas RAW y STAGING creadas correctamente")

cursor.close()
conexion.close()
