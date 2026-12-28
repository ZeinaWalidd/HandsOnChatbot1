"""
Copyright (C) 2024 by Brightskies inc.

This file is part of Hands-On Chatbot.

All rights reserved.
"""

import logging
from pathlib import Path

from .formatter import ColoredFormatter


PROJECT_ROOT = Path(__file__).resolve().parents[3]
LOGS_DIR = PROJECT_ROOT / "logs"

logger = logging.getLogger(__name__)


def setup_logger(log_file="app.log", log_level=logging.INFO):
    """Configure file and console logging handlers."""

    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    logger.setLevel(log_level)

    file_handler = logging.FileHandler(LOGS_DIR / log_file)
    file_handler.setLevel(log_level)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)

    formatter = ColoredFormatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    if not logger.handlers:
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)