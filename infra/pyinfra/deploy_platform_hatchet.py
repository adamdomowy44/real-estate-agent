"""Pyinfra deployment role for shared hatchet-bundle platform on OCI ARM64 (Quadlet).

Deploys:
- hatchet-net.network (shared private bridge network)
- hatchet-postgres.container (PostgreSQL 16 UTC, SKIP LOCKED queues)
- hatchet-lite.container (Go engine :8888 loopback/Tailscale + :7077 gRPC)
- hatchet-tailscale.container (optional private HTTPS Tailscale Serve for :8888)
"""

from pyinfra import host
from pyinfra.operations import files, server

USER_HOME = f"/home/{host.data.ssh_user}"
QUADLET_DIR = f"{USER_HOME}/.config/containers/systemd"
HATCHET_CFG_DIR = f"{USER_HOME}/.config/hatchet"
ENABLE_TAILSCALE = bool(host.data.get("enable_hatchet_tailscale", True))

server.shell(
    name="Ensure Quadlet and Hatchet config directories exist (chmod 700)",
    commands=[
        f"mkdir -p {QUADLET_DIR} {HATCHET_CFG_DIR}",
        f"chmod 700 {HATCHET_CFG_DIR}",
    ],
)

unit_files = [
    ("infra/quadlet/hatchet-net.network", f"{QUADLET_DIR}/hatchet-net.network"),
    ("infra/quadlet/platform/hatchet-postgres.container", f"{QUADLET_DIR}/hatchet-postgres.container"),
    ("infra/quadlet/platform/hatchet-lite.container", f"{QUADLET_DIR}/hatchet-lite.container"),
]
if ENABLE_TAILSCALE:
    unit_files.append(
        ("infra/quadlet/platform/hatchet-tailscale.container", f"{QUADLET_DIR}/hatchet-tailscale.container")
    )

for src, dest in unit_files:
    files.put(
        name=f"Sync {src}",
        src=src,
        dest=dest,
        mode="644",
    )

services = ["hatchet-postgres.service", "hatchet-lite.service"]
if ENABLE_TAILSCALE:
    services.append("hatchet-tailscale.service")

server.shell(
    name="Reload user systemd daemon and enable shared Hatchet platform",
    commands=[
        "systemctl --user daemon-reload",
        f"systemctl --user enable --now {' '.join(services)}",
    ],
)

server.shell(
    name="Verify Hatchet readiness on loopback :8888 (never public)",
    commands=[
        "curl -sf http://127.0.0.1:8888/api/ready",
    ],
)
