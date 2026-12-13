"""Restore the latest PostgreSQL backup into an ephemeral container (U-15)."""

from pyinfra import host
from pyinfra.operations import server

USER_HOME = f"/home/{host.data.ssh_user}"
BACKUP_DIR = f"{USER_HOME}/backups"

server.shell(
    name="Restore latest backup into ephemeral PostgreSQL 16 and verify",
    commands=[
        f"LATEST=$(ls -1t {BACKUP_DIR}/*.dump.zst 2>/dev/null | head -1)",
        'test -n "$LATEST"',
        (
            "podman run --rm -d --name restore-drill "
            "-e POSTGRES_PASSWORD=drill -e POSTGRES_USER=drill -e POSTGRES_DB=drill "
            "-p 127.0.0.1:55433:5432 docker.io/library/postgres:16-alpine"
        ),
        "sleep 5",
        'zstd -dc "$LATEST" | podman exec -i restore-drill pg_restore -U drill -d drill --no-owner --no-acl',
        "podman exec restore-drill psql -U drill -d drill -c 'SELECT 1'",
        "podman rm -f restore-drill",
    ],
)
