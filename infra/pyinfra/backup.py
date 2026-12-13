from datetime import datetime, timezone

from pyinfra import host
from pyinfra.operations import server

USER_HOME = f"/home/{host.data.ssh_user}"
STAMP = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
PG_DB = host.data.pg_db
PG_USER = host.data.pg_user
BACKUP_DIR = f"{USER_HOME}/backups"
ARCHIVE_PATH = f"{BACKUP_DIR}/{PG_DB}_{STAMP}.dump.zst"

commands = [
    f"mkdir -p {BACKUP_DIR}",
    f"podman exec postgres pg_dump -U {PG_USER} -Fc {PG_DB} | zstd -T0 -o {ARCHIVE_PATH}",
    f"chmod 600 {ARCHIVE_PATH}",
]

target_artifact = ARCHIVE_PATH
if host.data.age_recipient:
    encrypted_path = f"{ARCHIVE_PATH}.age"
    commands.extend(
        [
            f"age -r {host.data.age_recipient} -o {encrypted_path} {ARCHIVE_PATH}",
            f"rm -f {ARCHIVE_PATH}",
            f"chmod 600 {encrypted_path}",
        ]
    )
    target_artifact = encrypted_path

if host.data.oci_backup_bucket:
    commands.append(
        f"oci os object put --bucket-name {host.data.oci_backup_bucket} --file {target_artifact} --force"
    )

# Retain last 14 local backups
commands.append(f"ls -1t {BACKUP_DIR}/{PG_DB}_* | tail -n +15 | xargs -r rm -f")

server.shell(
    name="Run PostgreSQL backup, optional age encryption, and OCI Object Storage upload",
    commands=commands,
)
