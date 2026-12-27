#!/bin/bash

#==============================================================================
echo \
"""
Copyright (C) 2024 by Brightskies inc.

This file is part of Octopus Chatbot.

All rights reserved.
"""
#==============================================================================

# Define the desired Python version
PYTHON_VERSION="python3.12"

# Define the virtual environment name
VENV_NAME="venv"

# Check if the specified Python version is installed
if ! command -v $PYTHON_VERSION &> /dev/null
then
    echo "$PYTHON_VERSION could not be found. Please install $PYTHON_VERSION."
    exit
fi

# Create virtual environment
$PYTHON_VERSION -m venv $VENV_NAME

# Activate virtual environment
source $VENV_NAME/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
fi

echo \
 """
 Virtual environment setup complete.
 To activate it, run 'source $VENV_NAME/bin/activate'.
 To deactivate it, run 'deactivate'.
 """
