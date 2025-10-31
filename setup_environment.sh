#!/bin/bash

echo "Setting up Multi-Agent AI Knowledge Companion Environment"
echo

echo "Checking Python version..."
python3 --version || python --version
if [ $? -ne 0 ]; then
    echo "ERROR: Python not found. Please install Python 3.10 or higher."
    exit 1
fi

echo
echo "Creating .env file if it doesn't exist..."
if [ ! -f .env ]; then
    if [ -f .env.example ]; then
        cp .env.example .env
        echo ".env file created from .env.example"
        echo "IMPORTANT: Please edit .env and add your API keys!"
    else
        echo "WARNING: .env.example not found. Please create .env manually."
    fi
else
    echo ".env file already exists."
fi

echo
echo "Installing/updating dependencies..."
pip3 install --upgrade pip || pip install --upgrade pip
pip3 install -r requirements.txt || pip install -r requirements.txt

echo
echo "Creating necessary directories..."
mkdir -p uploads
mkdir -p vector_db
mkdir -p database/memories

echo
echo "Setup complete!"
echo
echo "Next steps:"
echo "1. Edit .env file and add your OPENAI_API_KEY and JINA_API_KEY"
echo "2. Run backend: python main.py"
echo "3. Run frontend: streamlit run frontend/streamlit_app.py"

