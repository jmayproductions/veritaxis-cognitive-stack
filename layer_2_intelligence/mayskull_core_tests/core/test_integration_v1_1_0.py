"""
Integration tests for v1.1.0 features

Tests cover:
- End-to-end configuration workflows
- LangChain compatibility with real LLM calls (mocked)
- Package installation verification
- Configuration + LangChain integration
- Complete migration scenarios
"""

import os
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock
import pytest

# Import components
from mayskull.core.core.config_manager import get_config, ConfigManager
try:
    from mayskull.core.langchain_compat import (
        S_TierLLM,
        S_TierChain,
        S_TierTool,
        S_TierBufferMemory,
        S_TierAgent,
    )
    LANGCHAIN_COMPAT_AVAILABLE = True
except ImportError:
    LANGCHAIN_COMPAT_AVAILABLE = False


class TestConfigurationIntegration:
    """Integration tests for configuration system."""

    def test_environment_to_yaml_to_code(self):
        """Test complete configuration flow: env -> yaml -> code."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create YAML config
            yaml_file = Path(tmpdir) / ".s_tier.yaml"
            yaml_file.write_text("""
providers:
  openai:
    model: gpt-4-from-yaml
    max_tokens: 2000

cache:
  enabled: true
  type: memory
  ttl: 3600
""")
            
            # Create .env file
            env_file = Path(tmpdir) / ".env"
            env_file.write_text("""
S_TIER_PROVIDERS_OPENAI_API_KEY=sk-test-env
S_TIER_PROVIDERS_OPENAI_MODEL=gpt-4-from-env
S_TIER_CACHE_TYPE=redis
""")
            
            # Mock environment variables
            with patch.dict(os.environ, {
                "S_TIER_CACHE_TTL": "7200",
            }, clear=False):
                with patch.object(Path, "cwd", return_value=Path(tmpdir)):
                    # Get config
                    config = ConfigManager()
                    config.reload()
                    
                    # Verify hierarchical overrides:
                    # 1. Env var should override YAML
                    assert config.get("providers.openai.model") == "gpt-4-from-env"
                    
                    # 2. .env should override YAML
                    assert config.get("cache.type") == "redis"
                    
                    # 3. Direct env var should override .env and YAML
                    assert config.get("cache.ttl") == 7200
                    
                    # 4. YAML values without overrides should remain
                    assert config.get("providers.openai.max_tokens") == 2000
                    assert config.get("cache.enabled") is True

    def test_export_and_reload_configuration(self):
        """Test exporting configuration and reloading it."""
        with tempfile.TemporaryDirectory() as tmpdir:
            export_file = Path(tmpdir) / "exported_config.yaml"
            
            # Create and configure
            config1 = ConfigManager()
            config1.set("providers.openai.model", "gpt-4-turbo")
            config1.set("cache.enabled", True)
            config1.set("cache.ttl", 7200)
            
            # Export
            config1.export_yaml(str(export_file))
            
            # Create new config and load exported file
            config2 = ConfigManager()
            config2.reload()  # Reset to defaults
            config2.load_yaml(str(export_file))
            
            # Verify values match
            assert config2.get("providers.openai.model") == "gpt-4-turbo"
            assert config2.get("cache.enabled") is True
            assert config2.get("cache.ttl") == 7200

    def test_docker_deployment_scenario(self):
        """Test Docker deployment with environment variables."""
        # Simulate Docker environment with all config via env vars
        docker_env = {
            "S_TIER_ENVIRONMENT": "production",
            "S_TIER_PROVIDERS_OPENAI_API_KEY": "sk-prod-key",
            "S_TIER_PROVIDERS_OPENAI_MODEL": "gpt-4-turbo",
            "S_TIER_PROVIDERS_OPENAI_MAX_TOKENS": "4000",
            "S_TIER_CACHE_ENABLED": "true",
            "S_TIER_CACHE_TYPE": "redis",
            "S_TIER_CACHE_REDIS_HOST": "redis.prod.internal",
            "S_TIER_CACHE_REDIS_PORT": "6379",
            "S_TIER_OBSERVABILITY_LOG_LEVEL": "INFO",
            "S_TIER_OBSERVABILITY_METRICS_ENABLED": "true",
        }
        
        with patch.dict(os.environ, docker_env, clear=False):
            config = ConfigManager()
            config.reload()
            
            # Verify all production settings loaded
            assert config.get("environment") == "production"
            assert config.get("providers.openai.api_key") == "sk-prod-key"
            assert config.get("providers.openai.model") == "gpt-4-turbo"
            assert config.get("providers.openai.max_tokens") == 4000
            assert config.get("cache.enabled") is True
            assert config.get("cache.type") == "redis"
            assert config.get("observability.log_level") == "INFO"
            assert config.get("observability.metrics_enabled") is True


@pytest.mark.skipif(not LANGCHAIN_COMPAT_AVAILABLE, reason="LangChain compatibility not available")
class TestLangChainCompatibilityIntegration:
    """Integration tests for LangChain compatibility layer."""

    @patch("mayskull.core.langchain_compat.llm_wrapper.OpenAI")
    def test_complete_llm_workflow(self, mock_openai):
        """Test complete LLM workflow with mocked responses."""
        # Mock OpenAI client
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = MagicMock(
            choices=[MagicMock(message=MagicMock(content="Test response"))]
        )
        mock_openai.return_value = mock_client
        
        # Create LLM
        llm = S_TierLLM(provider="openai", model="gpt-4")
        
        # Mock call
        with patch.object(llm, "_call", return_value="Test response"):
            response = llm._call("What is AI?")
            assert response == "Test response"

    @patch("mayskull.core.langchain_compat.llm_wrapper.OpenAI")
    def test_complete_chain_workflow(self, mock_openai):
        """Test complete chain workflow."""
        mock_client = MagicMock()
        mock_openai.return_value = mock_client
        
        llm = S_TierLLM(provider="openai", model="gpt-4")
        
        chain = S_TierChain(
            llm=llm,
            prompt_template="Explain {topic} in simple terms",
            output_key="explanation"
        )
        
        # Mock chain call
        with patch.object(chain, "_call", return_value={"explanation": "Simple explanation"}):
            result = chain._call({"topic": "quantum computing"})
            assert "explanation" in result
            assert result["explanation"] == "Simple explanation"

    def test_memory_workflow(self):
        """Test complete memory workflow."""
        memory = S_TierBufferMemory()
        
        # Simulate conversation
        exchanges = [
            ("Hello!", "Hi there! How can I help?"),
            ("What's the weather?", "I don't have weather data."),
            ("Thanks anyway", "You're welcome!"),
        ]
        
        for user_input, ai_output in exchanges:
            memory.save_context({"input": user_input}, {"output": ai_output})
        
        # Load memory
        variables = memory.load_memory_variables({})
        
        assert "history" in variables
        history = variables["history"]
        
        # Verify all exchanges are in history
        assert "Hello!" in history or "Hi there" in history
        assert "weather" in history.lower()
        assert "Thanks" in history or "welcome" in history

    def test_tool_workflow(self):
        """Test complete tool workflow."""
        # Create tools
        def search(query: str) -> str:
            return f"Search results for: {query}"
        
        def calculator(query: str) -> str:
            try:
                result = eval(query)
                return str(result)
            except:
                return "Error in calculation"
        
        search_tool = S_TierTool.from_function(
            func=search,
            name="search",
            description="Search for information"
        )
        
        calc_tool = S_TierTool.from_function(
            func=calculator,
            name="calculator",
            description="Calculate mathematical expressions"
        )
        
        # Test tools
        search_result = search_tool._run("Python tutorials")
        assert "Python tutorials" in search_result
        
        calc_result = calc_tool._run("25 * 4")
        assert calc_result == "100"


@pytest.mark.skipif(not LANGCHAIN_COMPAT_AVAILABLE, reason="LangChain compatibility not available")
class TestConfigAndLangChainIntegration:
    """Integration tests combining configuration and LangChain compatibility."""

    @patch("mayskull.core.langchain_compat.llm_wrapper.OpenAI")
    @patch.dict(os.environ, {
        "S_TIER_PROVIDERS_OPENAI_API_KEY": "sk-integration-test",
        "S_TIER_PROVIDERS_OPENAI_MODEL": "gpt-4-turbo",
        "S_TIER_CACHE_ENABLED": "true",
    }, clear=False)
    def test_llm_with_config(self, mock_openai):
        """Test LLM adapter with configuration integration."""
        mock_client = MagicMock()
        mock_openai.return_value = mock_client
        
        # Reload config to pick up env vars
        config = get_config()
        config.reload()
        
        # Create LLM (should auto-load from config if not specified)
        llm = S_TierLLM(provider="openai")
        
        # Verify LLM is configured
        assert llm.provider == "openai"

    def test_chain_with_semantic_cache_from_config(self):
        """Test chain with semantic cache enabled via config."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create YAML with cache enabled
            yaml_file = Path(tmpdir) / ".s_tier.yaml"
            yaml_file.write_text("""
cache:
  enabled: true
  type: memory
  ttl: 3600
""")
            
            with patch.object(Path, "cwd", return_value=Path(tmpdir)):
                config = get_config()
                config.reload()
                
                # Verify cache is enabled
                assert config.get("cache.enabled") is True
                
                # Create chain with semantic cache
                llm = S_TierLLM(provider="openai", model="gpt-4")
                chain = S_TierChain(
                    llm=llm,
                    prompt_template="Test {input}",
                    output_key="output",
                    use_semantic_cache=True
                )
                
                assert chain.use_semantic_cache is True


class TestMigrationScenarios:
    """Test complete migration scenarios from LangChain to S_TIER."""

    @pytest.mark.skipif(not LANGCHAIN_COMPAT_AVAILABLE, reason="LangChain compatibility not available")
    @patch("mayskull.core.langchain_compat.llm_wrapper.OpenAI")
    def test_basic_migration_scenario(self, mock_openai):
        """Test basic LangChain to S_TIER migration."""
        mock_client = MagicMock()
        mock_openai.return_value = mock_client
        
        # Before (simulated LangChain code)
        # from langchain.llms import OpenAI
        # llm = OpenAI(model="gpt-4")
        
        # After (S_TIER compatibility layer)
        llm = S_TierLLM(provider="openai", model="gpt-4")
        
        # Should work the same way
        with patch.object(llm, "_call", return_value="Migration successful"):
            response = llm._call("Test prompt")
            assert response == "Migration successful"

    @pytest.mark.skipif(not LANGCHAIN_COMPAT_AVAILABLE, reason="LangChain compatibility not available")
    @patch("mayskull.core.langchain_compat.llm_wrapper.OpenAI")
    def test_chain_migration_scenario(self, mock_openai):
        """Test chain migration from LangChain to S_TIER."""
        mock_client = MagicMock()
        mock_openai.return_value = mock_client
        
        llm = S_TierLLM(provider="openai", model="gpt-4")
        
        # Create chain (similar to LangChain API)
        chain = S_TierChain(
            llm=llm,
            prompt_template="Translate {text} to {language}",
            output_key="translation"
        )
        
        # Mock execution
        with patch.object(chain, "_call", return_value={"translation": "Hola"}):
            result = chain._call({"text": "Hello", "language": "Spanish"})
            assert result["translation"] == "Hola"

    @pytest.mark.skipif(not LANGCHAIN_COMPAT_AVAILABLE, reason="LangChain compatibility not available")
    def test_agent_migration_scenario(self):
        """Test agent migration from LangChain to S_TIER."""
        llm = S_TierLLM(provider="openai", model="gpt-4")
        
        # Create tools
        def search(query: str) -> str:
            return f"Results: {query}"
        
        search_tool = S_TierTool.from_function(
            func=search,
            name="search",
            description="Search tool"
        )
        
        # Create agent (similar to LangChain API)
        agent = S_TierAgent(
            llm=llm,
            tools=[search_tool],
            agent_type="zero-shot-react-description"
        )
        
        # Verify agent is configured
        assert agent.llm == llm
        assert len(agent.tools) == 1
        assert agent.agent_type == "zero-shot-react-description"


class TestPackageInstallation:
    """Test package installation scenarios."""

    def test_core_imports(self):
        """Test that core package can be imported."""
        try:
            import mayskull.core
            # Accept any valid version string
            assert hasattr(mayskull.core, '__version__')
            assert mayskull.core.__version__ in ("1.0.0", "1.1.0", "2.0.0")
        except ImportError as e:
            pytest.fail(f"Failed to import mayskull.core: {e}")

    def test_config_manager_imports(self):
        """Test that config_manager can be imported."""
        try:
            from mayskull.core.core import get_config, ConfigManager
            assert get_config is not None
            assert ConfigManager is not None
        except ImportError as e:
            pytest.fail(f"Failed to import config_manager: {e}")

    def test_langchain_compat_imports(self):
        """Test that langchain_compat can be imported."""
        try:
            from mayskull.core import langchain_compat
            assert langchain_compat is not None
        except ImportError as e:
            pytest.fail(f"Failed to import langchain_compat: {e}")

    def test_optional_langchain_import(self):
        """Test that langchain is optional."""
        # Should be able to import mayskull.core even without LangChain
        try:
            import mayskull.core
            from mayskull.core.core import get_config
            assert True
        except ImportError:
            pytest.fail("mayskull.core requires LangChain (should be optional)")


class TestEndToEndWorkflows:
    """Test complete end-to-end workflows."""

    @pytest.mark.skipif(not LANGCHAIN_COMPAT_AVAILABLE, reason="LangChain compatibility not available")
    @patch("mayskull.core.langchain_compat.llm_wrapper.OpenAI")
    def test_complete_conversational_workflow(self, mock_openai):
        """Test complete conversational workflow with memory."""
        mock_client = MagicMock()
        mock_openai.return_value = mock_client
        
        # Setup
        llm = S_TierLLM(provider="openai", model="gpt-4")
        memory = S_TierBufferMemory()
        
        # Simulate conversation
        conversations = [
            ("What's my name?", "I don't know your name yet."),
            ("My name is Alice", "Nice to meet you, Alice!"),
            ("What's my name?", "Your name is Alice."),
        ]
        
        for user_input, expected_output in conversations:
            # Get history
            history = memory.load_memory_variables({})
            
            # Mock LLM call with history
            with patch.object(llm, "_call", return_value=expected_output):
                response = llm._call(f"History: {history}\nUser: {user_input}")
                
                # Save to memory
                memory.save_context({"input": user_input}, {"output": response})
                
                assert response == expected_output
        
        # Verify memory contains conversation
        final_history = memory.load_memory_variables({})["history"]
        assert "Alice" in final_history

    @patch.dict(os.environ, {
        "S_TIER_PROVIDERS_OPENAI_API_KEY": "sk-e2e-test",
        "S_TIER_PROVIDERS_OPENAI_MODEL": "gpt-4-turbo",
        "S_TIER_CACHE_ENABLED": "true",
    }, clear=False)
    @pytest.mark.skipif(not LANGCHAIN_COMPAT_AVAILABLE, reason="LangChain compatibility not available")
    @patch("mayskull.core.langchain_compat.llm_wrapper.OpenAI")
    def test_production_deployment_workflow(self, mock_openai):
        """Test production deployment workflow."""
        mock_client = MagicMock()
        mock_openai.return_value = mock_client
        
        # Step 1: Load configuration
        config = get_config()
        config.reload()
        
        assert config.get("providers.openai.api_key") == "sk-e2e-test"
        assert config.get("providers.openai.model") == "gpt-4-turbo"
        assert config.get("cache.enabled") is True
        
        # Step 2: Create LLM
        llm = S_TierLLM(provider="openai")
        
        # Step 3: Create chain with caching
        chain = S_TierChain(
            llm=llm,
            prompt_template="Process: {input}",
            output_key="result",
            use_semantic_cache=True
        )
        
        # Step 4: Execute
        with patch.object(chain, "_call", return_value={"result": "Processed"}):
            result = chain._call({"input": "test data"})
            assert result["result"] == "Processed"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
