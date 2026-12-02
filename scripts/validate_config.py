"""Static configuration checks; these do not claim service runtime validation."""

import json
from pathlib import Path

import yaml

for folder in (".github", "observability", "dbt"):
    for path in Path(folder).rglob("*.yml"):
        yaml.safe_load(path.read_text(encoding="utf-8"))
yaml.safe_load(Path("compose.yaml").read_text())
json.loads(Path("observability/grafana/dashboards/platform.json").read_text())
workflow = Path(".github/workflows/daily-development.yml").read_text()
assert "0 15 * * *" in workflow
assert "DAILY_AGENT_ENABLED" in workflow
assert "openai/codex-action@" in workflow
assert "drop-sudo" in workflow
assert "--draft" in workflow
assert "--force" not in workflow
print("YAML/JSON parsed; scheduler time, opt-in, coding agent and review gates checked.")
