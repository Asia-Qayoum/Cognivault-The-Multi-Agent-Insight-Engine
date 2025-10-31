# 🚀 CogniVault - Quick Start Guide

## ⚡ Fast Setup (3 Steps)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

**If you get version conflicts:**
```bash
pip install --upgrade pip
pip uninstall langchain langchain-openai langchain-community langchain-core -y
pip install -r requirements.txt
```

### 2. Create .env File

Create a file named `.env` in the project root with:

```env
OPENAI_API_KEY=your_actual_openai_api_key
OPENAI_MODEL=gpt-4
JINA_API_KEY=your_actual_jina_api_key
VECTOR_DB_TYPE=faiss
```

**Replace the placeholder values with your real API keys!**

### 3. Run the Application

**Terminal 1 - Backend:**
```bash
python main.py
```
Wait for: `✅ Services initialized successfully`

**Terminal 2 - Frontend:**
```bash
python -m streamlit run frontend/streamlit_app.py
```

## 🎯 That's It!

- Backend: http://localhost:8000
- Frontend: http://localhost:8501
- API Docs: http://localhost:8000/docs

## ❗ Common Issues

**"OPENAI_API_KEY is required"**
→ Check your .env file exists and has your actual API key (not placeholder)

**Import errors**
→ Run `pip install -r requirements.txt` again

**Port already in use**
→ Close other applications using ports 8000 or 8501

**Pydantic compatibility errors**
→ Run:
```bash
pip install "pydantic>=2.7.4,<3.0.0"
pip install --upgrade langchain langchain-core langchain-openai langchain-community
```

**"streamlit is not recognized" (Windows)**
→ Use: `python -m streamlit run frontend/streamlit_app.py` instead of `streamlit run`

## 📖 Need More Help?

See `SETUP_GUIDE.md` for detailed instructions.

