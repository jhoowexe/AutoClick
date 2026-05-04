"""
player.py — Engine de reprodução da automação.

Executa os eventos gravados em uma QThread para não bloquear a interface.
Suporta:
  - Múltiplas repetições (ou loop infinito com repetitions=-1)
  - Ajuste de velocidade (speed multiplier)
  - Parada imediata via tecla ESC (pynput keyboard listener)
  - Parada via flag (botão Stop da UI)
  - Sleep interrompível em pequenos chunks para resposta rápida ao ESC
"""
import time
from typing import List, Optional

from PySide6.QtCore import QThread, Signal
from pynput import keyboard, mouse

from .models import MouseEvent

# Tamanho do chunk de sleep para verificar a flag de parada (50ms)
_SLEEP_CHUNK = 0.05


class PlayerThread(QThread):
    """Reproduz eventos de mouse em background thread."""

    # Sinal emitido quando o status muda (ex.: "Running... 2/5")
    status_changed = Signal(str)

    # Sinal emitido ao terminar (com ou sem parada antecipada)
    finished = Signal()

    def __init__(
        self,
        events: List[MouseEvent],
        repetitions: int = 1,
        speed: float = 1.0,
        parent=None,
    ):
        """
        Parâmetros
        ----------
        events      : lista de MouseEvent a reproduzir.
        repetitions : número de repetições; -1 = loop infinito.
        speed       : multiplicador de velocidade (ex.: 2.0 = 2x mais rápido).
        """
        super().__init__(parent)
        self.events = events
        self.repetitions = repetitions
        self.speed = max(speed, 0.01)  # Evita divisão por zero

        # Flags de controle — modificáveis de outras threads
        self._stop_flag: bool = False
        self._stopped_by_esc: bool = False

        # Controllers pynput
        self._mouse_ctrl = mouse.Controller()
        self._kb_listener: Optional[keyboard.Listener] = None

    # ------------------------------------------------------------------ #
    # API pública                                                          #
    # ------------------------------------------------------------------ #

    def stop(self, by_esc: bool = False) -> None:
        """Solicita parada (chamado da thread da UI ou do listener ESC)."""
        self._stopped_by_esc = by_esc
        self._stop_flag = True

    # ------------------------------------------------------------------ #
    # Loop principal (executado em background thread)                     #
    # ------------------------------------------------------------------ #

    def run(self) -> None:
        """Ponto de entrada da thread — loop de reprodução."""
        self._stop_flag = False
        self._stopped_by_esc = False

        # Inicia listener de ESC em sub-thread do pynput
        self._kb_listener = keyboard.Listener(on_press=self._on_key_press)
        self._kb_listener.start()

        try:
            infinite = self.repetitions <= 0
            rep = 0

            while not self._stop_flag:
                rep += 1

                if infinite:
                    label = f"∞  (ciclo {rep})"
                else:
                    label = f"{rep} / {self.repetitions}"

                self.status_changed.emit(f"Running...  {label}")

                # Reproduz todos os eventos uma vez
                for event in self.events:
                    if self._stop_flag:
                        break
                    self._interruptible_sleep(event.delay / self.speed)
                    if not self._stop_flag:
                        self._execute(event)

                # Verifica se deve parar após esta repetição
                if not infinite and rep >= self.repetitions:
                    break

        finally:
            # Para o listener de teclado
            if self._kb_listener:
                self._kb_listener.stop()

            # Emite status final
            if self._stopped_by_esc:
                self.status_changed.emit("⛔  Stopped by ESC")
            elif self._stop_flag:
                self.status_changed.emit("⏹  Stopped")
            else:
                self.status_changed.emit("✅  Automation finished")

            self.finished.emit()

    # ------------------------------------------------------------------ #
    # Execução de evento individual                                        #
    # ------------------------------------------------------------------ #

    def _execute(self, event: MouseEvent) -> None:
        """Executa um único evento de mouse."""
        ctrl = self._mouse_ctrl

        if event.event_type == "move":
            ctrl.position = (event.x, event.y)

        elif event.event_type == "click":
            ctrl.position = (event.x, event.y)
            ctrl.press(self._btn(event.button))

        elif event.event_type == "release":
            ctrl.position = (event.x, event.y)
            ctrl.release(self._btn(event.button))

    # ------------------------------------------------------------------ #
    # Helpers                                                              #
    # ------------------------------------------------------------------ #

    def _interruptible_sleep(self, seconds: float) -> None:
        """
        Dorme `seconds` segundos em chunks de _SLEEP_CHUNK,
        verificando a flag de parada a cada chunk.
        Isso permite resposta rápida ao ESC mesmo com delays longos.
        """
        if seconds <= 0:
            return
        slept = 0.0
        while slept < seconds and not self._stop_flag:
            chunk = min(_SLEEP_CHUNK, seconds - slept)
            time.sleep(chunk)
            slept += chunk

    @staticmethod
    def _btn(name: Optional[str]) -> mouse.Button:
        """Converte nome de botão para objeto pynput."""
        mapping = {
            "left": mouse.Button.left,
            "right": mouse.Button.right,
            "middle": mouse.Button.middle,
        }
        return mapping.get(name or "left", mouse.Button.left)

    def _on_key_press(self, key) -> None:
        """Listener de teclado — ESC para imediatamente."""
        if key == keyboard.Key.esc:
            self.stop(by_esc=True)
