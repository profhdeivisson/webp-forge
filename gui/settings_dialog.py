from __future__ import annotations

from config.settings import Settings, PROFILES
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QLabel,
    QSpinBox,
    QComboBox,
    QCheckBox,
    QPushButton,
    QGroupBox,
    QRadioButton,
    QButtonGroup,
)


class SettingsDialog(QDialog):
    settings_saved = Signal()

    def __init__(self, settings: Settings, parent=None) -> None:
        super().__init__(parent)
        self._settings = settings
        self.setWindowTitle("Configurações")
        self.setMinimumWidth(400)
        self._build_ui()
        self._load()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)

        title = QLabel("Configurações")
        title.setObjectName("app-title")
        layout.addWidget(title)

        conversion_group = QGroupBox("Conversão")
        conv_form = QFormLayout(conversion_group)
        conv_form.setSpacing(10)

        self._quality_spin = QSpinBox()
        self._quality_spin.setRange(10, 100)
        self._quality_spin.setSuffix("%")
        conv_form.addRow("Qualidade padrão:", self._quality_spin)

        self._width_spin = QSpinBox()
        self._width_spin.setRange(0, 9999)
        self._width_spin.setSuffix(" px")
        self._width_spin.setSpecialValueText("Sem redimensionamento")
        conv_form.addRow("Largura padrão:", self._width_spin)

        self._keep_aspect_check = QCheckBox("Manter proporção")
        conv_form.addRow("", self._keep_aspect_check)

        layout.addWidget(conversion_group)

        existing_group = QGroupBox("Arquivos existentes")
        existing_layout = QVBoxLayout(existing_group)
        self._btn_overwrite = QRadioButton("Sobrescrever")
        self._btn_rename = QRadioButton("Renomear automaticamente")
        self._btn_ignore = QRadioButton("Ignorar")
        self._existing_group = QButtonGroup(self)
        self._existing_group.addButton(self._btn_overwrite, 0)
        self._existing_group.addButton(self._btn_rename, 1)
        self._existing_group.addButton(self._btn_ignore, 2)
        existing_layout.addWidget(self._btn_overwrite)
        existing_layout.addWidget(self._btn_rename)
        existing_layout.addWidget(self._btn_ignore)
        layout.addWidget(existing_group)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("Salvar")
        btn_save.setObjectName("btn-convert")
        btn_save.clicked.connect(self._save)
        btn_row.addWidget(btn_cancel)
        btn_row.addWidget(btn_save)
        layout.addLayout(btn_row)

    def _load(self) -> None:
        self._quality_spin.setValue(self._settings.get("quality"))
        self._width_spin.setValue(self._settings.get("width") or 0)
        self._keep_aspect_check.setChecked(self._settings.get("keep_aspect"))
        existing = self._settings.get("existing_files")
        if existing == "overwrite":
            self._btn_overwrite.setChecked(True)
        elif existing == "ignore":
            self._btn_ignore.setChecked(True)
        else:
            self._btn_rename.setChecked(True)

    def _save(self) -> None:
        existing = "rename"
        if self._btn_overwrite.isChecked():
            existing = "overwrite"
        elif self._btn_ignore.isChecked():
            existing = "ignore"

        self._settings.update({
            "quality": self._quality_spin.value(),
            "width": self._width_spin.value() or None,
            "keep_aspect": self._keep_aspect_check.isChecked(),
            "existing_files": existing,
        })
        self.settings_saved.emit()
        self.accept()
