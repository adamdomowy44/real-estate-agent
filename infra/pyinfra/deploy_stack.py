from pyinfra import host
from pyinfra.operations import files, server

USER_HOME = f"/home/{host.data.ssh_user}"
QUADLET_DIR = f"{USER_HOME}/.config/containers/systemd"
APP_CFG_DIR = f"{USER_HOME}/.config/app"
WORKER_REPLICAS = max(0, int(host.data.get("worker_replicas", 1)))

# 1. Idempotently upload Podman Quadlet units and Caddyfile
unit_files = [
    ("infra/quadlet/app-net.network", f"{QUADLET_DIR}/app-net.network"),
    ("infra/quadlet/hatchet-net.network", f"{QUADLET_DIR}/hatchet-net.network"),
    ("infra/quadlet/postgres.container", f"{QUADLET_DIR}/postgres.container"),
    ("infra/quadlet/redis.container", f"{QUADLET_DIR}/redis.container"),
    ("infra/quadlet/api.container", f"{QUADLET_DIR}/api.container"),
    ("infra/quadlet/web.container", f"{QUADLET_DIR}/web.container"),
    ("infra/quadlet/caddy.container", f"{QUADLET_DIR}/caddy.container"),
    ("infra/Caddyfile", f"{APP_CFG_DIR}/Caddyfile"),
]
if WORKER_REPLICAS > 0:
    unit_files.append(("infra/quadlet/worker@.container", f"{QUADLET_DIR}/worker@.container"))

for src, dest in unit_files:
    files.put(
        name=f"Sync {src}",
        src=src,
        dest=dest,
        mode="644",
    )

# 2. Reload user systemd Quadlet generator and ensure PostgreSQL & Redis are running
server.shell(
    name="Reload user systemd daemon and ensure postgres + redis are up",
    commands=[
        "systemctl --user daemon-reload",
        "systemctl --user enable --now postgres.service redis.service",
    ],
)

# 2b. Require a fresh pre-deploy backup (<24h) before touching the schema
server.shell(
    name="Require fresh pre-deploy backup (<24h)",
    commands=[
        'test -n "$(ls -1t ~/backups/*.dump.zst 2>/dev/null | head -1)"',
        "find ~/backups -name '*.dump.zst' -mmin -1440 | grep -q .",
    ],
)

# 3. Pull latest API image (if remote registry) and execute Alembic migrations pre-start
server.shell(
    name="Pull latest API image and run Alembic migrations",
    commands=[
        f"podman pull {host.data.oci_registry}/api:prod || true",
        (
            "podman run --rm --network systemd-app-net "
            f"--env-file {APP_CFG_DIR}/api.env "
            f"{host.data.oci_registry}/api:prod alembic upgrade head"
        ),
    ],
)

# 4. Ensure stack services (including worker@1..N) are enabled and trigger podman auto-update
worker_units = " ".join(f"worker@{idx}.service" for idx in range(1, WORKER_REPLICAS + 1))
enable_cmd = f"systemctl --user enable --now api.service web.service caddy.service {worker_units}".strip()
server.shell(
    name="Start services (API, Web, Caddy, Worker Pool) and trigger podman auto-update",
    commands=[
        enable_cmd,
        "podman auto-update",
    ],
)

# 4b. Verify worker pool container is running and the engine is ready
server.shell(
    name="Verify worker pool registration",
    commands=[
        "podman ps --format '{{.Names}}' | grep -q 'worker'",
        "curl -sf http://127.0.0.1:8888/api/ready",
    ],
)

# 5. Live smoke-test of /api/health and unbuffered SSE heartbeat frame
server.shell(
    name="Verify live /health and SSE heartbeat frame",
    commands=[
        f"curl -sf https://{host.data.app_domain}/api/health",
        (
            f'curl -sfN -H "Accept: text/event-stream" '
            f'"https://{host.data.app_domain}/api/items/events?_max_events=1" | grep -q "event: heartbeat"'
        ),
    ],
)
