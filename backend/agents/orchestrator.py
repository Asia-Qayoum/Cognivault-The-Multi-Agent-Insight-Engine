"""
Agent Orchestrator for coordinating multi-agent interactions.
Manages collaboration between Research, Summarization, and Critique agents.
"""

from typing import Dict, Optional, List, Any
from backend.agents.research_agent import ResearchAgent
from backend.agents.summarization_agent import SummarizationAgent
from backend.agents.critique_agent import CritiqueAgent
from backend.services.memory_service import ConversationMemory
from backend.services.vector_db import VectorDB
from backend.services.embedding_service import EmbeddingService


class AgentOrchestrator:
    """Orchestrates multi-agent collaboration and reasoning."""
    
    def __init__(self, vector_db: VectorDB, embedding_service: EmbeddingService):
        """
        Initialize the agent orchestrator.
        
        Args:
            vector_db: Vector database instance
            embedding_service: Embedding service instance
        """
        self.vector_db = vector_db
        self.embedding_service = embedding_service
        
        # Initialize agents
        self.research_agent = ResearchAgent(vector_db, embedding_service)
        self.summarization_agent = SummarizationAgent()
        self.critique_agent = CritiqueAgent()
        
        self.agents = {
            'research': self.research_agent,
            'summarization': self.summarization_agent,
            'critique': self.critique_agent
        }
    
    def process_query(self, query: str, memory: ConversationMemory,
                     agents_to_use: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Process a query using the multi-agent system.
        
        Args:
            query: User query
            memory: Conversation memory
            agents_to_use: List of agent names to use (None = all)
            
        Returns:
            Combined response from agents
        """
        agents_to_use = agents_to_use or ['research', 'summarization', 'critique']
        
        # Add user query to memory
        memory.add_message('user', query)
        
        results = {}
        
        # Step 1: Research Agent - Find relevant information
        if 'research' in agents_to_use:
            research_context = {
                'conversation_history': memory.get_recent_context(3)
            }
            research_result = self.research_agent.research(query, research_context)
            results['research'] = research_result
            memory.add_message('assistant', research_result.get('output', ''), agent='Research Agent')
        
        # Step 2: Summarization Agent - Create summary
        if 'summarization' in agents_to_use:
            # Get content from research or query
            content_to_summarize = ""
            sources = []
            
            if 'research' in results:
                research_output = results['research'].get('output', '')
                sources = results['research'].get('sources', [])
                content_to_summarize = research_output
            else:
                content_to_summarize = query
            
            summary_result = self.summarization_agent.summarize(
                content_to_summarize,
                sources=sources,
                context={'conversation_history': memory.get_recent_context(2)}
            )
            results['summarization'] = summary_result
            memory.add_message('assistant', summary_result.get('output', ''), agent='Summarization Agent')
        
        # Step 3: Critique Agent - Evaluate content
        if 'critique' in agents_to_use:
            # Get content from summarization or research
            content_to_critique = ""
            if 'summarization' in results:
                content_to_critique = results['summarization'].get('output', '')
            elif 'research' in results:
                content_to_critique = results['research'].get('output', '')
            else:
                content_to_critique = query
            
            critique_result = self.critique_agent.critique(
                content_to_critique,
                context={'conversation_history': memory.get_recent_context(2)}
            )
            results['critique'] = critique_result
            memory.add_message('assistant', critique_result.get('output', ''), agent='Critique Agent')
        
        # Combine results
        combined_response = self._combine_results(results, query)
        memory.add_message('assistant', combined_response.get('final_response', ''), agent='System')
        
        return combined_response
    
    def _combine_results(self, results: Dict[str, Any], original_query: str) -> Dict[str, Any]:
        """
        Combine agent outputs into a coherent response.
        
        Args:
            results: Dictionary of agent results
            original_query: Original user query
            
        Returns:
            Combined response with all agent outputs
        """
        final_response_parts = []
        
        # Research findings
        if 'research' in results:
            research_output = results['research'].get('output', '')
            sources = results['research'].get('sources', [])
            
            final_response_parts.append("## Research Findings\n")
            final_response_parts.append(research_output)
            
            if sources:
                final_response_parts.append("\n### Sources:")
                for i, source in enumerate(sources[:5], 1):
                    file_name = source.get('file_name', 'Unknown')
                    score = source.get('score', 0)
                    final_response_parts.append(f"{i}. {file_name} (Relevance: {score:.2f})")
        
        # Summary
        if 'summarization' in results:
            summary_output = results['summarization'].get('output', '')
            final_response_parts.append("\n\n## Summary\n")
            final_response_parts.append(summary_output)
        
        # Critique
        if 'critique' in results:
            critique_output = results['critique'].get('output', '')
            final_response_parts.append("\n\n## Critical Analysis\n")
            final_response_parts.append(critique_output)
        
        final_response = "\n".join(final_response_parts)
        
        return {
            'final_response': final_response,
            'original_query': original_query,
            'agent_results': results,
            'confidence_score': self._calculate_confidence(results),
            'agents_used': list(results.keys())
        }
    
    def _calculate_confidence(self, results: Dict[str, Any]) -> float:
        """Calculate overall confidence score based on agent results."""
        if not results:
            return 0.0
        
        # Simple confidence calculation based on presence of sources and agent outputs
        confidence = 0.0
        
        if 'research' in results:
            sources = results['research'].get('sources', [])
            if sources:
                # Average source relevance scores
                scores = [s.get('score', 0) for s in sources]
                avg_score = sum(scores) / len(scores) if scores else 0
                confidence += avg_score * 0.4
        
        if 'summarization' in results:
            if results['summarization'].get('output'):
                confidence += 0.3
        
        if 'critique' in results:
            if results['critique'].get('output'):
                confidence += 0.3
        
        return min(confidence, 1.0)
    
    def get_agent_outputs(self, memory: ConversationMemory) -> Dict[str, List[str]]:
        """Get outputs from each agent in the conversation."""
        return memory.agent_outputs

