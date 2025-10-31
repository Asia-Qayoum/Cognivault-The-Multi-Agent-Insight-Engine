# Setup Guide - CogniVault: The Multi-Agent Insight Engine

This guide will help you set up and run the project end-to-end.

## Prerequisites

- Python 3.10 or higher (you have Python 3.11.9 ✓)
- OpenAI API Key
- Jina API Key

## Step 1: Install Dependencies

```bash
# Install all required packages
pip install -r requirements.txt
```

**Note:** If you encounter version conflicts, you may need to:
```bash
pip install --upgrade pip
pip uninstall langchain langchain-openai langchain-community langchain-core -y
pip install -r requirements.txt
```

## Step 2: Configure Environment Variables

1. **Create `.env` file** in the project root (copy from `.env.example` if it exists)

2. **Add your API keys:**
```env
OPENAI_API_KEY=your_actual_openai_api_key_here
OPENAI_MODEL=gpt-4
JINA_API_KEY=your_actual_jina_api_key_here

VECTOR_DB_TYPE=faiss
VECTOR_DB_PATH=./vector_db
```

**Important:** Replace `your_actual_openai_api_key_here` and `your_actual_jina_api_key_here` with your real API keys.

## Step 3: Verify Setup

Run the setup script:
```bash
# Windows
python setup.py

# Linux/Mac
python3 setup.py
```

This will:
- Check Python version
- Create necessary directories
- Verify .env file exists
- Check API keys are set

## Step 4: Run the Backend

```bash
# Option 1: Using Python directly
python main.py

# Option 2: Using uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The backend will start at `http://localhost:8000`

API Documentation: `http://localhost:8000/docs`

## Step 5: Run the Frontend

**In a new terminal window:**

```bash
# Windows (recommended)
python -m streamlit run frontend/streamlit_app.py

# Linux/Mac (if streamlit is in PATH)
streamlit run frontend/streamlit_app.py
```

The frontend will open in your browser at `http://localhost:8501`

## Troubleshooting

### Import Errors

If you see import errors:
1. Make sure you're in the project root directory
2. Activate your virtual environment (if using one)
3. Reinstall dependencies: `pip install -r requirements.txt`

### API Key Errors

If you see API key errors:
1. Check that `.env` file exists in the project root
2. Verify API keys are set (not using placeholder values)
3. Make sure there are no extra quotes around the keys
4. Restart the backend after updating .env

### Port Already in Use

If port 8000 or 8501 is already in use:
- Backend: Change port in `main.py` or use `--port` flag with uvicorn
- Frontend: Streamlit will automatically find another port

### LangChain/Pydantic Compatibility

If you see Pydantic compatibility errors:
```bash
pip install --upgrade langchain langchain-core langchain-openai langchain-community
pip install pydantic==2.4.2 pydantic-settings==2.0.3
```

### Vector Database Errors

If vector database operations fail:
1. Delete the `vector_db/` folder
2. Restart the backend
3. Re-upload your documents

## Quick Start Commands

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Create .env file (edit and add your keys)
# Copy from .env.example or create manually

# 3. Start backend (Terminal 1)
python main.py

# 4. Start frontend (Terminal 2)
streamlit run frontend/streamlit_app.py
```

## Verification Checklist

- [ ] Python 3.10+ installed
- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file created with API keys
- [ ] Backend starts without errors (`python main.py`)
- [ ] Frontend connects to backend (`streamlit run frontend/streamlit_app.py`)
- [ ] Can upload a document
- [ ] Can query the knowledge base

## Next Steps

1. Upload documents (PDF, TXT, DOCX) via the frontend
2. Query your knowledge base using the multi-agent system
3. Explore the API documentation at `http://localhost:8000/docs`

## Need Help?

Check the main README.md for more detailed information about:
- Architecture
- API endpoints
- Features
- Example use cases

