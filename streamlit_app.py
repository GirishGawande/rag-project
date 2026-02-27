"""
Streamlit web interface for the Legal RAG Chatbot
Provides a user-friendly UI for interacting with the legal document chatbot
"""

import streamlit as st
import os
from dotenv import load_dotenv
from rag_core import initialize_chatbot

load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Legal RAG Chatbot",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        color: #1f4788;
        text-align: center;
        margin-bottom: 2rem;
    }
    .query-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .answer-box {
        background-color: #e8f4f8;
        padding: 1rem;
        border-left: 4px solid #1f4788;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .context-box {
        background-color: #f9f9f9;
        padding: 0.8rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
        border: 1px solid #ddd;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'chatbot' not in st.session_state:
    with st.spinner("Initializing Legal RAG Chatbot..."):
        try:
            st.session_state.chatbot = initialize_chatbot(
                data_directory=os.getenv("DATA_DIRECTORY", "data"),
                reload_documents=os.getenv("RELOAD_DOCUMENTS", "false").lower() == "true"
            )
            st.session_state.initialized = True
        except Exception as e:
            st.session_state.initialized = False
            st.session_state.error = str(e)

if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []


# Main header
st.markdown("""
    <h1 style='text-align: center; color: #1f4788;'>⚖️ Legal RAG Chatbot</h1>
    <p style='text-align: center; color: #666;'>Ask legal questions and get answers from indexed documents</p>
""", unsafe_allow_html=True)

# Check if chatbot is initialized
if not st.session_state.initialized:
    st.error(f"❌ Failed to initialize chatbot: {st.session_state.error}")
    st.stop()

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")
    
    # Display chatbot status
    col1, col2 = st.columns(2)
    with col1:
        st.metric(
            "Documents",
            st.session_state.chatbot.vector_store.get_document_count()
        )
    with col2:
        st.metric(
            "Status",
            "✓ Ready"
        )
    
    st.divider()
    
    # Query parameters
    st.subheader("Query Parameters")
    top_k = st.slider(
        "Number of context documents to retrieve",
        min_value=1,
        max_value=20,
        value=5,
        help="Higher values provide more context but may be slower"
    )
    
    score_threshold = st.slider(
        "Relevance score threshold",
        min_value=0.0,
        max_value=1.0,
        value=0.0,
        step=0.1,
        help="Only retrieve documents with similarity score above this threshold"
    )
    
    include_sources = st.checkbox(
        "Include source documents in response",
        value=False,
        help="Show the retrieved documents that were used to generate the answer"
    )
    
    st.divider()
    
    st.subheader("About")
    st.info("""
    This is a **Retrieval-Augmented Generation (RAG)** chatbot designed for legal document analysis.
    
    It uses:
    - 📄 Document embeddings for semantic search
    - 🔍 LangChain for orchestration
    - 🧠 Groq LLM for answer generation
    - 🗂️ ChromaDB for vector storage
    """)
    
    # Clear chat history button
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.chat_history = []
        st.success("Chat history cleared!")


# Main content area
col1, col2 = st.columns([3, 1])
with col1:
    st.subheader("Ask Your Legal Question")

with col2:
    if st.button("📋 View Document Info", use_container_width=True):
        st.session_state.show_info = not st.session_state.get("show_info", False)

# Query input
user_query = st.text_area(
    "Enter your legal question:",
    height=100,
    placeholder="Example: What are the key provisions of the Bharatiya Nyaya Sanhita?",
    label_visibility="collapsed"
)

# Submit button
col1, col2, col3 = st.columns([1, 1, 2])
with col1:
    submit_button = st.button("🔍 Search", use_container_width=True, type="primary")
with col2:
    clear_button = st.button("✖️ Clear", use_container_width=True)

if clear_button:
    user_query = ""
    st.rerun()

# Process query
if submit_button:
    if not user_query.strip():
        st.error("Please enter a question!")
    else:
        with st.spinner("Searching and generating answer..."):
            try:
                result = st.session_state.chatbot.answer_query(
                    user_query,
                    top_k=top_k,
                    return_context=include_sources
                )
                
                if result['success']:
                    # Add to chat history
                    st.session_state.chat_history.append({
                        "question": user_query,
                        "answer": result['answer'],
                        "context": result.get('context', [])
                    })
                    
                    # Display answer
                    st.markdown("### 📝 Answer")
                    st.markdown(f"""
                    <div class='answer-box'>
                    {result['answer']}
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Display metadata
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Documents Used", result.get('num_context_docs', 0))
                    with col2:
                        st.metric("Status", "✓ Success")
                    with col3:
                        st.metric("Model", "mixtral-8x7b-32768")
                    
                    # Display source documents if requested
                    if include_sources and result.get('context'):
                        st.markdown("### 📚 Source Documents")
                        for idx, doc in enumerate(result['context'], 1):
                            with st.expander(f"📄 Document {idx} (Score: {doc['similarity_score']})"):
                                st.markdown(f"**Source:** {doc['metadata'].get('source_file', 'Unknown')}")
                                st.markdown(f"**Page:** {doc['metadata'].get('page', 'N/A')}")
                                st.markdown(f"**Relevance Score:** {doc['similarity_score']}")
                                st.markdown("---")
                                st.write(doc['content'])
                
                else:
                    st.error(f"❌ Error: {result.get('error', 'Unknown error')}")
            
            except Exception as e:
                st.error(f"❌ An error occurred: {str(e)}")

# Display chat history
if st.session_state.chat_history:
    st.markdown("---")
    st.markdown("### 📜 Chat History")
    
    for idx, chat in enumerate(st.session_state.chat_history, 1):
        with st.expander(f"Q{idx}: {chat['question'][:50]}..."):
            st.markdown("**Question:**")
            st.write(chat['question'])
            st.markdown("**Answer:**")
            st.write(chat['answer'])

# Information section
if st.session_state.get("show_info", False):
    st.markdown("---")
    st.markdown("### 📊 Document Information")
    
    try:
        doc_count = st.session_state.chatbot.vector_store.get_document_count()
        st.info(f"""
        **Total indexed documents:** {doc_count}
        
        The chatbot has been trained on legal documents and uses semantic search to find relevant 
        information from the indexed documents. Each query retrieves the most similar documents 
        and uses them as context for generating accurate legal answers.
        """)
    except Exception as e:
        st.error(f"Error retrieving document info: {e}")

# Footer
st.markdown("---")
st.markdown("""
<p style='text-align: center; color: #999; font-size: 0.8rem;'>
Legal RAG Chatbot v1.0 | Powered by LangChain, Groq, and Streamlit
</p>
""", unsafe_allow_html=True)
