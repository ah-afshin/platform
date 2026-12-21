#!/bin/sh
set -eu

base=/var/lib/postgresql/platform
data=$base/cluster
install -d -o postgres -g postgres -m 0700 "$base"

if [ ! -f "$data/PG_VERSION" ]; then
    staging=$(mktemp -d "$base/init.XXXXXXXX")
    chown postgres:postgres "$staging"
    cleanup() {
        runuser -u postgres -- pg_ctl -D "$staging" -m fast stop >/dev/null 2>&1 || true
        rm -rf -- "$staging"
    }
    trap cleanup EXIT
    trap 'exit 1' INT TERM
    runuser -u postgres -- initdb -D "$staging" --auth-local=peer --auth-host=scram-sha-256
    printf '\nhost all all samenet scram-sha-256\n' >>"$staging/pg_hba.conf"
    runuser -u postgres -- pg_ctl -D "$staging" -o "-c listen_addresses='' -c unix_socket_directories='$staging'" -w start
    export PLATFORM_TEST_DB="test_${POSTGRES_DB}"
    runuser -u postgres -- psql -X -h "$staging" -d postgres -v ON_ERROR_STOP=1 <<'SQL'
\getenv app_user POSTGRES_USER
\getenv app_password POSTGRES_PASSWORD
\getenv app_db POSTGRES_DB
\getenv test_db PLATFORM_TEST_DB
SELECT format('CREATE ROLE %I LOGIN PASSWORD %L', :'app_user', :'app_password') \gexec
SELECT format('CREATE DATABASE %I OWNER %I', :'app_db', :'app_user') \gexec
SELECT format('CREATE DATABASE %I OWNER %I', :'test_db', :'app_user') \gexec
SQL
    runuser -u postgres -- pg_ctl -D "$staging" -m fast -w stop
    mv -T -- "$staging" "$data"
    trap - EXIT INT TERM
fi

exec setpriv --reuid=postgres --regid=postgres --init-groups postgres -D "$data" -c listen_addresses='*'
