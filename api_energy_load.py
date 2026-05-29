import os
import json
import requests
import psycopg2
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://apidatos.ree.es/es/datos"

FECHA_FIN = datetime.now().date()
FECHA_INICIO = FECHA_FIN - timedelta(days=7)

START_DATE = f"{FECHA_INICIO}T00:00"
END_DATE = f"{FECHA_FIN}T23:59"

HEADERS = {
    "Accept": "application/json",
    "Content-Type": "application/json"
}


def conectar():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        port=os.getenv("DB_PORT")
    )


def llamar_api(endpoint, params):
    url = f"{BASE_URL}/{endpoint}"
    response = requests.get(url, headers=HEADERS, params=params, timeout=30)
    response.raise_for_status()
    return response.json()


def cargar_generacion(cursor, data):
    included = data.get("included", [])

    for bloque in included:
        categoria = bloque.get("type")
        contenidos = bloque.get("attributes", {}).get("content", [])

        for tecnologia in contenidos:
            atributos = tecnologia.get("attributes", {})
            tipo_energia = atributos.get("title")
            values = atributos.get("values", [])

            for item in values:
                fecha_hora = item.get("datetime")
                valor = item.get("value")
                porcentaje = item.get("percentage")

                if fecha_hora:
                    fecha = fecha_hora[:10]
                else:
                    fecha = None

                renovable = categoria == "Renovable"

                cursor.execute("""
                    INSERT INTO raw.raw_generacion
                    (
                        fecha,
                        fecha_hora,
                        categoria,
                        tipo_energia,
                        valor_mwh,
                        porcentaje,
                        renovable,
                        raw_json
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    fecha,
                    fecha_hora,
                    categoria,
                    tipo_energia,
                    valor,
                    porcentaje,
                    renovable,
                    json.dumps(item)
                ))


def cargar_demanda(cursor, data):
    included = data.get("included", [])

    for bloque in included:
        attributes = bloque.get("attributes", {})
        title = attributes.get("title")
        values = attributes.get("values", [])

        for item in values:
            fecha_hora = item.get("datetime")
            valor = item.get("value")

            if fecha_hora:
                fecha = fecha_hora[:10]
            else:
                fecha = None

            cursor.execute("""
                INSERT INTO raw.raw_demanda
                (
                    fecha,
                    fecha_hora,
                    tipo_demanda,
                    valor_mw,
                    raw_json
                )
                VALUES (%s, %s, %s, %s, %s)
            """, (
                fecha,
                fecha_hora,
                title,
                valor,
                json.dumps(item)
            ))


def main():
    conexion = conectar()
    cursor = conexion.cursor()

    params = {
        "start_date": START_DATE,
        "end_date": END_DATE,
        "time_trunc": "day"
    }

    print("Consultando generación / balance eléctrico...")
    generacion = llamar_api("balance/balance-electrico", params)
    cargar_generacion(cursor, generacion)

    print("Consultando demanda...")
    demanda = llamar_api("demanda/evolucion", params)
    cargar_demanda(cursor, demanda)

    conexion.commit()

    cursor.close()
    conexion.close()

    print("Datos energéticos cargados correctamente en RAW")


if __name__ == "__main__":
    main()
