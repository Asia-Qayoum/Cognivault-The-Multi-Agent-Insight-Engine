"""
Conversation memory service for managing multi-agent conversations.
Stores conversation history and context for agent collaboration.
"""

from typing import List, Dict, Optional
from datetime import datetime
import json
from pathlib import Path
from backend.config import settings


class ConversationMemory:
    """Manages conversation history for multi-agent interactions."""
    
    def __init__(self, session_id: Optional[str] = None):
        """
        Initialize conversation memory.
        
        Args:
            session_id: Unique session identifier
        """
        self.session_id = session_id or f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.messages: List[Dict[str, any]] = []
        self.agent_outputs: Dict[str, List[str]] = {}  # Track outputs by agent
        self.context: Dict[str, any] = {}
    
    def add_message(self, role: str, content: str, agent: Optional[str] = None, metadata: Optional[Dict] = None):
        """
        Add a message to conversation history.
        
        Args:
            role: 'user', 'assistant', or 'system'
            content: Message content
            agent: Name of agent that generated this message (if applicable)
            metadata: Additional metadata
        """
        message = {
            'timestamp': datetime.now().isoformat(),
            'role': role,
            'content': content,
            'agent': agent,
            'metadata': metadata or {}
        }
        self.messages.append(message)
        
        if agent:
            if agent not in self.agent_outputs:
                self.agent_outputs[agent] = []
            self.agent_outputs[agent].append(content)
    
    def get_conversation_history(self, limit: Optional[int] = None) -> List[Dict[str, any]]:
        """
        Get conversation history.
        
        Args:
            limit: Maximum number of messages to return (most recent)
            
        Returns:
            List of message dictionaries
        """
        if limit:
            return self.messages[-limit:]
        return self.messages
    
    def get_agent_outputs(self, agent: str) -> List[str]:
        """Get all outputs from a specific agent."""
        return self.agent_outputs.get(agent, [])
    
    def add_context(self, key: str, value: any):
        """Add context information."""
        self.context[key] = value
    
    def get_context(self, key: str, default: any = None) -> any:
        """Get context information."""
        return self.context.get(key, default)
    
    def get_recent_context(self, num_messages: int = 5) -> str:
        """
        Get recent conversation context as a formatted string.
        
        Args:
            num_messages: Number of recent messages to include
            
        Returns:
            Formatted context string
        """
        recent = self.get_conversation_history(limit=num_messages)
        context_lines = []
        for msg in recent:
            role = msg['role'].upper()
            agent = f" ({msg['agent']})" if msg.get('agent') else ""
            context_lines.append(f"{role}{agent}: {msg['content']}")
        return "\n".join(context_lines)
    
    def clear(self):
        """Clear all conversation history."""
        self.messages = []
        self.agent_outputs = {}
        self.context = {}
    
    def to_dict(self) -> Dict[str, any]:
        """Convert memory to dictionary for storage."""
        return {
            'session_id': self.session_id,
            'messages': self.messages,
            'agent_outputs': self.agent_outputs,
            'context': self.context
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, any]) -> 'ConversationMemory':
        """Create memory instance from dictionary."""
        memory = cls(data.get('session_id'))
        memory.messages = data.get('messages', [])
        memory.agent_outputs = data.get('agent_outputs', {})
        memory.context = data.get('context', {})
        return memory


class MemoryService:
    """Service for persisting and loading conversation memories."""
    
    def __init__(self, storage_path: Optional[str] = None):
        """
        Initialize memory service.
        
        Args:
            storage_path: Path to store memory files
        """
        self.storage_path = Path(storage_path or "./database/memories")
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.active_memories: Dict[str, ConversationMemory] = {}
    
    def get_or_create_memory(self, session_id: str) -> ConversationMemory:
        """Get existing memory or create a new one."""
        if session_id not in self.active_memories:
            self.active_memories[session_id] = ConversationMemory(session_id)
        return self.active_memories[session_id]
    
    def save_memory(self, memory: ConversationMemory):
        """Save memory to disk."""
        file_path = self.storage_path / f"{memory.session_id}.json"
        with open(file_path, 'w') as f:
            json.dump(memory.to_dict(), f, indent=2)
    
    def load_memory(self, session_id: str) -> Optional[ConversationMemory]:
        """Load memory from disk."""
        file_path = self.storage_path / f"{session_id}.json"
        if file_path.exists():
            with open(file_path, 'r') as f:
                data = json.load(f)
            return ConversationMemory.from_dict(data)
        return None
    
    def delete_memory(self, session_id: str):
        """Delete memory from disk and active memories."""
        if session_id in self.active_memories:
            del self.active_memories[session_id]
        file_path = self.storage_path / f"{session_id}.json"
        if file_path.exists():
            file_path.unlink()

