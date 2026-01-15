# Repository Structure Analysis

## Overview
This repository contains a production-ready RAG (Retrieval-Augmented Generation) system for PDF question answering. The codebase has been refactored from a FastAPI + Pinecone implementation to a clean Streamlit + FAISS architecture.

## Repository Structure

```
rag-assistant/
├── app.py                          # Main Streamlit application entry point
├── requirements.txt                # Python dependencies (Streamlit, LangChain, FAISS, etc.)
├── README.md                       # Comprehensive project documentation
├── ARCHITECTURE.md                 # This file - repository structure explanation
├── .gitignore                      # Git ignore rules
├── .env                            # Environment variables (not committed)
│
├── src/                            # Source code directory
│   ├── __init__.py
│   ├── rag_pipeline.py            # Main RAG pipeline orchestrator
│   │
│   ├── ingestion/                 # Document ingestion module
│   │   ├── __init__.py
│   │   └── document_loader.py     # PDF loading and text chunking
│   │
│   ├── embedding/                 # Embedding generation module
│   │   ├── __init__.py
│   │   └── embedding_generator.py # Text embedding generation using Google AI
│   │
│   ├── retrieval/                 # Vector store and retrieval module
│   │   ├── __init__.py
│   │   └── vector_store.py       # FAISS vector store management
│   │
│   └── qa/                        # Question answering module
│       ├── __init__.py
│       └── answer_generator.py   # LLM-based answer generation with prompts
│
├── vectorstore/                   # Persistent FAISS index (created at runtime)
│   ├── faiss_index/              # FAISS index files
│   └── index.pkl                 # LangChain metadata
│
├── app/                           # Old FastAPI implementation (deprecated)
│   ├── app.py                    # FastAPI backend (not used)
│   ├── templates/                # HTML templates (not used)
│   └── static/                   # CSS files (not used)
│
├── experiments/                   # Jupyter notebooks for experimentation
│   ├── llm-initializing.ipynb
│   ├── rag-assistant.ipynb
│   └── vectordb.ipynb
│
├── tests/                         # Test files
│   ├── eval_model.py             # Evaluation script
│   └── eval_queries.json          # Test queries
│
├── Dockerfile                     # Docker configuration (for FastAPI, needs update)
└── setup.py                       # Package setup (needs update)
```

## File Descriptions

### Core Application Files

#### `app.py`
- **Purpose**: Main Streamlit application
- **Key Features**:
  - PDF upload interface
  - Chat interface for questions
  - Source citation display
  - Session state management
- **Dependencies**: Streamlit, RAGPipeline

#### `src/rag_pipeline.py`
- **Purpose**: Orchestrates the complete RAG pipeline
- **Key Methods**:
  - `ingest_document()`: Processes and stores PDF documents
  - `answer_question()`: Retrieves context and generates answers
- **Dependencies**: All other src modules

### Module Breakdown

#### 1. Ingestion Module (`src/ingestion/`)

**`document_loader.py`**
- **Purpose**: Handles PDF loading and text chunking
- **Key Classes**:
  - `DocumentLoader`: Loads PDFs and splits into chunks
- **Key Methods**:
  - `load_pdf()`: Loads PDF and returns Document chunks
- **Dependencies**: PyMuPDF, LangChain text splitter

**Responsibilities**:
- File validation
- PDF parsing
- Text chunking with configurable size/overlap
- Metadata addition (chunk ID, source file)

#### 2. Embedding Module (`src/embedding/`)

**`embedding_generator.py`**
- **Purpose**: Generates text embeddings
- **Key Classes**:
  - `EmbeddingGenerator`: Manages embedding generation
- **Key Methods**:
  - `generate_embeddings()`: Batch embedding generation
  - `generate_query_embedding()`: Single query embedding
- **Dependencies**: Google Generative AI Embeddings

**Responsibilities**:
- API key validation
- Embedding model initialization
- Error handling for API calls

#### 3. Retrieval Module (`src/retrieval/`)

**`vector_store.py`**
- **Purpose**: Manages FAISS vector store
- **Key Classes**:
  - `VectorStore`: FAISS vector store wrapper
- **Key Methods**:
  - `add_documents()`: Adds documents to vector store
  - `similarity_search()`: Retrieves similar documents
  - `similarity_search_with_score()`: Retrieves with similarity scores
  - `save()`: Persists vector store to disk
- **Dependencies**: FAISS, LangChain FAISS integration

**Responsibilities**:
- Vector store initialization
- Document indexing
- Similarity search
- Persistence management

#### 4. QA Module (`src/qa/`)

**`answer_generator.py`**
- **Purpose**: Generates answers using LLM
- **Key Classes**:
  - `AnswerGenerator`: LLM-based answer generation
- **Key Methods**:
  - `format_context()`: Formats retrieved documents
  - `generate_answer()`: Generates answer with context
- **Dependencies**: Google Gemini LLM, LangChain

**Responsibilities**:
- Prompt template management
- Context formatting
- Answer generation with grounding
- Source extraction
- "I don't know" fallback handling

## Data Flow

### Document Ingestion Flow
```
PDF File → DocumentLoader.load_pdf() 
  → Text Chunks (List[Document])
  → EmbeddingGenerator.generate_embeddings()
  → VectorStore.add_documents()
  → FAISS Index (persisted to disk)
```

### Question Answering Flow
```
User Question → VectorStore.similarity_search()
  → Retrieved Context Documents
  → AnswerGenerator.format_context()
  → AnswerGenerator.generate_answer()
  → Answer + Sources
```

## Key Design Decisions

### 1. Clean Architecture
- **Separation of Concerns**: Each module has a single responsibility
- **Modularity**: Easy to test and extend individual components
- **Interview-Ready**: Clear structure that demonstrates software engineering principles

### 2. FAISS over Pinecone
- **Local Storage**: No external service dependencies
- **Cost**: Free, no API costs
- **Simplicity**: Easier to set up and run locally
- **Interview-Friendly**: Demonstrates understanding of vector stores

### 3. Streamlit over FastAPI
- **Rapid Prototyping**: Faster UI development
- **Simplicity**: Less boilerplate code
- **Interview-Friendly**: Easy to demonstrate and explain

### 4. Strict Context Grounding
- **No Hallucination**: System prompt explicitly prevents fabrication
- **Source Citation**: Every answer includes sources
- **Transparency**: Users can verify answers

## Configuration Points

### Chunking Parameters
- Location: `src/rag_pipeline.py` → `RAGPipeline.__init__()`
- Defaults: `chunk_size=1000`, `chunk_overlap=200`

### Retrieval Parameters
- Location: `app.py` → `rag_pipeline.answer_question(k=4)`
- Default: `k=4` (retrieve 4 most similar chunks)

### LLM Parameters
- Location: `src/qa/answer_generator.py` → `AnswerGenerator.__init__()`
- Defaults: `model="gemini-2.0-flash"`, `temperature=0.0`

### Vector Store Location
- Location: `src/rag_pipeline.py` → `RAGPipeline.__init__()`
- Default: `persist_directory="./vectorstore"`

## Dependencies Overview

### Core Dependencies
- **streamlit**: Web UI framework
- **langchain**: LLM orchestration
- **langchain-google-genai**: Google Gemini integration
- **langchain-community**: Community integrations (FAISS, PyMuPDF)
- **faiss-cpu**: Vector similarity search
- **PyMuPDF**: PDF parsing
- **python-dotenv**: Environment variable management

### Why These Choices?
- **LangChain**: Industry standard for LLM applications, provides abstractions
- **FAISS**: Fast, efficient vector search, used by Meta/Facebook
- **Streamlit**: Simplest way to build data apps in Python
- **Google Gemini**: Powerful, free-tier available LLM

## Testing Strategy

### Manual Testing
1. Upload a test PDF
2. Ask questions answerable from the document
3. Verify answers are grounded
4. Ask questions outside document scope
5. Verify "I don't know" responses

### Unit Testing (Future)
- Test each module independently
- Mock external dependencies (API calls)
- Test error handling

### Integration Testing (Future)
- Test end-to-end pipeline
- Test persistence across sessions
- Test concurrent requests

## Migration Notes

### From FastAPI to Streamlit
- Removed FastAPI routes → Streamlit UI components
- Removed MongoDB → Session state
- Removed Pinecone → FAISS
- Simplified deployment (no need for uvicorn)

### From Pinecone to FAISS
- Changed from cloud service to local storage
- Updated vector store implementation
- Removed Pinecone API key dependency
- Added persistence logic

## Future Improvements (Not Implemented)

To keep the code interview-ready, these are intentionally not implemented:
- Unit tests
- Integration tests
- CI/CD pipeline
- Authentication
- Rate limiting
- Monitoring/observability
- Multi-format support (DOCX, TXT)
- Advanced retrieval (reranking, hybrid search)

## Running the System

1. Install dependencies: `pip install -r requirements.txt`
2. Set up `.env` with `GOOGLE_API_KEY`
3. Run: `streamlit run app.py`
4. Access: `http://localhost:8501`

## Summary

This repository demonstrates a production-ready RAG system with:
- ✅ Clean architecture
- ✅ Proper separation of concerns
- ✅ Error handling and logging
- ✅ Context grounding (no hallucination)
- ✅ Source citation
- ✅ Interview-ready code quality
- ✅ Comprehensive documentation

The codebase is designed to be:
- **Readable**: Clear naming, good structure
- **Maintainable**: Modular, well-documented
- **Extensible**: Easy to add features
- **Interview-Safe**: Demonstrates best practices without over-engineering
