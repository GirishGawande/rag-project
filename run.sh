#!/bin/bash

# Legal RAG Chatbot - Startup Script for Linux/Mac
# This script sets up and runs the Flask API and Streamlit app

set -e

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Functions for colored output
print_header() {
    echo -e "\n${BLUE}╔════════════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║${NC}  $1"
    echo -e "${BLUE}╚════════════════════════════════════════════════════════════════════╝${NC}\n"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_info() {
    echo -e "${YELLOW}ℹ${NC}  $1"
}

# Main setup
print_header "Legal RAG Chatbot - Local Development Setup"

# Check if .env file exists
if [ ! -f .env ]; then
    print_info ".env file not found!"
    print_info "Creating .env from .env.example..."
    cp .env.example .env
    print_error "IMPORTANT: Edit .env and add your GROQ_API_KEY"
    print_info "Then run this script again."
    exit 1
fi

# Check if virtual environment exists
if [ ! -d venv ]; then
    print_info "Creating Python virtual environment..."
    python3 -m venv venv
    print_success "Virtual environment created"
fi

# Activate virtual environment
print_info "Activating virtual environment..."
source venv/bin/activate
print_success "Virtual environment activated"

# Install dependencies
echo ""
print_info "Checking and installing dependencies..."
pip install -q -r requirements.txt 2>/dev/null || print_error "Some packages may not have installed correctly"
print_success "Dependencies installed"

# Create data directories
mkdir -p data/{pdf,text_files,vector_store}
print_success "Data directories ready"

# Display menu
while true; do
    clear
    print_header "Legal RAG Chatbot - Menu"
    
    echo "   1. Run Flask API (Port 5000)"
    echo "   2. Run Streamlit Web App (Port 8501)"
    echo "   3. Run Both (Flask API + Streamlit)"
    echo "   4. Run Tests"
    echo "   5. Show API Documentation"
    echo "   6. View Deployment Guide"
    echo "   7. Exit"
    echo ""
    read -p "Select an option (1-7): " choice
    
    case $choice in
        1)
            clear
            print_info "Starting Flask API..."
            echo ""
            echo -e "${BLUE}🚀 Flask API running at:${NC} http://localhost:5000"
            echo -e "${BLUE}   Health Check:${NC} http://localhost:5000/health"
            echo ""
            echo "Press Ctrl+C to stop the server"
            echo ""
            python app.py
            ;;
        2)
            clear
            print_info "Starting Streamlit app..."
            echo ""
            echo -e "${BLUE}🚀 Streamlit running at:${NC} http://localhost:8501"
            echo ""
            echo "Press Ctrl+C to stop the server"
            echo ""
            streamlit run streamlit_app.py --logger.level=error
            ;;
        3)
            clear
            print_info "Starting Flask API and Streamlit..."
            echo ""
            
            # Start Flask in background
            python app.py &
            FLASK_PID=$!
            
            sleep 3
            
            # Start Streamlit in background
            streamlit run streamlit_app.py --logger.level=error &
            STREAMLIT_PID=$!
            
            echo -e "${GREEN}✓${NC} Both services started!"
            echo ""
            echo -e "${BLUE}Flask API:${NC} http://localhost:5000"
            echo -e "${BLUE}Streamlit:${NC} http://localhost:8501"
            echo ""
            echo "Press Ctrl+C to stop both services..."
            
            # Wait for interrupt
            wait
            
            # Clean up on exit
            kill $FLASK_PID $STREAMLIT_PID 2>/dev/null || true
            ;;
        4)
            clear
            print_info "Running API Tests..."
            echo ""
            print_info "Make sure Flask API is running on port 5000!"
            echo ""
            sleep 3
            python test_api.py
            echo ""
            read -p "Press Enter to return to menu..."
            ;;
        5)
            clear
            echo ""
            echo -e "${BLUE}╔════════════════════════════════════════════════════════════════════╗${NC}"
            echo -e "${BLUE}║${NC}                     API Documentation                            ${BLUE}║${NC}"
            echo -e "${BLUE}╚════════════════════════════════════════════════════════════════════╝${NC}"
            echo ""
            echo "Flask API Endpoints:"
            echo "────────────────────────────────────────────────────────────────────"
            echo ""
            echo "1. Health Check"
            echo "   GET /health"
            echo ""
            echo "2. Query Legal Documents"
            echo "   POST /api/query"
            echo "   Body: { \"question\": \"Your legal question\", \"top_k\": 5 }"
            echo ""
            echo "3. Chat (with sources)"
            echo "   POST /api/chat"
            echo "   Body: { \"message\": \"Your message\", \"include_sources\": true }"
            echo ""
            echo "4. Retrieve Documents"
            echo "   POST /api/retrieve"
            echo "   Body: { \"query\": \"search term\", \"top_k\": 5 }"
            echo ""
            echo "5. Document Information"
            echo "   GET /api/documents"
            echo ""
            echo "6. Status"
            echo "   GET /api/status"
            echo ""
            echo "────────────────────────────────────────────────────────────────────"
            echo ""
            read -p "Press Enter to return to menu..."
            ;;
        6)
            clear
            if command -v less &> /dev/null; then
                less DEPLOYMENT_GUIDE.md
            else
                cat DEPLOYMENT_GUIDE.md
            fi
            ;;
        7)
            echo ""
            print_success "Thank you for using Legal RAG Chatbot!"
            echo ""
            exit 0
            ;;
        *)
            print_error "Invalid option"
            sleep 2
            ;;
    esac
done
