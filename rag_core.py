"""
Core RAG (Retrieval-Augmented Generation) module for legal chatbot
Handles document embedding, vector storage, retrieval, and LLM integration
"""

import os
import uuid
import numpy as np
from typing import List, Dict, Any
from pathlib import Path
from dotenv import load_dotenv

from langchain_community.document_loaders import PyPDFLoader, TextLoader, DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_groq import ChatGroq
from sentence_transformers import SentenceTransformer
import chromadb


load_dotenv()


class EmbeddingManager:
    """Handles document embedding generation using SentenceTransformer"""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize the embedding manager
        
        Args:
            model_name: HuggingFace model name for sentence embeddings
        """
        self.model_name = model_name
        self.model = None
        self._load_model()

    def _load_model(self):
        """Load the SentenceTransformer model"""
        try:
            print(f"Loading embedding model: {self.model_name}")
            self.model = SentenceTransformer(self.model_name)
            print(f"Model loaded successfully. Embedding dimension: {self.model.get_sentence_embedding_dimension()}")
        except Exception as e:
            print(f"Error loading model {self.model_name}: {e}")
            raise

    def generate_embeddings(self, texts: List[str]) -> np.ndarray:
        """
        Generate embeddings for a list of texts
        
        Args:
            texts: List of text strings to embed
            
        Returns:
            numpy array of embeddings with shape (len(texts), embedding_dim)
        """
        if not self.model:
            raise ValueError("Model not loaded")
        
        print(f"Generating embeddings for {len(texts)} texts...")
        embeddings = self.model.encode(texts, show_progress_bar=False)
        print(f"Generated embeddings with shape: {embeddings.shape}")
        return embeddings


class DocumentProcessor:
    """Handles document loading and text splitting"""
    
    @staticmethod
    def process_all_pdfs(pdf_directory: str) -> List[Document]:
        """Process all PDF files in directory"""
        all_documents = []
        pdf_dir = Path(pdf_directory)

        pdf_files = list(pdf_dir.glob("**/*.pdf"))
        print(f"Found {len(pdf_files)} PDF files to process")

        for pdf_file in pdf_files:
            print(f"Processing: {pdf_file.name}")
            try:
                loader = PyPDFLoader(str(pdf_file))
                documents = loader.load()
                
                for doc in documents:
                    doc.metadata['source_file'] = pdf_file.name
                    doc.metadata['file_type'] = 'pdf'

                all_documents.extend(documents)
                print(f"Loaded {len(documents)} pages")

            except Exception as e:
                print(f"Error: {e}")

        print(f"Total documents loaded: {len(all_documents)}")
        return all_documents

    @staticmethod
    def process_all_text_files(text_directory: str) -> List[Document]:
        """Process all text files in directory"""
        try:
            dir_loader = DirectoryLoader(
                text_directory,
                glob="**/*.txt",
                loader_cls=TextLoader,
                loader_kwargs={'encoding': 'utf-8'},
                show_progress=False
            )
            documents = dir_loader.load()
            print(f"Loaded {len(documents)} text files")
            return documents
        except Exception as e:
            print(f"Error loading text files: {e}")
            return []

    @staticmethod
    def split_documents(documents: List[Document], chunk_size: int = 1000, chunk_overlap: int = 200) -> List[Document]:
        """Split documents into smaller chunks for better RAG performance"""
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
        split_docs = text_splitter.split_documents(documents)
        print(f"Split {len(documents)} documents into {len(split_docs)} chunks")
        return split_docs


class VectorStore:
    """Manages document embeddings in a ChromaDB vector store"""
    
    def __init__(self, collection_name: str = "legal_documents", persist_directory: str = "data/vector_store"):
        """
        Initialize the vector store
        
        Args:
            collection_name: Name of the ChromaDB collection
            persist_directory: Directory to persist the vector store
        """
        self.collection_name = collection_name
        self.persist_directory = persist_directory
        self.client = None
        self.collection = None
        self._initialize_store()

    def _initialize_store(self):
        """Initialize ChromaDB client and collection"""
        try:
            os.makedirs(self.persist_directory, exist_ok=True)
            self.client = chromadb.PersistentClient(path=self.persist_directory)
            
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"description": "Legal document embeddings for RAG"}
            )
            print(f"Vector store initialized. Collection: {self.collection_name}")
            print(f"Existing documents in collection: {self.collection.count()}")
            
        except Exception as e:
            print(f"Error initializing vector store: {e}")
            raise

    def add_documents(self, documents: List[Document], embeddings: np.ndarray):
        """Add documents and their embeddings to the vector store"""
        if len(documents) != len(embeddings):
            raise ValueError("Number of documents must match number of embeddings")
        
        print(f"Adding {len(documents)} documents to vector store...")
        
        ids = []
        metadatas = []
        documents_text = []
        embeddings_list = []
        
        for i, (doc, embedding) in enumerate(zip(documents, embeddings)):
            doc_id = f"doc_{uuid.uuid4().hex[:8]}_{i}"
            ids.append(doc_id)
            
            metadata = dict(doc.metadata)
            metadata['doc_index'] = i
            metadata['content_length'] = len(doc.page_content)
            metadatas.append(metadata)
            
            documents_text.append(doc.page_content)
            embeddings_list.append(embedding.tolist())
        
        try:
            self.collection.add(
                ids=ids,
                embeddings=embeddings_list,
                metadatas=metadatas,
                documents=documents_text
            )
            print(f"Successfully added {len(documents)} documents to vector store")
            print(f"Total documents in collection: {self.collection.count()}")
            
        except Exception as e:
            print(f"Error adding documents: {e}")
            raise

    def get_document_count(self) -> int:
        """Get total number of documents in the collection"""
        return self.collection.count()


class RAGRetriever:
    """Handles query-based retrieval from the vector store"""
    
    def __init__(self, vector_store: VectorStore, embedding_manager: EmbeddingManager):
        """
        Initialize the retriever
        
        Args:
            vector_store: Vector store containing document embeddings
            embedding_manager: Manager for generating query embeddings
        """
        self.vector_store = vector_store
        self.embedding_manager = embedding_manager

    def retrieve(self, query: str, top_k: int = 5, score_threshold: float = 0.0) -> List[Dict[str, Any]]:
        """
        Retrieve relevant documents for a query
        
        Args:
            query: The search query
            top_k: Number of top results to return
            score_threshold: Minimum similarity score threshold
            
        Returns:
            List of dictionaries containing retrieved documents and metadata
        """
        print(f"Retrieving documents for query: '{query}' (top_k={top_k}, threshold={score_threshold})")
        
        query_embedding = self.embedding_manager.generate_embeddings([query])[0]
        
        try:
            results = self.vector_store.collection.query(
                query_embeddings=[query_embedding.tolist()],
                n_results=top_k
            )
            
            retrieved_docs = []
            
            if results['documents'] and results['documents'][0]:
                documents = results['documents'][0]
                metadatas = results['metadatas'][0]
                distances = results['distances'][0]
                ids = results['ids'][0]
                
                for i, (doc_id, document, metadata, distance) in enumerate(zip(ids, documents, metadatas, distances)):
                    similarity_score = 1 - distance
                    
                    # print individual scores for debugging
                    print(f"  doc {i} id={doc_id} score={similarity_score:.4f} metadata={metadata}")
                    
                    if similarity_score >= score_threshold:
                        retrieved_docs.append({
                            'id': doc_id,
                            'content': document,
                            'metadata': metadata,
                            'similarity_score': round(float(similarity_score), 4),
                            'distance': round(float(distance), 4),
                            'rank': i + 1
                        })
                
                print(f"Retrieved {len(retrieved_docs)} documents after applying threshold")
            else:
                print("No documents found during vector query")
            
            return retrieved_docs
            
        except Exception as e:
            print(f"Error during retrieval: {e}")
            return []


class LegalChatbot:
    """Main RAG chatbot for legal queries"""
    
    def __init__(self, vector_store: VectorStore, retriever: RAGRetriever, llm: ChatGroq):
        """
        Initialize the chatbot
        
        Args:
            vector_store: The vector store instance
            retriever: The RAG retriever instance
            llm: The language model instance
        """
        self.vector_store = vector_store
        self.retriever = retriever
        self.llm = llm

    def answer_query(self, query: str, top_k: int = 5, return_context: bool = False) -> Dict[str, Any]:
        """
        Answer a legal query using RAG
        
        Args:
            query: The user's query
            top_k: Number of documents to retrieve
            return_context: Whether to return the context documents
            
        Returns:
            Dictionary containing answer and optional context
        """
        if not query.strip():
            return {
                "success": False,
                "error": "Query cannot be empty",
                "answer": None,
                "context": []
            }

        try:
            # Retrieve context
            retrieved_docs = self.retriever.retrieve(query, top_k=top_k)
            
            print(f"retrieved_docs length: {len(retrieved_docs)}")
            for rd in retrieved_docs:
                print(f"  snippet: {rd['content'][:100].replace('\n',' ')}...")
            
            if not retrieved_docs:
                return {
                    "success": False,
                    "error": "No relevant documents found",
                    "answer": None,
                    "context": []
                }
            
            context = "\n\n".join([doc['content'] for doc in retrieved_docs])
            
            # Generate answer using LLM
            prompt = f"""You are a knowledgeable legal assistant. Use the following **context** to compose a concise, accurate response to the question below.

Context:
{context}

Question: {query}

If the context does not contain relevant information, say so explicitly. Otherwise, answer using the provided text and do not hallucinate.

Answer:"""
            
            print("Prompt sent to LLM:", prompt[:500], "...")
            # invoke expects a list of prompts for current implementation
            response = self.llm.invoke([prompt])
            # `invoke` may return a single object or list depending on version
            if isinstance(response, list) and response:
                answer = response[0].content
            else:
                answer = getattr(response, 'content', str(response))
            
            print("LLM raw answer:", answer)
            # Check for generic/empty response
            if not answer or answer.strip().lower().startswith("no relevant"):
                return {
                    "success": False,
                    "error": "LLM did not return a useful answer",
                    "answer": answer,
                    "query": query,
                    "context": retrieved_docs if return_context else retrieved_docs,
                    "num_context_docs": len(retrieved_docs)
                }

            result = {
                "success": True,
                "answer": answer,
                "query": query,
                "context": retrieved_docs if return_context else None,
                "num_context_docs": len(retrieved_docs)
            }

            return result

        except Exception as e:
            err_msg = str(e)
            print(f"Error answering query: {err_msg}")
            if "invalid_api_key" in err_msg.lower() or "401" in err_msg:
                err_msg = "Invalid or expired GROQ_API_KEY. Please set a valid key."
            return {
                "success": False,
                "error": err_msg,
                "answer": None,
                "context": []
            }


def initialize_chatbot(data_directory: str = "data", 
                       vector_store_dir: str = "data/vector_store",
                       reload_documents: bool = False) -> LegalChatbot:
    """
    Initialize the RAG chatbot with all components
    
    Args:
        data_directory: Directory containing PDF and text files
        vector_store_dir: Directory for vector store persistence
        reload_documents: If True, reload and reprocess documents
        
    Returns:
        Initialized LegalChatbot instance
    """
    # Initialize Groq LLM
    groq_api_key = os.getenv("GROQ_API_KEY")
    if not groq_api_key:
        raise ValueError("GROQ_API_KEY environment variable not set")
    
    # Strip any accidental quotes or whitespace
    groq_api_key = groq_api_key.strip().strip('"').strip("'")
    
    # perform a quick validation by creating the client
    try:
        llm = ChatGroq(
            groq_api_key=groq_api_key,
            model_name="openai/gpt-oss-120b",  # Lightweight, currently active Groq model
            temperature=0.1,
            max_tokens=1024
        )
        # optionally perform a harmless call to validate key
        # (skipping because it may consume tokens; rely on client validation)
    except Exception as e:
        raise ValueError(f"Failed to initialize Groq LLM. Check GROQ_API_KEY: {e}")
    
    # Initialize embedding manager
    embedding_manager = EmbeddingManager()
    
    # Initialize vector store
    vector_store = VectorStore(persist_directory=vector_store_dir)
    
    # Load and process documents if needed
    if reload_documents or vector_store.get_document_count() == 0:
        print("Loading and processing documents...")
        
        # Load PDFs and text files
        pdf_docs = DocumentProcessor.process_all_pdfs(os.path.join(data_directory, "pdf"))
        text_docs = DocumentProcessor.process_all_text_files(os.path.join(data_directory, "text_files"))
        
        all_docs = pdf_docs + text_docs
        
        if all_docs:
            # Split documents
            split_docs = DocumentProcessor.split_documents(all_docs)
            
            # Generate embeddings and add to vector store
            texts = [doc.page_content for doc in split_docs]
            embeddings = embedding_manager.generate_embeddings(texts)
            vector_store.add_documents(split_docs, embeddings)
        else:
            print("Warning: No documents found to process")
    
    # Initialize retriever
    retriever = RAGRetriever(vector_store, embedding_manager)
    
    # Initialize and return chatbot
    chatbot = LegalChatbot(vector_store, retriever, llm)
    print("✓ Chatbot initialized successfully!")
    
    return chatbot
