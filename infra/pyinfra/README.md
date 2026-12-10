# OCI ARM64 Rootless Podman Quadlet + `pyinfra` Templates (`real-estate-agent`)

> **Uwaga:** Pliki w `infra/quadlet/` i `infra/pyinfra/` są przygotowanymi lokalnie szablonami wdrożeniowymi Fazy F6 (Bramka H3). Żadne polecenia nie uruchamiają się automatycznie na zdalnym OCI bez jawnego zatwierdzenia człowieka.

### Kolejność ról wdrożeniowych (`pyinfra`, `MyFramework/tools/infra/pyinfra/`)
1. **Pre-deploy backup obu baz PostgreSQL (`rea-postgres` + `hatchet-postgres`):** `uvx pyinfra inventory.py backup_all.py`
2. **Warstwa platformowa (`hatchet-bundle`):** `uvx pyinfra inventory.py deploy_platform_hatchet.py` (`hatchet-net.network`, `hatchet-postgres` `UTC`, `hatchet-lite`, `hatchet-tailscale`)
3. **Warstwa aplikacyjna (`real-estate-agent`):** `uvx pyinfra inventory.py deploy_stack.py` (`postgres`, `redis`, `api`, `worker@1..N`, `web`, `caddy`)
4. **Rollback:** `uvx pyinfra inventory.py rollback.py --data rollback_tag=<prev_sha>`

### Zasady bezpieczeństwa
* `.env` wyłącznie na hoście docelowym (`chmod 600` w `~/.config/app/` i `~/.config/hatchet/`), nigdy w Git.
* Porty Hatchet (`:8888` i `:7077`) nigdy nie są wystawiane przez `caddy.container`.
