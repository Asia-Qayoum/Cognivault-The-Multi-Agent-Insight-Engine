"""
Research Agent for retrieval-augmented generation (RAG).
Finds and retrieves relevant content from the vector database and web.
"""

from typing import List, Dict, Optional, Any
import warnings
# Suppress warnings from langchain_community during import
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", message=".*__modify_schema__.*")

from langchain.tools import Tool
from langchain.agents import create_openai_tools_agent, AgentExecutor
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from backend.agents.base_agent import BaseAgent
from backend.services.vector_db import VectorDB
from backend.services.embedding_service import EmbeddingService
from backend.config import settings


class ResearchAgent(BaseAgent):
    """Agent specialized in finding and retrieving relevant information."""
    
    def __init__(self, vector_db: VectorDB, embedding_service: EmbeddingService):
        """
        Initialize Research Agent.
        
        Args:
            vector_db: Vector database instance for semantic search
            embedding_service: Embedding service for query encoding
        """
        self.vector_db = vector_db
        self.embedding_service = embedding_service
        
        system_prompt = """You are a Research Agent specialized in finding and retrieving relevant information.
Your role is to:
1. Understand user queries and search for relevant content in the knowledge base
2. Retrieve documents that match the semantic meaning of the query
3. Provide detailed citations with source information
4. Rank results by relevance
5. When needed, you can search the web for additional context (if configured)

Always provide:
- Direct quotes from retrieved documents
- Source citations (file names, URLs, chunk indices)
- Relevance scores
- Context about why each result is relevant

Be thorough but concise. Focus on accuracy and relevance."""

        # Create tools
        tools = self._create_tools()
        
        super().__init__(
            name="Research Agent",
            system_prompt=system_prompt,
            tools=tools
        )
    
    def _create_tools(self) -> List[Tool]:
        """Create tools available to the Research Agent."""
        tools = []
        
        # Vector database search tool
        def search_knowledge_base(query: str) -> str:
            """Search the knowledge base for relevant documents.
            
            Args:
                query: The search query
                
            Returns:
                Formatted string with search results
            """
            try:
                # Generate embedding for query
                query_embedding = self.embedding_service.embed_text(query)
                
                # Search vector database
                results = self.vector_db.search(query_embedding, k=5)
                
                if not results:
                    return "No relevant documents found in the knowledge base."
                
                # Format results
                formatted_results = []
                for i, result in enumerate(results, 1):
                    source = result['metadata'].get('source', 'Unknown')
                    file_name = result['metadata'].get('file_name', 'Unknown')
                    score = result.get('score', 0)
                    
                    formatted_results.append(
                        f"\n[Result {i}]\n"
                        f"Source: {source}\n"
                        f"File: {file_name}\n"
                        f"Relevance Score: {score:.3f}\n"
                        f"Content:\n{result['text'][:500]}...\n"
                        f"Chunk Index: {result.get('chunk_index', 'N/A')}\n"
                    )
                
                return "\n".join(formatted_results)
            
            except Exception as e:
                return f"Error searching knowledge base: {str(e)}"
        
        tools.append(Tool(
            name="search_knowledge_base",
            func=search_knowledge_base,
            description="Search the uploaded documents and knowledge base for relevant information. "
                       "Use this for finding specific facts, concepts, or content related to the query."
        ))
        
        # Web search tool (optional)
        if settings.google_search_api_key and settings.google_search_engine_id:
            def search_web(query: str) -> str:
                """Search the web for additional information.
                
                Args:
                    query: The search query
                    
                Returns:
                    Search results from the web
                """
                try:
                    from googlesearch import search
                    
                    results = []
                    for url in search(query, num=5, stop=5, pause=2):
                        results.append(f"- {url}")
                    
                    return "\n".join(results) if results else "No web results found."
                
                except Exception as e:
                    return f"Error searching web: {str(e)}"
            
            tools.append(Tool(
                name="search_web",
                func=search_web,
                description="Search the web for additional context and information. "
                           "Use this when the knowledge base doesn't have sufficient information."
            ))
        
        return tools
    
    def research(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Perform research on a given query.
        
        Args:
            query: Research query
            context: Additional context
            
        Returns:
            Research results with citations
        """
        # Add context about vector database stats
        db_stats = self.vector_db.get_stats()
        if context is None:
            context = {}
        context['vector_db_stats'] = f"Total documents in knowledge base: {db_stats.get('total_vectors', 0)}"
        
        result = self.run(f"Research the following query: {query}", context)
        
        # Enhance result with retrieved documents
        try:
            query_embedding = self.embedding_service.embed_text(query)
            search_results = self.vector_db.search(query_embedding, k=3)
            
            result['sources'] = []
            for r in search_results:
                metadata = r.get('metadata', {})
                result['sources'].append({
                    'text': r.get('text', ''),
                    'source': metadata.get('source'),
                    'file_name': metadata.get('file_name', 'Unknown'),
                    'score': r.get('score', 0.0),
                    'chunk_index': r.get('chunk_index')
                })
        except Exception as e:
            result['sources'] = []
            result['error'] = f"Error retrieving sources: {str(e)}"
        
        return result

