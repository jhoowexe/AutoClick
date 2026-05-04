"""
run_tab.py — Aba de reprodução da automação.

Permite configurar:
  - Número de repetições (ou loop infinito)
  - Velocidade de reprodução (0.25x a 4x)

A reprodução roda num PlayerThread (QThread) para não bloquear a UI.
A tecla ESC para a automação imediatamente (via pynput keyboard listener).
"""
from typing import List, Optional

from PySide6.QtCore import Qt, Signal, Slot
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from ..models import MouseEvent
from ..player import PlayerThread

# Mapa de strings do combo → float multiplicador
_SPEED_MAP = {
    "0.25x  (Very Slow)": 0.25,
    "0.5x   (Slow)":      0.5,
    "1x     (Normal)":    1.0,
    "2x     (Fast)":      2.0,
    "4x     (Very Fast)": 4.0,
}
_DEFAULT_SPEED_INDEX = 2   # "1x (Normal)"


class RunTab(QWidget):
    """Aba para configurar e executar a automação gravada."""

    # Sinal para atualizar a status bar da janela principal
    status_message = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._events: List[MouseEvent] = []
        self._player: Optional[PlayerThread] = None

        self._build_ui()

    # ------------------------------------------------------------------ #
    # Construção da UI                                                     #
    # ------------------------------------------------------------------ #

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setSpacing(12)
        root.setContentsMargins(10, 10, 10, 10)

        # ── Grupo: Configurações de reprodução ───────────────────────── #
        settings_group = QGroupBox("Playback Settings")
        settings_row = QHBoxLayout(settings_group)
        settings_row.setSpacing(30)

        # --- Repetições ---
        rep_col = QVBoxLayout()
        rep_label = QLabel("Repetitions")
        rep_label.setStyleSheet("color: #a6adc8; font-size: 12px; font-weight: 600;")
        rep_col.addWidget(rep_label)

        rep_inner = QHBoxLayout()
        rep_inner.setSpacing(8)

        self.spin_reps = QSpinBox()
        self.spin_reps.setRange(1, 9999)
        self.spin_reps.setValue(1)
        self.spin_reps.setMinimumWidth(80)
        self.spin_reps.setToolTip("Número de vezes que a automação será repetida")

        self.chk_loop = QCheckBox("∞ Loop")
        self.chk_loop.setToolTip("Repetir indefinidamente até apertar Stop ou ESC")
        self.chk_loop.toggled.connect(self._on_loop_toggled)

        rep_inner.addWidget(self.spin_reps)
        rep_inner.addWidget(self.chk_loop)
        rep_col.addLayout(rep_inner)
        settings_row.addLayout(rep_col)

        # Separador vertical
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setStyleSheet("color: #313244;")
        settings_row.addWidget(sep)

        # --- Velocidade ---
        speed_col = QVBoxLayout()
        speed_label = QLabel("Playback Speed")
        speed_label.setStyleSheet("color: #a6adc8; font-size: 12px; font-weight: 600;")
        speed_col.addWidget(speed_label)

        self.combo_speed = QComboBox()
        for key in _SPEED_MAP:
            self.combo_speed.addItem(key)
        self.combo_speed.setCurrentIndex(_DEFAULT_SPEED_INDEX)
        self.combo_speed.setMinimumWidth(180)
        self.combo_speed.setToolTip("Multiplicador de velocidade aplicado aos delays originais")
        speed_col.addWidget(self.combo_speed)
        settings_row.addLayout(speed_col)

        settings_row.addStretch()
        root.addWidget(settings_group)

        # ── Grupo: Controles ─────────────────────────────────────────── #
        ctrl_group = QGroupBox("Controls")
        ctrl_layout = QVBoxLayout(ctrl_group)
        ctrl_layout.setSpacing(10)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.btn_run = QPushButton("▶   Run Automation")
        self.btn_run.setObjectName("btn_run")
        self.btn_run.setMinimumHeight(52)
        self.btn_run.setEnabled(False)
        self.btn_run.setToolTip("Inicia a reprodução da automação gravada")

        self.btn_stop = QPushButton("⏹   Stop")
        self.btn_stop.setObjectName("btn_stop_run")
        self.btn_stop.setMinimumHeight(52)
        self.btn_stop.setEnabled(False)
        self.btn_stop.setToolTip("Para a automação")

        btn_row.addWidget(self.btn_run, stretch=3)
        btn_row.addWidget(self.btn_stop, stretch=1)
        ctrl_layout.addLayout(btn_row)

        # Banner ESC
        esc_banner = QLabel(
            "⌨️   Press  ESC  at any time to stop the automation immediately"
        )
        esc_banner.setAlignment(Qt.AlignmentFlag.AlignCenter)
        esc_banner.setStyleSheet(
            "color: #fab387; font-size: 12px; font-style: italic;"
            "padding: 6px; border: 1px solid #45475a; border-radius: 6px;"
            "background-color: #1a1a2e;"
        )
        ctrl_layout.addWidget(esc_banner)

        root.addWidget(ctrl_group)

        # ── Grupo: Status ────────────────────────────────────────────── #
        status_group = QGroupBox("Status")
        status_layout = QVBoxLayout(status_group)
        status_layout.setSpacing(6)

        self.lbl_status = QLabel(
            "No automation loaded.\n"
            "Record events in the Record tab, then come back here to run."
        )
        self.lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_status.setWordWrap(True)
        self.lbl_status.setStyleSheet(
            "color: #6c7086; font-size: 14px; padding: 20px;"
        )
        status_layout.addWidget(self.lbl_status)

        self.lbl_events_info = QLabel("")
        self.lbl_events_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_events_info.setStyleSheet("color: #585b70; font-size: 12px; padding-bottom: 8px;")
        status_layout.addWidget(self.lbl_events_info)

        root.addWidget(status_group)
        root.addStretch()

        # ── Conexões ─────────────────────────────────────────────────── #
        self.btn_run.clicked.connect(self._start_playback)
        self.btn_stop.clicked.connect(self._request_stop)

    # ------------------------------------------------------------------ #
    # Slot: atualizar eventos vindos do RecordTab                         #
    # ------------------------------------------------------------------ #

    @Slot(list)
    def set_events(self, events: List[MouseEvent]) -> None:
        """Recebe a lista de eventos atualizada pelo RecordTab."""
        self._events = events
        count = len(events)

        if count > 0:
            self.btn_run.setEnabled(True)
            self._set_status("Ready to run ✓", "#a6e3a1")
            self.lbl_events_info.setText(f"{count} events loaded")
        else:
            self.btn_run.setEnabled(False)
            self._set_status(
                "No automation loaded.\n"
                "Record events in the Record tab, then come back here to run.",
                "#6c7086",
            )
            self.lbl_events_info.setText("")

    # ------------------------------------------------------------------ #
    # Controle de reprodução                                               #
    # ------------------------------------------------------------------ #

    @Slot()
    def _start_playback(self) -> None:
        """Cria e inicia o PlayerThread com as configurações atuais."""
        if not self._events:
            return

        speed = _SPEED_MAP.get(self.combo_speed.currentText(), 1.0)
        reps = -1 if self.chk_loop.isChecked() else self.spin_reps.value()

        # Cria nova instância do player a cada execução
        self._player = PlayerThread(
            events=self._events,
            repetitions=reps,
            speed=speed,
            parent=self,
        )
        self._player.status_changed.connect(self._on_player_status)
        self._player.finished.connect(self._on_playback_finished)

        # Atualiza UI
        self.btn_run.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self._set_status("Running...", "#89b4fa")
        self.status_message.emit("Automation running...")

        self._player.start()

    @Slot()
    def _request_stop(self) -> None:
        """Botão Stop — solicita parada ao player."""
        if self._player and self._player.isRunning():
            self._player.stop(by_esc=False)

    # ------------------------------------------------------------------ #
    # Slots do PlayerThread                                                #
    # ------------------------------------------------------------------ #

    @Slot(str)
    def _on_player_status(self, msg: str) -> None:
        """Atualiza status durante a execução."""
        # Cor baseada no conteúdo da mensagem
        if "Running" in msg:
            color = "#89b4fa"
        elif "finished" in msg or "✅" in msg:
            color = "#a6e3a1"
        else:
            color = "#f38ba8"

        self._set_status(msg, color)
        self.status_message.emit(msg)

    @Slot()
    def _on_playback_finished(self) -> None:
        """Reativa os botões após o término da reprodução."""
        self.btn_run.setEnabled(bool(self._events))
        self.btn_stop.setEnabled(False)

    # ------------------------------------------------------------------ #
    # Slots de configuração                                                #
    # ------------------------------------------------------------------ #

    @Slot(bool)
    def _on_loop_toggled(self, checked: bool) -> None:
        self.spin_reps.setEnabled(not checked)

    # ------------------------------------------------------------------ #
    # Helper                                                               #
    # ------------------------------------------------------------------ #

    def _set_status(self, text: str, color: str = "#a6adc8") -> None:
        self.lbl_status.setText(text)
        self.lbl_status.setStyleSheet(
            f"color: {color}; font-size: 14px; padding: 16px; font-weight: 500;"
        )
