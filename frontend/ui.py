"""
Copyright (C) 2024 by Brightskies inc.

This file is part of Hands-On Chatbot.

All rights reserved.
"""

import os
import time
import uuid
import requests
import streamlit as st

from app.core.logging.setup import setup_logger
from app.core.config import UI_CONFIG

def main():
    """
    Main function to create a simple chatbot interface using Streamlit.

    This function initializes the chatbot interface, displays a logo, a title,
    and manages the chat history. It allows users to input messages and
    displays both user and assistant responses in the chat interface.
    """

    # @todo: Fix this
    if "session_id" not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())

    if "input_disabled" not in st.session_state:
        st.session_state.input_disabled = False

    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Insert logo
    logo_path = os.path.join(os.path.dirname(__file__), UI_CONFIG['logo-path'])
    st.image(logo_path)

    # Display chat messages from history on app rerun
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Accept user input
    if prompt := st.chat_input(UI_CONFIG['chat-input-message'],
                               disabled=st.session_state.input_disabled):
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
            try:
                response = requests.post(
                    f"{os.getenv('API_BASE_URL', 'http://127.0.0.1:8000')}/v1/chat",
                    json={
                        "session_id": st.session_state.session_id,
                        "message": st.session_state.messages[-1]["content"]
                    },
                    timeout=600
                )

                response.raise_for_status()
                answer = response.json()["answer"].strip()

                message_placeholder = st.empty()
                full_response = []

                for ch in answer:
                    full_response.append(ch)
                    message_placeholder.markdown(
                        ''.join(full_response) + "▌"
                    )
                    time.sleep(UI_CONFIG['streaming-delay'])

                full_response = ''.join(full_response)

                message_placeholder.markdown(full_response)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": full_response
                })

            except requests.RequestException as error:
                st.error(f"Could not communicate with the backend: {error}")

            finally:
                st.session_state.input_disabled = False
                st.rerun()



if __name__ == "__main__":
    setup_logger()
    main()
