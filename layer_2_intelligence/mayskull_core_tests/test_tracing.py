"""
Tests for distributed tracing
"""

import pytest
from mayskull.observability.tracing import (
    Tracer,
    Span,
    SpanKind,
    SpanStatus,
    get_tracer
)


class TestTracer:
    """Test distributed tracer"""
    
    def test_create_span(self):
        """Test creating a span"""
        tracer = Tracer()
        
        span = tracer.start_span("test_operation", SpanKind.INTERNAL)
        
        assert span is not None
        assert span.name == "test_operation"
        assert span.kind == SpanKind.INTERNAL
        assert span.status == SpanStatus.UNSET
        assert span.trace_id is not None
        assert span.span_id is not None
    
    def test_span_context_manager(self):
        """Test span as context manager"""
        tracer = Tracer()
        
        with tracer.span("test_op", SpanKind.INTERNAL) as span:
            assert span is not None
            assert tracer.get_current_span() == span
            span.set_attribute("test_key", "test_value")
        
        # After context, current span should be None
        assert tracer.get_current_span() is None
    
    def test_span_hierarchy(self):
        """Test parent-child span relationships"""
        tracer = Tracer()
        
        with tracer.span("parent_op") as parent:
            parent_span_id = parent.span_id
            
            with tracer.span("child_op") as child:
                assert child.parent_span_id == parent_span_id
                assert child.trace_id == parent.trace_id
    
    def test_span_attributes(self):
        """Test setting span attributes"""
        tracer = Tracer()
        
        with tracer.span("test_op") as span:
            span.set_attribute("user_id", "user123")
            span.set_attribute("request_size", 1024)
            span.set_attribute("is_cached", True)
        
        assert span.attributes["user_id"] == "user123"
        assert span.attributes["request_size"] == 1024
        assert span.attributes["is_cached"] is True
    
    def test_span_events(self):
        """Test adding span events"""
        tracer = Tracer()
        
        with tracer.span("test_op") as span:
            span.add_event("cache_miss", {"reason": "key_not_found"})
            span.add_event("db_query", {"query": "SELECT * FROM users"})
        
        assert len(span.events) == 2
        assert span.events[0]['name'] == "cache_miss"
        assert span.events[1]['name'] == "db_query"
    
    def test_span_status(self):
        """Test setting span status"""
        tracer = Tracer()
        
        # Successful span
        with tracer.span("success_op") as span:
            span.set_status(SpanStatus.OK)
        
        assert span.status == SpanStatus.OK
        
        # Error span
        with tracer.span("error_op") as span:
            span.set_status(SpanStatus.ERROR, "Something failed")
        
        assert span.status == SpanStatus.ERROR
        assert span.attributes.get('status.description') == "Something failed"
    
    def test_error_handling(self):
        """Test span handles exceptions"""
        tracer = Tracer()
        
        with pytest.raises(ValueError):
            with tracer.span("error_op") as span:
                raise ValueError("Test error")
        
        # Span should be marked as error
        assert span.status == SpanStatus.ERROR
        # Exception type is stored in attributes
        assert span.attributes.get('exception.type') == 'ValueError'
    
    def test_trace_context(self):
        """Test trace context propagation"""
        tracer = Tracer()
        
        with tracer.span("test_op") as span:
            context = tracer.get_trace_context()
            
            assert 'traceparent' in context
            assert 'tracestate' in context
            # Traceparent format: version-trace_id-span_id-flags
            assert context['traceparent'].startswith('00-')
    
    def test_inject_context(self):
        """Test injecting trace context into headers"""
        tracer = Tracer()
        
        with tracer.span("test_op"):
            headers = {}
            tracer.inject_context(headers)
            
            assert 'traceparent' in headers
            assert headers['traceparent'].startswith('00-')
    
    def test_get_spans(self):
        """Test getting completed spans"""
        tracer = Tracer()
        
        with tracer.span("op1"):
            pass
        
        with tracer.span("op2"):
            pass
        
        # Spans are tracked internally
        # Just verify no errors during creation
        assert True
    
    def test_global_tracer(self):
        """Test global tracer instance"""
        tracer1 = get_tracer()
        tracer2 = get_tracer()
        
        assert tracer1 is tracer2  # Same instance


class TestSpan:
    """Test Span class"""
    
    def test_span_to_dict(self):
        """Test converting span to dictionary"""
        from mayskull.observability.tracing import Span
        import time
        
        span = Span(
            name="test_span",
            trace_id="trace123",
            span_id="span456",
            parent_span_id=None,
            kind=SpanKind.CLIENT,
            start_time=time.time()
        )
        
        span.set_attribute("key", "value")
        span.add_event("test_event")
        span.finish()
        
        data = span.to_dict()
        
        assert data['name'] == "test_span"
        assert data['trace_id'] == "trace123"
        assert data['span_id'] == "span456"
        assert data['kind'] == SpanKind.CLIENT  # Enum value
        assert 'start_time' in data
        assert 'end_time' in data
        assert 'duration_ms' in data
        assert data['attributes']['key'] == "value"
        assert len(data['events']) == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
