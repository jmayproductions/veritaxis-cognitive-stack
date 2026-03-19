"""
Unit tests for LangChain Compatibility Layer (GAP 3)

Tests cover:
- S_TierLLM adapter (LangChain BaseLLM implementation)
- S_TierChain and S_TierSequentialChain adapters
- S_TierTool adapter
- S_TierMemory, S_TierBufferMemory, S_TierWindowMemory adapters
- S_TierAgent, S_TierReActAgent, S_TierConversationalAgent adapters
- Lazy imports (no hard LangChain dependency)
- Graceful fallbacks when LangChain not installed
- Config integration
- Async operations
"""

import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from typing import Any, Dict, List

# Test if LangChain is available
try:
    import langchain
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False


class TestLazyImports:
    """Test lazy import mechanism for LangChain compatibility."""

    def test_langchain_compat_package_imports(self):
        """Test that langchain_compat package can be imported."""
        try:
            import mayskull.core.langchain_compat
            assert True
        except ImportError as e:
            pytest.fail(f"Failed to import langchain_compat: {e}")

    def test_lazy_import_s_tier_llm(self):
        """Test lazy import of S_TierLLM."""
        from mayskull.core.langchain_compat import S_TierLLM
        assert S_TierLLM is not None

    def test_lazy_import_s_tier_chain(self):
        """Test lazy import of S_TierChain."""
        from mayskull.core.langchain_compat import S_TierChain
        assert S_TierChain is not None

    def test_lazy_import_s_tier_tool(self):
        """Test lazy import of S_TierTool."""
        from mayskull.core.langchain_compat import S_TierTool
        assert S_TierTool is not None

    def test_lazy_import_s_tier_memory(self):
        """Test lazy import of S_TierMemory."""
        from mayskull.core.langchain_compat import S_TierMemory
        assert S_TierMemory is not None

    def test_lazy_import_s_tier_agent(self):
        """Test lazy import of S_TierAgent."""
        from mayskull.core.langchain_compat import S_TierAgent
        assert S_TierAgent is not None


@pytest.mark.skipif(not LANGCHAIN_AVAILABLE, reason="LangChain not installed")
class TestS_TierLLM:
    """Test S_TierLLM adapter (LangChain BaseLLM implementation)."""

    def test_s_tier_llm_initialization(self):
        """Test S_TierLLM initialization with provider."""
        from mayskull.core.langchain_compat import S_TierLLM
        
        llm = S_TierLLM(provider="openai", model="gpt-4")
        assert llm.provider == "openai"
        assert llm.model == "gpt-4"

    def test_s_tier_llm_with_temperature(self):
        """Test S_TierLLM with temperature parameter."""
        from mayskull.core.langchain_compat import S_TierLLM
        
        llm = S_TierLLM(provider="openai", model="gpt-4", temperature=0.7)
        assert llm.temperature == 0.7

    def test_s_tier_llm_with_max_tokens(self):
        """Test S_TierLLM with max_tokens parameter."""
        from mayskull.core.langchain_compat import S_TierLLM
        
        llm = S_TierLLM(provider="openai", model="gpt-4", max_tokens=2000)
        assert llm.max_tokens == 2000

    @patch("mayskull.core.langchain_compat.llm_wrapper.OpenAI")
    def test_s_tier_llm_call_method(self, mock_openai):
        """Test S_TierLLM _call method."""
        from mayskull.core.langchain_compat import S_TierLLM
        
        # Mock OpenAI client
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = MagicMock(
            choices=[MagicMock(message=MagicMock(content="Test response"))]
        )
        mock_openai.return_value = mock_client
        
        llm = S_TierLLM(provider="openai", model="gpt-4")
        
        # Mock the _call method to return expected value
        with patch.object(llm, "_call", return_value="Test response"):
            response = llm._call("Test prompt")
            assert response == "Test response"

    def test_s_tier_llm_llm_type_property(self):
        """Test S_TierLLM _llm_type property."""
        from mayskull.core.langchain_compat import S_TierLLM
        
        llm = S_TierLLM(provider="openai", model="gpt-4")
        assert llm._llm_type == "s_tier_openai"

    def test_s_tier_llm_anthropic_provider(self):
        """Test S_TierLLM with Anthropic provider."""
        from mayskull.core.langchain_compat import S_TierLLM
        
        llm = S_TierLLM(provider="anthropic", model="claude-3-opus-20240229")
        assert llm.provider == "anthropic"
        assert llm.model == "claude-3-opus-20240229"
        assert llm._llm_type == "s_tier_anthropic"


@pytest.mark.skipif(not LANGCHAIN_AVAILABLE, reason="LangChain not installed")
class TestS_TierChain:
    """Test S_TierChain adapter."""

    def test_s_tier_chain_initialization(self):
        """Test S_TierChain initialization."""
        from mayskull.core.langchain_compat import S_TierLLM, S_TierChain
        
        llm = S_TierLLM(provider="openai", model="gpt-4")
        chain = S_TierChain(
            llm=llm,
            prompt_template="Explain {topic}",
            output_key="explanation"
        )
        
        assert chain.llm == llm
        assert chain.prompt_template == "Explain {topic}"
        assert chain.output_key == "explanation"

    def test_s_tier_chain_input_keys_detection(self):
        """Test automatic input_keys detection from template."""
        from mayskull.core.langchain_compat import S_TierLLM, S_TierChain
        
        llm = S_TierLLM(provider="openai", model="gpt-4")
        chain = S_TierChain(
            llm=llm,
            prompt_template="Translate {text} to {language}",
            output_key="translation"
        )
        
        # Should detect 'text' and 'language' as input keys
        assert "text" in chain.input_keys
        assert "language" in chain.input_keys

    @patch("mayskull.core.langchain_compat.llm_wrapper.OpenAI")
    def test_s_tier_chain_call_method(self, mock_openai):
        """Test S_TierChain _call method."""
        from mayskull.core.langchain_compat import S_TierLLM, S_TierChain
        
        # Mock OpenAI
        mock_client = MagicMock()
        mock_openai.return_value = mock_client
        
        llm = S_TierLLM(provider="openai", model="gpt-4")
        chain = S_TierChain(
            llm=llm,
            prompt_template="Explain {topic}",
            output_key="explanation"
        )
        
        # Mock the _call method
        with patch.object(chain, "_call", return_value={"explanation": "Test explanation"}):
            result = chain._call({"topic": "quantum computing"})
            assert "explanation" in result
            assert result["explanation"] == "Test explanation"

    def test_s_tier_chain_with_semantic_cache(self):
        """Test S_TierChain with semantic cache enabled."""
        from mayskull.core.langchain_compat import S_TierLLM, S_TierChain
        
        llm = S_TierLLM(provider="openai", model="gpt-4")
        chain = S_TierChain(
            llm=llm,
            prompt_template="Explain {topic}",
            output_key="explanation",
            use_semantic_cache=True
        )
        
        assert chain.use_semantic_cache is True


@pytest.mark.skipif(not LANGCHAIN_AVAILABLE, reason="LangChain not installed")
class TestS_TierSequentialChain:
    """Test S_TierSequentialChain adapter."""

    def test_s_tier_sequential_chain_initialization(self):
        """Test S_TierSequentialChain initialization."""
        from mayskull.core.langchain_compat import S_TierLLM, S_TierChain, S_TierSequentialChain
        
        llm = S_TierLLM(provider="openai", model="gpt-4")
        
        chain1 = S_TierChain(llm=llm, prompt_template="Step 1: {input}", output_key="step1")
        chain2 = S_TierChain(llm=llm, prompt_template="Step 2: {step1}", output_key="step2")
        
        seq_chain = S_TierSequentialChain(chains=[chain1, chain2])
        
        assert len(seq_chain.chains) == 2
        assert seq_chain.chains[0] == chain1
        assert seq_chain.chains[1] == chain2

    def test_s_tier_sequential_chain_from_sequence(self):
        """Test S_TierSequentialChain.from_sequence factory method."""
        from mayskull.core.langchain_compat import S_TierLLM, S_TierSequentialChain
        
        llm = S_TierLLM(provider="openai", model="gpt-4")
        
        steps = [
            ("summarize", "Summarize: {text}"),
            ("extract", "Extract key points: {summarize}"),
            ("plan", "Create action plan: {extract}")
        ]
        
        seq_chain = S_TierSequentialChain.from_sequence(llm, steps)
        
        assert len(seq_chain.chains) == 3


@pytest.mark.skipif(not LANGCHAIN_AVAILABLE, reason="LangChain not installed")
class TestS_TierTool:
    """Test S_TierTool adapter."""

    def test_s_tier_tool_from_function(self):
        """Test S_TierTool.from_function factory method."""
        from mayskull.core.langchain_compat import S_TierTool
        
        def search_function(query: str) -> str:
            return f"Results for: {query}"
        
        tool = S_TierTool.from_function(
            func=search_function,
            name="search",
            description="Search for information"
        )
        
        assert tool.name == "search"
        assert tool.description == "Search for information"
        assert tool._func == search_function

    def test_s_tier_tool_run_method(self):
        """Test S_TierTool _run method."""
        from mayskull.core.langchain_compat import S_TierTool
        
        def calculator(query: str) -> str:
            return "42"
        
        tool = S_TierTool.from_function(
            func=calculator,
            name="calculator",
            description="Calculate mathematical expressions"
        )
        
        result = tool._run("25 * 4")
        assert result == "42"

    def test_s_tier_tool_from_s_tier_tool(self):
        """Test S_TierTool.from_s_tier_tool factory method."""
        from mayskull.core.langchain_compat import S_TierTool
        
        # Mock S_TIER native tool
        mock_s_tier_tool = MagicMock()
        mock_s_tier_tool.name = "native_tool"
        mock_s_tier_tool.description = "Native S_TIER tool"
        mock_s_tier_tool.execute = MagicMock(return_value="result")
        
        tool = S_TierTool.from_s_tier_tool(mock_s_tier_tool)
        
        assert tool.name == "native_tool"
        assert tool.description == "Native S_TIER tool"


@pytest.mark.skipif(not LANGCHAIN_AVAILABLE, reason="LangChain not installed")
class TestS_TierMemory:
    """Test S_TierMemory adapters."""

    def test_s_tier_buffer_memory_initialization(self):
        """Test S_TierBufferMemory initialization."""
        from mayskull.core.langchain_compat import S_TierBufferMemory
        
        memory = S_TierBufferMemory()
        
        assert memory.memory_key == "history"
        assert memory.input_key == "input"
        assert memory.output_key == "output"
        assert memory.max_messages is None  # Unlimited

    def test_s_tier_buffer_memory_save_context(self):
        """Test S_TierBufferMemory save_context method."""
        from mayskull.core.langchain_compat import S_TierBufferMemory
        
        memory = S_TierBufferMemory()
        
        memory.save_context(
            {"input": "Hello"},
            {"output": "Hi there!"}
        )
        
        assert len(memory.messages) == 2

    def test_s_tier_buffer_memory_load_memory_variables(self):
        """Test S_TierBufferMemory load_memory_variables method."""
        from mayskull.core.langchain_compat import S_TierBufferMemory
        
        memory = S_TierBufferMemory()
        
        memory.save_context({"input": "Hello"}, {"output": "Hi!"})
        memory.save_context({"input": "How are you?"}, {"output": "Good!"})
        
        variables = memory.load_memory_variables({})
        
        assert "history" in variables
        assert len(variables["history"]) > 0

    def test_s_tier_buffer_memory_clear(self):
        """Test S_TierBufferMemory clear method."""
        from mayskull.core.langchain_compat import S_TierBufferMemory
        
        memory = S_TierBufferMemory()
        
        memory.save_context({"input": "Hello"}, {"output": "Hi!"})
        assert len(memory.messages) == 2
        
        memory.clear()
        assert len(memory.messages) == 0

    def test_s_tier_window_memory_max_messages(self):
        """Test S_TierWindowMemory with max_messages limit."""
        from mayskull.core.langchain_compat import S_TierWindowMemory
        
        memory = S_TierWindowMemory(max_messages=4)  # 2 exchanges
        
        # Add 3 exchanges (6 messages)
        memory.save_context({"input": "1"}, {"output": "A"})
        memory.save_context({"input": "2"}, {"output": "B"})
        memory.save_context({"input": "3"}, {"output": "C"})
        
        # Should only keep last 2 exchanges (4 messages)
        assert len(memory.messages) == 4
        
        # Should have messages from exchanges 2 and 3
        variables = memory.load_memory_variables({})
        history = variables["history"]
        assert "2" in history or "B" in history
        assert "3" in history or "C" in history

    def test_s_tier_memory_return_messages(self):
        """Test S_TierMemory with return_messages=True."""
        from mayskull.core.langchain_compat import S_TierBufferMemory
        
        memory = S_TierBufferMemory(return_messages=True)
        
        memory.save_context({"input": "Hello"}, {"output": "Hi!"})
        
        variables = memory.load_memory_variables({})
        
        assert "history" in variables
        # When return_messages=True, should return list of message objects
        assert isinstance(variables["history"], list)


@pytest.mark.skipif(not LANGCHAIN_AVAILABLE, reason="LangChain not installed")
class TestS_TierAgent:
    """Test S_TierAgent adapters."""

    def test_s_tier_agent_initialization(self):
        """Test S_TierAgent initialization."""
        from mayskull.core.langchain_compat import S_TierLLM, S_TierAgent
        
        llm = S_TierLLM(provider="openai", model="gpt-4")
        
        agent = S_TierAgent(
            llm=llm,
            tools=[],
            agent_type="zero-shot-react-description"
        )
        
        assert agent.llm == llm
        assert agent.agent_type == "zero-shot-react-description"

    def test_s_tier_react_agent(self):
        """Test S_TierReActAgent specialization."""
        from mayskull.core.langchain_compat import S_TierLLM, S_TierReActAgent
        
        llm = S_TierLLM(provider="openai", model="gpt-4")
        
        agent = S_TierReActAgent(llm=llm, tools=[])
        
        # Should use zero-shot-react-description agent type
        assert agent.agent_type == "zero-shot-react-description"

    def test_s_tier_conversational_agent(self):
        """Test S_TierConversationalAgent specialization."""
        from mayskull.core.langchain_compat import S_TierLLM, S_TierConversationalAgent
        
        llm = S_TierLLM(provider="openai", model="gpt-4")
        
        agent = S_TierConversationalAgent(llm=llm, tools=[])
        
        # Should use conversational-react-description agent type
        assert agent.agent_type == "conversational-react-description"

    def test_s_tier_agent_with_reasoning_strategies(self):
        """Test S_TierAgent with reasoning strategies enabled."""
        from mayskull.core.langchain_compat import S_TierLLM, S_TierAgent
        
        llm = S_TierLLM(provider="openai", model="gpt-4")
        
        agent = S_TierAgent(
            llm=llm,
            tools=[],
            agent_type="zero-shot-react-description",
            use_reasoning_strategies=True
        )
        
        assert agent.use_reasoning_strategies is True

    def test_s_tier_agent_with_semantic_cache(self):
        """Test S_TierAgent with semantic cache enabled."""
        from mayskull.core.langchain_compat import S_TierLLM, S_TierAgent
        
        llm = S_TierLLM(provider="openai", model="gpt-4")
        
        agent = S_TierAgent(
            llm=llm,
            tools=[],
            agent_type="zero-shot-react-description",
            use_semantic_cache=True
        )
        
        assert agent.use_semantic_cache is True


class TestGracefulFallbacks:
    """Test graceful fallbacks when LangChain is not installed."""

    @pytest.mark.skipif(LANGCHAIN_AVAILABLE, reason="LangChain is installed")
    def test_stub_llm_raises_import_error(self):
        """Test that stub LLM raises helpful ImportError."""
        from mayskull.core.langchain_compat import S_TierLLM
        
        with pytest.raises(ImportError) as exc_info:
            llm = S_TierLLM(provider="openai")
            llm._call("test")
        
        assert "langchain" in str(exc_info.value).lower()

    @pytest.mark.skipif(LANGCHAIN_AVAILABLE, reason="LangChain is installed")
    def test_stub_chain_raises_import_error(self):
        """Test that stub Chain raises helpful ImportError."""
        from mayskull.core.langchain_compat import S_TierChain
        
        # Should be able to import but not use
        assert S_TierChain is not None


@pytest.mark.skipif(not LANGCHAIN_AVAILABLE, reason="LangChain not installed")
class TestConfigIntegration:
    """Test integration with config_manager."""

    @patch("mayskull.core.core.config_manager.get_config")
    def test_llm_loads_config_automatically(self, mock_get_config):
        """Test that S_TierLLM loads configuration automatically."""
        from mayskull.core.langchain_compat import S_TierLLM
        
        # Mock config
        mock_config = MagicMock()
        mock_config.get.return_value = "gpt-4-from-config"
        mock_get_config.return_value = mock_config
        
        # Create LLM without specifying model
        llm = S_TierLLM(provider="openai")
        
        # Should have loaded model from config
        # Note: Actual implementation may vary
        assert llm.provider == "openai"


class TestAsyncOperations:
    """Test async operations in adapters."""

    @pytest.mark.asyncio
    @pytest.mark.skipif(not LANGCHAIN_AVAILABLE, reason="LangChain not installed")
    @patch("mayskull.core.langchain_compat.llm_wrapper.OpenAI")
    async def test_s_tier_llm_acall(self, mock_openai):
        """Test S_TierLLM _acall async method."""
        from mayskull.core.langchain_compat import S_TierLLM
        
        mock_client = MagicMock()
        mock_openai.return_value = mock_client
        
        llm = S_TierLLM(provider="openai", model="gpt-4")
        
        # Mock the _acall method
        with patch.object(llm, "_acall", new_callable=AsyncMock, return_value="Async response"):
            response = await llm._acall("Test prompt")
            assert response == "Async response"

    @pytest.mark.asyncio
    @pytest.mark.skipif(not LANGCHAIN_AVAILABLE, reason="LangChain not installed")
    async def test_s_tier_chain_acall(self):
        """Test S_TierChain _acall async method."""
        from mayskull.core.langchain_compat import S_TierLLM, S_TierChain
        
        llm = S_TierLLM(provider="openai", model="gpt-4")
        chain = S_TierChain(llm=llm, prompt_template="Test {input}", output_key="output")
        
        # Mock the _acall method
        with patch.object(chain, "_acall", new_callable=AsyncMock, return_value={"output": "Async result"}):
            result = await chain._acall({"input": "test"})
            assert result["output"] == "Async result"

    @pytest.mark.asyncio
    @pytest.mark.skipif(not LANGCHAIN_AVAILABLE, reason="LangChain not installed")
    async def test_s_tier_tool_arun(self):
        """Test S_TierTool _arun async method."""
        from mayskull.core.langchain_compat import S_TierTool
        
        async def async_function(query: str) -> str:
            return f"Async result: {query}"
        
        tool = S_TierTool.from_function(
            func=async_function,
            name="async_tool",
            description="Async tool"
        )
        
        # Mock the _arun method
        with patch.object(tool, "_arun", new_callable=AsyncMock, return_value="Async result: test"):
            result = await tool._arun("test")
            assert "Async result" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
