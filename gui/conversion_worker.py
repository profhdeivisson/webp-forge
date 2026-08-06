from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path

from PySide6.QtCore import QThread, Signal


class ConversionWorker(QThread):
    progress = Signal(int, int, dict)
    finished = Signal(dict)
    error = Signal(str)

    def __init__(
        self,
        node_bin: str,
        converter_script: Path,
        config: dict,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self._node_bin = node_bin
        self._converter_script = converter_script
        self._config = config
        self._cancelled = False
        self._proc: subprocess.Popen | None = None
        self._stats: dict = {
            "converted": 0,
            "errors": 0,
            "skipped": 0,
            "total_input_bytes": 0,
            "total_output_bytes": 0,
            "elapsed": 0.0,
        }

    def cancel(self) -> None:
        self._cancelled = True
        if self._proc:
            self._proc.terminate()

    def run(self) -> None:
        start = time.time()
        config_json = json.dumps(self._config).encode()

        try:
            self._proc = subprocess.Popen(
                [self._node_bin, str(self._converter_script)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=False,
            )
            self._proc.stdin.write(config_json)
            self._proc.stdin.close()
        except Exception as exc:
            self.error.emit(str(exc))
            return

        total = 0

        for raw_line in self._proc.stdout:
            if self._cancelled:
                break
            raw_line = raw_line.strip()
            if not raw_line:
                continue
            try:
                msg = json.loads(raw_line)
            except json.JSONDecodeError:
                continue

            kind = msg.get("type")
            if kind == "total":
                total = msg["total"]
            elif kind == "progress":
                completed = msg["completed"]
                result = msg.get("result", {})
                self._accumulate(result)
                self.progress.emit(completed, total, result)
            elif kind == "done":
                break

        self._proc.wait()
        self._stats["elapsed"] = round(time.time() - start, 1)
        self.finished.emit(self._stats)

    def _accumulate(self, result: dict) -> None:
        status = result.get("status")
        if status == "ok":
            self._stats["converted"] += 1
            self._stats["total_input_bytes"] += result.get("inputSize", 0)
            self._stats["total_output_bytes"] += result.get("outputSize", 0)
        elif status == "error":
            self._stats["errors"] += 1
        elif status == "skipped":
            self._stats["skipped"] += 1
