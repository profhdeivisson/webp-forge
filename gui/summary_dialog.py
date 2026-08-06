from __future__ import annotations

import subprocess

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
)


class SummaryDialog(QDialog):
    new_conversion = Signal()

    def __init__(self, stats: dict, output_dir: str | None, parent=None) -> None:
        super().__init__(parent)
        self._stats = stats
        self._output_dir = output_dir
        self.setWindowTitle("Conversão concluída")
        self.setMinimumWidth(420)
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(32, 32, 32, 32)

        title = QLabel("✅ Conversão concluída")
        title.setObjectName("app-title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        layout.addWidget(_separator())

        converted = self._stats.get("converted", 0)
        errors = self._stats.get("errors", 0)
        elapsed = self._stats.get("elapsed", 0)
        input_bytes = self._stats.get("total_input_bytes", 0)
        output_bytes = self._stats.get("total_output_bytes", 0)

        saving_pct = 0.0
        if input_bytes > 0:
            saving_pct = round((1 - output_bytes / input_bytes) * 100, 2)

        rows = [
            ("Arquivos convertidos", str(converted)),
            ("Erros", str(errors)),
            ("Tempo", f"{elapsed} s"),
            ("Antes", _fmt_bytes(input_bytes)),
            ("Depois", _fmt_bytes(output_bytes)),
            ("Economia", f"{saving_pct}%"),
        ]
        if self._output_dir:
            rows.append(("Local", self._output_dir))

        for label, value in rows:
            row = QHBoxLayout()
            lbl = QLabel(label)
            lbl.setObjectName("section-label")
            val = QLabel(value)
            val.setWordWrap(True)
            row.addWidget(lbl)
            row.addStretch()
            row.addWidget(val)
            layout.addLayout(row)

        layout.addWidget(_separator())

        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        if self._output_dir:
            btn_open = QPushButton("Abrir pasta")
            btn_open.clicked.connect(self._open_folder)
            btn_row.addWidget(btn_open)

        btn_close = QPushButton("Fechar")
        btn_close.setObjectName("btn-convert")
        btn_close.clicked.connect(self.accept)
        btn_row.addWidget(btn_close)

        layout.addLayout(btn_row)

    def _open_folder(self) -> None:
        if self._output_dir:
            subprocess.Popen(["xdg-open", self._output_dir])


def _separator() -> QFrame:
    line = QFrame()
    line.setFrameShape(QFrame.Shape.HLine)
    line.setFrameShadow(QFrame.Shadow.Sunken)
    return line


def _fmt_bytes(n: int) -> str:
    if n >= 1_048_576:
        return f"{n / 1_048_576:.2f} MB"
    if n >= 1024:
        return f"{n / 1024:.1f} KB"
    return f"{n} B"
