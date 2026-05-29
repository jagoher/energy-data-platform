{{ config(
    materialized='table',
    schema='marts'
) }}

SELECT
    fecha,
    tipo_demanda,
    SUM(valor_mw) AS demanda_total_mw,
    AVG(valor_mw) AS demanda_media_mw
FROM {{ ref('stg_demanda') }}
GROUP BY
    fecha,
    tipo_demanda
