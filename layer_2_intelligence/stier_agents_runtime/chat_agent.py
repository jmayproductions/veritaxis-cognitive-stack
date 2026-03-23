# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Chat Agent
# ═══════════════════════════════════════════════════════════════════════════════
# Conversational agent for multi-turn dialogue.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, ClassVar, Dict, List, Optional, Set

from ..core import (
    BaseAgent,
    AgentConfig,
    AgentAction,
    ExecutionContext,
    Result,
    Ok,
    Err,
    CoreAgentError,
)
from ..providers import BaseProvider, ChatRequest, ChatResponse, Message


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class ConversationTurn:
    """A single turn in conversation."""
    role: str
    content: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ChatAgentConfig(AgentConfig):
    """Configuration for chat agent."""
    system_prompt: str = "You are a helpful AI assistant."
    max_history: int = 50
    temperature: float = 0.7
    max_tokens: Optional[int] = None
    include_system_in_history: bool = True


# ═══════════════════════════════════════════════════════════════════════════════
# CHAT AGENT
# ═══════════════════════════════════════════════════════════════════════════════

class ChatAgent(BaseAgent):
    """
    Conversational agent for multi-turn dialogue.
    
    Features:
    - Maintains conversation history
    - Supports multiple providers
    - System prompt customization
    - History management
    
    Example:
        provider = OpenAIProvider(api_key="...")
        agent = ChatAgent(
            provider=provider,
            config=ChatAgentConfig(
                system_prompt="You are a coding assistant."
            )
        )
        
        async with agent.lifecycle() as a:
            response = await a.chat("How do I read a file in Python?")
            print(response)
    """
    
    MODULE_NAME: ClassVar[str] = "ChatAgent"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"agent", "chat", "conversation"}
    
    def __init__(
        self,
        provider: BaseProvider,
        config: Optional[ChatAgentConfig] = None,
        **kwargs,
    ):
        """
        Initialize the chat agent.
        
        Args:
            provider: LLM provider for generation
            config: Agent configuration
            **kwargs: Additional BaseAgent arguments
        """
        agent_config = config or ChatAgentConfig()
        super().__init__(config=agent_config, **kwargs)
        
        self._provider = provider
        self._chat_config = agent_config
        self._history: List[ConversationTurn] = []
        self._session_id = self.id
    
    @property
    def history(self) -> List[ConversationTurn]:
        """Get conversation history."""
        return self._history.copy()
    
    @property
    def session_id(self) -> str:
        """Get the session ID."""
        return self._session_id
    
    def clear_history(self) -> None:
        """Clear conversation history."""
        self._history.clear()
    
    async def chat(
        self,
        message: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> Result[str, Exception]:
        """
        Send a message and get a response.
        
        Args:
            message: User message
            context: Optional additional context
            
        Returns:
            Result containing the assistant response or error
        """
        try:
            # Add user message to history
            self._history.append(ConversationTurn(
                role="user",
                content=message,
                metadata=context or {},
            ))
            
            # Build messages
            messages = self._build_messages()
            
            # Create request
            request = ChatRequest(
                messages=messages,
                model=self._chat_config.default_model,
                temperature=self._chat_config.temperature,
                max_tokens=self._chat_config.max_tokens,
            )
            
            # Get response
            result = await self._provider.chat(request)
            
            if result.is_err():
                return Err(result.error)
            
            response = result.value
            assistant_message = response.content
            
            # Add to history
            self._history.append(ConversationTurn(
                role="assistant",
                content=assistant_message,
                metadata={
                    "model": response.model,
                    "tokens": {
                        "prompt": response.usage.prompt_tokens if response.usage else 0,
                        "completion": response.usage.completion_tokens if response.usage else 0,
                    },
                },
            ))
            
            # Trim history if needed
            self._trim_history()
            
            return Ok(assistant_message)
            
        except Exception as e:
            return Err(CoreAgentError(f"Chat failed: {e}", cause=e))
    
    def _build_messages(self) -> List[Message]:
        """Build message list for API call."""
        messages: List[Message] = []
        
        # Add system prompt
        if self._chat_config.include_system_in_history:
            messages.append(Message(
                role="system",
                content=self._chat_config.system_prompt,
            ))
        
        # Add history
        for turn in self._history:
            messages.append(Message(
                role=turn.role,
                content=turn.content,
            ))
        
        return messages
    
    def _trim_history(self) -> None:
        """Trim history to max length."""
        max_turns = self._chat_config.max_history
        if len(self._history) > max_turns:
            # Keep most recent turns
            self._history = self._history[-max_turns:]
    
    # ═══════════════════════════════════════════════════════════════════════════
    # BASE AGENT IMPLEMENTATION
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def _decide_action(self, context: ExecutionContext) -> AgentAction:
        """Decide next action - for chat agent, always respond."""
        return AgentAction(
            action_type="respond",
            parameters={"input": context.inputs.get("message", "")},
        )
    
    async def _execute_action(
        self,
        action: AgentAction,
        context: ExecutionContext,
    ) -> Result[Dict[str, Any], Exception]:
        """Execute an action - for chat agent, generate response."""
        message = action.parameters.get("input", "")
        result = await self.chat(message)
        
        if result.is_ok():
            return Ok({"response": result.value})
        return Err(result.error)
    
    async def _on_initialize(self) -> None:
        """Initialize the provider if needed."""
        if hasattr(self._provider, 'initialize'):
            await self._provider.initialize()
    
    async def _on_shutdown(self) -> None:
        """Clean up."""
        if hasattr(self._provider, 'shutdown'):
            await self._provider.shutdown()
