import os
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _find_node() -> str:
    nvm_dir = Path(os.environ.get("NVM_DIR", str(Path.home() / ".nvm")))
    nvmrc = BASE_DIR / ".nvmrc"

    if nvmrc.exists():
        raw = nvmrc.read_text().strip()
        major = raw.lstrip("v").split(".")[0]
        versions_dir = nvm_dir / "versions" / "node"
        if versions_dir.exists():
            matches = sorted(versions_dir.glob(f"v{major}.*"))
            if matches:
                candidate = matches[-1] / "bin" / "node"
                if candidate.exists():
                    return str(candidate)

    for name in ["node", "nodejs"]:
        result = subprocess.run(["which", name], capture_output=True, text=True)
        if result.returncode == 0:
            return result.stdout.strip()

    return "node"


NODE_BIN = _find_node()
CONVERTER_SCRIPT = BASE_DIR / "converter" / "converter.js"
