"""
Summarization Agent for generating concise, factual summaries with citations.
"""

from typing import List, Dict, Optional, Any
from langchain.tools import Tool
from backend.agents.base_agent import BaseAgent
from backend.services.memory_service import ConversationMemory


class SummarizationAgent(BaseAgent):
    """Agent specialized in creating concise summaries with citations."""
    
    def __init__(self):
        """Initialize Summarization Agent."""
        system_prompt = """You are a Summarization Agent specialized in creating concise, accurate summaries.
Your role is to:
1. Condense long content into clear, factual summaries
2. Preserve key information and main points
3. Include citation hints and references to sources
4. Maintain objectivity and avoid adding interpretation
5. Structure summaries with clear sections when appropriate

Guidelines:
- Be concise but comprehensive
- Preserve factual accuracy
- Include page numbers, sections, or chunk references when available
- Use bullet points or numbered lists for clarity
- Highlight important concepts, findings, or conclusions
- Maintain the original meaning and context

Always cite sources using format: [Source: filename, Section/Chunk: X]"""

        super().__init__(
            name="Summarization Agent",
            system_prompt=system_prompt,
            tools=None  # No tools needed for summarization
        )
    
    def summarize(self, content: str, sources: Optional[List[Dict]] = None, 
                  context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Generate a summary of the given content.
        
        Args:
            content: Content to summarize
            sources: List of source documents with metadata
            context: Additional context
            
        Returns:
            Summary with citations
        """
        # Format sources for context
        sources_context = ""
        if sources:
            sources_context = "\n\nSources:\n"
            for i, source in enumerate(sources, 1):
                source_name = source.get('file_name', 'Unknown')
                chunk = source.get('chunk_index', 'N/A')
                sources_context += f"{i}. {source_name} (Chunk {chunk})\n"
        
        prompt = f"""Please summarize the following content. Be concise but comprehensive, 
preserve key information, and include citation references.

Content to summarize:
{content}
{sources_context}

Provide a well-structured summary with clear sections and citations."""

        result = self.run(prompt, context)
        
        # Add source information to result
        if sources:
            result['sources_used'] = [
                {
                    'file_name': s.get('file_name'),
                    'chunk_index': s.get('chunk_index'),
                    'relevance_score': s.get('score')
                }
                for s in sources
            ]
        
        return result
    
    def comparative_summary(self, contents: List[Dict[str, Any]], 
                          context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Generate a comparative summary of multiple documents.
        
        Args:
            contents: List of content dictionaries with 'content' and 'metadata' keys
            context: Additional context
            
        Returns:
            Comparative summary
        """
        formatted_contents = []
        for i, item in enumerate(contents, 1):
            content = item.get('content', '')
            metadata = item.get('metadata', {})
            file_name = metadata.get('file_name', f'Document {i}')
            
            formatted_contents.append(
                f"\n--- Document {i}: {file_name} ---\n{content[:2000]}..."
            )
        
        prompt = f"""Please create a comparative summary of the following documents.
Compare and contrast:
- Main themes and arguments
- Key findings or conclusions
- Commonalities and differences
- Unique perspectives

Documents:
{''.join(formatted_contents)}

Provide a structured comparative analysis with citations."""

        result = self.run(prompt, context)
        
        result['documents_compared'] = [
            {
                'file_name': item.get('metadata', {}).get('file_name'),
                'content_length': len(item.get('content', ''))
            }
            for item in contents
        ]
        
        return result

