"""Configuração de logging estruturado para o backend."""

import logging
import sys


def configure_logging(level: int = logging.INFO) -> None:
    """Inicializa logger padrão com formato uniforme."""
    root = logging.getLogger()
    if root.handlers:
        return

    handler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(formatter)
    root.setLevel(level)
    root.addHandler(handler)
