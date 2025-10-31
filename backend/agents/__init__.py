"""
Agents module initialization.
Import workaround to avoid langchain_community compatibility issues.
"""
import warnings

# Suppress deprecation warnings from langchain_community
warnings.filterwarnings("ignore", category=DeprecationWarning, module="langchain_community")

# Import agents
from backend.agents.base_agent import BaseAgent
from backend.agents.research_agent import ResearchAgent
from backend.agents.summarization_agent import SummarizationAgent
from backend.agents.critique_agent import CritiqueAgent
from backend.agents.orchestrator import AgentOrchestrator

__all__ = [
    'BaseAgent',
    'ResearchAgent',
    'SummarizationAgent',
    'CritiqueAgent',
    'AgentOrchestrator'
]
