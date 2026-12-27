"""
Copyright (C) 2024 by Brightskies inc.

This file is part of Hands-On Chatbot.

All rights reserved.
"""

import logging
import os
from .formatter import ColoredFormatter

# Create a logger instance
logger = logging.getLogger(__name__)


def setup_logger(log_file='app.log', log_level=logging.INFO):
    # Create the logs directory if it doesn't exist
    if not os.path.exists('logs'):
        os.makedirs('logs')

    logger.setLevel(log_level)

    # Create a file handler
    file_handler = logging.FileHandler(os.path.join('logs', log_file))
    file_handler.setLevel(log_level)

    # Create a console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)

    # Create a formatter
    formatter = ColoredFormatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    # Add handlers to the logger
    if not logger.handlers:  # Avoid adding multiple handlers
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
