# ⚖️ Legal RAG Chatbot - Complete Solution

A production-ready **Retrieval-Augmented Generation (RAG)** chatbot for legal document analysis and Q&A. Includes Flask REST API, Streamlit web UI, Docker deployment, and cloud hosting options.

![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue)
![Flask](https://img.shields.io/badge/Flask-API-lightblue)
![Streamlit](https://img.shields.io/badge/Streamlit-WebUI-orange)
![Docker](https://img.shields.io/badge/Docker-Deployment-blue)

## 🚀 Quick Start

### Option 1: Windows Users (Easiest)

```bash
# Double-click run.bat
run.bat

# Then select option 1, 2, or 3 from the menu
```

### Option 2: Linux/Mac Users

```bash
chmod +x run.sh
./run.sh
```

### Option 3: Manual Setup

```bash
# Create virtual environment
python -m venv .venv
.\.venv\Scripts\activate.bat  # Windows
source .venv/bin/activate      # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Configure
copy .env.example .env
# Edit .env and add your GROQ_API_KEY

# Run Flask API
python app.py

# Or run Streamlit (in another terminal)
streamlit run streamlit_app.py
```

## 🎯 What You Get

### 1. **Flask REST API** (Port 5000)
- RESTful endpoints for chatbot queries
- Document retrieval API
- Health check & status endpoints
- Perfect for integration with other systems

### 2. **Streamlit Web UI** (Port 8501)
- Beautiful, user-friendly interface
- Real-time chat with document sources
- Chat history tracking
- Adjustable parameters

### 3. **Docker Deployment**
- Single-click deployment
- Docker Compose for local dev
- Production-ready configuration

### 4. **Cloud Ready**
- Render.com deployment guide
- Streamlit Cloud support
- Environment variable configuration

## 📁 Project Structure

```
c:\Girish\RAG\
├── app.py                      # Flask API
├── streamlit_app.py            # Streamlit web UI
├── rag_core.py                 # RAG logic & embeddings
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Container setup
├── docker-compose.yml          # Multi-service setup
├── render.yaml                 # Render deployment config
├── test_api.py                 # API test suite
├── DEPLOYMENT_GUIDE.md         # Detailed deployment docs
├── .env.example                # Environment template
├── run.bat                      # Windows startup script
├── run.sh                       # Linux/Mac startup script
├── data/
│   ├── pdf/                    # Place PDF files here
│   ├── text_files/             # Place .txt files here
│   └── vector_store/           # ChromaDB storage
└── notebook/                   # Original Jupyter notebooks
```

## ⚙️ API Endpoints

### Health & Status
```bash
# Health check
curl http://localhost:5000/health

# Get status
curl http://localhost:5000/api/status
```

### Query Endpoints
```bash
# Quick query
POST /api/query
{
  "question": "What are the key legal provisions?",
  "top_k": 5,
  "return_context": false
}

# Chat with sources
POST /api/chat
{
  "message": "Explain this concept",
  "top_k": 5,
  "include_sources": true
}

# Retrieve documents only
POST /api/retrieve
{
  "query": "legal concept",
  "top_k": 5,
  "score_threshold": 0.0
}
```

### Information
```bash
# Get document count
GET /api/documents

# Get indexed documents
curl http://localhost:5000/api/documents
```

## 📋 Quick Reference

### Setting Up GROQ API Key

1. Go to [console.groq.com](https://console.groq.com)
2. Sign up or log in
3. Create an API key
4. Copy and paste into `.env` file

### Adding Legal Documents

1. Place PDF files in `data/pdf/`
2. Place TXT files in `data/text_files/`
3. Set `RELOAD_DOCUMENTS=true` in `.env` (optional)
4. Restart the application

### Testing the API

```bash
# Run comprehensive tests (Flask API must be running)
python test_api.py
```

## 🐳 Docker Quick Start

```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f

# Access services
# Flask API: http://localhost:5000
# Streamlit: http://localhost:8501

# Stop services
docker-compose down
```

## ☁️ Deploy to Render.com

1. Push code to GitHub
2. Go to [dashboard.render.com](https://dashboard.render.com)
3. Create new Web Service from GitHub repo
4. Set `GROQ_API_KEY` environment variable
5. Deploy!

See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for detailed instructions.

## 🔧 Configuration

All settings are in `.env`:

```env
# Required
GROQ_API_KEY=your_api_key_here

# Optional
FLASK_PORT=5000
FLASK_DEBUG=false
DATA_DIRECTORY=data
RELOAD_DOCUMENTS=false
```

## 📚 Core Components

### RAG Pipeline
- **Document Loader**: Reads PDF and TXT files
- **Text Splitter**: Chunks documents for better retrieval
- **Embeddings**: SentenceTransformer models for semantic search
- **Vector Store**: ChromaDB for efficient similarity search
- **LLM**: Groq's Mixtral model for answer generation

### RAG Core Module (`rag_core.py`)
- `EmbeddingManager`: Handles text embeddings
- `DocumentProcessor`: Loads and splits documents
- `VectorStore`: Manages ChromaDB operations
- `RAGRetriever`: Implements semantic search
- `LegalChatbot`: Main Q&A interface

## 🐛 Troubleshooting

### "GROQ_API_KEY not found"
- Copy `.env.example` to `.env`
- Add your actual API key to `.env`

### "No documents found"
- Add PDFs to `data/pdf/`
- Add TXT files to `data/text_files/`
- Set `RELOAD_DOCUMENTS=true` in `.env`

### "Port already in use"
- Change `FLASK_PORT` in `.env`
- Or kill the process using the port

### "Out of memory"
- Reduce `top_k` parameter (default: 5)
- Use smaller document chunks
- Process documents in batches

See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for more solutions.

## 📝 Example Queries

```bash
# Legal information
"What are the main provisions of the Bharatiya Nyaya Sanhita?"

# Concept explanation
"Explain the concept of liability in contract law"

# Document search
"What legal procedures are outlined for disputes?"

# Compliance check
"What compliance requirements are mentioned?"
```

## 🌍 Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                  Flask REST API                         │
│              (Port 5000)                                │
├─────────────────────────────────────────────────────────┤
│                  Streamlit UI                           │
│              (Port 8501)                                │
├─────────────────────────────────────────────────────────┤
│                   RAG Core                              │
│  ┌──────────────────────────────────────────────────┐  │
│  │ Document Processing → Embeddings → Vector DB    │  │
│  │ Retrieval → LLM Generation → Response           │  │
│  └──────────────────────────────────────────────────┘  │
├─────────────────────────────────────────────────────────┤
│  Data Layer (ChromaDB + Documents)                     │
└─────────────────────────────────────────────────────────┘
```

## 📊 Performance Tips

- **Chunk Size**: Default 1000 chars works well for legal docs
- **Top K**: 3-5 usually sufficient, 10 for thorough search
- **Score Threshold**: 0.0-0.3 for strict matching
- **Batch Processing**: Process documents incrementally

## 🔐 Security Notes

- Keep `.env` file secure (not in Git)
- Use environment variables for sensitive data
- API runs on localhost by default (change in `app.py` if needed)
- Validate inputs on production deployment

## 📦 Dependencies

- **LangChain**: Document processing & orchestration
- **Groq**: Fast LLM inference
- **ChromaDB**: Vector database
- **Sentence Transformers**: Embeddings
- **Flask**: REST API framework
- **Streamlit**: Web UI framework

See `requirements.txt` for complete list and versions.

## 🚢 Production Deployment Checklist

- [ ] Set strong `GROQ_API_KEY`
- [ ] Enable HTTPS/SSL
- [ ] Configure proper CORS
- [ ] Set up monitoring & logging
- [ ] Use production WSGI server (e.g., Gunicorn)
- [ ] Configure database backups
- [ ] Set up rate limiting
- [ ] Add authentication if needed

## 📖 Documentation

- **[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)** - Comprehensive deployment guide
- **[rag_core.py](rag_core.py)** - Core RAG implementation
- **[app.py](app.py)** - Flask API code
- **[streamlit_app.py](streamlit_app.py)** - Streamlit UI code

## 💡 Next Steps

1. ✅ Set up `.env` with GROQ_API_KEY
2. ✅ Add legal documents to `data/` folder
3. ✅ Run `run.bat` (Windows) or `./run.sh` (Linux/Mac)
4. ✅ Test at http://localhost:5000/health or http://localhost:8501
5. ✅ Deploy to Render.com or Docker

## 📧 Support

For issues:
1. Check logs: `docker-compose logs -f`
2. Review [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)
3. Run tests: `python test_api.py`
4. Check Groq status: [status.groq.com](https://status.groq.com)

## 📄 License

This project is provided as-is for legal document analysis.

---

**Made with ❤️ for the legal community**

🎯 **Get Started Now**: Run `run.bat` or `./run.sh`

Happy Chatting! 🚀
