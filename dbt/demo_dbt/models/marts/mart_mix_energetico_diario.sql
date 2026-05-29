{{ config(
    materialized='table',
    schema='marts'
) }}

SELECT
    fecha,
    categoria,
    tipo_energia,
    renovable,
    SUM(valor_mwh) AS total_mwh,
    AVG(porcentaje) AS porcentaje_medio
FROM {{ ref('stg_generacion') }}
GROUP BY
    fecha,
    categoria,
    tipo_energia,
    renovable
