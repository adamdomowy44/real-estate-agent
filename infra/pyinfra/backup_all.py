"""Pre-deploy backup of BOTH PostgreSQL 16 instances:
1. Domain database (`postgres` container, e.g. `real_estate_agent`)
2. Shared Hatchet queue database (`hatchet-postgres` container, `hatchet`)

Compresses with zstd, optionally encrypts with age, optionally uploads to OCI Object Storage,
and retains the last 14 backups per database.
"""

from datetime import datetime, timezone

from pyinfra import host
from pyinfra.operations import server

USER_HOME = f"/home/{host.data.ssh_user}"
STAMP = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
BACKUP_DIR = f"{USER_HOME}/backups"
AGE_RECIPIENT = host.data.get("age_recipient", "")
OCI_BUCKET = host.data.get("oci_backup_bucket", "")

TARGETS = [
    ("postgres", host.data.pg_user, host.data.pg_db),
    ("hatchet-postgres", host.data.get("hatchet_pg_user", "hatchet"), host.data.get("hatchet_pg_db", "hatchet")),
]

commands: list[str] = [f"mkdir -p {BACKUP_DIR}"]

for container, user, db in TARGETS:
    archive_path = f"{BACKUP_DIR}/{container}_{db}_{STAMP}.dump.zst"
    commands.extend(
        [
            f"podman exec {container} pg_dump -U {user} -Fc {db} | zstd -T0 -o {archive_path}",
            f"chmod 600 {archive_path}",
        ]
    )
    target_artifact = archive_path
    if AGE_RECIPIENT:
        encrypted_path = f"{archive_path}.age"
        commands.extend(
            [
                f"age -r {AGE_RECIPIENT} -o {encrypted_path} {archive_path}",
                f"rm -f {archive_path}",
                f"chmod 600 {encrypted_path}",
            ]
        )
        target_artifact = encrypted_path
    if OCI_BUCKET:
        commands.append(
            f"oci os object put --bucket-name {OCI_BUCKET} --file {target_artifact} --force"
        )
    commands.append(f"ls -1t {BACKUP_DIR}/{container}_{db}_* | tail -n +15 | xargs -r rm -f")

server.shell(
    name="Pre-deploy backup of domain PostgreSQL and hatchet-postgres",
    commands=commands,
)
