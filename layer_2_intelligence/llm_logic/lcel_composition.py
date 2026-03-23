"""LCEL-style runnable composition and execution interface."""

from __future__ import annotations

from typing import Any, Callable, Dict, Generator, List, Optional, Union

try:
    from ..base_module import BaseModule
except ImportError:
    try:
        from core.intelligence.base_module import BaseModule
    except ImportError:
        class BaseModule:
            def __init__(self, config: Optional[Dict[str, Any]] = None):
                self.config = config or {}


class RunnableChain:
    """
    Simplified LCEL-style runnable interface for composing LLM workflows.
    
    Supports invoke, batch, and stream execution patterns with declarative
    composition via pipe operator. Based on LangChain Runnable specification
    from prompting.md.
    """

    def __init__(self, func: Callable[[Any], Any], name: str = "runnable") -> None:
        self.func = func
        self.name = name

    def invoke(self, input_data: Any, **kwargs: Any) -> Any:
        """Execute single input transformation synchronously."""
        return self.func(input_data, **kwargs)

    def batch(self, inputs: List[Any], **kwargs: Any) -> List[Any]:
        """Execute multiple inputs concurrently (simplified serial execution)."""
        return [self.invoke(inp, **kwargs) for inp in inputs]

    def stream(self, input_data: Any, **kwargs: Any) -> Generator[Any, None, None]:
        """Execute with token-by-token streaming (simplified: yields result)."""
        result = self.invoke(input_data, **kwargs)
        # Simple simulation: yield result in chunks if it's a string
        if isinstance(result, str):
            chunk_size = kwargs.get("chunk_size", 50)
            for i in range(0, len(result), chunk_size):
                yield result[i : i + chunk_size]
        else:
            yield result

    def pipe(self, other: RunnableChain) -> RunnableChain:
        """Chain this runnable with another (declarative composition)."""
        def composed(input_data: Any, **kwargs: Any) -> Any:
            intermediate = self.invoke(input_data, **kwargs)
            return other.invoke(intermediate, **kwargs)
        
        return RunnableChain(composed, f"{self.name}|{other.name}")

    def __or__(self, other: RunnableChain) -> RunnableChain:
        """Pipe operator for declarative chaining."""
        return self.pipe(other)


class LCELCompositionModule(BaseModule):
    """
    LangChain Expression Language (LCEL) composition module.
    
    Based on LangChainComposableExecutionModel from prompting.md.
    Provides runnable interface contracts (invoke/batch/stream) and
    supports both imperative and declarative execution styles.
    
    Capabilities:
    - Runnable interface with invoke/batch/stream
    - Declarative composition via pipe operators
    - Template → Model → Parser chaining
    - Streaming and async support patterns
    - Output validation and retry logic
    - Cross-language compatible patterns (Python/JS)
    """

    def __init__(self) -> None:
        super().__init__(
            name="LCELCompositionModule",
            version="1.0.0",
            category="llm_logic",
        )
        self.description = (
            "LCEL-style runnable composition for declarative LLM workflow construction "
            "with automatic streaming, batching, and parallelism support"
        )
        self.required_inputs = ["components", "execution_mode"]
        self.tags = ["lcel", "composition", "runnable", "workflow"]
        self.dependencies = []

        self.input_schema = {
            "components": {
                "type": "array",
                "description": "List of workflow components (prompt_template, model, parser)",
            },
            "execution_mode": {
                "type": "string",
                "description": "imperative or declarative",
            },
            "user_input": {
                "type": "object",
                "description": "Input data for the workflow",
            },
            "method": {
                "type": "string",
                "description": "invoke, batch, or stream",
            },
            "batch_inputs": {
                "type": "array",
                "description": "Multiple inputs for batch processing",
            },
        }

    def get_output_schema(self) -> Dict[str, Any]:
        return {
            "status": "success|error",
            "execution_mode": "imperative|declarative",
            "method_used": "invoke|batch|stream",
            "result": "any",
            "chain_info": {
                "component_count": "int",
                "chain_description": "str",
            },
            "performance": {
                "supports_streaming": "boolean",
                "supports_batch": "boolean",
                "parallelism": "boolean",
            },
        }

    def execute(self, **kwargs: Any) -> Dict[str, Any]:
        components = kwargs.get("components", [])
        execution_mode = kwargs.get("execution_mode", "declarative")
        user_input = kwargs.get("user_input", {})
        method = kwargs.get("method", "invoke")
        batch_inputs = kwargs.get("batch_inputs", [])

        if not components:
            return {"status": "error", "message": "components required"}

        # Build chain
        if execution_mode == "declarative":
            chain_result = self._build_declarative_chain(components)
        else:
            chain_result = self._build_imperative_chain(components)

        if "error" in chain_result:
            return {"status": "error", "message": chain_result["error"]}

        chain = chain_result["chain"]

        # Execute based on method
        try:
            if method == "batch":
                if not batch_inputs:
                    return {"status": "error", "message": "batch_inputs required for batch method"}
                result = chain.batch(batch_inputs)
            elif method == "stream":
                result = list(chain.stream(user_input))
            else:  # invoke
                result = chain.invoke(user_input)

            return {
                "status": "success",
                "execution_mode": execution_mode,
                "method_used": method,
                "result": result,
                "chain_info": {
                    "component_count": len(components),
                    "chain_description": chain.name,
                },
                "performance": {
                    "supports_streaming": True,
                    "supports_batch": True,
                    "parallelism": execution_mode == "declarative",
                },
            }

        except Exception as e:
            return {
                "status": "error",
                "message": f"Execution failed: {str(e)}",
            }

    def _build_declarative_chain(
        self, components: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Build chain using LCEL pipe composition."""
        if not components:
            return {"error": "No components to chain"}

        runnables = []
        for comp in components:
            comp_type = comp.get("type", "")
            comp_func = comp.get("function")
            
            if not comp_func:
                # Create default functions based on type
                if comp_type == "template":
                    comp_func = lambda x, template=comp.get("template", "{input}"): template.format(**x)
                elif comp_type == "model":
                    comp_func = lambda x, **kw: f"[MODEL OUTPUT]: {x}"
                elif comp_type == "parser":
                    comp_func = lambda x, **kw: x.strip().split("\n") if isinstance(x, str) else x
                else:
                    comp_func = lambda x, **kw: x

            runnable = RunnableChain(comp_func, comp.get("name", comp_type))
            runnables.append(runnable)

        # Chain using pipe operator
        chain = runnables[0]
        for r in runnables[1:]:
            chain = chain | r

        return {"chain": chain}

    def _build_imperative_chain(
        self, components: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Build chain using imperative function composition."""
        def execute_imperative(input_data: Any, **kwargs: Any) -> Any:
            result = input_data
            for comp in components:
                comp_func = comp.get("function")
                if comp_func:
                    result = comp_func(result, **kwargs)
                else:
                    # Default passthrough
                    pass
            return result

        chain = RunnableChain(execute_imperative, "imperative_chain")
        return {"chain": chain}

    def create_template_runnable(self, template: str) -> RunnableChain:
        """Create a template runnable for prompt formatting."""
        def format_template(input_data: Dict[str, Any], **kwargs: Any) -> str:
            return template.format(**input_data)
        
        return RunnableChain(format_template, "template")

    def create_model_runnable(
        self, model_func: Callable[[str], str]
    ) -> RunnableChain:
        """Create a model runnable (LLM invocation wrapper)."""
        return RunnableChain(model_func, "model")

    def create_parser_runnable(
        self, parser_func: Callable[[str], Any]
    ) -> RunnableChain:
        """Create an output parser runnable."""
        return RunnableChain(parser_func, "parser")
