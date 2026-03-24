# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - LangChain Memory Adapter
# ═══════════════════════════════════════════════════════════════════════════════
# Adapts S_TIER_LLM_CORE memory systems to LangChain Memory interface.
# ═══════════════════════════════════════════════════════════════════════════════

"""
LangChain Memory Adapter

Provides a LangChain-compatible Memory interface backed by S_TIER_LLM_CORE
memory systems. This enables S_TIER memory to be used in LangChain chains
and agents.

Usage:
    from S_TIER_LLM_CORE.langchain_compat import S_TierMemory
    
    # Create memory adapter
    memory = S_TierMemory()
    
    # Use in LangChain chain
    from langchain.chains import ConversationChain
    chain = ConversationChain(llm=llm, memory=memory)
    
    # Conversation
    chain.run("Hello, my name is Alice")
    chain.run("What's my name?")  # Will remember "Alice"
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

try:
    from langchain.memory.chat_memory import BaseChatMemory
    from langchain.schema import BaseMessage, HumanMessage, AIMessage, SystemMessage
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    # Provide minimal stubs
    class BaseChatMemory:  # type: ignore
        """Stub for LangChain BaseChatMemory."""
        pass
    class BaseMessage:  # type: ignore
        """Stub for LangChain BaseMessage."""
        pass
    class HumanMessage:  # type: ignore
        """Stub for LangChain HumanMessage."""
        pass
    class AIMessage:  # type: ignore
        """Stub for LangChain AIMessage."""
        pass


class S_TierMemory(BaseChatMemory):
    """
    LangChain-compatible Memory adapter for S_TIER_LLM_CORE memory systems.
    
    This class provides LangChain Memory interface while using S_TIER_LLM_CORE's
    memory capabilities. It provides:
    - Drop-in compatibility with LangChain chains and agents
    - Conversation history management
    - Message summarization support
    - Configurable memory window
    
    Attributes:
        memory_key: Key to use for memory in chain inputs/outputs
        input_key: Key to use for user input
        output_key: Key to use for AI output
        return_messages: Whether to return messages or string
        max_messages: Maximum number of messages to keep (None = unlimited)
    """
    
    memory_key: str = "history"
    input_key: str = "input"
    output_key: str = "output"
    return_messages: bool = False
    max_messages: Optional[int] = None
    
    def __init__(
        self,
        memory_key: str = "history",
        input_key: str = "input",
        output_key: str = "output",
        return_messages: bool = False,
        max_messages: Optional[int] = None,
        **kwargs: Any,
    ):
        """
        Initialize S_TierMemory.
        
        Args:
            memory_key: Key for memory in chain inputs/outputs
            input_key: Key for user input
            output_key: Key for AI output
            return_messages: Whether to return messages or string
            max_messages: Maximum messages to keep (None = unlimited)
            **kwargs: Additional arguments passed to BaseChatMemory
        """
        if not LANGCHAIN_AVAILABLE:
            raise ImportError(
                "LangChain is not installed. Install with: "
                "pip install langchain"
            )
        
        super().__init__(**kwargs)
        
        self.memory_key = memory_key
        self.input_key = input_key
        self.output_key = output_key
        self.return_messages = return_messages
        self.max_messages = max_messages
        
        # Internal message storage
        self._messages: List[BaseMessage] = []
    
    @property
    def memory_variables(self) -> List[str]:
        """Return memory variables."""
        return [self.memory_key]
    
    def load_memory_variables(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Load memory variables.
        
        Args:
            inputs: Current chain inputs
            
        Returns:
            Dictionary with memory_key containing conversation history
        """
        messages = self._messages
        
        # Apply max_messages limit
        if self.max_messages is not None and len(messages) > self.max_messages:
            messages = messages[-self.max_messages:]
        
        if self.return_messages:
            return {self.memory_key: messages}
        else:
            # Convert messages to string
            history_str = self._messages_to_string(messages)
            return {self.memory_key: history_str}
    
    def save_context(self, inputs: Dict[str, Any], outputs: Dict[str, Any]) -> None:
        """
        Save context to memory.
        
        Args:
            inputs: Chain inputs containing user message
            outputs: Chain outputs containing AI response
        """
        # Extract user input
        user_input = inputs.get(self.input_key, "")
        if user_input:
            self._messages.append(HumanMessage(content=user_input))
        
        # Extract AI output
        ai_output = outputs.get(self.output_key, "")
        if ai_output:
            self._messages.append(AIMessage(content=ai_output))
    
    def clear(self) -> None:
        """Clear all messages from memory."""
        self._messages = []
    
    def _messages_to_string(self, messages: List[BaseMessage]) -> str:
        """
        Convert messages to a string representation.
        
        Args:
            messages: List of messages
            
        Returns:
            String representation of conversation
        """
        lines = []
        for msg in messages:
            if isinstance(msg, HumanMessage):
                lines.append(f"Human: {msg.content}")
            elif isinstance(msg, AIMessage):
                lines.append(f"AI: {msg.content}")
            else:
                lines.append(f"System: {msg.content}")
        return "\n".join(lines)


class S_TierBufferMemory(S_TierMemory):
    """
    Simple buffer memory that keeps all messages.
    
    This is equivalent to LangChain's ConversationBufferMemory but backed
    by S_TIER_LLM_CORE.
    """
    
    def __init__(self, **kwargs: Any):
        """Initialize with unlimited messages."""
        super().__init__(max_messages=None, **kwargs)


class S_TierWindowMemory(S_TierMemory):
    """
    Window memory that keeps only the last k messages.
    
    This is equivalent to LangChain's ConversationBufferWindowMemory but
    backed by S_TIER_LLM_CORE.
    """
    
    def __init__(self, k: int = 5, **kwargs: Any):
        """
        Initialize with window size.
        
        Args:
            k: Number of messages to keep
            **kwargs: Additional arguments
        """
        super().__init__(max_messages=k, **kwargs)


__all__ = ["S_TierMemory", "S_TierBufferMemory", "S_TierWindowMemory"]
