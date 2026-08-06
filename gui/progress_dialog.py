from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QTextEdit,
    QSizePolicy,
)


class ProgressDialog(QDialog):
    cancelled = Signal()

    def __init__(self, total: int, parent=None) -> None:
        super().__init__(parent)
        self._total = total
        self.setWindowTitle("Convertendo…")
        self.setMinimumWidth(520)
        self.setModal(True)
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(14)
        layout.setContentsMargins(24, 24, 24, 24)

        title = QLabel("Convertendo imagens…")
        title.setObjectName("app-title")
        layout.addWidget(title)

        self._progress_bar = QProgressBar()
        self._progress_bar.setRange(0, self._total)
        self._progress_bar.setValue(0)
        self._progress_bar.setFixedHeight(10)
        layout.addWidget(self._progress_bar)

        self._counter_label = QLabel(f"0 de {self._total} imagens")
        self._counter_label.setObjectName("section-label")
        layout.addWidget(self._counter_label)

        self._log = QTextEdit()
        self._log.setObjectName("log-view")
        self._log.setReadOnly(True)
        self._log.setMinimumHeight(200)
        layout.addWidget(self._log)

        self._btn_cancel = QPushButton("Cancelar")
        self._btn_cancel.setFixedWidth(100)
        self._btn_cancel.clicked.connect(self._on_cancel)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        btn_row.addWidget(self._btn_cancel)
        layout.addLayout(btn_row)

    def update_progress(self, completed: int, total: int, result: dict) -> None:
        self._progress_bar.setMaximum(total)
        self._progress_bar.setValue(completed)
        self._counter_label.setText(f"{completed} de {total} imagens")

        status = result.get("status")
        input_path = result.get("inputPath", "")
        filename = input_path.split("/")[-1] if input_path else ""

        if status == "ok":
            self._log.append(f'<span style="color:#a6e3a1">✔ {filename}</span>')
        elif status == "skipped":
            self._log.append(f'<span style="color:#f9e2af">⚠ {filename} ignorada</span>')
        elif status == "error":
            err = result.get("error", "")
            self._log.append(f'<span style="color:#f38ba8">❌ erro ao converter {filename}: {err}</span>')

    def mark_done(self) -> None:
        self._btn_cancel.setText("Fechar")
        self._btn_cancel.clicked.disconnect()
        self._btn_cancel.clicked.connect(self.accept)

    def _on_cancel(self) -> None:
        self.cancelled.emit()
        self._btn_cancel.setEnabled(False)
        self._btn_cancel.setText("Cancelando…")
