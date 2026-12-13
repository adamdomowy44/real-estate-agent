import os

vps_hosts = [
    (
        os.environ["OCI_VPS_IP"],
        {
            "ssh_user": os.getenv("OCI_SSH_USER", "deploy"),
            "app_domain": os.getenv("APP_DOMAIN", "twojadomena.pl"),
            "oci_registry": os.getenv("OCI_REGISTRY", "localhost/my-public-app"),
            "pg_db": os.getenv("POSTGRES_DB", "my_public_app"),
            "pg_user": os.getenv("POSTGRES_USER", "app"),
            "hatchet_pg_db": os.getenv("HATCHET_POSTGRES_DB", "hatchet"),
            "hatchet_pg_user": os.getenv("HATCHET_POSTGRES_USER", "hatchet"),
            "worker_replicas": int(os.getenv("WORKER_REPLICAS", "1")),
            "enable_hatchet_tailscale": os.getenv("ENABLE_HATCHET_TAILSCALE", "true").lower() == "true",
            "oci_backup_bucket": os.getenv("OCI_BACKUP_BUCKET", ""),
            "age_recipient": os.getenv("BACKUP_AGE_RECIPIENT", ""),
        },
    )
]
