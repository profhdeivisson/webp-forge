#!/usr/bin/env python3
import subprocess
import sys
import time
from pathlib import Path

WATCH_DIR = Path(__file__).resolve().parent
EXTENSIONS = {".py", ".qss"}


def get_mtimes(directory: Path) -> dict:
    mtimes = {}
    for ext in EXTENSIONS:
        for f in directory.rglob(f"*{ext}"):
            if "__pycache__" not in str(f):
                mtimes[f] = f.stat().st_mtime
    return mtimes


def main():
    print("🔄  Modo hot reload ativo — feche a janela para recarregar após salvar.")
    print("    Ctrl+C para encerrar.\n")

    last_mtimes = get_mtimes(WATCH_DIR)

    while True:
        proc = subprocess.Popen([sys.executable, "app.py"], cwd=WATCH_DIR)

        while proc.poll() is None:
            time.sleep(0.5)
            current_mtimes = get_mtimes(WATCH_DIR)
            if current_mtimes != last_mtimes:
                changed = [
                    str(f.relative_to(WATCH_DIR))
                    for f in current_mtimes
                    if current_mtimes.get(f) != last_mtimes.get(f)
                ]
                last_mtimes = current_mtimes
                print(f"\n📝  Alteração detectada: {', '.join(changed)}")
                print("    Reiniciando app...\n")
                proc.terminate()
                proc.wait()
                break

        if proc.returncode not in (0, -15, None):
            print(f"\n❌  App encerrou com código {proc.returncode}. Aguardando 2s...")
            time.sleep(2)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋  Encerrado.")
