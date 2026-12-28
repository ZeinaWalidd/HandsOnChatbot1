"""
Copyright (C) 2024 by Brightskies inc.

This file is part of Hands-On Chatbot.

All rights reserved.
"""
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = PROJECT_ROOT / "config" / "config.yaml"

# Load the configuration file
with CONFIG_PATH.open("r", encoding="utf-8") as file:
    config = yaml.safe_load(file)


def get_section(section_name: str, default: dict | None = None) -> dict:
    """
    Retrieve a specific section of the configuration.

    Args:
        section_name (str): The name of the section to retrieve.
        default: The default value to return if the section is not found.

    Returns:
        dict: A dictionary containing the settings in the specified section,
              or the default value if the section is not found.
    """
    return config.get(section_name, default or {})


# Accessing the configuration sections
UI_CONFIG = get_section("ui")
HANDLER_CONFIG = get_section("handler")