# Hands-On Chatbot

Welcome to the Hands-On Chatbot project! This repository provides a framework for building a chatbot using
retrieval-augmented generation (RAG) techniques. Follow the instructions below to set up the environment and start
working on the chatbot.

## Getting Started

### Prerequisites

Before you begin, ensure you have the following installed on your system:

- Python 3.12

### Setup Instructions

1. **Download Data**  
   Use the provided script to download the necessary data files:
   ```bash
   scripts/data.sh
   ```

2. **Download Models**  
   Download the required models. Download both the embedding model and the language model (LLM) by running:
   ```bash
   scripts/models.sh
    ```
   **Note:** For the llm, when prompted to choose between the 2b and 9b models, select the 9b model version for better
   performance.

3. **Set Up the Virtual Environment**  
   Set up a virtual environment for the project using:
   ```bash
   scripts/setup_venv.sh

4. **Start Hands-On Tasks**  
   Follow the specified tasks in the `TODO.md` file to guide your implementation and development.

5. **Run the Application**  
   After completing all tasks, you can start the application by executing:
   ```bash
   scripts/start.sh

## Acknowledgements
Thanks to LangChain and the open-source community for their contributions to the tools and frameworks used in this project.