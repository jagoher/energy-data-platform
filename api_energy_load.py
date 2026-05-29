import os
import json
import requests
import psycopg2
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://apidatos.ree.es/es/datos"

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


def obtener_ultima_fecha(cursor):
    cursor.execute("SELECT MAX(fecha) FROM raw.raw_generacion")
    resultado = cursor.fetchone()[0]
    return resultado


def calcular_rango_fechas(cursor):
    fecha_fin = datetime.now().date()
    ultima_fecha = obtener_ultima_fecha(cursor)

    if ultima_fecha is None:
        fecha_inicio = fecha_fin - timedelta(days=7)
        print(f"No hay datos previos. Cargando desde {fecha_inicio} hasta {fecha_fin}")
    else:
        fecha_inicio = ultima_fecha + timedelta(days=1)
        print(f"Última fecha en RAW: {ultima_fecha}")
        print(f"Cargando datos nuevos desde {fecha_inicio} hasta {fecha_fin}")

    if fecha_inicio > fecha_fin:
        print("No hay fechas nuevas para cargar.")
        return None, None

    start_date = f"{fecha_inicio}T00:00"
    end_date = f"{fecha_fin}T23:59"

    return start_date, end_date


def llamar_api(endpoint, params):
    url = f"{BASE_URL}/{endpoint}"
    response = requests.get(url, headers=HEADERS, params=params, timeout=30)
    response.raise_for_status()
    return response.json()


def cargar_generacion(cursor, data):
    filas_insertadas = 0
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

                fecha = fecha_hora[:10] if fecha_hora else None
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

                filas_insertadas += 1

    return filas_insertadas


def cargar_demanda(cursor, data):
    filas_insertadas = 0
    included = data.get("included", [])

    for bloque in included:
        attributes = bloque.get("attributes", {})
        title = attributes.get("title")
        values = attributes.get("values", [])

        for item in values:
            fecha_hora = item.get("datetime")
            valor = item.get("value")

            fecha = fecha_hora[:10] if fecha_hora else None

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

            filas_insertadas += 1

    return filas_insertadas


def main():
    conexion = conectar()
    cursor = conexion.cursor()

    start_date, end_date = calcular_rango_fechas(cursor)

    if start_date is None or end_date is None:
        cursor.close()
        conexion.close()
        print("Proceso finalizado sin carga nueva.")
        return

    params = {
        "start_date": start_date,
        "end_date": end_date,
        "time_trunc": "day"
    }

    print("Consultando generación / balance eléctrico...")
    generacion = llamar_api("balance/balance-electrico", params)
    filas_generacion = cargar_generacion(cursor, generacion)

    print("Consultando demanda...")
    demanda = llamar_api("demanda/evolucion", params)
    filas_demanda = cargar_demanda(cursor, demanda)

    conexion.commit()

    cursor.close()
    conexion.close()

    print(f"Filas insertadas en raw.raw_generacion: {filas_generacion}")
    print(f"Filas insertadas en raw.raw_demanda: {filas_demanda}")
    print("Carga incremental finalizada correctamente.")


if __name__ == "__main__":
    main()
