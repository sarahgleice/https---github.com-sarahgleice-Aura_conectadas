"""Camada de armazenamento local desacoplada e preparada para nuvem."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Protocol


def slugify(value: str) -> str:
    """Converte um título em slug seguro para diretórios."""
    normalized = value.lower().strip()
    normalized = re.sub(r"[^a-z0-9]+", "-", normalized)
    normalized = normalized.strip("-")
    return normalized or "projeto"


class StorageBackend(Protocol):
    """Contrato abstrato de armazenamento para permitir troca futura (ex.: S3/GCS)."""

    def ensure_base_structure(self) -> None: ...
    def ensure_project_workspace(self, project_id: str, project_title: str) -> dict[str, Path]: ...
    def save_bytes(self, relative_path: str, data: bytes) -> str: ...
    def resolve_path(self, relative_path: str) -> Path: ...


class LocalStorageService:
    """Implementação local em sistema de arquivos organizada por projeto."""

    SUBDIRS = ("projects", "references", "generated", "exports")

    def __init__(self, base_path: Path) -> None:
        self.base_path = base_path.resolve()

    def ensure_base_structure(self) -> None:
        self.base_path.mkdir(parents=True, exist_ok=True)
        for sub in self.SUBDIRS:
            (self.base_path / sub).mkdir(parents=True, exist_ok=True)

    def project_folder_name(self, project_id: str, project_title: str) -> str:
        short_id = project_id.split("-")[0]
        return f"{slugify(project_title)}-{short_id}"

    def ensure_project_workspace(self, project_id: str, project_title: str) -> dict[str, Path]:
        self.ensure_base_structure()
        folder = self.project_folder_name(project_id, project_title)
        paths: dict[str, Path] = {}
        for sub in self.SUBDIRS:
            target = self.base_path / sub / folder
            target.mkdir(parents=True, exist_ok=True)
            paths[sub] = target
        return paths

    def save_bytes(self, relative_path: str, data: bytes) -> str:
        target = self.resolve_path(relative_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        return relative_path

    def resolve_path(self, relative_path: str) -> Path:
        candidate = (self.base_path / relative_path).resolve()
        if not str(candidate).startswith(str(self.base_path)):
            raise ValueError("Caminho inválido fora da raiz de armazenamento.")
        return candidate
