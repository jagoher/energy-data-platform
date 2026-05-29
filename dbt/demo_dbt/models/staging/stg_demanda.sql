{{ config(
    materialized='view',
    schema='staging'
) }}

SELECT
    id,
    fecha,
    fecha_hora,
    tipo_demanda,
    valor_mw,
    fecha_carga
FROM raw.raw_demanda
WHERE valor_mw IS NOT NULL
