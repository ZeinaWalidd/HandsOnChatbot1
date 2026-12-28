#!/bin/bash

#==============================================================================
echo \
"""
Copyright (C) 2024 by Brightskies inc.

This file is part of Hands-On Chatbot.

All rights reserved.
"""
#==============================================================================

export PYTHONPATH="."
streamlit run ./frontend/ui.py
