# CogniVault: The Multi-Agent Insight Engine

<div align="center">

![CogniVault](https://img.shields.io/badge/CogniVault-Multi--Agent%20AI-blue)
![Python](https://img.shields.io/badge/Python-3.10+-green)
![LangChain](https://img.shields.io/badge/LangChain-0.3+-orange)
![License](https://img.shields.io/badge/License-MIT-yellow)

**An intelligent knowledge companion powered by multi-agent AI**

[Features](#-features) • [Quick Start](#-quick-start) • [Architecture](#-architecture) • [Documentation](#-documentation)

</div>

---

## 🎯 Overview

**CogniVault** is an advanced AI-powered knowledge management system that enables users to upload documents, build semantic knowledge bases, and interact with a sophisticated multi-agent AI system. The platform combines LangChain agents, Jina embeddings, and OpenAI GPT models to provide intelligent document analysis and querying capabilities.

### Key Capabilities

- 📄 **Document Ingestion**: Support for PDF, TXT, DOCX, and web URLs
- 🔍 **Semantic Search**: Vector-based retrieval using Jina embeddings
- 🤖 **Multi-Agent System**: Three specialized AI agents working collaboratively
- 💬 **Interactive UI**: Modern, glassmorphic Streamlit interface
- 📊 **Analytics**: Visual insights into query patterns and agent performance

---

## 🤖 Multi-Agent System

The platform employs three specialized LangChain agents:

1. **🔍 Research Agent**: Retrieves relevant content from the knowledge base using RAG (Retrieval-Augmented Generation)
2. **📝 Summarization Agent**: Creates concise, factual summaries with proper citations
3. **🎯 Critique Agent**: Evaluates content for bias, tone, logical gaps, and completeness

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- OpenAI API Key
- Jina API Key

### Installation

```bash
# Clone the repository
git clone https://github.com/Asia-Qayoum/Cognivault-The-Multi-Agent-Insight-Engine.git
cd Cognivault-The-Multi-Agent-Insight-Engine

# Install dependencies
pip install -r requirements.txt
```

### Configuration

1. Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4
JINA_API_KEY=your_jina_api_key_here
VECTOR_DB_TYPE=faiss
```

2. Run the setup script (optional):

```bash
python setup.py
```

### Running the Application

**Terminal 1 - Backend:**
```bash
python main.py
```

**Terminal 2 - Frontend:**
```bash
python -m streamlit run frontend/streamlit_app.py
```

- 🌐 Backend API: http://localhost:8000
- 💻 Frontend UI: http://localhost:8501
- 📚 API Docs: http://localhost:8000/docs

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│              Modern Streamlit Frontend                       │
│         (Glassmorphic UI, Interactive Dashboard)            │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Backend                          │
│         (/api/upload, /api/query, /api/stats)              │
└───────────────────────┬─────────────────────────────────────┘
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        ▼               ▼               ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│  Document    │ │  Embedding   │ │   Vector     │
│  Processor   │ │   Service    │ │  Database    │
│              │ │  (Jina API)  │ │ (FAISS/Chroma)│
└──────┬───────┘ └──────┬───────┘ └──────┬───────┘
       │                │                 │
       └────────────────┼─────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│              Agent Orchestrator                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │
│  │   Research    │  │Summarization │  │   Critique   │   │
│  │    Agent      │  │    Agent     │  │    Agent     │   │
│  │  (LangChain)  │  │  (LangChain) │  │  (LangChain) │   │
│  └──────────────┘  └──────────────┘  └──────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## ✨ Features

### Core Features
- ✅ Document upload (PDF, TXT, DOCX)
- ✅ Web page ingestion from URLs
- ✅ Semantic vector search using Jina embeddings
- ✅ Multi-agent collaboration with LangChain
- ✅ Conversation memory and session management
- ✅ Citation and source tracking
- ✅ Confidence scoring

### UI Features
- 🎨 Modern glassmorphic design
- 📱 Responsive layout
- 🎭 Smooth animations and transitions
- 📊 Interactive visualizations
- 🔄 Real-time status updates

---

## 📁 Project Structure

```
Cognivault-The-Multi-Agent-Insight-Engine/
├── backend/
│   ├── agents/
│   │   ├── base_agent.py
│   │   ├── research_agent.py
│   │   ├── summarization_agent.py
│   │   ├── critique_agent.py
│   │   └── orchestrator.py
│   ├── services/
│   │   ├── document_processor.py
│   │   ├── embedding_service.py
│   │   ├── vector_db.py
│   │   └── memory_service.py
│   └── config.py
├── frontend/
│   ├── streamlit_app.py
│   └── style.css
├── main.py
├── requirements.txt
├── setup.py
├── README.md
├── START_HERE.md
├── SETUP_GUIDE.md
└── ARCHITECTURE.md
```

---

## 📡 API Endpoints

### POST `/api/upload`
Upload and process a document.

**Request**: Multipart form data with `file` field

**Response**:
```json
{
  "message": "Document processed and added to knowledge base",
  "file_name": "example.pdf",
  "chunks_processed": 15,
  "vector_db_stats": {
    "type": "faiss",
    "total_vectors": 15
  }
}
```

### POST `/api/upload-url`
Process a document from URL.

### POST `/api/query`
Query the knowledge base using multi-agent system.

**Request**:
```json
{
  "query": "What are the main ethical concerns?",
  "session_id": "optional_session_id",
  "agents": ["research", "summarization", "critique"]
}
```

### GET `/api/stats`
Get vector database statistics.

### DELETE `/api/clear`
Clear the vector database.

---

## 🛠️ Tech Stack

- **Backend**: FastAPI
- **Frontend**: Streamlit with modern glassmorphic UI
- **LLM**: OpenAI GPT-4 / GPT-3.5-turbo
- **Embeddings**: Jina Embeddings API
- **Vector Database**: FAISS / Chroma
- **Framework**: LangChain
- **Visualization**: Plotly

---

## 📚 Documentation

- **[START_HERE.md](START_HERE.md)** - Quick start guide
- **[SETUP_GUIDE.md](SETUP_GUIDE.md)** - Detailed setup instructions
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System architecture details

---

## 🔒 Security

- API keys stored in `.env` file (gitignored)
- Environment variable validation
- CORS configuration for production
- File size limits (10MB default)

---

## 🐛 Troubleshooting

### Common Issues

**Import Errors**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**API Key Errors**
- Verify `.env` file exists and contains valid keys
- Ensure keys are not surrounded by quotes

**Port Already in Use**
- Change port in `main.py` or use `--port` flag
- Close other applications using ports 8000/8501

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

## 📄 License

This project is for educational purposes.

---

## 🙏 Acknowledgments

- LangChain team for the excellent framework
- OpenAI for GPT models
- Jina AI for embeddings
- Streamlit for rapid frontend development

---

## 📞 Contact

For issues, questions, or contributions, please open an issue on GitHub.

---

<div align="center">

**Built with ❤️ using LangChain, Jina, and OpenAI**

[⭐ Star this repo](https://github.com/Asia-Qayoum/Cognivault-The-Multi-Agent-Insight-Engine) if you find it useful!

</div>
