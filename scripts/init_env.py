"""Create ignored local credentials without displaying them."""

import secrets
from pathlib import Path

target = Path(".env")
if target.exists():
    raise SystemExit(".env exists; refusing to overwrite credentials")
content = Path(".env.example").read_text(encoding="utf-8")
for name in ("API_KEY", "POSTGRES_PASSWORD", "GRAFANA_PASSWORD"):
    content = content.replace(f"\n{name}=\n", f"\n{name}={secrets.token_urlsafe(32)}\n")
target.write_text(content, encoding="utf-8")
Path("var/secrets").mkdir(parents=True, exist_ok=True)
token = next(line.split("=", 1)[1] for line in content.splitlines() if line.startswith("API_KEY="))
Path("var/secrets/api_key").write_text(token, encoding="utf-8")
print("Created .env and Prometheus credential file. Both are ignored by Git.")
