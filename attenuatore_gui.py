from __future__ import annotations

import os
import sys
from decimal import Decimal

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QFontDatabase
from PySide6.QtWidgets import (
    QApplication,
    QDoubleSpinBox,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


APP_TITLE = "Convertitore HEX"
MIN_FONT_PT = 13
WINDOW_W = 760
WINDOW_H = 360


def resource_path(*parts: str) -> str:
    if getattr(sys, "frozen", False):
        base_dir = sys._MEIPASS
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, *parts)


def load_custom_font() -> str | None:
    font_dir = resource_path("font")
    if not os.path.isdir(font_dir):
        return None

    for filename in os.listdir(font_dir):
        if filename.lower().endswith((".ttf", ".otf")):
            path = os.path.join(font_dir, filename)
            font_id = QFontDatabase.addApplicationFont(path)
            if font_id != -1:
                families = QFontDatabase.applicationFontFamilies(font_id)
                if families:
                    return families[0]
    return None


def db_to_byte(att_db: Decimal) -> int:
    if att_db < 0:
        raise ValueError("L'attenuazione non può essere negativa.")

    if (att_db * 2) != (att_db * 2).to_integral_value():
        raise ValueError("L'attenuazione deve essere a step di 0.5 dB.")

    byte_val = int(att_db / Decimal("0.5"))

    if not (0 <= byte_val <= 255):
        raise ValueError("Il valore non entra in un byte.")

    return byte_val


def build_command(att_db: Decimal) -> tuple[int, str, str]:
    byte_val = db_to_byte(att_db)
    hex_val = f"{byte_val:02X}"
    command = f"7E 7E 01 00 01 {hex_val} 0A 0D"
    return byte_val, hex_val, command


class OutputLine(QLineEdit):
    def __init__(self, big: bool = False, parent=None):
        super().__init__(parent)
        self.setReadOnly(True)
        self.setAlignment(Qt.AlignCenter)
        self.setProperty("big", big)


class MainWindow(QMainWindow):
    def __init__(self, font_family: str | None = None):
        super().__init__()
        self.setWindowTitle(APP_TITLE)
        self.setMinimumSize(WINDOW_W, WINDOW_H)

        if font_family:
            app_font = QFont(font_family, MIN_FONT_PT)
        else:
            app_font = QFont("Consolas", MIN_FONT_PT)

        app_font.setStyleHint(QFont.Monospace)
        self.setFont(app_font)

        self._build_ui()
        self._apply_style()
        self._connect_signals()
        self.calculate()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(18, 18, 18, 18)
        main_layout.setSpacing(16)

        title = QLabel("CONVERTITORE ATTENUAZIONE -> HEX")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title)

        subtitle = QLabel("Comando fisso: 7E 7E 01 00 01 XX 0A 0D")
        subtitle.setObjectName("subtitle")
        subtitle.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(subtitle)

        group = QGroupBox("Inserimento e risultati")
        grid = QGridLayout(group)
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(14)

        self.att_label = QLabel("Attenuazione [dB]")
        self.att_spin = QDoubleSpinBox()
        self.att_spin.setRange(0.0, 127.5)
        self.att_spin.setSingleStep(0.5)
        self.att_spin.setDecimals(1)
        self.att_spin.setValue(0.0)
        self.att_spin.setAlignment(Qt.AlignCenter)

        self.dec_label = QLabel("Valore decimale")
        self.dec_edit = OutputLine()

        self.hex_label = QLabel("Byte HEX (XX)")
        self.hex_edit = OutputLine(big=True)

        self.cmd_label = QLabel("Stringa comando finale")
        self.cmd_edit = OutputLine(big=True)

        grid.addWidget(self.att_label, 0, 0)
        grid.addWidget(self.att_spin, 0, 1)

        grid.addWidget(self.dec_label, 1, 0)
        grid.addWidget(self.dec_edit, 1, 1)

        grid.addWidget(self.hex_label, 2, 0)
        grid.addWidget(self.hex_edit, 2, 1)

        grid.addWidget(self.cmd_label, 3, 0)
        grid.addWidget(self.cmd_edit, 3, 1)

        main_layout.addWidget(group)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)

        self.copy_hex_btn = QPushButton("Copia HEX")
        self.copy_cmd_btn = QPushButton("Copia comando")
        self.reset_btn = QPushButton("Reset")
        self.exit_btn = QPushButton("Esci")

        btn_layout.addWidget(self.copy_hex_btn)
        btn_layout.addWidget(self.copy_cmd_btn)
        btn_layout.addWidget(self.reset_btn)
        btn_layout.addWidget(self.exit_btn)

        main_layout.addLayout(btn_layout)

        formula = QLabel("Formula: attenuazione / 0.5 = valore del byte")
        formula.setObjectName("formula")
        formula.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(formula)

    def _apply_style(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #0b0b0b;
                color: #f2f2f2;
            }

            QLabel {
                font-size: 13pt;
            }

            QLabel#title {
                font-size: 18pt;
                font-weight: bold;
                color: #ffffff;
                padding: 4px;
            }

            QLabel#subtitle {
                font-size: 14pt;
                color: #9ef79e;
                padding-bottom: 6px;
            }

            QLabel#formula {
                font-size: 13pt;
                color: #cfcfcf;
                padding-top: 6px;
            }

            QGroupBox {
                border: 2px solid #4e4e4e;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 18px;
                font-size: 14pt;
                font-weight: bold;
                color: #ffffff;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px;
            }

            QDoubleSpinBox, QLineEdit {
                background-color: #181818;
                color: #ffffff;
                border: 2px solid #5f5f5f;
                border-radius: 6px;
                padding: 10px;
                min-height: 28px;
                font-size: 14pt;
            }

            QLineEdit[big="true"] {
                font-size: 16pt;
                font-weight: bold;
                color: #9ef79e;
                border: 2px solid #8acb88;
                background-color: #101510;
            }

            QDoubleSpinBox {
                font-size: 16pt;
                font-weight: bold;
                color: #9ef79e;
            }

            QPushButton {
                background-color: #202020;
                color: #ffffff;
                border: 2px solid #5f5f5f;
                border-radius: 6px;
                padding: 10px 16px;
                font-size: 13pt;
                min-height: 34px;
            }

            QPushButton:hover {
                background-color: #343434;
            }

            QPushButton:pressed {
                background-color: #4a4a4a;
            }
        """)

    def _connect_signals(self):
        self.att_spin.valueChanged.connect(self.calculate)
        self.copy_hex_btn.clicked.connect(self.copy_hex)
        self.copy_cmd_btn.clicked.connect(self.copy_command)
        self.reset_btn.clicked.connect(self.reset_fields)
        self.exit_btn.clicked.connect(self.close)

    def calculate(self):
        try:
            att_db = Decimal(str(self.att_spin.value()))
            byte_val, hex_val, command = build_command(att_db)
            self.dec_edit.setText(str(byte_val))
            self.hex_edit.setText(hex_val)
            self.cmd_edit.setText(command)
        except Exception as exc:
            self.dec_edit.clear()
            self.hex_edit.clear()
            self.cmd_edit.clear()
            QMessageBox.critical(self, "Errore", str(exc))

    def copy_hex(self):
        value = self.hex_edit.text().strip()
        if not value:
            return
        QApplication.clipboard().setText(value)

    def copy_command(self):
        value = self.cmd_edit.text().strip()
        if not value:
            return
        QApplication.clipboard().setText(value)

    def reset_fields(self):
        self.att_spin.setValue(0.0)

def main():
    app = QApplication(sys.argv)

    font_family = load_custom_font()
    if font_family:
        app.setFont(QFont(font_family, MIN_FONT_PT))
    else:
        app.setFont(QFont("Consolas", MIN_FONT_PT))

    window = MainWindow(font_family)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()