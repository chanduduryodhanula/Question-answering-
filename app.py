"""
Streamlit App for RAG-based PDF Question Answering System
"""

import streamlit as st
import logging
import os
import tempfile
from pathlib import Path
from dotenv import load_dotenv

from src.rag_pipeline import RAGPipeline

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="RAG PDF Assistant",
    page_icon="📚",
    layout="wide"
)

# Initialize session state
if 'rag_pipeline' not in st.session_state:
    try:
        st.session_state.rag_pipeline = RAGPipeline()
        logger.info("RAG pipeline initialized")
    except Exception as e:
        st.error(f"Failed to initialize RAG pipeline: {str(e)}")
        st.stop()

if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

if 'uploaded_files' not in st.session_state:
    st.session_state.uploaded_files = []


def main():
    """Main Streamlit application."""
    
    # Header
    st.title("📚 RAG-based PDF Question Answering System")
    st.markdown("---")
    
    # Sidebar for document upload
    with st.sidebar:
        st.header("📄 Document Upload")
        
        uploaded_file = st.file_uploader(
            "Upload a PDF file",
            type=['pdf'],
            help="Upload a PDF document to add to the knowledge base"
        )
        
        if uploaded_file is not None:
            if st.button("Process Document", type="primary"):
                with st.spinner("Processing document..."):
                    try:
                        # Save uploaded file temporarily
                        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                            tmp_file.write(uploaded_file.read())
                            tmp_path = tmp_file.name
                        
                        # Ingest document
                        success = st.session_state.rag_pipeline.ingest_document(tmp_path)
                        
                        # Clean up temp file
                        os.unlink(tmp_path)
                        
                        if success:
                            st.success(f"✅ Successfully processed: {uploaded_file.name}")
                            if uploaded_file.name not in st.session_state.uploaded_files:
                                st.session_state.uploaded_files.append(uploaded_file.name)
                            st.rerun()
                        else:
                            st.error("❌ Failed to process document. Please check logs.")
                            
                    except Exception as e:
                        st.error(f"Error processing document: {str(e)}")
                        logger.error(f"Error processing document: {str(e)}")
        
        st.markdown("---")
        st.subheader("📋 Uploaded Documents")
        if st.session_state.uploaded_files:
            for file in st.session_state.uploaded_files:
                st.text(f"• {file}")
        else:
            st.info("No documents uploaded yet.")
        
        st.markdown("---")
        if st.button("Clear Chat History"):
            st.session_state.chat_history = []
            st.rerun()
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("💬 Chat with Your Documents")
        
        # Display chat history
        chat_container = st.container()
        with chat_container:
            for i, message in enumerate(st.session_state.chat_history):
                if message['role'] == 'user':
                    with st.chat_message("user"):
                        st.write(message['content'])
                else:
                    with st.chat_message("assistant"):
                        st.write(message['content'])
                        
                        # Show sources if available
                        if 'sources' in message and message['sources']:
                            with st.expander("📎 View Sources"):
                                for j, source in enumerate(message['sources'], 1):
                                    st.markdown(f"**Source {j}** (from {source['source']}, page {source['page']}):")
                                    st.text(source['content'])
        
        # Chat input
        user_question = st.chat_input("Ask a question about your documents...")
        
        if user_question:
            # Add user message to history
            st.session_state.chat_history.append({
                'role': 'user',
                'content': user_question
            })
            
            # Display user message
            with st.chat_message("user"):
                st.write(user_question)
            
            # Generate answer
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    try:
                        result = st.session_state.rag_pipeline.answer_question(
                            question=user_question,
                            k=4
                        )
                        
                        answer = result.get('answer', 'No answer generated.')
                        sources = result.get('sources', [])
                        
                        # Display answer
                        st.write(answer)
                        
                        # Display sources
                        if sources:
                            with st.expander("📎 View Sources"):
                                for j, source in enumerate(sources, 1):
                                    st.markdown(f"**Source {j}** (from {source['source']}, page {source['page']}):")
                                    st.text(source['content'])
                        
                        # Add assistant response to history
                        st.session_state.chat_history.append({
                            'role': 'assistant',
                            'content': answer,
                            'sources': sources
                        })
                        
                    except Exception as e:
                        error_msg = f"I encountered an error: {str(e)}"
                        st.error(error_msg)
                        logger.error(f"Error generating answer: {str(e)}")
                        st.session_state.chat_history.append({
                            'role': 'assistant',
                            'content': error_msg
                        })
    
    with col2:
        st.header("ℹ️ About")
        st.markdown("""
        **How it works:**
        
        1. **Upload PDFs** - Add documents to the knowledge base
        2. **Ask Questions** - Query your documents naturally
        3. **Get Answers** - Receive context-aware responses
        
        **Features:**
        - ✅ Context-aware answering
        - ✅ Source citation
        - ✅ No hallucination
        - ✅ FAISS vector search
        - ✅ LangChain integration
        """)
        
        st.markdown("---")
        st.subheader("🔧 System Info")
        
        # Check API key
        api_key_set = os.getenv("GOOGLE_API_KEY") is not None
        st.write(f"API Key: {'✅ Set' if api_key_set else '❌ Not Set'}")
        
        # Vector store stats
        stats = st.session_state.rag_pipeline.get_vector_store_stats()
        st.write(f"Vector Store: {'✅ Ready' if stats['exists'] else '⚠️ Empty'}")


if __name__ == "__main__":
    main()
