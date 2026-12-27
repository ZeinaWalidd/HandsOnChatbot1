"""
Copyright (C) 2024 by Brightskies inc.

This file is part of Hands-On Chatbot.

All rights reserved.
"""

import yaml

# Load the configuration file
with open('./config/config.yaml', 'r') as file:
    config = yaml.safe_load(file)


def get_section(section_name, default=None):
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
UI_CONFIG = get_section('ui')
HANDLER_CONFIG = config.get('handler')
