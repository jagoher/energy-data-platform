{{ config(
    materialized='view',
    schema='staging'
) }}

SELECT
    id,
    fecha,
    fecha_hora,
    categoria,
    tipo_energia,
    valor_mwh,
    porcentaje,
    renovable,
    fecha_carga
FROM raw.raw_generacion
WHERE valor_mwh IS NOT NULL
