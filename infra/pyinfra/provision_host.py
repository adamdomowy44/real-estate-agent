from pyinfra import host
from pyinfra.operations import files, server

# 1. SSH hardening (key-only authentication, disable root login)
files.line(
    name="Disable SSH password authentication",
    path="/etc/ssh/sshd_config",
    line=r"^#?PasswordAuthentication\s+.*",
    replace="PasswordAuthentication no",
    _sudo=True,
)
files.line(
    name="Disable SSH root login",
    path="/etc/ssh/sshd_config",
    line=r"^#?PermitRootLogin\s+.*",
    replace="PermitRootLogin no",
    _sudo=True,
)

# 2. Allow rootless Caddy container to bind ports 80 and 443
server.sysctl(
    name="Allow unprivileged ports from 80 for rootless Caddy",
    key="net.ipv4.ip_unprivileged_port_start",
    value=80,
    persist=True,
    _sudo=True,
)

# 3. Enable lingering so rootless systemd Quadlets survive reboot without SSH session
server.shell(
    name="Enable systemd lingering for deploy user",
    commands=[f"loginctl enable-linger {host.data.ssh_user}"],
    _sudo=True,
)

# 4. Create Quadlet and restricted secret directories
files.directory(
    name="Ensure Quadlet systemd directory exists",
    path=f"/home/{host.data.ssh_user}/.config/containers/systemd",
    mode="755",
)
files.directory(
    name="Ensure private app config directory exists",
    path=f"/home/{host.data.ssh_user}/.config/app",
    mode="700",
)
files.directory(
    name="Ensure local backup staging directory exists",
    path=f"/home/{host.data.ssh_user}/backups",
    mode="700",
)

# 5. Enable rootless Podman automatic image update timer
server.shell(
    name="Enable rootless podman-auto-update.timer",
    commands=["systemctl --user enable --now podman-auto-update.timer"],
)
