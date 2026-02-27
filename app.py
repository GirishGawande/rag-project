"""
Flask REST API for the Legal RAG Chatbot
Provides endpoints for querying legal documents and retrieving relevant information
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from dotenv import load_dotenv
from rag_core import initialize_chatbot

load_dotenv()

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Global chatbot instance
chatbot = None


@app.before_request
def initialize():
    """Initialize chatbot on first request"""
    global chatbot
    if chatbot is None:
        try:
            print("Initializing chatbot...")
            chatbot = initialize_chatbot(
                data_directory=os.getenv("DATA_DIRECTORY", "data"),
                reload_documents=os.getenv("RELOAD_DOCUMENTS", "false").lower() == "true"
            )
        except Exception as e:
            print(f"Error initializing chatbot: {e}")
            raise


def get_web_ui_html():
    """Generate the web UI HTML interface"""
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Legal RAG Chatbot</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
                padding: 20px;
            }
            
            .container {
                width: 100%;
                max-width: 900px;
                background: white;
                border-radius: 15px;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                overflow: hidden;
            }
            
            .header {
                background: linear-gradient(135deg, #1f4788 0%, #2d5aa3 100%);
                color: white;
                padding: 40px;
                text-align: center;
            }
            
            .header h1 {
                font-size: 2.5em;
                margin-bottom: 10px;
            }
            
            .header p {
                font-size: 1.1em;
                opacity: 0.9;
            }
            
            .content {
                padding: 40px;
            }
            
            .status-bar {
                background: #f0f2f6;
                padding: 15px 20px;
                border-radius: 8px;
                margin-bottom: 30px;
                display: flex;
                justify-content: space-between;
                align-items: center;
                flex-wrap: wrap;
                gap: 10px;
            }
            
            .status-item {
                display: flex;
                align-items: center;
                gap: 8px;
            }
            
            .status-dot {
                width: 10px;
                height: 10px;
                border-radius: 50%;
                background: #22c55e;
            }
            
            .form-group {
                margin-bottom: 25px;
            }
            
            label {
                display: block;
                margin-bottom: 10px;
                font-weight: 600;
                color: #1f4788;
            }
            
            textarea {
                width: 100%;
                padding: 15px;
                border: 2px solid #e5e7eb;
                border-radius: 8px;
                font-size: 1em;
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                resize: vertical;
                min-height: 120px;
                transition: border-color 0.3s;
            }
            
            textarea:focus {
                outline: none;
                border-color: #667eea;
                box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
            }
            
            .controls {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 15px;
                margin-bottom: 25px;
            }
            
            .control-group {
                display: flex;
                flex-direction: column;
            }
            
            input[type="number"] {
                padding: 10px;
                border: 2px solid #e5e7eb;
                border-radius: 8px;
                font-size: 1em;
            }
            
            input[type="number"]:focus {
                outline: none;
                border-color: #667eea;
            }
            
            .checkbox-group {
                display: flex;
                align-items: center;
                gap: 10px;
            }
            
            input[type="checkbox"] {
                width: 18px;
                height: 18px;
                cursor: pointer;
            }
            
            .button-group {
                display: flex;
                gap: 10px;
                justify-content: flex-end;
            }
            
            button {
                padding: 12px 30px;
                border: none;
                border-radius: 8px;
                font-size: 1em;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.3s;
            }
            
            .btn-primary {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
            }
            
            .btn-primary:hover {
                transform: translateY(-2px);
                box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
            }
            
            .btn-secondary {
                background: #e5e7eb;
                color: #1f4788;
            }
            
            .btn-secondary:hover {
                background: #d1d5db;
            }
            
            .btn-primary:disabled {
                opacity: 0.6;
                cursor: not-allowed;
                transform: none;
            }
            
            .output-section {
                margin-top: 30px;
                display: none;
            }
            
            .output-section.active {
                display: block;
            }
            
            .answer-box {
                background: #e8f4f8;
                border-left: 4px solid #1f4788;
                padding: 20px;
                border-radius: 8px;
                margin-bottom: 20px;
            }
            
            .answer-title {
                color: #1f4788;
                font-weight: 600;
                margin-bottom: 10px;
            }
            
            .answer-text {
                color: #374151;
                line-height: 1.6;
                white-space: pre-wrap;
                word-wrap: break-word;
            }
            
            .sources-section {
                margin-top: 20px;
            }
            
            .sources-title {
                color: #1f4788;
                font-weight: 600;
                margin-bottom: 10px;
            }
            
            .source-item {
                background: #f9f9f9;
                padding: 15px;
                border-radius: 8px;
                margin-bottom: 10px;
                border: 1px solid #ddd;
            }
            
            .source-header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 8px;
            }
            
            .source-file {
                font-weight: 600;
                color: #1f4788;
            }
            
            .source-score {
                background: #667eea;
                color: white;
                padding: 4px 8px;
                border-radius: 4px;
                font-size: 0.85em;
            }
            
            .source-content {
                color: #666;
                font-size: 0.95em;
                line-height: 1.5;
                max-height: 150px;
                overflow-y: auto;
            }
            
            .loader {
                display: inline-block;
                width: 20px;
                height: 20px;
                border: 3px solid #f3f3f3;
                border-top: 3px solid #667eea;
                border-radius: 50%;
                animation: spin 1s linear infinite;
            }
            
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
            
            .error-box {
                background: #fee2e2;
                border-left: 4px solid #dc2626;
                padding: 15px;
                border-radius: 8px;
                color: #991b1b;
                margin-bottom: 20px;
            }
            
            .success-box {
                background: #dcfce7;
                border-left: 4px solid #16a34a;
                padding: 15px;
                border-radius: 8px;
                color: #15803d;
                margin-bottom: 20px;
            }
            
            .metadata {
                display: flex;
                gap: 20px;
                margin-top: 15px;
                font-size: 0.9em;
                color: #666;
                flex-wrap: wrap;
            }
            
            .metadata-item {
                display: flex;
                align-items: center;
                gap: 5px;
            }
            
            @media (max-width: 768px) {
                .container {
                    border-radius: 0;
                }
                
                .header h1 {
                    font-size: 1.8em;
                }
                
                .controls {
                    grid-template-columns: 1fr;
                }
                
                .button-group {
                    flex-direction: column;
                }
                
                button {
                    width: 100%;
                }
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>⚖️ Legal RAG Chatbot</h1>
                <p>Ask your legal questions and get instant answers from indexed documents</p>
            </div>
            
            <div class="content">
                <div class="status-bar" id="statusBar">
                    <div class="status-item">
                        <div class="status-dot"></div>
                        <span id="statusText">Loading...</span>
                    </div>
                    <div class="status-item" id="docCount"></div>
                    <div class="status-item">
                        <button class="btn-secondary" style="font-size:0.9em;padding:6px 12px;" onclick="reloadDocuments()">🔄 Reload Docs</button>
                    </div>
                </div>
                
                <form id="queryForm">
                    <div class="form-group">
                        <label for="question">Your Question:</label>
                        <textarea id="question" name="question" placeholder="Example: What are the key provisions of the Bharatiya Nyaya Sanhita?" required></textarea>
                    </div>
                    
                    <div class="controls">
                        <div class="control-group">
                            <label for="topK">Number of Sources:</label>
                            <input type="number" id="topK" name="topK" min="1" max="20" value="5">
                        </div>
                        <div class="control-group">
                            <label class="checkbox-group">
                                <input type="checkbox" id="includeSources" name="includeSources">
                                <span>Show Source Documents</span>
                            </label>
                        </div>
                    </div>
                    
                    <div class="button-group">
                        <button type="button" class="btn-secondary" onclick="clearForm()">Clear</button>
                        <button type="submit" class="btn-primary" id="submitBtn">🔍 Ask Question</button>
                    </div>
                </form>
                
                <div class="output-section" id="outputSection">
                    <div id="output"></div>
                </div>
            </div>
        </div>
        
        <script>
            const API_BASE = window.location.origin;
            
            // Load initial status
            window.addEventListener('DOMContentLoaded', async () => {
                await loadStatus();
            });
            
            async function loadStatus() {
                try {
                    const response = await fetch(API_BASE + '/api/status');
                    const data = await response.json();
                    
                    if (data.success) {
                        document.getElementById('statusText').textContent = '✓ Chatbot Ready';
                        document.getElementById('docCount').innerHTML = `<span>📄 ${data.total_documents} Documents Indexed</span>`;
                    }
                } catch (error) {
                    document.getElementById('statusText').textContent = '⚠️ Loading...';
                }
            }
            
            document.getElementById('queryForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                await submitQuery();
            });
            
            async function submitQuery() {
                const question = document.getElementById('question').value.trim();
                const topK = parseInt(document.getElementById('topK').value);
                const includeSources = document.getElementById('includeSources').checked;
                const submitBtn = document.getElementById('submitBtn');
                
                if (!question) {
                    alert('Please enter a question');
                    return;
                }
                
                submitBtn.disabled = true;
                const originalText = submitBtn.textContent;
                submitBtn.innerHTML = '<div class="loader"></div> Processing...';
                
                try {
                    const response = await fetch(API_BASE + '/api/query', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({
                            question: question,
                            top_k: topK,
                            return_context: includeSources
                        })
                    });
                    
                    const data = await response.json();
                    displayResult(data, includeSources);
                    
                } catch (error) {
                    displayError(`Error: ${error.message}`);
                } finally {
                    submitBtn.disabled = false;
                    submitBtn.textContent = originalText;
                }
            }
            
            async function reloadDocuments() {
                const btn = document.querySelector('button[onclick="reloadDocuments()"]');
                btn.disabled = true;
                const old = btn.textContent;
                btn.textContent = 'Reloading...';
                try {
                    const res = await fetch(API_BASE + '/api/reload', { method: 'POST' });
                    const data = await res.json();
                    if (data.success) {
                        alert(`Reloaded ${data.total_documents} documents`);
                        loadStatus();
                    } else {
                        alert('Reload failed: ' + data.error);
                    }
                } catch (e) {
                    alert('Error reloading: ' + e.message);
                } finally {
                    btn.disabled = false;
                    btn.textContent = old;
                }
            }
            
            function displayResult(data, includeSources) {
                const outputSection = document.getElementById('outputSection');
                const output = document.getElementById('output');
                
                if (data.success) {
                    let html = `
                        <div class="success-box">✓ Answer Generated Successfully</div>
                        <div class="answer-box">
                            <div class="answer-title">📝 Answer</div>
                            <div class="answer-text">${escapeHtml(data.answer)}</div>
                            <div class="metadata">
                                <div class="metadata-item">📚 Sources Used: ${data.num_context_docs}</div>
                    `;
                    
                    if (data.context && data.context.length > 0) {
                        html += `
                            <div class="sources-section">
                                <div class="sources-title">📄 Source Documents</div>
                        `;
                        
                        data.context.forEach((doc, idx) => {
                            const source = doc.metadata?.source_file || 'Unknown Source';
                            const score = (doc.similarity_score * 100).toFixed(1);
                            const content = doc.content.substring(0, 200) + (doc.content.length > 200 ? '...' : '');
                            
                            html += `
                                <div class="source-item">
                                    <div class="source-header">
                                        <div class="source-file">${idx + 1}. ${escapeHtml(source)}</div>
                                        <div class="source-score">Match: ${score}%</div>
                                    </div>
                                    <div class="source-content">${escapeHtml(content)}</div>
                                </div>
                            `;
                        });
                        
                        html += `</div>`;
                    }
                    
                    html += `
                            </div>
                        </div>
                    `;
                    
                    output.innerHTML = html;
                } else {
                    output.innerHTML = `<div class="error-box">❌ Error: ${escapeHtml(data.error || 'Unknown error')}</div>`;
                }
                
                outputSection.classList.add('active');
                outputSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
            }
            
            function displayError(message) {
                const outputSection = document.getElementById('outputSection');
                const output = document.getElementById('output');
                output.innerHTML = `<div class="error-box">❌ ${escapeHtml(message)}</div>`;
                outputSection.classList.add('active');
            }
            
            function clearForm() {
                document.getElementById('queryForm').reset();
                document.getElementById('outputSection').classList.remove('active');
            }
            
            function escapeHtml(text) {
                const map = {
                    '&': '&amp;',
                    '<': '&lt;',
                    '>': '&gt;',
                    '"': '&quot;',
                    "'": '&#039;'
                };
                return text.replace(/[&<>"']/g, m => map[m]);
            }
        </script>
    </body>
    </html>
    """


@app.route('/', methods=['GET'])
def root():
    """Root endpoint - serve web UI"""
    return get_web_ui_html(), 200, {'Content-Type': 'text/html; charset=utf-8'}


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "message": "Legal RAG Chatbot API is running",
        "chatbot_ready": chatbot is not None
    }), 200


@app.route('/api/query', methods=['POST'])
def query():
    """
    Query the legal RAG chatbot
    
    Request JSON:
    {
        "question": "Your legal question here",
        "top_k": 5,  # Number of context documents (optional)
        "return_context": false  # Include context documents in response (optional)
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'question' not in data:
            return jsonify({
                "success": False,
                "error": "Missing required field: 'question'"
            }), 400
        
        question = data['question'].strip()
        top_k = data.get('top_k', 5)
        return_context = data.get('return_context', False)
        
        if not question:
            return jsonify({
                "success": False,
                "error": "Question cannot be empty"
            }), 400
        
        # Get answer from chatbot
        result = chatbot.answer_query(question, top_k=top_k, return_context=return_context)
        
        status_code = 200 if result['success'] else 400
        return jsonify(result), status_code
    
    except Exception as e:
        print(f"Error processing query: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/documents', methods=['GET'])
def documents():
    """Get information about indexed documents"""
    try:
        count = chatbot.vector_store.get_document_count()
        return jsonify({
            "success": True,
            "total_documents": count,
            "vector_store_collection": chatbot.vector_store.collection_name
        }), 200
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/chat', methods=['POST'])
def chat():
    """
    Enhanced chat endpoint with conversation context
    
    Request JSON:
    {
        "message": "Your message here",
        "top_k": 5,
        "include_sources": false
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({
                "success": False,
                "error": "Missing required field: 'message'"
            }), 400
        
        message = data['message'].strip()
        top_k = data.get('top_k', 5)
        include_sources = data.get('include_sources', False)
        
        if not message:
            return jsonify({
                "success": False,
                "error": "Message cannot be empty"
            }), 400
        
        result = chatbot.answer_query(message, top_k=top_k, return_context=include_sources)
        
        if result['success'] and include_sources and result['context']:
            # Format sources for display
            sources = []
            for doc in result['context']:
                source_info = {
                    'content': doc['content'][:200] + "..." if len(doc['content']) > 200 else doc['content'],
                    'relevance_score': doc['similarity_score'],
                    'metadata': doc['metadata']
                }
                sources.append(source_info)
            result['sources'] = sources
        
        status_code = 200 if result['success'] else 400
        return jsonify(result), status_code
    
    except Exception as e:
        print(f"Error in chat endpoint: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/retrieve', methods=['POST'])
def retrieve():
    """
    Retrieve relevant documents for a query without LLM generation
    
    Request JSON:
    {
        "query": "Search query",
        "top_k": 5,
        "score_threshold": 0.0
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'query' not in data:
            return jsonify({
                "success": False,
                "error": "Missing required field: 'query'"
            }), 400
        
        query_text = data['query'].strip()
        top_k = data.get('top_k', 5)
        score_threshold = data.get('score_threshold', 0.0)
        
        if not query_text:
            return jsonify({
                "success": False,
                "error": "Query cannot be empty"
            }), 400
        
        retrieved_docs = chatbot.retriever.retrieve(query_text, top_k=top_k, score_threshold=score_threshold)
        
        return jsonify({
            "success": True,
            "query": query_text,
            "num_results": len(retrieved_docs),
            "results": retrieved_docs
        }), 200
    
    except Exception as e:
        print(f"Error in retrieve endpoint: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/status', methods=['GET'])
def status():
    """Get chatbot status and configuration"""
    try:
        return jsonify({
            "success": True,
            "chatbot_initialized": chatbot is not None,
            "total_documents": chatbot.vector_store.get_document_count() if chatbot else 0,
            "vector_store_collection": chatbot.vector_store.collection_name if chatbot else None,
            "api_version": "1.0.0",
            "service": "Legal RAG Chatbot"
        }), 200
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/reload', methods=['POST'])
def reload_documents():
    """Force reload and reprocess all documents from disk"""
    global chatbot
    try:
        # reinitialize chatbot with reload flag
        chatbot = initialize_chatbot(
            data_directory=os.getenv("DATA_DIRECTORY", "data"),
            reload_documents=True
        )
        return jsonify({
            "success": True,
            "message": "Documents reloaded and vector store updated",
            "total_documents": chatbot.vector_store.get_document_count()
        }), 200
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        "success": False,
        "error": "Endpoint not found"
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({
        "success": False,
        "error": "Internal server error"
    }), 500


if __name__ == '__main__':
    # Run the Flask app
    port = int(os.getenv("FLASK_PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    
    print(f"Starting Legal RAG Chatbot API on port {port}...")
    app.run(host='0.0.0.0', port=port, debug=debug)
