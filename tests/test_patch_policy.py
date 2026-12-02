import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("check_patch", Path("scripts/check_patch.py"))
policy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(policy)


def patch_for(path, mode="100644"):
    return (
        f"diff --git a/{path} b/{path}\nnew file mode {mode}\n"
        f"--- /dev/null\n+++ b/{path}\n@@ -0,0 +1 @@\n+example\n"
    )


@pytest.mark.parametrize(
    "path,mode",
    [
        ("docs/report.md", "100644"),
        (".github/workflows/evil.yml", "100644"),
        ("infra/secret.tfvars", "100644"),
        ("src/link", "120000"),
    ],
)
def test_patch_rejects_unsafe_or_nonengineering_changes(tmp_path, path, mode):
    patch = tmp_path / "change.patch"
    patch.write_text(patch_for(path, mode), encoding="utf-8")
    with pytest.raises(ValueError):
        policy.validate(str(patch))


def test_patch_accepts_engineering_change(tmp_path):
    patch = tmp_path / "change.patch"
    patch.write_text(patch_for("src/platform_app/example.py"), encoding="utf-8")
    assert policy.validate(str(patch)) == ["src/platform_app/example.py"]
