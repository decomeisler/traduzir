"""Guarda a chave da API em um arquivo .env ao lado do aplicativo,
para que o usuário não precise mexer em variáveis de ambiente."""

from __future__ import annotations

import os
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parent / ".env"


def load_env() -> None:
    """Carrega o .env (se existir) sem sobrescrever variáveis já definidas."""
    if not ENV_FILE.exists():
        return
    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def has_api_key() -> bool:
    return bool(os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN"))


def save_api_key(key: str) -> None:
    lines: list[str] = []
    if ENV_FILE.exists():
        lines = [
            l for l in ENV_FILE.read_text(encoding="utf-8").splitlines()
            if not l.startswith("ANTHROPIC_API_KEY=")
        ]
    lines.append(f"ANTHROPIC_API_KEY={key}")
    ENV_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    try:
        os.chmod(ENV_FILE, 0o600)  # só o dono lê a chave
    except OSError:
        pass
    os.environ["ANTHROPIC_API_KEY"] = key
