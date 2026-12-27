#!/bin/bash

# Check if the user provided a path as an argument
if [ -z "$1" ]; then
  echo "Usage: $0 <path/to/directory>"
  exit 1
fi

# -------------------------------
# Step 1: Download Embedding Model
# -------------------------------

# Accept the path from user argument and concatenate model directory to it
PATH_MODEL_EMBEDDING="$1/embedding/sentence-transformers/paraphrase-distilroberta-base-v1"

# Create the models directory if it doesn't exist
mkdir -p "$PATH_MODEL_EMBEDDING"

# Download the required model files into the specified directory
wget "https://huggingface.co/sentence-transformers/paraphrase-distilroberta-base-v1/resolve/main/pytorch_model.bin" -P "$PATH_MODEL_EMBEDDING"
wget "https://huggingface.co/sentence-transformers/paraphrase-distilroberta-base-v1/resolve/main/config.json" -P "$PATH_MODEL_EMBEDDING"
wget "https://huggingface.co/sentence-transformers/paraphrase-distilroberta-base-v1/resolve/main/tokenizer.json" -P "$PATH_MODEL_EMBEDDING"

echo "Model downloaded to $PATH_MODEL_EMBEDDING"

# -------------------------------
# Step 2: Download LLM
# -------------------------------

# Accept the path from user argument and concatenate model directory to it
PATH_MODEL_LLM="$1/llm"

# Create the models directory if it doesn't exist
mkdir -p "$PATH_MODEL_LLM"

# Define model paths and URLs
MODEL_2B="gemma-2-2b-it-Q5_K_M.gguf"
MODEL_9B="gemma-2-9b-it-Q5_K_M.gguf"
URL_2B="https://huggingface.co/bartowski/gemma-2-2b-it-GGUF/resolve/main/$MODEL_2B"
URL_9B="https://huggingface.co/bartowski/gemma-2-9b-it-GGUF/resolve/main/$MODEL_9B"

# Prompt user to select model version
echo "Which model file do you want to download?"
echo "1. $MODEL_2B (2B model)"
echo "2. $MODEL_9B (9B model)"
read -p "Enter the number (1 or 2): " choice

if [ "$choice" == "1" ]; then
    MODEL_FILE="$PATH_MODEL_LLM/$MODEL_2B"
    DOWNLOAD_URL="$URL_2B"
elif [ "$choice" == "2" ]; then
    MODEL_FILE="$PATH_MODEL_LLM/$MODEL_9B"
    DOWNLOAD_URL="$URL_9B"
else
    echo "Invalid choice. Exiting."
    exit 1
fi

# Check if the model file already exists
if [ -f "$MODEL_FILE" ]; then
    echo "Model '$MODEL_FILE' already exists, skipping download."
else
    echo "Model not found, downloading..."
    # Download the model file into the specified directory
    wget "$DOWNLOAD_URL" -P "$PATH_MODEL_LLM"
    echo "Model file downloaded to $MODEL_FILE"
fi
