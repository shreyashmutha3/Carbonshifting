import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_postgres import PGVector
from ..database.session import DATABASE_URL

def ingest_document(file_path: str, doc_id: str, doc_type: str = "general") -> bool:
    try:
        # 1. Load using Langchain PyPDF (Stubbed for Docling as Docling needs specific setup)
        # We would use Docling's specific integration, but falling back to PyPDFLoader for this mock.
        loader = PyPDFLoader(file_path)
        docs = loader.load()
        
        # 2. Chunking
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
        chunks = text_splitter.split_documents(docs)
        
        # Add metadata
        for chunk in chunks:
            chunk.metadata["doc_id"] = doc_id
            chunk.metadata["doc_type"] = doc_type
            
        # 3. Embeddings (Mocking OpenAI Key if not present)
        # Ensure OPENAI_API_KEY is in environment
        if not os.getenv("OPENAI_API_KEY"):
            print("WARNING: OPENAI_API_KEY not set. Cannot generate embeddings.")
            return False
            
        embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
        
        # 4. Store in pgvector
        vector_store = PGVector(
            connection=DATABASE_URL,
            embeddings=embeddings,
            collection_name="project_documents",
            use_jsonb=True,
        )
        
        vector_store.add_documents(chunks)
        return True
    except Exception as e:
        print(f"Error ingesting document {doc_id}: {e}")
        return False

def rag_query(user_question: str, project_id: int) -> dict:
    """
    New RAG Architecture:
    1. Intent Detection
    2. Graph Search
    3. Vector Search
    4. Merge Context
    """
    from ..graph.graph_service import GraphService
    
    # 1. Intent Detection (Stubbed)
    intent = "find_equipment" if "equipment" in user_question.lower() else "general"
    
    # 2. Graph Search
    graph_context = GraphService.search_graph(intent, {"project_id": project_id})
    
    # 3. Vector Search
    if not os.getenv("OPENAI_API_KEY"):
        return {"answer": "Error: OPENAI_API_KEY not set.", "citations": []}
        
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    vector_store = PGVector(
        connection=DATABASE_URL,
        embeddings=embeddings,
        collection_name="project_documents"
    )
    
    # Only retrieve top 5 chunks
    vector_results = vector_store.similarity_search(user_question, k=5)
    vector_context = [{"content": doc.page_content, "metadata": doc.metadata} for doc in vector_results]
    
    # 4. Merge Context (Returning structured context for LLM generation)
    merged_context = {
        "graph_data": graph_context,
        "vector_data": vector_context
    }
    
    return merged_context
