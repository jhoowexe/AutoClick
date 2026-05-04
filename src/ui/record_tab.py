"""
record_tab.py — Aba de gravação de eventos de mouse.

Desafio de threading:
  O pynput escuta eventos numa thread separada. Para atualizar a QTableWidget
  com segurança, usamos um _Bridge(QObject) que emite um Signal.
  Qt detecta que é cross-thread e usa QueuedConnection automaticamente,
  enfileirando a atualização no loop de eventos principal.
"""
from typing import List

from PySide6.QtCore import Qt, QObject, Signal, Slot
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from ..models import MouseEvent
from ..recorder import MouseRecorder
from ..storage import load_recording, save_recording


# --------------------------------------------------------------------------- #
# Bridge thread-safe pynput → Qt                                               #
# --------------------------------------------------------------------------- #

class _Bridge(QObject):
    """
    Intermediário thread-safe entre o pynput (background thread) e a UI (main thread).

    O pynput chama `on_event()` direto da sua thread. Emitir um Signal de fora
    da main thread é seguro no Qt/PySide6 — a connection será automaticamente
    QueuedConnection quando as threads são diferentes.
    """
    event_arrived = Signal(object)  # carrega um MouseEvent

    def on_event(self, event: MouseEvent) -> None:
        """Chamado pela thread do pynput; encaminha para a main thread."""
        self.event_arrived.emit(event)


# --------------------------------------------------------------------------- #
# Cores por tipo de evento (tema Catppuccin Mocha)                             #
# --------------------------------------------------------------------------- #
_TYPE_COLOR = {
    "move":    "#89b4fa",   # Azul
    "click":   "#a6e3a1",   # Verde
    "release": "#f38ba8",   # Vermelho suave
}


# --------------------------------------------------------------------------- #
# RecordTab                                                                    #
# --------------------------------------------------------------------------- #

class RecordTab(QWidget):
    """Aba para gravar sequências de eventos de mouse."""

    # Emitido sempre que a lista de eventos mudar (para o RunTab atualizar)
    events_updated = Signal(list)

    # Emitido para atualizar a status bar da janela principal
    status_message = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._events: List[MouseEvent] = []
        self._recorder = MouseRecorder()
        self._bridge = _Bridge()

        # Liga o callback do recorder ao bridge
        self._recorder.on_event = self._bridge.on_event
        self._bridge.event_arrived.connect(self._on_event_arrived)

        self._build_ui()

    # ------------------------------------------------------------------ #
    # Construção da UI                                                     #
    # ------------------------------------------------------------------ #

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setSpacing(10)
        root.setContentsMargins(10, 10, 10, 10)

        # ── Grupo: Controles de gravação ─────────────────────────────── #
        rec_group = QGroupBox("Recording Controls")
        rec_row = QHBoxLayout(rec_group)
        rec_row.setSpacing(8)

        self.btn_start = QPushButton("⏺   Start Recording")
        self.btn_start.setObjectName("btn_start_record")
        self.btn_start.setMinimumHeight(42)
        self.btn_start.setToolTip("Inicia a captura de movimentos e cliques do mouse")

        self.btn_stop = QPushButton("⏹   Stop Recording")
        self.btn_stop.setObjectName("btn_stop_record")
        self.btn_stop.setMinimumHeight(42)
        self.btn_stop.setEnabled(False)
        self.btn_stop.setToolTip("Para a gravação")

        self.btn_clear = QPushButton("🗑   Clear All")
        self.btn_clear.setMinimumHeight(42)
        self.btn_clear.setToolTip("Remove todos os eventos gravados")

        rec_row.addWidget(self.btn_start)
        rec_row.addWidget(self.btn_stop)
        rec_row.addWidget(self.btn_clear)
        root.addWidget(rec_group)

        # ── Grupo: Save / Load ───────────────────────────────────────── #
        file_group = QGroupBox("Save / Load Automation")
        file_row = QHBoxLayout(file_group)
        file_row.setSpacing(8)

        self.btn_save = QPushButton("💾   Save Recording")
        self.btn_save.setObjectName("btn_save")
        self.btn_save.setMinimumHeight(38)

        self.btn_load = QPushButton("📂   Load Recording")
        self.btn_load.setObjectName("btn_load")
        self.btn_load.setMinimumHeight(38)

        file_row.addWidget(self.btn_save)
        file_row.addWidget(self.btn_load)
        root.addWidget(file_group)

        # ── Status label ─────────────────────────────────────────────── #
        self.lbl_status = QLabel("Status: Ready")
        self.lbl_status.setObjectName("status_label")
        self.lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._set_status("Ready  —  Click 'Start Recording' to begin.", "#a6adc8")
        root.addWidget(self.lbl_status)

        # ── Grupo: Tabela de eventos ──────────────────────────────────── #
        table_group = QGroupBox("Captured Events")
        table_layout = QVBoxLayout(table_group)
        table_layout.setSpacing(6)

        # Contador de eventos (canto direito)
        self.lbl_count = QLabel("0 events")
        self.lbl_count.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.lbl_count.setStyleSheet("color: #6c7086; font-size: 12px;")
        table_layout.addWidget(self.lbl_count)

        # Tabela
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["#", "Type", "X", "Y", "Button", "Delay (ms)"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(True)
        table_layout.addWidget(self.table)

        root.addWidget(table_group, stretch=1)

        # ── Conexões ─────────────────────────────────────────────────── #
        self.btn_start.clicked.connect(self._start_recording)
        self.btn_stop.clicked.connect(self._stop_recording)
        self.btn_clear.clicked.connect(self._clear_events)
        self.btn_save.clicked.connect(self._save)
        self.btn_load.clicked.connect(self._load)

    # ------------------------------------------------------------------ #
    # Slots de controle                                                    #
    # ------------------------------------------------------------------ #

    @Slot()
    def _start_recording(self) -> None:
        """Limpa eventos anteriores e inicia o recorder."""
        self._events = []
        self.table.setRowCount(0)
        self.lbl_count.setText("0 events")

        self._recorder.start()

        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.btn_clear.setEnabled(False)
        self.btn_save.setEnabled(False)
        self.btn_load.setEnabled(False)

        self._set_status("🔴  Recording...", "#f38ba8")
        self.status_message.emit("Recording mouse events...")

    @Slot()
    def _stop_recording(self) -> None:
        """Para o recorder e atualiza a UI."""
        self._recorder.stop()

        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.btn_clear.setEnabled(True)
        self.btn_save.setEnabled(True)
        self.btn_load.setEnabled(True)

        count = len(self._events)
        self._set_status(f"⏹  Stopped  —  {count} events captured", "#a6e3a1")
        self.status_message.emit(f"Recording stopped. {count} events captured.")

        # Notifica o RunTab com a nova lista de eventos
        self.events_updated.emit(self._events.copy())

    @Slot()
    def _clear_events(self) -> None:
        """Remove todos os eventos da memória e da tabela."""
        self._events = []
        self.table.setRowCount(0)
        self.lbl_count.setText("0 events")
        self._set_status("Ready  —  All events cleared.", "#a6adc8")
        self.status_message.emit("Events cleared.")
        self.events_updated.emit([])

    # ------------------------------------------------------------------ #
    # Slot: novo evento do recorder (main thread, via bridge)             #
    # ------------------------------------------------------------------ #

    @Slot(object)
    def _on_event_arrived(self, event: MouseEvent) -> None:
        """Atualiza a tabela ao receber um evento do bridge (main thread)."""
        self._events.append(event)
        self._append_table_row(event, len(self._events))
        self.lbl_count.setText(f"{len(self._events)} events")
        self.table.scrollToBottom()

    def _append_table_row(self, event: MouseEvent, row_num: int) -> None:
        """Adiciona uma linha na tabela sem recriar toda ela."""
        row = self.table.rowCount()
        self.table.insertRow(row)

        color = QColor(_TYPE_COLOR.get(event.event_type, "#cdd6f4"))
        delay_ms = f"{event.delay * 1000:.0f}"

        cells = [
            str(row_num),
            event.event_type,
            str(event.x),
            str(event.y),
            event.button or "—",
            delay_ms,
        ]

        for col, text in enumerate(cells):
            item = QTableWidgetItem(text)
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if col == 1:  # Coluna "Type" recebe a cor do evento
                item.setForeground(color)
            self.table.setItem(row, col, item)

    # ------------------------------------------------------------------ #
    # Save / Load                                                          #
    # ------------------------------------------------------------------ #

    @Slot()
    def _save(self) -> None:
        if not self._events:
            QMessageBox.warning(
                self, "Nothing to Save",
                "There are no events to save.\nRecord a sequence first."
            )
            return

        path, _ = QFileDialog.getSaveFileName(
            self, "Save Automation", "my_automation.json",
            "JSON Files (*.json);;All Files (*)"
        )
        if not path:
            return

        ok, msg = save_recording(self._events, path)
        if ok:
            self._set_status(f"✓  {msg}", "#a6e3a1")
            self.status_message.emit(f"✓  {msg}")
        else:
            QMessageBox.critical(self, "Save Error", msg)

    @Slot()
    def _load(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Load Automation", "",
            "JSON Files (*.json);;All Files (*)"
        )
        if not path:
            return

        events, msg = load_recording(path)
        if not events:
            QMessageBox.critical(self, "Load Error", msg)
            return

        self._events = events
        self._reload_table()
        self.events_updated.emit(self._events.copy())
        self._set_status(f"✓  {msg}", "#a6e3a1")
        self.status_message.emit(f"✓  {msg}")

    def _reload_table(self) -> None:
        """Reconstrói a tabela inteira a partir de self._events."""
        self.table.setRowCount(0)
        for i, event in enumerate(self._events):
            self._append_table_row(event, i + 1)
        self.lbl_count.setText(f"{len(self._events)} events")

    # ------------------------------------------------------------------ #
    # Helper de status                                                     #
    # ------------------------------------------------------------------ #

    def _set_status(self, text: str, color: str = "#a6adc8") -> None:
        self.lbl_status.setText(text)
        self.lbl_status.setStyleSheet(
            f"color: {color}; font-size: 13px; padding: 5px; font-weight: 500;"
        )
