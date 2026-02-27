# Legal RAG Chatbot Deployment Guide

A comprehensive Retrieval-Augmented Generation (RAG) chatbot designed for legal document analysis and Q&A. This guide covers local development, Docker deployment, and cloud deployment options.

## 📋 Table of Contents

- [Features](#features)
- [Prerequisites](#prerequisites)
- [Local Development](#local-development)
- [Docker Deployment](#docker-deployment)
- [Render Cloud Deployment](#render-cloud-deployment)
- [Streamlit Deployment](#streamlit-deployment)
- [API Documentation](#api-documentation)
- [Environment Configuration](#environment-configuration)
- [Troubleshooting](#troubleshooting)

## ✨ Features

- **RAG Pipeline**: Retrieves relevant legal documents and generates answers using LLM
- **Multi-Source Support**: Processes PDF and text files
- **Vector Database**: ChromaDB for semantic search
- **REST API**: Flask-based API for integration
- **Web UI**: Streamlit web interface for easy interaction
- **Docker Ready**: Container deployment for scalability
- **Cloud Ready**: Render.com deployment configuration

## 📦 Prerequisites

- Python 3.10+
- pip or conda
- GROQ_API_KEY (Get it from [Groq Console](https://console.groq.com))
- Docker & Docker Compose (for containerized deployment)

## 🚀 Local Development

### 1. Clone and Setup

```bash
cd "c:\Girish\RAG"
```

### 2. Create Virtual Environment

```bash
# On Windows
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# On Linux/Mac
python -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

```bash
# Copy the example .env file
copy .env.example .env

# Edit .env and add your GROQ_API_KEY
# Use Notepad or your favorite editor
```

Edit `.env` file:
```
GROQ_API_KEY=your_actual_api_key_here
FLASK_PORT=5000
FLASK_DEBUG=false
DATA_DIRECTORY=data
RELOAD_DOCUMENTS=false
```

### 5. Prepare Data

Place your documents in the following directories:
```
data/
├── pdf/              (Place PDF files here)
└── text_files/       (Place .txt files here)
```

### 6. Run Flask API Locally

```bash
python app.py
```

The API will be available at: `http://localhost:5000`

**Test the API:**
```bash
# Health check
curl http://localhost:5000/health

# Query endpoint
curl -X POST http://localhost:5000/api/query ^
  -H "Content-Type: application/json" ^
  -d "{\"question\": \"What is the Bharatiya Nyaya Sanhita?\"}"
```

### 7. Run Streamlit App Locally

```bash
streamlit run streamlit_app.py
```

The web app will open at: `http://localhost:8501`

## 🐳 Docker Deployment

### Prerequisites
- Docker installed ([Download Docker Desktop](https://www.docker.com/products/docker-desktop))

### Option 1: Single Container (Flask API)

```bash
# Build the image
docker build -t legal-rag-api .

# Run the container
docker run -p 5000:5000 ^
  -e GROQ_API_KEY=your_api_key_here ^
  -v %CD%\data:/app/data ^
  legal-rag-api
```

### Option 2: Docker Compose (Recommended)

```bash
# Create .env file with your GROQ_API_KEY
copy .env.example .env
# Edit .env and add your API key

# Start both Flask API and Streamlit
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

**Access Services:**
- Flask API: `http://localhost:5000`
- Streamlit: `http://localhost:8501`

### Useful Docker Commands

```bash
# View running containers
docker ps

# View logs
docker logs legal-rag-flask
docker logs legal-rag-streamlit

# Stop services
docker stop legal-rag-flask legal-rag-streamlit

# Remove containers
docker rm legal-rag-flask legal-rag-streamlit

# Build without cache
docker-compose build --no-cache
```

## ☁️ Render Cloud Deployment

### Prerequisites
1. Render.com account ([Sign up free](https://render.com))
2. GitHub repository with your code
3. GROQ_API_KEY

### Step 1: Prepare Your Repository

```bash
# Add render.yaml to your repository (already included)
git add render.yaml
git commit -m "Add Render deployment config"
git push
```

### Step 2: Deploy on Render.com

1. Go to [https://dashboard.render.com](https://dashboard.render.com)
2. Click "New" → "Web Service"
3. Connect your GitHub repository
4. Configure:
   - **Name**: legal-rag-api
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python app.py`
5. Add Environment Variable:
   - **GROQ_API_KEY**: Your actual API key
6. Click "Deploy"

### Step 3: Monitor Deployment

- Render will automatically build and deploy your app
- Check logs in the Render dashboard
- Your API will be available at: `https://your-app-name.onrender.com`

### Redeploy After Changes

```bash
git push  # Render automatically redeploys on push
```

## 📱 Streamlit Cloud Deployment

### Prerequisites
1. GitHub account with your repository
2. Streamlit Cloud account ([https://streamlit.io/cloud](https://streamlit.io/cloud))
3. GROQ_API_KEY

### Step 1: Create Secrets File

Create `.streamlit/secrets.toml` in your repository:
```toml
GROQ_API_KEY = "your_api_key_here"
DATA_DIRECTORY = "data"
```

Add to `.gitignore`:
```
.streamlit/secrets.toml
```

### Step 2: Deploy on Streamlit Cloud

1. Go to [https://share.streamlit.io](https://share.streamlit.io)
2. Click "Deploy an app"
3. Connect your GitHub repository
4. Configure:
   - **Repository**: Your repo
   - **Branch**: main (or your default)
   - **File**: streamlit_app.py
5. Click "Deploy"

### Step 3: Access Your App

Your app will be available at: `https://your-username-app.streamlit.app`

## 📚 API Documentation

### Base URL
```
http://localhost:5000  # Local
https://your-app.onrender.com  # Render
```

### Endpoints

#### 1. Health Check
```
GET /health

Response:
{
  "status": "healthy",
  "message": "Legal RAG Chatbot API is running",
  "chatbot_ready": true
}
```

#### 2. Query Legal Documents
```
POST /api/query

Request:
{
  "question": "What are the key provisions of the law?",
  "top_k": 5,
  "return_context": false
}

Response:
{
  "success": true,
  "answer": "The key provisions are...",
  "query": "What are the key provisions of the law?",
  "num_context_docs": 5,
  "context": null
}
```

#### 3. Chat Endpoint (with sources)
```
POST /api/chat

Request:
{
  "message": "Explain this legal concept",
  "top_k": 5,
  "include_sources": true
}

Response:
{
  "success": true,
  "answer": "...",
  "sources": [...]
}
```

#### 4. Retrieve Documents
```
POST /api/retrieve

Request:
{
  "query": "legal concept",
  "top_k": 5,
  "score_threshold": 0.0
}

Response:
{
  "success": true,
  "query": "legal concept",
  "num_results": 5,
  "results": [...]
}
```

#### 5. Get Document Info
```
GET /api/documents

Response:
{
  "success": true,
  "total_documents": 150,
  "vector_store_collection": "legal_documents"
}
```

#### 6. Chatbot Status
```
GET /api/status

Response:
{
  "success": true,
  "chatbot_initialized": true,
  "total_documents": 150,
  "api_version": "1.0.0"
}
```

## 🔧 Environment Configuration

### Required Variables
- **GROQ_API_KEY**: Your Groq API key (Get from [console.groq.com](https://console.groq.com))

### Optional Variables
- **FLASK_PORT**: Port for Flask API (default: 5000)
- **FLASK_DEBUG**: Enable Flask debug mode (default: false)
- **DATA_DIRECTORY**: Directory for data files (default: data)
- **RELOAD_DOCUMENTS**: Force reload documents on startup (default: false)

## 🐛 Troubleshooting

### Issue: GROQ_API_KEY not found
**Solution**: 
- Ensure `.env` file exists in the project root
- Check that GROQ_API_KEY is set correctly
- Verify key from [console.groq.com](https://console.groq.com)

### Issue: No documents found
**Solution**:
- Place PDF/text files in `data/pdf` or `data/text_files`
- Set `RELOAD_DOCUMENTS=true` in `.env`
- Check file permissions
- View logs: `docker-compose logs -f`

### Issue: Port already in use
**Solution**:
```bash
# Find process using port 5000
netstat -ano | findstr :5000

# Kill the process (replace PID)
taskkill /PID <PID> /F

# Or use different port
set FLASK_PORT=5001
python app.py
```

### Issue: Out of memory with large PDFs
**Solution**:
- Reduce `top_k` parameter (default: 5)
- Use text files instead of PDFs
- Increase chunk_overlap in `rag_core.py`

### Issue: Docker build fails
**Solution**:
```bash
# Build without cache
docker-compose build --no-cache

# Check logs
docker-compose logs -f
```

### Issue: Render deployment fails
**Solution**:
1. Check that `requirements.txt` has all dependencies
2. Ensure `GROQ_API_KEY` is set in Render environment
3. Check build logs in Render dashboard
4. Verify free tier resource limits

## 📝 Example Queries

```bash
# Query 1: General legal information
curl -X POST http://localhost:5000/api/query \
  -H "Content-Type: application/json" \
  -d "{\"question\": \"What is the Bharatiya Nyaya Sanhita?\"}"

# Query 2: With context documents
curl -X POST http://localhost:5000/api/query \
  -H "Content-Type: application/json" \
  -d "{\"question\": \"What specific provisions are mentioned?\", \"return_context\": true, \"top_k\": 3}"

# Query 3: Retrieve without LLM
curl -X POST http://localhost:5000/api/retrieve \
  -H "Content-Type: application/json" \
  -d "{\"query\": \"legal concept\", \"top_k\": 10}"
```

## 📞 Support

For issues or questions:
1. Check the Troubleshooting section
2. Review logs: `docker-compose logs -f`
3. Test API endpoints with curl
4. Check Groq API status: [https://status.groq.com](https://status.groq.com)

## 📄 License

This project is provided as-is for legal document analysis.

---

**Happy coding! 🚀**
