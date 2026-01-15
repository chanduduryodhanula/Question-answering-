# 📚 RAG-based PDF Question Answering System

A production-ready, interview-ready implementation of a Retrieval-Augmented Generation (RAG) system for answering questions from PDF documents. Built with Python, LangChain, FAISS, and Streamlit.

## 🎯 Overview

This system allows users to:
1. **Upload PDF documents** to build a knowledge base
2. **Ask questions** about the uploaded documents
3. **Receive accurate, context-grounded answers** with source citations
4. **Prevent hallucination** by strictly grounding answers in retrieved context

## 🏗️ Architecture

### RAG Pipeline Flow

```
PDF Upload → Document Loading → Text Chunking → Embedding Generation 
    → FAISS Vector Store → Similarity Search → Context Retrieval 
    → LLM Answer Generation → Response with Sources
```

### Project Structure

```
rag-assistant/
├── app.py                      # Streamlit main application
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── .env                        # Environment variables (not committed)
├── src/
│   ├── __init__.py
│   ├── rag_pipeline.py         # Main RAG pipeline orchestrator
│   ├── ingestion/
│   │   ├── __init__.py
│   │   └── document_loader.py  # PDF loading and chunking
│   ├── embedding/
│   │   ├── __init__.py
│   │   └── embedding_generator.py  # Text embedding generation
│   ├── retrieval/
│   │   ├── __init__.py
│   │   └── vector_store.py     # FAISS vector store management
│   └── qa/
│       ├── __init__.py
│       └── answer_generator.py # LLM-based answer generation
└── vectorstore/                # Persistent FAISS index (created at runtime)
```

### Component Details

#### 1. **Document Ingestion** (`src/ingestion/document_loader.py`)
- Loads PDF files using PyMuPDF
- Splits documents into chunks using `RecursiveCharacterTextSplitter`
- Configurable chunk size (default: 1000 chars) and overlap (default: 200 chars)
- Adds metadata (chunk ID, source file) to each chunk

#### 2. **Embedding Generation** (`src/embedding/embedding_generator.py`)
- Uses Google Generative AI embeddings (`models/embedding-001`)
- Generates embeddings for document chunks and queries
- Handles API errors gracefully

#### 3. **Vector Store** (`src/retrieval/vector_store.py`)
- Manages FAISS vector store for efficient similarity search
- Persists vector store to disk for reuse across sessions
- Supports similarity search with configurable `k` (number of results)
- Returns documents with similarity scores

#### 4. **Question Answering** (`src/qa/answer_generator.py`)
- Uses Google Gemini 2.0 Flash LLM
- Implements context-aware prompt template
- Strictly grounds answers in retrieved context
- Returns "I don't know" when context is insufficient
- Provides source citations for transparency

#### 5. **RAG Pipeline** (`src/rag_pipeline.py`)
- Orchestrates all components
- Provides high-level API for document ingestion and question answering
- Manages vector store persistence

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Google API key for Gemini models

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd rag-assistant
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   
   Create a `.env` file in the root directory:
   ```env
   GOOGLE_API_KEY=your_google_api_key_here
   ```

4. **Run the application**
   ```bash
   streamlit run app.py
   ```

5. **Access the UI**
   
   Open your browser to `http://localhost:8501`

## 📖 Usage Guide

### Step 1: Upload a PDF
1. Click "Browse files" in the sidebar
2. Select a PDF document
3. Click "Process Document"
4. Wait for processing to complete (you'll see a success message)

### Step 2: Ask Questions
1. Type your question in the chat input at the bottom
2. Press Enter or click Send
3. View the answer and expand "View Sources" to see the retrieved context chunks

### Step 3: Continue Conversation
- The system maintains chat history during your session
- Ask follow-up questions naturally
- Clear chat history using the button in the sidebar

## 🔧 Configuration

### Chunking Parameters

Modify in `src/rag_pipeline.py`:
```python
RAGPipeline(
    chunk_size=1000,      # Characters per chunk
    chunk_overlap=200     # Overlap between chunks
)
```

### Retrieval Parameters

Modify in `app.py` or `src/rag_pipeline.py`:
```python
result = rag_pipeline.answer_question(
    question=question,
    k=4  # Number of context chunks to retrieve
)
```

### LLM Model

Modify in `src/qa/answer_generator.py`:
```python
AnswerGenerator(model_name="gemini-2.0-flash", temperature=0.0)
```

## 🛡️ Key Features

### 1. **No Hallucination**
- Answers are strictly grounded in retrieved context
- System prompt explicitly instructs LLM to say "I don't know" when context is insufficient
- No fabrication of information

### 2. **Source Citation**
- Every answer includes source information
- Shows which document and page each chunk came from
- Displays the actual text chunks used for answering

### 3. **Clean Architecture**
- Separation of concerns: ingestion, embedding, retrieval, QA
- Modular design for easy testing and extension
- Interview-ready code structure

### 4. **Error Handling**
- Comprehensive logging throughout the pipeline
- Graceful error handling with user-friendly messages
- Validation of inputs and API responses

### 5. **Persistent Storage**
- FAISS vector store persists to disk
- Documents remain searchable across sessions
- No need to re-upload documents

## 📊 How RAG Works

### Retrieval-Augmented Generation Explained

1. **Document Processing**
   - PDFs are loaded and split into smaller chunks
   - Each chunk is converted to a vector (embedding) using an embedding model

2. **Vector Storage**
   - Embeddings are stored in FAISS (Facebook AI Similarity Search)
   - FAISS enables fast similarity search in high-dimensional space

3. **Query Processing**
   - User question is converted to an embedding
   - FAISS finds the most similar document chunks (using cosine similarity)

4. **Answer Generation**
   - Retrieved chunks are formatted as context
   - LLM generates answer based on the context
   - Answer is returned with source citations

### Why RAG?

- **Overcomes LLM limitations**: LLMs have knowledge cutoff dates and can hallucinate
- **Domain-specific**: Can answer questions about your specific documents
- **Transparent**: Shows sources, making answers verifiable
- **Efficient**: Only processes relevant context, not entire documents

## 🧪 Testing

### Manual Testing

1. Upload a test PDF (e.g., a research paper or documentation)
2. Ask questions that should be answerable from the document
3. Verify answers are grounded in the document
4. Ask questions outside the document scope - should return "I don't know"

### Example Test Cases

```
Question: "What is the main topic of this document?"
Expected: Answer based on document content

Question: "What did the author say about X?"
Expected: Answer with specific quotes/citations

Question: "What is the weather today?"
Expected: "I don't have enough information in the provided documents..."
```

## 🐛 Troubleshooting

### Issue: "GOOGLE_API_KEY environment variable not set"
**Solution**: Create a `.env` file with your Google API key

### Issue: "Failed to initialize embedding model"
**Solution**: Check your API key is valid and has access to Gemini models

### Issue: "No documents to search"
**Solution**: Upload at least one PDF document before asking questions

### Issue: "Vector store is empty"
**Solution**: The vectorstore directory may be corrupted. Delete it and re-upload documents.

## 📝 Code Quality

- **Type hints**: All functions include type annotations
- **Docstrings**: Comprehensive documentation for all classes and methods
- **Error handling**: Try-except blocks with logging
- **Logging**: Structured logging throughout the pipeline
- **Clean code**: Follows PEP 8, readable and maintainable

## 🔮 Future Enhancements

Potential improvements (not implemented to keep it interview-ready):

- Support for other file formats (DOCX, TXT, etc.)
- Multi-document chat sessions
- Advanced retrieval strategies (reranking, hybrid search)
- User authentication
- Usage analytics
- Streaming responses
- Batch document processing

## 📚 Dependencies

### Core Libraries
- **streamlit**: Web UI framework
- **langchain**: LLM orchestration and abstractions
- **langchain-google-genai**: Google Gemini integration
- **faiss-cpu**: Vector similarity search
- **PyMuPDF**: PDF parsing

### See `requirements.txt` for complete list

## 🤝 Contributing

This is an interview-ready implementation. For production use, consider:
- Adding unit tests
- Adding integration tests
- Adding CI/CD pipeline
- Adding monitoring and observability
- Adding rate limiting
- Adding authentication

## 📄 License

MIT License - feel free to use and modify.

## 🙏 Acknowledgments

- LangChain for excellent abstractions
- FAISS for efficient vector search
- Google Gemini for powerful LLM capabilities
- Streamlit for easy UI development

---

**Built with ❤️ for production-ready RAG systems**