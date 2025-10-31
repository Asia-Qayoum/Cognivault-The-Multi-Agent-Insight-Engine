"""
Base agent class for LangChain agents.
Provides common functionality and structure for all agents.
"""

from typing import List, Dict, Optional, Any
import warnings
# Suppress warnings from langchain_community during import
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", message=".*__modify_schema__.*")

from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI
from langchain.tools import Tool
from langchain.memory import ConversationBufferMemory
from backend.config import settings


class BaseAgent:
    """Base class for all agents in the system."""
    
    def __init__(self, name: str, system_prompt: str, tools: Optional[List[Tool]] = None):
        """
        Initialize base agent.
        
        Args:
            name: Agent name
            system_prompt: System prompt defining agent behavior
            tools: List of LangChain tools available to the agent
        """
        self.name = name
        self.system_prompt = system_prompt
        self.tools = tools or []
        
        # Initialize LLM
        self.llm = ChatOpenAI(
            model=settings.openai_model,
            temperature=0.7,
            api_key=settings.openai_api_key
        )
        
        # Create prompt template
        self.prompt = self._create_prompt()
        
        # Initialize memory
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
        
        # Create agent
        if self.tools:
            self.agent = create_openai_tools_agent(
                llm=self.llm,
                tools=self.tools,
                prompt=self.prompt
            )
            self.executor = AgentExecutor(
                agent=self.agent,
                tools=self.tools,
                memory=self.memory,
                verbose=settings.debug,
                max_iterations=10,
                handle_parsing_errors=True
            )
        else:
            # Agent without tools (just LLM)
            self.executor = None
    
    def _create_prompt(self) -> ChatPromptTemplate:
        """Create the prompt template for the agent."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", self.system_prompt),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad")
        ])
        return prompt
    
    def run(self, input_text: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Run the agent with given input.
        
        Args:
            input_text: User input or task description
            context: Additional context dictionary
            
        Returns:
            Dictionary with 'output', 'metadata', and 'agent_name'
        """
        try:
            if self.executor:
                # Agent with tools
                full_input = self._format_input(input_text, context)
                result = self.executor.invoke({"input": full_input})
                output = result.get("output", "")
            else:
                # Simple LLM call
                try:
                    messages = self.prompt.format_messages(
                        chat_history=self.memory.chat_memory.messages,
                        input=input_text,
                        agent_scratchpad=[]
                    )
                    response = self.llm.invoke(messages)
                    output = response.content
                except Exception as llm_error:
                    # Handle OpenAI API errors gracefully
                    error_msg = str(llm_error)
                    if "api_key" in error_msg.lower() or "authentication" in error_msg.lower():
                        output = f"Authentication error: Please check your OPENAI_API_KEY in .env file. Error: {error_msg}"
                    elif "rate_limit" in error_msg.lower():
                        output = f"Rate limit exceeded. Please try again later. Error: {error_msg}"
                    elif "insufficient_quota" in error_msg.lower():
                        output = f"Insufficient API quota. Please check your OpenAI account. Error: {error_msg}"
                    else:
                        output = f"OpenAI API error: {error_msg}"
            
            return {
                'output': output,
                'agent_name': self.name,
                'metadata': {
                    'model': settings.openai_model,
                    'has_tools': len(self.tools) > 0
                }
            }
        except Exception as e:
            error_msg = str(e)
            return {
                'output': f"Error in {self.name}: {error_msg}",
                'agent_name': self.name,
                'error': error_msg
            }
    
    def _format_input(self, input_text: str, context: Optional[Dict[str, Any]]) -> str:
        """Format input with context information."""
        if context:
            context_str = "\n".join([f"{k}: {v}" for k, v in context.items()])
            return f"{input_text}\n\nContext:\n{context_str}"
        return input_text
    
    def update_memory(self, messages: List[Dict[str, str]]):
        """Update agent memory with conversation history."""
        for msg in messages:
            if msg.get('role') == 'user':
                self.memory.chat_memory.add_user_message(msg.get('content', ''))
            elif msg.get('role') == 'assistant':
                self.memory.chat_memory.add_ai_message(msg.get('content', ''))

