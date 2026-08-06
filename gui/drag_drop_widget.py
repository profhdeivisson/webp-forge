from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QDragEnterEvent, QDropEvent
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QFileDialog,
    QSizePolicy,
    QFrame,
)

SUPPORTED = {".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".tif"}


class _DropZone(QFrame):
    dropped = Signal(list)
    pick_files_requested = Signal()
    pick_folder_requested = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("drop-zone")
        self.setAcceptDrops(True)
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(14)
        layout.setContentsMargins(20, 20, 20, 20)

        icon_label = QLabel("🖼  Arraste imagens ou pastas aqui")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        font = icon_label.font()
        font.setPointSize(12)
        font.setBold(True)
        icon_label.setFont(font)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        self._btn_files = QPushButton("Adicionar Arquivos")
        self._btn_files.setObjectName("btn-secondary")
        self._btn_files.clicked.connect(self.pick_files_requested.emit)

        self._btn_folder = QPushButton("Adicionar Pasta")
        self._btn_folder.setObjectName("btn-secondary")
        self._btn_folder.clicked.connect(self.pick_folder_requested.emit)

        btn_row.addStretch()
        btn_row.addWidget(self._btn_files)
        btn_row.addWidget(self._btn_folder)
        btn_row.addStretch()

        layout.addWidget(icon_label)
        layout.addLayout(btn_row)

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.setProperty("drag-active", "true")
            self.style().unpolish(self)
            self.style().polish(self)

    def dragLeaveEvent(self, event) -> None:
        self.setProperty("drag-active", "false")
        self.style().unpolish(self)
        self.style().polish(self)

    def dropEvent(self, event: QDropEvent) -> None:
        self.setProperty("drag-active", "false")
        self.style().unpolish(self)
        self.style().polish(self)
        paths = [url.toLocalFile() for url in event.mimeData().urls()]
        if paths:
            self.dropped.emit(paths)


class DragDropWidget(QWidget):
    files_changed = Signal(list)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._paths: list[str] = []
        self._build_ui()
        self.setAcceptDrops(True)

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(0, 0, 0, 0)

        self._drop_zone = _DropZone(self)
        self._drop_zone.dropped.connect(self._on_dropped)
        self._drop_zone.pick_files_requested.connect(self._pick_files)
        self._drop_zone.pick_folder_requested.connect(self._pick_folder)
        layout.addWidget(self._drop_zone)

        self._list = QListWidget()
        self._list.setObjectName("file-list")
        self._list.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)
        self._list.setFixedHeight(120)
        layout.addWidget(self._list)

        footer_row = QHBoxLayout()
        footer_row.setSpacing(8)

        self._btn_clear = QPushButton("Limpar")
        self._btn_clear.setObjectName("btn-secondary")
        self._btn_clear.clicked.connect(self.clear)

        self._count_label = QLabel("Nenhum arquivo adicionado")
        self._count_label.setObjectName("section-label")
        self._count_label.setAlignment(Qt.AlignmentFlag.AlignRight)

        footer_row.addWidget(self._btn_clear)
        footer_row.addStretch()
        footer_row.addWidget(self._count_label)
        layout.addLayout(footer_row)

    def _on_dropped(self, paths: list[str]) -> None:
        self._add_paths(paths)

    def _pick_files(self) -> None:
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Selecionar Imagens",
            "",
            "Imagens (*.jpg *.jpeg *.png *.bmp *.tiff *.tif)",
        )
        if files:
            self._add_paths(files)

    def _pick_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Selecionar Pasta")
        if folder:
            self._add_paths([folder])

    def _add_paths(self, raw: list[str]) -> None:
        existing = set(self._paths)
        for p in raw:
            if p not in existing:
                self._paths.append(p)
                existing.add(p)
                item = QListWidgetItem(p)
                self._list.addItem(item)
        self._refresh_count()
        self.files_changed.emit(self._paths)

    def _refresh_count(self) -> None:
        n = len(self._paths)
        if n == 0:
            self._count_label.setText("Nenhum arquivo adicionado")
        elif n == 1:
            self._count_label.setText("1 entrada adicionada")
        else:
            self._count_label.setText(f"{n} entradas adicionadas")

    def clear(self) -> None:
        self._paths.clear()
        self._list.clear()
        self._refresh_count()
        self.files_changed.emit(self._paths)

    @property
    def paths(self) -> list[str]:
        return list(self._paths)
