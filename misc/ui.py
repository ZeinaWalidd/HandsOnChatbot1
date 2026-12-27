"""
Copyright (C) 2024 by Brightskies inc.

This file is part of Hands-On Chatbot.

All rights reserved.
"""

import os
import time
import streamlit as st

from logger.setup import setup_logger
from core import ChatHandler
from config.base import UI_CONFIG, HANDLER_CONFIG


def main():
    """
    Main function to create a simple chatbot interface using Streamlit.

    This function initializes the chatbot interface, displays a logo, a title,
    and manages the chat history. It allows users to input messages and
    displays both user and assistant responses in the chat interface.
    """

    # @todo: Fix this
    if "chat_handler" not in st.session_state:
        st.session_state.chat_handler = ChatHandler(config=HANDLER_CONFIG)

    if "input_disabled" not in st.session_state:
        st.session_state.input_disabled = False

    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Insert logo
    logo_path = os.path.join(os.path.dirname(__file__), 'logo.png')  # @todo: Read from config
    st.image(logo_path)

    # Display chat messages from history on app rerun
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Accept user input
    if prompt := st.chat_input("Message Chatbot ...",
                               disabled=st.session_state.input_disabled):  # @todo: Read from config
        # Disable input here
        st.session_state.input_disabled = True

        # Display user message in chat message container
        with st.chat_message("user"):
            st.markdown(prompt)
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})

        # Re-run to disable input field and dropdown immediately after submitting the prompt
        st.rerun()

    # Invoke chatbot & respond to user input
    if st.session_state.input_disabled:
        # Display assistant response in chat message container
        with st.chat_message("assistant"):
            # @todo: Fix this
            response = "How can I help you?"
            response = st.session_state.chat_handler.chat(prompt=st.session_state.messages[-1]['content'])

            # Visualize streaming response
            message_placeholder = st.empty()
            full_response = []
            for ch in response:
                full_response.append(ch)
                message_placeholder.markdown(''.join(full_response) + "▌")  # Add a blinking cursor to simulate typing
                time.sleep(0.005)  # @todo: Read from config or remove if not needed

            full_response = ''.join(full_response)
            message_placeholder.markdown(full_response)

            # Add assistant response to chat history
            st.session_state.messages.append({"role": "assistant", "content": full_response})

            # Re-enable input here
            st.session_state.input_disabled = False
            st.rerun()


if __name__ == "__main__":
    setup_logger()
    main()
