"""
OpenTelemetry Distributed Tracing Configuration
Provides automatic instrumentation for FastAPI, HTTP clients, and databases.
"""

import logging
from typing import Optional
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.sdk.resources import Resource, SERVICE_NAME, SERVICE_VERSION
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry.instrumentation.aiohttp_client import AioHttpClientInstrumentor
from opentelemetry.instrumentation.redis import RedisInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor

logger = logging.getLogger(__name__)


class TracingConfig:
    """Configuration for OpenTelemetry tracing."""
    
    def __init__(
        self,
        service_name: str = "llm-framework",
        service_version: str = "6.1.0",
        environment: str = "production",
        otlp_endpoint: Optional[str] = None,
        jaeger_endpoint: Optional[str] = None,
        enable_console: bool = False,
        sample_rate: float = 1.0
    ):
        """
        Initialize tracing configuration.
        
        Args:
            service_name: Name of the service
            service_version: Version of the service
            environment: Environment (dev/staging/production)
            otlp_endpoint: OTLP collector endpoint (e.g., http://localhost:4317)
            jaeger_endpoint: Jaeger endpoint (e.g., localhost:6831)
            enable_console: Enable console exporter for debugging
            sample_rate: Sampling rate (0.0 to 1.0)
        """
        self.service_name = service_name
        self.service_version = service_version
        self.environment = environment
        self.otlp_endpoint = otlp_endpoint
        self.jaeger_endpoint = jaeger_endpoint
        self.enable_console = enable_console
        self.sample_rate = sample_rate
    
    @classmethod
    def from_env(cls) -> "TracingConfig":
        """Create configuration from environment variables."""
        import os
        
        return cls(
            service_name=os.getenv("OTEL_SERVICE_NAME", "llm-framework"),
            service_version=os.getenv("SERVICE_VERSION", "6.1.0"),
            environment=os.getenv("ENVIRONMENT", "production"),
            otlp_endpoint=os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT"),
            jaeger_endpoint=os.getenv("JAEGER_AGENT_HOST"),
            enable_console=os.getenv("OTEL_ENABLE_CONSOLE", "false").lower() == "true",
            sample_rate=float(os.getenv("OTEL_SAMPLE_RATE", "1.0"))
        )


def setup_tracing(config: Optional[TracingConfig] = None) -> TracerProvider:
    """
    Setup OpenTelemetry tracing with automatic instrumentation.
    
    Args:
        config: Tracing configuration. If None, reads from environment.
    
    Returns:
        Configured TracerProvider
    
    Example:
        >>> from monitoring.tracing import setup_tracing, TracingConfig
        >>> config = TracingConfig(
        ...     service_name="llm-api",
        ...     otlp_endpoint="http://localhost:4317"
        ... )
        >>> tracer_provider = setup_tracing(config)
    """
    if config is None:
        config = TracingConfig.from_env()
    
    # Create resource with service information
    resource = Resource.create({
        SERVICE_NAME: config.service_name,
        SERVICE_VERSION: config.service_version,
        "environment": config.environment,
    })
    
    # Create tracer provider
    tracer_provider = TracerProvider(resource=resource)
    
    # Add span processors based on configuration
    exporters_added = 0
    
    # OTLP Exporter (for collectors like Grafana Tempo, Honeycomb)
    if config.otlp_endpoint:
        try:
            otlp_exporter = OTLPSpanExporter(endpoint=config.otlp_endpoint)
            tracer_provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
            logger.info(f"OTLP exporter configured: {config.otlp_endpoint}")
            exporters_added += 1
        except Exception as e:
            logger.warning(f"Failed to configure OTLP exporter: {e}")
    
    # Jaeger Exporter
    if config.jaeger_endpoint:
        try:
            host, port = config.jaeger_endpoint.split(":")
            jaeger_exporter = JaegerExporter(
                agent_host_name=host,
                agent_port=int(port)
            )
            tracer_provider.add_span_processor(BatchSpanProcessor(jaeger_exporter))
            logger.info(f"Jaeger exporter configured: {config.jaeger_endpoint}")
            exporters_added += 1
        except Exception as e:
            logger.warning(f"Failed to configure Jaeger exporter: {e}")
    
    # Console Exporter (for development/debugging)
    if config.enable_console:
        console_exporter = ConsoleSpanExporter()
        tracer_provider.add_span_processor(BatchSpanProcessor(console_exporter))
        logger.info("Console exporter enabled")
        exporters_added += 1
    
    if exporters_added == 0:
        logger.warning("No trace exporters configured. Traces will be dropped.")
    
    # Set as global tracer provider
    trace.set_tracer_provider(tracer_provider)
    
    logger.info(
        f"Tracing initialized: service={config.service_name}, "
        f"version={config.service_version}, exporters={exporters_added}"
    )
    
    return tracer_provider


def instrument_fastapi(app) -> None:
    """
    Instrument FastAPI application with OpenTelemetry.
    
    Args:
        app: FastAPI application instance
    
    Example:
        >>> from fastapi import FastAPI
        >>> from monitoring.tracing import setup_tracing, instrument_fastapi
        >>> 
        >>> app = FastAPI()
        >>> setup_tracing()
        >>> instrument_fastapi(app)
    """
    FastAPIInstrumentor.instrument_app(app)
    logger.info("FastAPI instrumented with OpenTelemetry")


def instrument_http_clients() -> None:
    """
    Instrument HTTP clients (httpx, aiohttp) with OpenTelemetry.
    
    Call this once at application startup to automatically trace all HTTP requests.
    
    Example:
        >>> from monitoring.tracing import instrument_http_clients
        >>> instrument_http_clients()
    """
    try:
        HTTPXClientInstrumentor().instrument()
        logger.info("HTTPX client instrumented")
    except Exception as e:
        logger.warning(f"Failed to instrument HTTPX: {e}")
    
    try:
        AioHttpClientInstrumentor().instrument()
        logger.info("AioHttp client instrumented")
    except Exception as e:
        logger.warning(f"Failed to instrument AioHttp: {e}")


def instrument_redis() -> None:
    """
    Instrument Redis client with OpenTelemetry.
    
    Call this once at application startup to trace Redis operations.
    
    Example:
        >>> from monitoring.tracing import instrument_redis
        >>> instrument_redis()
    """
    try:
        RedisInstrumentor().instrument()
        logger.info("Redis client instrumented")
    except Exception as e:
        logger.warning(f"Failed to instrument Redis: {e}")


def instrument_sqlalchemy(engine) -> None:
    """
    Instrument SQLAlchemy engine with OpenTelemetry.
    
    Args:
        engine: SQLAlchemy engine instance
    
    Example:
        >>> from sqlalchemy import create_engine
        >>> from monitoring.tracing import instrument_sqlalchemy
        >>> 
        >>> engine = create_engine("postgresql://...")
        >>> instrument_sqlalchemy(engine)
    """
    try:
        SQLAlchemyInstrumentor().instrument(engine=engine)
        logger.info("SQLAlchemy instrumented")
    except Exception as e:
        logger.warning(f"Failed to instrument SQLAlchemy: {e}")


def get_tracer(name: str = __name__) -> trace.Tracer:
    """
    Get a tracer for manual span creation.
    
    Args:
        name: Name of the tracer (usually __name__)
    
    Returns:
        Tracer instance
    
    Example:
        >>> from monitoring.tracing import get_tracer
        >>> 
        >>> tracer = get_tracer(__name__)
        >>> with tracer.start_as_current_span("my_operation"):
        ...     # Your code here
        ...     pass
    """
    return trace.get_tracer(name)


# Convenience function for full setup
def setup_complete_tracing(
    app,
    config: Optional[TracingConfig] = None,
    instrument_clients: bool = True,
    redis_enabled: bool = True
) -> TracerProvider:
    """
    Complete tracing setup with all instrumentations.
    
    Args:
        app: FastAPI application instance
        config: Tracing configuration. If None, reads from environment.
        instrument_clients: Whether to instrument HTTP clients
        redis_enabled: Whether to instrument Redis
    
    Returns:
        Configured TracerProvider
    
    Example:
        >>> from fastapi import FastAPI
        >>> from monitoring.tracing import setup_complete_tracing
        >>> 
        >>> app = FastAPI()
        >>> setup_complete_tracing(app)
    """
    # Setup base tracing
    tracer_provider = setup_tracing(config)
    
    # Instrument FastAPI
    instrument_fastapi(app)
    
    # Instrument HTTP clients
    if instrument_clients:
        instrument_http_clients()
    
    # Instrument Redis
    if redis_enabled:
        instrument_redis()
    
    logger.info("Complete tracing setup finished")
    return tracer_provider


# Example usage
if __name__ == "__main__":
    # Example 1: Basic setup with environment variables
    from fastapi import FastAPI
    
    app = FastAPI()
    setup_complete_tracing(app)
    
    # Example 2: Custom configuration
    config = TracingConfig(
        service_name="llm-api",
        otlp_endpoint="http://localhost:4317",
        enable_console=True
    )
    setup_complete_tracing(app, config=config)
    
    # Example 3: Manual span creation
    tracer = get_tracer(__name__)
    with tracer.start_as_current_span("example_operation") as span:
        span.set_attribute("custom.attribute", "value")
        # Your code here
        pass
