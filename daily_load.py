import os
import random
import psycopg2
from faker import Faker
from dotenv import load_dotenv

load_dotenv()
fake = Faker("es_ES")

conexion = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    database=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    port=os.getenv("DB_PORT")
)

cursor = conexion.cursor()

datos_generados = []

for _ in range(80):
    nombre = fake.name()
    edad = str(random.randint(18, 80))
    email = fake.email()
    ciudad = fake.city()
    salario = str(round(random.uniform(18000, 90000), 2))

    datos_generados.append((nombre, edad, email, ciudad, salario))

# Añadir duplicados
for _ in range(10):
    datos_generados.append(random.choice(datos_generados))

# Añadir nulos
for _ in range(10):
    datos_generados.append((
        fake.name(),
        None,
        fake.email(),
        None,
        None
    ))

for nombre, edad, email, ciudad, salario in datos_generados:
    cursor.execute("""
        INSERT INTO raw_usuarios
        (nombre, edad, email, ciudad, salario)
        VALUES (%s, %s, %s, %s, %s)
    """, (
        nombre,
        edad,
        email,
        ciudad,
        salario
    ))

conexion.commit()

print("Datos RAW con nulos y duplicados insertados correctamente")

cursor.close()
conexion.close()
