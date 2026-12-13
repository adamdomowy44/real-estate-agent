from pyinfra import host
from pyinfra.operations import files, server

rollback_tag = host.data.get("rollback_tag")
if not rollback_tag:
    raise ValueError("Provide rollback tag via: uvx pyinfra inventory.py rollback.py --data rollback_tag=<sha>")

USER_HOME = f"/home/{host.data.ssh_user}"
QUADLET_DIR = f"{USER_HOME}/.config/containers/systemd"
REGISTRY = host.data.oci_registry
WORKER_REPLICAS = max(0, int(host.data.get("worker_replicas", 1)))

# 1. Pin API, Worker, and Web Quadlet container units to the target known-good SHA tag
files.line(
    name=f"Pin api.container image to tag {rollback_tag}",
    path=f"{QUADLET_DIR}/api.container",
    line=r"^Image=.*",
    replace=f"Image={REGISTRY}/api:{rollback_tag}",
)
if WORKER_REPLICAS > 0:
    files.line(
        name=f"Pin worker@.container image to tag {rollback_tag}",
        path=f"{QUADLET_DIR}/worker@.container",
        line=r"^Image=.*",
        replace=f"Image={REGISTRY}/api:{rollback_tag}",
    )
files.line(
    name=f"Pin web.container image to tag {rollback_tag}",
    path=f"{QUADLET_DIR}/web.container",
    line=r"^Image=.*",
    replace=f"Image={REGISTRY}/web:{rollback_tag}",
)

# 2. Reload Quadlet units, pull target tag if needed, and restart services
worker_units = " ".join(f"worker@{idx}.service" for idx in range(1, WORKER_REPLICAS + 1))
restart_cmd = f"systemctl --user restart api.service web.service {worker_units}".strip()
server.shell(
    name="Pull rollback images, reload systemd, and restart api/web/worker",
    commands=[
        f"podman pull {REGISTRY}/api:{rollback_tag} || true",
        f"podman pull {REGISTRY}/web:{rollback_tag} || true",
        "systemctl --user daemon-reload",
        restart_cmd,
    ],
)

# 3. Verify health and SSE after rollback
server.shell(
    name="Verify /health and SSE after rollback",
    commands=[
        f"curl -sf https://{host.data.app_domain}/api/health",
        (
            f'curl -sfN -H "Accept: text/event-stream" '
            f'"https://{host.data.app_domain}/api/items/events?_max_events=1" | grep -q "event: heartbeat"'
        ),
    ],
)
