"""
recorder.py — Captura global de eventos de mouse.

Usa pynput para escutar mouse globalmente (fora da janela do app).
Amostragem inteligente evita gravar milhares de pontos desnecessários:
  - Movimentos só são registrados se o cursor deslocou >= MIN_PIXELS.
  - Cliques e releases são sempre registrados.
"""
import math
import time
from typing import Callable, List, Optional

from pynput import mouse

from .models import MouseEvent


class MouseRecorder:
    """Grava eventos do mouse com amostragem inteligente."""

    # Distância mínima em pixels para registrar um evento 'move'.
    MIN_PIXELS: int = 5

    def __init__(self, on_event: Optional[Callable[[MouseEvent], None]] = None):
        """
        Parâmetros
        ----------
        on_event: função chamada a cada novo evento gravado.
                  É chamada da thread do pynput — use um bridge Qt para
                  atualizar a UI com segurança (veja RecordTab._Bridge).
        """
        self.events: List[MouseEvent] = []
        self.is_recording: bool = False

        self.on_event = on_event         # Callback externo (thread pynput)

        self._listener: Optional[mouse.Listener] = None
        self._last_time: float = 0.0
        self._last_x: Optional[int] = None
        self._last_y: Optional[int] = None

    # ------------------------------------------------------------------ #
    # Controle público                                                     #
    # ------------------------------------------------------------------ #

    def start(self) -> None:
        """Inicia a gravação; limpa eventos anteriores."""
        self.events = []
        self.is_recording = True
        self._last_time = time.perf_counter()
        self._last_x = None
        self._last_y = None

        self._listener = mouse.Listener(
            on_move=self._on_move,
            on_click=self._on_click,
        )
        self._listener.start()

    def stop(self) -> None:
        """Para a gravação e encerra o listener."""
        self.is_recording = False
        if self._listener:
            self._listener.stop()
            self._listener = None

    # ------------------------------------------------------------------ #
    # Propriedades úteis                                                   #
    # ------------------------------------------------------------------ #

    @property
    def event_count(self) -> int:
        return len(self.events)

    # ------------------------------------------------------------------ #
    # Callbacks internos do pynput (thread separada)                      #
    # ------------------------------------------------------------------ #

    def _elapsed_seconds(self) -> float:
        """Retorna tempo decorrido desde o último evento e reinicia o timer."""
        now = time.perf_counter()
        elapsed = now - self._last_time
        self._last_time = now
        return elapsed

    def _distance(self, x: int, y: int) -> float:
        """Distância euclidiana desde a última posição registrada."""
        if self._last_x is None:
            return float("inf")
        return math.hypot(x - self._last_x, y - self._last_y)

    def _record(self, event: MouseEvent) -> None:
        """Adiciona evento à lista e notifica callback."""
        self.events.append(event)
        if self.on_event:
            self.on_event(event)

    def _on_move(self, x: int, y: int) -> None:
        """Callback de movimento — filtra pontos muito próximos."""
        if not self.is_recording:
            return

        # Amostragem: só grava se moveu pixels suficientes
        if self._distance(x, y) < self.MIN_PIXELS:
            return

        delay = self._elapsed_seconds()
        self._last_x, self._last_y = x, y

        self._record(MouseEvent(
            event_type="move",
            x=x, y=y,
            button=None,
            pressed=None,
            delay=round(delay, 4),
        ))

    def _on_click(self, x: int, y: int, button: mouse.Button, pressed: bool) -> None:
        """Callback de clique/release — sempre gravado."""
        if not self.is_recording:
            return

        delay = self._elapsed_seconds()
        self._last_x, self._last_y = x, y

        self._record(MouseEvent(
            event_type="click" if pressed else "release",
            x=x, y=y,
            button=button.name,   # 'left', 'right', 'middle'
            pressed=pressed,
            delay=round(delay, 4),
        ))
