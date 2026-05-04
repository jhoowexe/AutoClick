"""
models.py — Estruturas de dados do Mouse Automator.

MouseEvent representa um único evento de mouse gravado,
com tipo, posição, botão pressionado e delay desde o evento anterior.
"""
from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class MouseEvent:
    """Representa um único evento de mouse capturado."""

    event_type: str          # 'move' | 'click' | 'release'
    x: int                   # Posição X do cursor
    y: int                   # Posição Y do cursor
    button: Optional[str]    # 'left' | 'right' | 'middle' | None (para move)
    pressed: Optional[bool]  # True = pressionado, False = solto, None = move
    delay: float             # Segundos desde o evento anterior

    # ------------------------------------------------------------------ #
    # Serialização                                                         #
    # ------------------------------------------------------------------ #

    def to_dict(self) -> dict:
        """Converte para dict pronto para JSON."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "MouseEvent":
        """Reconstrói a partir de um dict JSON."""
        return cls(**data)

    # ------------------------------------------------------------------ #
    # Helpers                                                              #
    # ------------------------------------------------------------------ #

    def label(self) -> str:
        """Descrição legível do evento."""
        if self.event_type == "move":
            return f"Move → ({self.x}, {self.y})"
        if self.event_type == "click":
            return f"Click {self.button} ↓ ({self.x}, {self.y})"
        if self.event_type == "release":
            return f"Release {self.button} ↑ ({self.x}, {self.y})"
        return f"{self.event_type} ({self.x}, {self.y})"
