"""
Project-wide logging configuration.

Use LOG_LEVEL env var to control verbosity (default: INFO).
"""

from __future__ import annotations

import logging
import os
import sys


def setup_logging(name: str | None = None) -> logging.Logger:
    level_name = os.getenv("LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)

    logging.basicConfig(
        level=level,
        stream=sys.stdout,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )
    return logging.getLogger(name or __name__)
