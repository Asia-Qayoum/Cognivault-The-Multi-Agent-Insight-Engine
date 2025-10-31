"""
Setup script for Multi-Agent AI Knowledge Companion
Helps verify environment and create necessary directories
"""

import os
import sys
from pathlib import Path


def check_python_version():
    """Check if Python version is 3.8 or higher."""
    if sys.version_info < (3, 8):
        print("[ERROR] Python 3.8+ is required. Current version:", sys.version)
        return False
    print(f"[OK] Python version: {sys.version.split()[0]}")
    return True


def create_directories():
    """Create necessary directories."""
    directories = [
        "./uploads",
        "./vector_db",
        "./database",
        "./database/memories"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"[OK] Created directory: {directory}")


def check_env_file():
    """Check if .env file exists."""
    if not Path(".env").exists():
        if Path(".env.example").exists():
            print("[!] .env file not found. Please copy .env.example to .env and add your API keys.")
            return False
        else:
            print("[!] .env.example not found.")
            return False
    print("[OK] .env file exists")
    return True


def check_api_keys():
    """Check if API keys are set in environment."""
    from dotenv import load_dotenv
    load_dotenv()
    
    openai_key = os.getenv("OPENAI_API_KEY", "")
    jina_key = os.getenv("JINA_API_KEY", "")
    
    if not openai_key or openai_key == "your_openai_api_key_here":
        print("[ERROR] OPENAI_API_KEY not set in .env")
        return False
    print("[OK] OPENAI_API_KEY is set")
    
    if not jina_key or jina_key == "your_jina_api_key_here":
        print("[ERROR] JINA_API_KEY not set in .env")
        return False
    print("[OK] JINA_API_KEY is set")
    
    return True


def main():
    """Run setup checks."""
    print("Multi-Agent AI Knowledge Companion - Setup Check\n")
    
    all_good = True
    
    # Check Python version
    if not check_python_version():
        all_good = False
    
    print()
    
    # Create directories
    print("Creating directories...")
    create_directories()
    
    print()
    
    # Check .env file
    if not check_env_file():
        all_good = False
    
    print()
    
    # Check API keys
    if check_env_file():
        print("Checking API keys...")
        if not check_api_keys():
            all_good = False
    
    print()
    
    if all_good:
        print("[OK] Setup complete! You can now run:")
        print("   Backend:  python main.py")
        print("   Frontend: streamlit run frontend/streamlit_app.py")
    else:
        print("[!] Setup incomplete. Please fix the issues above.")
    
    print()


if __name__ == "__main__":
    try:
        main()
    except ImportError as e:
        print(f"[ERROR] Missing dependency: {e}")
        print("Please run: pip install -r requirements.txt")

