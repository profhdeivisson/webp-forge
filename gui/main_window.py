from __future__ import annotations

import os
from pathlib import Path

from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QDialog,
    QFileDialog,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QRadioButton,
    QButtonGroup,
    QPushButton,
    QCheckBox,
    QComboBox,
    QScrollArea,
    QSizePolicy,
    QSpinBox,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from config.settings import Settings, PROFILES
from converter import NODE_BIN, CONVERTER_SCRIPT
from gui.drag_drop_widget import DragDropWidget
from gui.conversion_worker import ConversionWorker
from gui.progress_dialog import ProgressDialog
from gui.summary_dialog import SummaryDialog
from gui.settings_dialog import SettingsDialog

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"


class MainWindow(QMainWindow):
    def __init__(self, settings: Settings) -> None:
        super().__init__()
        self._settings = settings
        self._worker: ConversionWorker | None = None
        self._last_output_dir: str | None = None
        self._updating_profile = False

        self.setWindowTitle("WebP Forge")
        self.setMinimumSize(700, 760)
        self._set_icon()
        self._build_ui()
        self._load_settings()

    def _set_icon(self) -> None:
        icon_path = ASSETS_DIR / "icon.png"
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setSpacing(0)
        root.setContentsMargins(0, 0, 0, 0)

        root.addWidget(self._build_header())

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        container = QWidget()
        scroll_layout = QVBoxLayout(container)
        scroll_layout.setSpacing(16)
        scroll_layout.setContentsMargins(24, 20, 24, 20)

        self._drag_drop = DragDropWidget()
        self._drag_drop.files_changed.connect(self._on_files_changed)
        scroll_layout.addWidget(self._drag_drop)

        scroll_layout.addWidget(self._build_separator())
        scroll_layout.addWidget(self._build_conversion_settings())
        scroll_layout.addWidget(self._build_destination_settings())
        scroll_layout.addWidget(self._build_existing_settings())
        scroll_layout.addWidget(self._build_profile_row())
        scroll_layout.addWidget(self._build_separator())
        scroll_layout.addWidget(self._build_convert_button())

        scroll.setWidget(container)
        root.addWidget(scroll, stretch=1)

    def _build_header(self) -> QWidget:
        header = QWidget()
        header.setObjectName("header")
        header.setFixedHeight(52)
        layout = QHBoxLayout(header)
        layout.setContentsMargins(20, 0, 20, 0)

        icon_path = ASSETS_DIR / "icon.png"
        if icon_path.exists():
            icon_lbl = QLabel()
            pix = QPixmap(str(icon_path)).scaled(
                28, 28, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            icon_lbl.setPixmap(pix)
            layout.addWidget(icon_lbl)

        title = QLabel("WebP Forge")
        title.setObjectName("app-title")
        layout.addWidget(title)
        layout.addStretch()

        btn_settings = QToolButton()
        btn_settings.setText("⚙")
        btn_settings.setToolTip("Configurações")
        btn_settings.clicked.connect(self._open_settings)
        layout.addWidget(btn_settings)

        return header

    def _build_separator(self) -> QFrame:
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        return line

    def _build_conversion_settings(self) -> QGroupBox:
        group = QGroupBox("Conversão")
        layout = QHBoxLayout(group)
        layout.setSpacing(24)

        quality_col = QVBoxLayout()
        quality_label = QLabel("Qualidade")
        quality_label.setObjectName("section-label")
        self._quality_spin = QSpinBox()
        self._quality_spin.setRange(10, 100)
        self._quality_spin.setSuffix("%")
        self._quality_spin.setFixedWidth(90)
        self._quality_spin.valueChanged.connect(self._on_setting_changed)
        quality_col.addWidget(quality_label)
        quality_col.addWidget(self._quality_spin)
        layout.addLayout(quality_col)

        width_col = QVBoxLayout()
        width_label = QLabel("Largura")
        width_label.setObjectName("section-label")
        self._width_spin = QSpinBox()
        self._width_spin.setRange(0, 9999)
        self._width_spin.setSuffix(" px")
        self._width_spin.setSpecialValueText("Original")
        self._width_spin.setFixedWidth(110)
        self._width_spin.valueChanged.connect(self._on_setting_changed)
        width_col.addWidget(width_label)
        width_col.addWidget(self._width_spin)
        layout.addLayout(width_col)

        self._keep_aspect_check = QCheckBox("Manter proporção")
        self._keep_aspect_check.setChecked(True)
        layout.addWidget(self._keep_aspect_check)
        layout.addStretch()

        return group

    def _build_destination_settings(self) -> QGroupBox:
        group = QGroupBox("Destino")
        layout = QVBoxLayout(group)
        layout.setSpacing(6)

        self._dest_webp = QRadioButton('Criar pasta "webp"')
        self._dest_same = QRadioButton("Salvar na mesma pasta")
        self._dest_custom = QRadioButton("Escolher pasta")
        self._dest_group = QButtonGroup(self)
        self._dest_group.addButton(self._dest_webp, 0)
        self._dest_group.addButton(self._dest_same, 1)
        self._dest_group.addButton(self._dest_custom, 2)
        self._dest_webp.setChecked(True)

        layout.addWidget(self._dest_webp)
        layout.addWidget(self._dest_same)

        custom_row = QHBoxLayout()
        custom_row.addWidget(self._dest_custom)
        self._custom_dir_edit = QLineEdit()
        self._custom_dir_edit.setPlaceholderText("Caminho da pasta…")
        self._custom_dir_edit.setEnabled(False)
        btn_browse = QPushButton("…")
        btn_browse.setFixedWidth(32)
        btn_browse.clicked.connect(self._browse_custom_dir)
        custom_row.addWidget(self._custom_dir_edit)
        custom_row.addWidget(btn_browse)
        layout.addLayout(custom_row)

        self._dest_custom.toggled.connect(self._custom_dir_edit.setEnabled)
        self._dest_custom.toggled.connect(btn_browse.setEnabled)
        btn_browse.setEnabled(False)

        return group

    def _build_existing_settings(self) -> QGroupBox:
        group = QGroupBox("Arquivos existentes")
        layout = QHBoxLayout(group)
        layout.setSpacing(24)

        self._existing_overwrite = QRadioButton("Sobrescrever")
        self._existing_rename = QRadioButton("Renomear automaticamente")
        self._existing_ignore = QRadioButton("Ignorar")
        self._existing_group = QButtonGroup(self)
        self._existing_group.addButton(self._existing_overwrite, 0)
        self._existing_group.addButton(self._existing_rename, 1)
        self._existing_group.addButton(self._existing_ignore, 2)
        self._existing_rename.setChecked(True)

        layout.addWidget(self._existing_overwrite)
        layout.addWidget(self._existing_rename)
        layout.addWidget(self._existing_ignore)
        layout.addStretch()

        return group

    def _build_profile_row(self) -> QWidget:
        row = QWidget()
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        lbl = QLabel("Perfil:")
        lbl.setObjectName("section-label")
        self._profile_combo = QComboBox()
        self._profile_combo.addItems(list(PROFILES.keys()))
        self._profile_combo.currentTextChanged.connect(self._on_profile_changed)
        self._profile_combo.setFixedWidth(200)

        layout.addWidget(lbl)
        layout.addWidget(self._profile_combo)
        layout.addStretch()

        return row

    def _build_convert_button(self) -> QWidget:
        row = QWidget()
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 8, 0, 8)

        self._btn_convert = QPushButton("⚡  Converter")
        self._btn_convert.setObjectName("btn-convert")
        self._btn_convert.setFixedHeight(48)
        self._btn_convert.setEnabled(False)
        self._btn_convert.clicked.connect(self._start_conversion)

        layout.addStretch()
        layout.addWidget(self._btn_convert)
        layout.addStretch()

        return row

    def _load_settings(self) -> None:
        self._quality_spin.setValue(self._settings.get("quality"))
        width = self._settings.get("width")
        self._width_spin.setValue(width if width else 0)
        self._keep_aspect_check.setChecked(self._settings.get("keep_aspect"))

        dest = self._settings.get("destination_mode")
        if dest == "same":
            self._dest_same.setChecked(True)
        elif dest == "custom":
            self._dest_custom.setChecked(True)
        else:
            self._dest_webp.setChecked(True)

        custom_dir = self._settings.get("custom_dir", "")
        if custom_dir:
            self._custom_dir_edit.setText(custom_dir)

        existing = self._settings.get("existing_files")
        if existing == "overwrite":
            self._existing_overwrite.setChecked(True)
        elif existing == "ignore":
            self._existing_ignore.setChecked(True)
        else:
            self._existing_rename.setChecked(True)

        profile = self._settings.get("profile", "Landing Page")
        idx = self._profile_combo.findText(profile)
        if idx >= 0:
            self._profile_combo.setCurrentIndex(idx)

    def _save_current_settings(self) -> None:
        dest = "webp_folder"
        if self._dest_same.isChecked():
            dest = "same"
        elif self._dest_custom.isChecked():
            dest = "custom"

        existing = "rename"
        if self._existing_overwrite.isChecked():
            existing = "overwrite"
        elif self._existing_ignore.isChecked():
            existing = "ignore"

        self._settings.update({
            "quality": self._quality_spin.value(),
            "width": self._width_spin.value() or None,
            "keep_aspect": self._keep_aspect_check.isChecked(),
            "destination_mode": dest,
            "custom_dir": self._custom_dir_edit.text(),
            "existing_files": existing,
            "profile": self._profile_combo.currentText(),
        })

    def _on_files_changed(self, paths: list[str]) -> None:
        has_files = len(paths) > 0
        self._btn_convert.setEnabled(has_files)

    def _on_setting_changed(self) -> None:
        if self._updating_profile:
            return

        current_profile = self._profile_combo.currentText()
        if current_profile == "Personalizado":
            return

        profile_data = PROFILES.get(current_profile, {})
        expected_q = profile_data.get("quality")
        expected_w = profile_data.get("width")
        actual_q = self._quality_spin.value()
        actual_w = self._width_spin.value() or None

        if actual_q != expected_q or actual_w != expected_w:
            idx = self._profile_combo.findText("Personalizado")
            if idx >= 0:
                self._profile_combo.setCurrentIndex(idx)

    def _on_profile_changed(self, profile: str) -> None:
        if profile == "Personalizado":
            return
        data = PROFILES.get(profile, {})
        self._updating_profile = True
        try:
            if "quality" in data:
                self._quality_spin.setValue(data["quality"])
            if "width" in data:
                self._width_spin.setValue(data["width"] or 0)
        finally:
            self._updating_profile = False

    def _browse_custom_dir(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Escolher pasta de destino")
        if folder:
            self._custom_dir_edit.setText(folder)

    def _open_settings(self) -> None:
        dlg = SettingsDialog(self._settings, self)
        dlg.settings_saved.connect(self._load_settings)
        dlg.exec()

    def _start_conversion(self) -> None:
        paths = self._drag_drop.paths
        if not paths:
            return

        self._save_current_settings()

        dest = "webp_folder"
        if self._dest_same.isChecked():
            dest = "same"
        elif self._dest_custom.isChecked():
            dest = "custom"

        existing = "rename"
        if self._existing_overwrite.isChecked():
            existing = "overwrite"
        elif self._existing_ignore.isChecked():
            existing = "ignore"

        config = {
            "paths": paths,
            "quality": self._quality_spin.value(),
            "width": self._width_spin.value() or None,
            "keepAspect": self._keep_aspect_check.isChecked(),
            "destinationMode": dest,
            "customDir": self._custom_dir_edit.text() or None,
            "existingFiles": existing,
            "parallelism": self._settings.get("parallelism"),
        }

        dlg = ProgressDialog(0, self)

        self._worker = ConversionWorker(NODE_BIN, CONVERTER_SCRIPT, config, self)
        self._worker.progress.connect(dlg.update_progress)
        self._worker.finished.connect(lambda stats: self._on_finished(stats, dlg, dest, config.get("customDir")))
        self._worker.error.connect(lambda msg: self._on_error(msg, dlg))
        dlg.cancelled.connect(self._worker.cancel)

        self._worker.start()
        dlg.exec()

    def _on_finished(self, stats: dict, progress_dlg: ProgressDialog, dest_mode: str, custom_dir: str | None) -> None:
        progress_dlg.mark_done()
        progress_dlg.accept()

        paths = self._drag_drop.paths
        output_dir = self._resolve_output_dir(paths, dest_mode, custom_dir)

        summary = SummaryDialog(stats, output_dir, self)
        summary.exec()

    def _resolve_output_dir(self, paths: list[str], dest_mode: str, custom_dir: str | None) -> str | None:
        if dest_mode == "custom" and custom_dir:
            return custom_dir
        if not paths:
            return None
        from pathlib import Path as _Path
        first_path = _Path(paths[0])
        base = first_path if first_path.is_dir() else first_path.parent
        if dest_mode == "same":
            return str(base)
        return str(base / "webp")

    def _on_error(self, msg: str, progress_dlg: ProgressDialog) -> None:
        progress_dlg.accept()
        QMessageBox.critical(self, "Erro", f"Falha ao iniciar conversão:\n{msg}")
