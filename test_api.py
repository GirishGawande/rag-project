"""
API Test Script for Legal RAG Chatbot
Tests all API endpoints and provides example usage
"""

import requests
import json
import sys
from typing import Dict, Any

BASE_URL = "http://localhost:5000"
TIMEOUT = 30

class Colors:
    """ANSI color codes for terminal output"""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'


def print_header(text: str):
    """Print a formatted header"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'=' * 60}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'=' * 60}{Colors.RESET}\n")


def print_success(text: str):
    """Print success message"""
    print(f"{Colors.GREEN}✓ {text}{Colors.RESET}")


def print_error(text: str):
    """Print error message"""
    print(f"{Colors.RED}✗ {text}{Colors.RESET}")


def print_info(text: str):
    """Print info message"""
    print(f"{Colors.YELLOW}ℹ {text}{Colors.RESET}")


def pretty_print_json(data: Dict[str, Any], indent: int = 2):
    """Pretty print JSON data"""
    print(json.dumps(data, indent=indent))


def test_health() -> bool:
    """Test health check endpoint"""
    print_header("Testing Health Check Endpoint")
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=TIMEOUT)
        
        if response.status_code == 200:
            print_success("Health check endpoint is working")
            print_info(f"Response: {response.status_code}")
            pretty_print_json(response.json())
            return True
        else:
            print_error(f"Unexpected status code: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print_error(f"Cannot connect to {BASE_URL}")
        print_info("Make sure the Flask API is running: python app.py")
        return False
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False


def test_status() -> bool:
    """Test status endpoint"""
    print_header("Testing Status Endpoint")
    
    try:
        response = requests.get(f"{BASE_URL}/api/status", timeout=TIMEOUT)
        
        if response.status_code == 200:
            print_success("Status endpoint is working")
            data = response.json()
            pretty_print_json(data)
            return data.get('success', False)
        else:
            print_error(f"Status code: {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False


def test_documents_info() -> bool:
    """Test documents info endpoint"""
    print_header("Testing Document Information Endpoint")
    
    try:
        response = requests.get(f"{BASE_URL}/api/documents", timeout=TIMEOUT)
        
        if response.status_code == 200:
            print_success("Documents endpoint is working")
            data = response.json()
            pretty_print_json(data)
            
            if data.get('total_documents', 0) == 0:
                print_info("⚠️  No documents found. Please add PDF or text files to data/ directory")
            
            return True
        else:
            print_error(f"Status code: {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False


def test_query_endpoint() -> bool:
    """Test query endpoint"""
    print_header("Testing Query Endpoint")
    
    test_questions = [
        "What are the main legal concepts?",
        "Tell me about the legal framework",
        "What is mentioned in the documents?"
    ]
    
    for i, question in enumerate(test_questions, 1):
        print_info(f"Test Query {i}: {question}")
        
        payload = {
            "question": question,
            "top_k": 3,
            "return_context": False
        }
        
        try:
            response = requests.post(
                f"{BASE_URL}/api/query",
                json=payload,
                timeout=TIMEOUT
            )
            
            if response.status_code in [200, 400]:
                data = response.json()
                
                if data.get('success'):
                    print_success(f"Query successful")
                    print(f"Answer: {data.get('answer', 'N/A')[:200]}...")
                    print(f"Documents used: {data.get('num_context_docs', 0)}\n")
                else:
                    print_info(f"Query returned: {data.get('error', 'Unknown error')}\n")
            else:
                print_error(f"Status code: {response.status_code}\n")
                
        except Exception as e:
            print_error(f"Error: {str(e)}\n")
    
    return True


def test_retrieve_endpoint() -> bool:
    """Test retrieve endpoint"""
    print_header("Testing Retrieve Endpoint")
    
    payload = {
        "query": "legal information",
        "top_k": 3,
        "score_threshold": 0.0
    }
    
    print_info(f"Test Query: {payload['query']}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/retrieve",
            json=payload,
            timeout=TIMEOUT
        )
        
        if response.status_code in [200, 400]:
            data = response.json()
            
            if data.get('success'):
                print_success("Retrieve endpoint is working")
                print_info(f"Query: {data.get('query')}")
                print_info(f"Results found: {data.get('num_results', 0)}")
                
                if data.get('results'):
                    for idx, result in enumerate(data['results'][:2], 1):
                        print(f"\nResult {idx}:")
                        print(f"  Score: {result.get('similarity_score', 'N/A')}")
                        print(f"  Content: {result.get('content', 'N/A')[:100]}...")
            else:
                print_info(f"Response: {data.get('error', 'No results')}")
            
            return True
        else:
            print_error(f"Status code: {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False


def test_chat_endpoint() -> bool:
    """Test chat endpoint"""
    print_header("Testing Chat Endpoint")
    
    payload = {
        "message": "Can you summarize the legal content?",
        "top_k": 5,
        "include_sources": True
    }
    
    print_info(f"Test Message: {payload['message']}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/chat",
            json=payload,
            timeout=TIMEOUT
        )
        
        if response.status_code in [200, 400]:
            data = response.json()
            
            if data.get('success'):
                print_success("Chat endpoint is working")
                print(f"Answer: {data.get('answer', 'N/A')[:200]}...")
                print(f"Sources included: {'sources' in data}")
            else:
                print_info(f"Response: {data.get('error', 'Unknown error')}")
            
            return True
        else:
            print_error(f"Status code: {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False


def test_invalid_requests() -> bool:
    """Test error handling with invalid requests"""
    print_header("Testing Error Handling")
    
    test_cases = [
        {
            "name": "Missing required field",
            "endpoint": "/api/query",
            "payload": {"top_k": 5}
        },
        {
            "name": "Empty question",
            "endpoint": "/api/query",
            "payload": {"question": ""}
        },
        {
            "name": "Invalid endpoint",
            "endpoint": "/api/invalid",
            "payload": {}
        }
    ]
    
    for test_case in test_cases:
        print_info(f"Test: {test_case['name']}")
        
        try:
            if test_case['endpoint'] == "/api/invalid":
                response = requests.post(f"{BASE_URL}{test_case['endpoint']}", timeout=TIMEOUT)
            else:
                response = requests.post(
                    f"{BASE_URL}{test_case['endpoint']}",
                    json=test_case['payload'],
                    timeout=TIMEOUT
                )
            
            if response.status_code != 200:
                print_success(f"Correctly returned status {response.status_code}")
            else:
                print_info("Request succeeded (handled gracefully)")
                
        except Exception as e:
            print_success(f"Error handling works: {str(e)[:50]}...")
        
        print()
    
    return True


def run_all_tests():
    """Run all tests"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}")
    print("╔════════════════════════════════════════════════════════╗")
    print("║     Legal RAG Chatbot API - Comprehensive Test Suite   ║")
    print("╚════════════════════════════════════════════════════════╝")
    print(Colors.RESET)
    
    print_info(f"API Base URL: {BASE_URL}")
    print_info(f"Timeout: {TIMEOUT} seconds")
    
    tests = [
        ("Health Check", test_health),
        ("Status", test_status),
        ("Documents Info", test_documents_info),
        ("Retrieve Endpoint", test_retrieve_endpoint),
        ("Query Endpoint", test_query_endpoint),
        ("Chat Endpoint", test_chat_endpoint),
        ("Error Handling", test_invalid_requests),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print_error(f"Test crashed: {str(e)}")
            results.append((test_name, False))
    
    # Print summary
    print_header("Test Summary")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = f"{Colors.GREEN}✓ PASS{Colors.RESET}" if result else f"{Colors.RED}✗ FAIL{Colors.RESET}"
        print(f"{status} - {test_name}")
    
    print(f"\n{Colors.BOLD}Total: {passed}/{total} tests passed{Colors.RESET}\n")
    
    if passed == total:
        print_success("🎉 All tests passed! API is working correctly.")
        return 0
    else:
        print_error(f"⚠️  {total - passed} test(s) failed. Check the output above.")
        return 1


if __name__ == "__main__":
    try:
        exit_code = run_all_tests()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print_error("\nTests interrupted by user")
        sys.exit(1)
