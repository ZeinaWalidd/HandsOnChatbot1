#!/bin/bash

# Check if the user provided a path as an argument
if [ -z "$1" ]; then
  echo "Usage: $0 <path/to/directory>"
  exit 1
fi

# Accept the path from user argument and concatenate model directory to it
PATH_DATA="$1/docs/"

# Create the models directory if it doesn't exist
mkdir -p "$PATH_DATA"

# List of files to download
FILES=(
    "https://see.stanford.edu/materials/aimlcs229/transcripts/MachineLearning-Lecture01.pdf"
    "https://see.stanford.edu/materials/aimlcs229/transcripts/MachineLearning-Lecture02.pdf"
    "https://see.stanford.edu/materials/aimlcs229/transcripts/MachineLearning-Lecture03.pdf"
)

# Loop through the list of files
for FILE in "${FILES[@]}"; do
    # Extract the filename from the URL
    FILENAME=$(basename "$FILE")

    # Check if the file already exists
    if [ -f "$PATH_DATA/$FILENAME" ]; then
        echo "File '$FILENAME' already exists, skipping download."
    else
        echo "File '$FILENAME' not found, downloading..."
        # Download the file into the specified directory
        wget "$FILE" -P "$PATH_DATA"
        echo "File '$FILENAME' downloaded to $PATH_DATA"
    fi
done