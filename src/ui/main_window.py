"""
main_window.py — Janela principal do Mouse Automator.

Gerencia:
  - QTabWidget com as abas Record e Run
  - Stylesheet global (tema escuro Catppuccin Mocha)
  - Comunicação entre abas via signals/slots
  - Limpeza segura ao fechar (para recorder e player em execução)
"""
from PySide6.QtCore import Qt, Slot
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QStatusBar,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from .record_tab import RecordTab
from .run_tab import RunTab

# =========================================================================== #
#  Stylesheet global — Tema Catppuccin Mocha                                   #
# =========================================================================== #

_STYLESHEET = """
/* ── Base ───────────────────────────────────────────────────── */
QWidget {
    background-color: #1e1e2e;
    color: #cdd6f4;
    font-family: 'Segoe UI', 'Arial', sans-serif;
    font-size: 13px;
}

/* ── Abas ───────────────────────────────────────────────────── */
QTabWidget::pane {
    border: 1px solid #313244;
    border-radius: 6px;
    background-color: #1e1e2e;
}
QTabBar::tab {
    background-color: #181825;
    color: #a6adc8;
    padding: 9px 22px;
    border: 1px solid #313244;
    border-bottom: none;
    border-top-left-radius: 5px;
    border-top-right-radius: 5px;
    margin-right: 3px;
    font-size: 13px;
}
QTabBar::tab:selected {
    background-color: #1e1e2e;
    color: #cba6f7;
    font-weight: 600;
    border-bottom: 2px solid #cba6f7;
}
QTabBar::tab:hover:!selected {
    background-color: #24273a;
    color: #cdd6f4;
}

/* ── Botões base ─────────────────────────────────────────────── */
QPushButton {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 7px;
    padding: 8px 18px;
    font-size: 13px;
    font-weight: 500;
}
QPushButton:hover { background-color: #45475a; border-color: #585b70; }
QPushButton:pressed { background-color: #585b70; }
QPushButton:disabled { background-color: #181825; color: #585b70; border-color: #313244; }

/* ── Botões coloridos ────────────────────────────────────────── */
QPushButton#btn_start_record {
    background-color: #a6e3a1; color: #1e1e2e;
    border: none; font-weight: 700;
}
QPushButton#btn_start_record:hover  { background-color: #8fd68a; }
QPushButton#btn_start_record:pressed { background-color: #7eca7a; }

QPushButton#btn_stop_record, QPushButton#btn_stop_run {
    background-color: #f38ba8; color: #1e1e2e;
    border: none; font-weight: 700;
}
QPushButton#btn_stop_record:hover,
QPushButton#btn_stop_run:hover  { background-color: #e07899; }

QPushButton#btn_run {
    background-color: #89b4fa; color: #1e1e2e;
    border: none; font-weight: 700;
}
QPushButton#btn_run:hover  { background-color: #74a6f5; }
QPushButton#btn_run:pressed { background-color: #5e97ef; }

QPushButton#btn_save { background-color: #f9e2af; color: #1e1e2e; border: none; font-weight: 600; }
QPushButton#btn_save:hover  { background-color: #f0d49e; }
QPushButton#btn_load { background-color: #cba6f7; color: #1e1e2e; border: none; font-weight: 600; }
QPushButton#btn_load:hover  { background-color: #b89de8; }

/* ── Tabela ──────────────────────────────────────────────────── */
QTableWidget {
    background-color: #181825;
    alternate-background-color: #1e1e2e;
    border: 1px solid #313244;
    border-radius: 5px;
    gridline-color: #313244;
    color: #cdd6f4;
}
QTableWidget::item { padding: 4px 8px; }
QTableWidget::item:selected { background-color: #313244; color: #cdd6f4; }
QHeaderView::section {
    background-color: #11111b;
    color: #a6adc8;
    border: none;
    border-right: 1px solid #313244;
    border-bottom: 1px solid #313244;
    padding: 6px 8px;
    font-weight: 700;
    font-size: 12px;
}

/* ── Inputs ──────────────────────────────────────────────────── */
QSpinBox, QComboBox {
    background-color: #181825;
    color: #cdd6f4;
    border: 1px solid #313244;
    border-radius: 5px;
    padding: 6px 10px;
    min-width: 90px;
}
QSpinBox:focus, QComboBox:focus { border-color: #cba6f7; }
QSpinBox:hover, QComboBox:hover { border-color: #585b70; }
QSpinBox::up-button, QSpinBox::down-button { width: 0; }

QComboBox::drop-down { border: none; width: 24px; }
QComboBox QAbstractItemView {
    background-color: #181825;
    color: #cdd6f4;
    border: 1px solid #313244;
    selection-background-color: #313244;
    outline: none;
}

/* ── Checkbox ────────────────────────────────────────────────── */
QCheckBox { color: #cdd6f4; spacing: 8px; }
QCheckBox::indicator {
    width: 16px; height: 16px;
    border-radius: 3px;
    border: 1px solid #585b70;
    background-color: #181825;
}
QCheckBox::indicator:checked { background-color: #cba6f7; border-color: #cba6f7; }
QCheckBox::indicator:hover   { border-color: #a6adc8; }

/* ── GroupBox ────────────────────────────────────────────────── */
QGroupBox {
    border: 1px solid #313244;
    border-radius: 7px;
    margin-top: 18px;
    padding-top: 10px;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 14px;
    padding: 0 6px;
    color: #cba6f7;
    font-weight: 700;
    font-size: 12px;
}

/* ── Scrollbar ───────────────────────────────────────────────── */
QScrollBar:vertical   { background: #181825; width: 8px; border-radius: 4px; margin: 0; }
QScrollBar::handle:vertical { background: #45475a; border-radius: 4px; min-height: 24px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: none; }

/* ── Status bar ──────────────────────────────────────────────── */
QStatusBar {
    background-color: #11111b;
    color: #a6adc8;
    border-top: 1px solid #313244;
    font-size: 12px;
    padding: 2px 8px;
}
QStatusBar::item { border: none; }

/* ── ToolTip ─────────────────────────────────────────────────── */
QToolTip {
    background-color: #181825;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 4px;
    padding: 4px 8px;
    font-size: 12px;
}

/* ── Frame separador ─────────────────────────────────────────── */
QFrame[frameShape="5"] { color: #313244; }
"""


# =========================================================================== #
#  MainWindow                                                                  #
# =========================================================================== #

class MainWindow(QMainWindow):
    """Janela principal do Mouse Automator."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("🖱️  Mouse Automator")
        self.setMinimumSize(780, 580)
        self.resize(900, 680)
        self.setStyleSheet(_STYLESHEET)

        self._build_ui()

    # ------------------------------------------------------------------ #
    # Construção da UI                                                     #
    # ------------------------------------------------------------------ #

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(12, 12, 12, 4)
        root.setSpacing(8)

        # ── Cabeçalho ────────────────────────────────────────────────── #
        header = QHBoxLayout()
        title_lbl = QLabel("🖱️  Mouse Automator")
        title_lbl.setStyleSheet(
            "color: #cba6f7; font-size: 18px; font-weight: 700; padding: 4px 0;"
        )
        subtitle_lbl = QLabel("Record & replay local mouse automation")
        subtitle_lbl.setStyleSheet(
            "color: #6c7086; font-size: 12px; padding: 4px 0;"
        )
        header.addWidget(title_lbl)
        header.addStretch()
        header.addWidget(subtitle_lbl)
        root.addLayout(header)

        # ── Abas ─────────────────────────────────────────────────────── #
        self.tabs = QTabWidget()
        self.record_tab = RecordTab()
        self.run_tab = RunTab()

        self.tabs.addTab(self.record_tab, "🔴   Record")
        self.tabs.addTab(self.run_tab,    "▶   Run")
        root.addWidget(self.tabs)

        # ── Comunicação entre abas ────────────────────────────────────── #
        # RecordTab avisa RunTab quando os eventos mudam
        self.record_tab.events_updated.connect(self.run_tab.set_events)

        # Ambas as abas podem atualizar a status bar
        self.record_tab.status_message.connect(self._show_status)
        self.run_tab.status_message.connect(self._show_status)

        # ── Status bar ────────────────────────────────────────────────── #
        self._status_bar = QStatusBar()
        self.setStatusBar(self._status_bar)
        self._status_bar.showMessage("Ready  —  Go to the Record tab to start.")

    # ------------------------------------------------------------------ #
    # Slots                                                                #
    # ------------------------------------------------------------------ #

    @Slot(str)
    def _show_status(self, msg: str) -> None:
        self._status_bar.showMessage(msg)

    # ------------------------------------------------------------------ #
    # Fechamento seguro                                                    #
    # ------------------------------------------------------------------ #

    def closeEvent(self, event: QCloseEvent) -> None:
        """Para recorder e player antes de fechar para evitar crashes."""
        # Para gravação se ativa
        if self.record_tab._recorder.is_recording:
            self.record_tab._recorder.stop()

        # Para player se em execução
        player = self.run_tab._player
        if player and player.isRunning():
            player.stop()
            player.wait(2000)  # Aguarda até 2s

        event.accept()
