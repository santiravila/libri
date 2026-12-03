#!/bin/bash
# =============================================================================
# Crea el ROL DE APLICACIÓN de mínimos privilegios.
#
# Postgres ejecuta los scripts de /docker-entrypoint-initdb.d UNA sola vez:
# cuando el volumen de datos (pgdata) está vacío. Para reaplicarlo hay que
# recrear el volumen (ver Manual Técnico).
#
# Idea (regla de oro del docente): la API NO se conecta como superusuario.
#   - El rol dueño ($POSTGRES_USER) posee el esquema y corre las migraciones.
#   - El rol de app ($APP_DB_USER) solo puede leer/escribir filas (DML),
#     nunca alterar la estructura (DDL).
# =============================================================================
set -euo pipefail

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    -- Rol de aplicación: puede iniciar sesión, nada más por ahora.
    CREATE ROLE "${APP_DB_USER}" WITH LOGIN PASSWORD '${APP_DB_PASSWORD}';

    -- Conexión a la base y uso del esquema public.
    GRANT CONNECT ON DATABASE "${POSTGRES_DB}" TO "${APP_DB_USER}";
    GRANT USAGE   ON SCHEMA   public           TO "${APP_DB_USER}";

    -- Privilegios POR DEFECTO: las tablas y secuencias que el DUEÑO cree
    -- MÁS ADELANTE (al correr las migraciones) otorgarán automáticamente
    -- DML al rol de app. Nunca se otorga CREATE/DROP/ALTER.
    ALTER DEFAULT PRIVILEGES IN SCHEMA public
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO "${APP_DB_USER}";
    ALTER DEFAULT PRIVILEGES IN SCHEMA public
        GRANT USAGE, SELECT ON SEQUENCES TO "${APP_DB_USER}";
EOSQL

echo "Rol de aplicación '${APP_DB_USER}' creado con privilegios mínimos (DML)."
