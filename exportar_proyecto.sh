#!/bin/bash

SALIDA="backup_compose_demo_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$SALIDA"

echo "Exportando scripts y configuración..."

cp Dockerfile "$SALIDA/" 2>/dev/null
cp docker-compose.yml "$SALIDA/" 2>/dev/null
cp requirements.txt "$SALIDA/" 2>/dev/null
cp crear_tablas.py "$SALIDA/" 2>/dev/null
cp daily_load.py "$SALIDA/" 2>/dev/null
cp .env "$SALIDA/" 2>/dev/null

cp -r app "$SALIDA/" 2>/dev/null
cp -r dbt "$SALIDA/" 2>/dev/null
cp -r models "$SALIDA/" 2>/dev/null

echo "Exportando datos PostgreSQL..."

docker exec postgresdb pg_dump -U adminjon -d basedatos > "$SALIDA/basedatos.sql"

echo "Creando comprimido..."

tar -czf "$SALIDA.tar.gz" "$SALIDA"

echo "Backup creado:"
echo "$SALIDA.tar.gz"
