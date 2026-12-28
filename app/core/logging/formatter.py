"""
Copyright (C) 2024 by Brightskies inc.

This file is part of Hands-On Chatbot.

All rights reserved.
"""

import logging
from .colors import LogColors


class ColoredFormatter(logging.Formatter):
    def format(self, record):
        log_color = LogColors.COLOR_MAP.get(record.levelname, LogColors.RESET)
        record.msg = f"{log_color}{record.msg}{LogColors.RESET}"
        return super().format(record)
