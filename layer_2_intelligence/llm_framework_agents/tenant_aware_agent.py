"""
Tenant-Aware Agent Base Classes

Provides base classes for agents with mandatory tenant context.
All agent operations automatically enforce tenant isolation.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, List
from ..security.tenant_context import (
    TenantContext,
    TenantIdentity,
    requires_tenant,
    TenantContextError
)


class TenantAwareAgent(ABC):
    """
    Base class for all agents with mandatory tenant context.
    
    Key Design:
    - Constructor requires TenantIdentity (cannot create without tenant)
    - All operations automatically have tenant context
    - Subclasses cannot bypass tenant enforcement
    
    Example:
        >>> class MyAgent(TenantAwareAgent):
        ...     def _initialize(self):
        ...         self.tools = load_tools()
        ...
        ...     def _execute_impl(self, task: str, **kwargs):
        ...         tenant = TenantContext.require()
        ...         return process_task(task)
        ...
        >>> tenant = TenantIdentity(...)
        >>> agent = MyAgent(tenant=tenant)
        >>> result = agent.execute("task description")
    """
    
    def __init__(
        self, 
        tenant: TenantIdentity,
        config: Optional[Dict[str, Any]] = None,
        name: Optional[str] = None
    ):
        """
        Initialize agent with tenant identity.
        
        Args:
            tenant: Required tenant identity. Cannot be None.
            config: Optional agent configuration
            name: Optional agent name
            
        Raises:
            TypeError: If tenant is not TenantIdentity instance
        """
        if not isinstance(tenant, TenantIdentity):
            raise TypeError(f"tenant must be TenantIdentity instance, got {type(tenant)}")
        
        self._tenant = tenant
        self._config = config or {}
        self._name = name or self.__class__.__name__
        
        # Validate tenant context and initialize
        with TenantContext.activate(self._tenant):
            self._initialize()
    
    @abstractmethod
    def _initialize(self):
        """
        Subclass initialization hook.
        Called within tenant context scope.
        
        Override this to set up agent-specific resources.
        Tenant context is GUARANTEED to be active when this is called.
        """
        pass
    
    @property
    def tenant(self) -> TenantIdentity:
        """Get agent's tenant identity (read-only)."""
        return self._tenant
    
    @property
    def name(self) -> str:
        """Get agent name."""
        return self._name
    
    @property
    def config(self) -> Dict[str, Any]:
        """Get agent configuration."""
        return self._config
    
    @requires_tenant
    def execute(self, task: str, **kwargs) -> Any:
        """
        Execute agent task with tenant context.
        
        Automatically activates tenant context for the entire execution.
        
        Args:
            task: Task description or command
            **kwargs: Additional task parameters
            
        Returns:
            Task execution result
        """
        with TenantContext.activate(self._tenant):
            return self._execute_impl(task, **kwargs)
    
    @abstractmethod
    def _execute_impl(self, task: str, **kwargs) -> Any:
        """
        Implementation of agent execution.
        
        Tenant context is GUARANTEED to be active when this is called.
        Subclasses can safely call TenantContext.require().
        
        Args:
            task: Task description
            **kwargs: Task parameters
            
        Returns:
            Execution result
        """
        pass
    
    @requires_tenant
    def get_state(self) -> Dict[str, Any]:
        """
        Get agent state with tenant context.
        
        Returns:
            Agent state dictionary
        """
        tenant = TenantContext.require()
        
        return {
            'tenant_id': tenant.tenant_id,
            'agent_name': self._name,
            'agent_type': self.__class__.__name__,
            'config': self._config
        }
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(tenant={self._tenant.tenant_id}, name={self._name})"


class AgentWithMemory(TenantAwareAgent):
    """
    Agent with tenant-scoped memory support.
    
    Provides convenience methods for memory operations.
    """
    
    def __init__(
        self,
        tenant: TenantIdentity,
        config: Optional[Dict[str, Any]] = None,
        name: Optional[str] = None,
        memory_store: Optional[Any] = None
    ):
        """
        Initialize agent with memory support.
        
        Args:
            tenant: Tenant identity
            config: Agent configuration
            name: Agent name
            memory_store: Optional memory store instance
        """
        self._memory_store = memory_store
        super().__init__(tenant, config, name)
    
    @requires_tenant
    def get_memory(self, session_id: str) -> Dict[str, Any]:
        """
        Retrieve agent memory for session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Memory data
        """
        tenant = TenantContext.require()
        
        if self._memory_store is None:
            return {}
        
        # Delegate to tenant-aware memory store
        return self._memory_store.get_memory(tenant, session_id)
    
    @requires_tenant
    def store_memory(self, session_id: str, data: Dict[str, Any]):
        """
        Store agent memory for session.
        
        Args:
            session_id: Session identifier
            data: Memory data to store
        """
        tenant = TenantContext.require()
        
        if self._memory_store is None:
            return
        
        self._memory_store.store_memory(tenant, session_id, data)
    
    @requires_tenant
    def clear_memory(self, session_id: str):
        """
        Clear agent memory for session.
        
        Args:
            session_id: Session identifier
        """
        tenant = TenantContext.require()
        
        if self._memory_store is None:
            return
        
        self._memory_store.clear_memory(tenant, session_id)


class AgentWithRAG(TenantAwareAgent):
    """
    Agent with tenant-scoped RAG (Retrieval-Augmented Generation) support.
    
    Provides convenience methods for knowledge base operations.
    """
    
    def __init__(
        self,
        tenant: TenantIdentity,
        config: Optional[Dict[str, Any]] = None,
        name: Optional[str] = None,
        rag_store: Optional[Any] = None,
        collection: str = "default"
    ):
        """
        Initialize agent with RAG support.
        
        Args:
            tenant: Tenant identity
            config: Agent configuration
            name: Agent name
            rag_store: Optional RAG store instance
            collection: RAG collection name
        """
        self._rag_store = rag_store
        self._collection = collection
        super().__init__(tenant, config, name)
    
    @requires_tenant
    def search_knowledge(
        self, 
        query: str,
        top_k: int = 10,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search agent's knowledge base (RAG).
        
        Args:
            query: Search query
            top_k: Number of results to return
            filters: Optional search filters
            
        Returns:
            List of search results
        """
        tenant = TenantContext.require()
        
        if self._rag_store is None:
            return []
        
        return self._rag_store.search(
            tenant=tenant,
            query=query,
            collection=f"agent_{self._name}_{self._collection}",
            top_k=top_k,
            filters=filters
        )
    
    @requires_tenant
    def index_knowledge(
        self,
        documents: List[Dict[str, Any]],
        metadata: Optional[Dict[str, Any]] = None
    ) -> int:
        """
        Index documents into agent's knowledge base.
        
        Args:
            documents: List of documents to index
            metadata: Optional metadata
            
        Returns:
            Number of documents indexed
        """
        tenant = TenantContext.require()
        
        if self._rag_store is None:
            return 0
        
        return self._rag_store.index_documents(
            tenant=tenant,
            documents=documents,
            collection=f"agent_{self._name}_{self._collection}",
            metadata=metadata
        )


class AgentFactory:
    """
    Factory for creating tenant-aware agents.
    
    Ensures all agents are properly initialized with tenant context.
    """
    
    def __init__(self):
        self._agent_registry: Dict[str, type] = {}
    
    def register(self, agent_type: str, agent_class: type):
        """
        Register an agent class.
        
        Args:
            agent_type: Unique agent type identifier
            agent_class: Agent class (must inherit from TenantAwareAgent)
        """
        if not issubclass(agent_class, TenantAwareAgent):
            raise TypeError(f"{agent_class} must inherit from TenantAwareAgent")
        
        self._agent_registry[agent_type] = agent_class
    
    def create(
        self,
        agent_type: str,
        tenant: TenantIdentity,
        **kwargs
    ) -> TenantAwareAgent:
        """
        Create agent instance with tenant context.
        
        All agents MUST be created through this factory to ensure
        tenant context is properly initialized.
        
        Args:
            agent_type: Type of agent to create
            tenant: Tenant identity
            **kwargs: Agent-specific configuration
            
        Returns:
            Agent instance
            
        Raises:
            ValueError: If agent_type is not registered
            TypeError: If tenant is not TenantIdentity
        """
        if not isinstance(tenant, TenantIdentity):
            raise TypeError("tenant required for agent creation")
        
        if agent_type not in self._agent_registry:
            raise ValueError(
                f"Unknown agent type: {agent_type}. "
                f"Available: {list(self._agent_registry.keys())}"
            )
        
        agent_class = self._agent_registry[agent_type]
        
        # Create agent with tenant
        with TenantContext.activate(tenant):
            agent = agent_class(tenant=tenant, **kwargs)
        
        return agent
    
    def list_types(self) -> List[str]:
        """List all registered agent types."""
        return list(self._agent_registry.keys())


# Global agent factory instance
_global_agent_factory = AgentFactory()


def register_agent(agent_type: str):
    """
    Decorator to register an agent class with the global factory.
    
    Example:
        >>> @register_agent('research')
        ... class ResearchAgent(TenantAwareAgent):
        ...     def _initialize(self):
        ...         pass
        ...
        ...     def _execute_impl(self, task: str, **kwargs):
        ...         return "result"
    """
    def decorator(agent_class: type):
        _global_agent_factory.register(agent_type, agent_class)
        return agent_class
    return decorator


def create_agent(
    agent_type: str,
    tenant: TenantIdentity,
    **kwargs
) -> TenantAwareAgent:
    """
    Create agent using global factory.
    
    Args:
        agent_type: Type of agent
        tenant: Tenant identity
        **kwargs: Agent configuration
        
    Returns:
        Agent instance
    """
    return _global_agent_factory.create(agent_type, tenant, **kwargs)


def get_agent_factory() -> AgentFactory:
    """Get global agent factory instance."""
    return _global_agent_factory


__all__ = [
    'TenantAwareAgent',
    'AgentWithMemory',
    'AgentWithRAG',
    'AgentFactory',
    'register_agent',
    'create_agent',
    'get_agent_factory',
]
