# Configuration & Setup Guide

This guide provides detailed instructions for setting up and configuring the Legal RAG Chatbot.

## Table of Contents

1. [Initial Setup](#initial-setup)
2. [API Configuration](#api-configuration)
3. [Environment Variables](#environment-variables)
4. [Document Configuration](#document-configuration)
5. [Deployment Options](#deployment-options)

## Initial Setup

### Windows

```bash
# Open PowerShell as Administrator in project directory

# Option 1: Use Startup Script (Recommended)
.\run.bat

# Option 2: Manual Setup
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# Edit .env with your editor
python app.py
```

### Linux/Mac

```bash
# Option 1: Use Startup Script (Recommended)
chmod +x run.sh
./run.sh

# Option 2: Manual Setup
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your editor
python app.py
```

## API Configuration

### Flask API (`app.py`)

The Flask API is the core service providing REST endpoints for the chatbot.

**Key Configuration:**

```python
# Port configuration
FLASK_PORT=5000          # Default Flask port
FLASK_DEBUG=false        # Set to true only for development

# Auto-initialization
# Chatbot loads on first API request

# CORS Enabled
# Accepts requests from any origin (modify for production)
```

**Running the API:**

```bash
python app.py
```

**Access:**
- Health Check: http://localhost:5000/health
- API Status: http://localhost:5000/api/status
- API Docs: See DEPLOYMENT_GUIDE.md

### Streamlit App (`streamlit_app.py`)

Beautiful web interface for interacting with the chatbot.

**Features:**
- Interactive chat interface
- Document source display
- Query parameter adjustment
- Chat history tracking

**Running:**

```bash
streamlit run streamlit_app.py
```

**Access:**
- Web UI: http://localhost:8501

## Environment Variables

### Required Variables

#### GROQ_API_KEY (REQUIRED)

Your Groq LLM API key.

**How to get:**
1. Go to https://console.groq.com
2. Sign up or log in
3. Create an API key
4. Copy the key

**Where to set:**
```bash
# In .env file
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxx

# Or as environment variable
export GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxx
```

### Optional Variables

#### FLASK_PORT
- **Purpose:** Port for Flask API
- **Default:** 5000
- **Format:** Integer (1024-65535 usually)
- **Example:** `FLASK_PORT=5000`

#### FLASK_DEBUG
- **Purpose:** Enable Flask debug mode
- **Default:** false
- **Values:** true | false
- **Example:** `FLASK_DEBUG=false`
- **⚠️ Warning:** Never set to true in production

#### DATA_DIRECTORY
- **Purpose:** Directory containing documents
- **Default:** data
- **Format:** Relative path or absolute path
- **Example:** `DATA_DIRECTORY=data`
- **Expected Structure:**
  ```
  data/
  ├── pdf/              # PDF files
  ├── text_files/       # Text files
  └── vector_store/     # ChromaDB storage
  ```

#### RELOAD_DOCUMENTS
- **Purpose:** Force reload and reprocess documents on startup
- **Default:** false
- **Values:** true | false
- **Example:** `RELOAD_DOCUMENTS=false`
- **Use Cases:**
  - true: When adding new documents
  - false: For normal operation (faster startup)

### Complete .env Example

```env
# Required
GROQ_API_KEY=gsk_9b7d1234567890abcdefghijk

# Flask Configuration
FLASK_PORT=5000
FLASK_DEBUG=false

# Application Configuration
DATA_DIRECTORY=data
RELOAD_DOCUMENTS=false

# Optional: Cloud deployment credentials
# RENDER_API_KEY=your_render_key
# STREAMLIT_API_KEY=your_streamlit_key
```

## Document Configuration

### Supported Formats

- **PDF Files** (`.pdf`)
  - Automatically extracted with PyMuPDFLoader
  - Preserves formatting and page structure
  - Place in: `data/pdf/`

- **Text Files** (`.txt`)
  - Plain text format
  - UTF-8 encoding recommended
  - Place in: `data/text_files/`

### Adding Documents

**Step 1: Prepare Documents**
```bash
# Windows
mkdir data\pdf
mkdir data\text_files

# Linux/Mac
mkdir -p data/{pdf,text_files}
```

**Step 2: Add Documents**

```bash
# Copy your legal documents
# Windows
copy path\to\legal_doc.pdf data\pdf\
copy path\to\legal_text.txt data\text_files\

# Linux/Mac
cp /path/to/legal_doc.pdf data/pdf/
cp /path/to/legal_text.txt data/text_files/
```

**Step 3: Reload Vector Store**

Option A: Automatic (on next startup if no documents exist)
```bash
# First run automatically processes documents
python app.py
```

Option B: Force reload
```bash
# Set environment variable
RELOAD_DOCUMENTS=true
python app.py

# Or edit .env
RELOAD_DOCUMENTS=true
```

### Document Processing

**Default Settings:**

```python
# In rag_core.py
chunk_size = 1000          # Characters per chunk
chunk_overlap = 200        # Overlap between chunks
model_name = "all-MiniLM-L6-v2"  # Embedding model
```

**Customizing:**

Edit `rag_core.py` to change:

```python
# For DocumentProcessor.split_documents()
split_docs = DocumentProcessor.split_documents(
    documents,
    chunk_size=1500,      # Increase for longer chunks
    chunk_overlap=300
)

# For initialize_chatbot()
llm = ChatGroq(
    model_name="mixtral-8x7b-32768",  # Change model
    temperature=0.1,       # Lower = more deterministic
    max_tokens=1024        # Max response length
)
```

### Verify Documents Loaded

```bash
# Check via API
curl http://localhost:5000/api/documents

# Expected response:
{
  "success": true,
  "total_documents": 150,
  "vector_store_collection": "legal_documents"
}

# Or in Streamlit UI
# Check "Documents" metric in sidebar
```

## Deployment Options

### Local Development

```bash
# Simple: One service at a time
python app.py
# or
streamlit run streamlit_app.py

# Advanced: Both services
# Terminal 1
python app.py

# Terminal 2
streamlit run streamlit_app.py
```

### Docker Development

```bash
# Single service (API only)
docker build -t legal-rag-api .
docker run -p 5000:5000 \
  -e GROQ_API_KEY=your_key \
  -v %CD%\data:/app/data \
  legal-rag-api

# Multiple services (Recommended)
docker-compose up -d
docker-compose logs -f
docker-compose down
```

### Render.com Production

**Prerequisites:**
- GitHub account with repository
- Render.com account

**Process:**
1. Update `render.yaml` with your settings
2. Push to GitHub
3. Create Web Service on Render.com
4. Connect GitHub repository
5. Set environment variables:
   - `GROQ_API_KEY`: Your actual key
6. Deploy

**Custom Domain:**
- Go to Render dashboard
- Add custom domain to your service
- Update DNS records

### Streamlit Cloud

**Prerequisites:**
- GitHub account
- Streamlit Cloud account (streamlit.io/cloud)

**Setup:**
1. Create `.streamlit/secrets.toml`:
   ```toml
   GROQ_API_KEY = "your_api_key_here"
   ```

2. Add to `.gitignore`:
   ```
   .streamlit/secrets.toml
   ```

3. Deploy on Streamlit Cloud:
   - Connect GitHub repo
   - Select `streamlit_app.py`
   - Deploy

### Manual VPS/Server Deployment

```bash
# On your server
git clone <your-repo-url>
cd Legal-RAG-Chatbot

# Setup
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Create .env
cp .env.example .env
# Edit .env with your key

# Running with Gunicorn (Production)
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Or with systemd service
# Create /etc/systemd/system/legal-rag.service
# [Unit]
# Description=Legal RAG Chatbot
# After=network.target
# 
# [Service]
# Type=notify
# User=www-data
# WorkingDirectory=/path/to/app
# ExecStart=/path/to/venv/bin/gunicorn -w 4 app:app
# Restart=always
#
# [Install]
# WantedBy=multi-user.target

# Enable and start
systemctl enable legal-rag
systemctl start legal-rag
```

## Performance Optimization

### For Large Document Sets

```env
# Increase chunk size to reduce document count
# In rag_core.py, line ~150
chunk_size=1500      # Instead of 1000

# Reduce top_k to speed up retrieval
# Default in API is 5, reduce to 3-4
```

### For Memory Constraints

```env
# Use smaller embedding model
# In rag_core.py, EmbeddingManager.__init__
model_name="all-MiniLM-L6-v2"  # Already uses small model

# Reduce batch processing
# Process documents in smaller batches
```

### For Better Quality Answers

```env
# Increase top_k context documents
# API parameter: "top_k": 10 (instead of 5)

# Lower temperature for more focused answers
# In rag_core.py, line ~260
temperature=0.1      # Already optimal for legal
```

## Troubleshooting Configuration

### Issue: API not responding

**Check:**
```bash
curl http://localhost:5000/health
```

**Fix:**
- Verify GROQ_API_KEY is set
- Check port 5000 isn't in use
- Review logs: `docker-compose logs flask-api`

### Issue: No documents found

**Check:**
```bash
curl http://localhost:5000/api/documents
```

**Fix:**
- Add files to `data/pdf/` or `data/text_files/`
- Set `RELOAD_DOCUMENTS=true` in `.env`
- Restart API

### Issue: Slow responses

**Reduce:**
- `top_k` parameter in requests
- Number of documents queried

**Check:**
- Available system RAM
- CPU usage
- Document chunk sizes

## Security Configuration

### For Production

```env
# Change these for production
FLASK_DEBUG=false              # Never true
GROQ_API_KEY=***SECURE***      # Use secrets manager
CORS_ORIGINS=*.yourdomain.com  # Restrict origins
```

### Rate Limiting

Edit `app.py` to add:
```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)
```

## Next Steps

1. ✅ Complete Initial Setup above
2. ✅ Configure GROQ_API_KEY
3. ✅ Add legal documents
4. ✅ Test endpoints
5. ✅ Choose deployment option
6. ✅ Scale for production

---

For more help, see:
- [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)
- [README.md](README.md)
