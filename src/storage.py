"""
storage.py — Persistência das automações em JSON.

Formato do arquivo:
{
  "version": "1.0",
  "event_count": 42,
  "events": [
    {"event_type": "move", "x": 100, "y": 200, "button": null,
     "pressed": null, "delay": 0.032},
    ...
  ]
}
"""
import json
import os
from typing import List, Tuple

from .models import MouseEvent

_FORMAT_VERSION = "1.0"


def save_recording(
    events: List[MouseEvent], filepath: str
) -> Tuple[bool, str]:
    """
    Salva lista de eventos em arquivo JSON.

    Retorna (True, mensagem_ok) ou (False, mensagem_erro).
    """
    try:
        payload = {
            "version": _FORMAT_VERSION,
            "event_count": len(events),
            "events": [e.to_dict() for e in events],
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)

        name = os.path.basename(filepath)
        return True, f"Saved {len(events)} events → {name}"

    except OSError as exc:
        return False, f"Save failed: {exc}"


def load_recording(filepath: str) -> Tuple[List[MouseEvent], str]:
    """
    Carrega eventos de um arquivo JSON.

    Retorna (lista_de_eventos, mensagem).
    Em caso de erro retorna ([], mensagem_erro).
    """
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            payload = json.load(f)

        raw_events = payload.get("events", [])
        events = [MouseEvent.from_dict(e) for e in raw_events]

        name = os.path.basename(filepath)
        return events, f"Loaded {len(events)} events ← {name}"

    except (OSError, KeyError, TypeError, json.JSONDecodeError) as exc:
        return [], f"Load failed: {exc}"
