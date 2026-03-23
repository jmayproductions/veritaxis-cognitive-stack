"""
Module 28: Production Inference Optimization
Extracted from: Building LLMs for Production (Bouchard, 2024)

Key capabilities:
- Intelligent caching with semantic deduplication
- Request batching and dynamic batch sizing
- Streaming response optimization
- Latency profiling and bottleneck detection
- Inference cost prediction and optimization
- Load balancing across model endpoints

Integration points:
- ModelManager: Model routing and selection
- ProductionMonitor: Latency and throughput tracking
- CostOptimization: Cost-aware inference decisions
- ToolCalling: Parallel inference orchestration
- Guardrails: Inference-time safety checks
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Callable
from datetime import datetime, timedelta
from collections import deque, defaultdict
import hashlib
import time
import statistics

try:
    from ..base_module import BaseModule
except ImportError:
    try:
        from core.intelligence.base_module import BaseModule
    except ImportError:
        class BaseModule:
            def __init__(self, config: Optional[Dict[str, Any]] = None):
                self.config = config or {}


class CacheStrategy(Enum):
    """Caching strategies for inference optimization"""
    EXACT_MATCH = "exact_match"
    SEMANTIC_SIMILARITY = "semantic_similarity"
    PREFIX_MATCH = "prefix_match"
    TEMPLATE_BASED = "template_based"
    HYBRID = "hybrid"


class BatchStrategy(Enum):
    """Batching strategies for throughput optimization"""
    FIXED_SIZE = "fixed_size"
    DYNAMIC_TIMEOUT = "dynamic_timeout"
    ADAPTIVE_LOAD = "adaptive_load"
    PRIORITY_BASED = "priority_based"


class StreamingMode(Enum):
    """Streaming response modes"""
    DISABLED = "disabled"
    TOKEN_BY_TOKEN = "token_by_token"
    SENTENCE_BY_SENTENCE = "sentence_by_sentence"
    CHUNK_BASED = "chunk_based"


class OptimizationGoal(Enum):
    """Primary optimization objectives"""
    MINIMIZE_LATENCY = "latency"
    MAXIMIZE_THROUGHPUT = "throughput"
    MINIMIZE_COST = "cost"
    BALANCED = "balanced"


class InferenceStage(Enum):
    """Stages of inference pipeline"""
    PREPROCESSING = "preprocessing"
    TOKENIZATION = "tokenization"
    MODEL_FORWARD = "model_forward"
    DECODING = "decoding"
    POSTPROCESSING = "postprocessing"
    TOTAL = "total"


@dataclass
class CacheEntry:
    """Cached inference result"""
    key: str
    prompt: str
    response: str
    tokens_generated: int
    latency_ms: float
    created_at: str
    access_count: int = 0
    last_accessed: str = ""
    ttl_seconds: int = 3600
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def is_expired(self) -> bool:
        """Check if cache entry has expired"""
        if not self.created_at:
            return True
        created = datetime.fromisoformat(self.created_at)
        return (datetime.now() - created).total_seconds() > self.ttl_seconds


@dataclass
class InferenceRequest:
    """Request for model inference"""
    id: str
    prompt: str
    max_tokens: int
    temperature: float
    priority: int
    submitted_at: str
    stream: bool = False
    cache_enabled: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class InferenceResult:
    """Result of model inference"""
    request_id: str
    response: str
    tokens_generated: int
    cache_hit: bool
    latency_breakdown: Dict[InferenceStage, float]
    total_latency_ms: float
    cost_estimate: float
    timestamp: str
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'request_id': self.request_id,
            'response': self.response,
            'tokens': self.tokens_generated,
            'cache_hit': self.cache_hit,
            'latency_ms': round(self.total_latency_ms, 2),
            'latency_breakdown': {
                stage.value: round(ms, 2) 
                for stage, ms in self.latency_breakdown.items()
            },
            'cost': round(self.cost_estimate, 6),
            'timestamp': self.timestamp
        }


@dataclass
class BatchExecution:
    """Batch of requests executed together"""
    batch_id: str
    requests: List[InferenceRequest]
    batch_size: int
    submitted_at: str
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    throughput_rps: float = 0.0


@dataclass
class LatencyProfile:
    """Latency profiling for optimization"""
    stage_latencies: Dict[InferenceStage, List[float]]
    percentiles: Dict[str, float]
    bottleneck_stage: InferenceStage
    optimization_suggestions: List[str]


@dataclass
class LoadBalancerState:
    """State of load balancer across endpoints"""
    endpoint_latencies: Dict[str, deque]
    endpoint_loads: Dict[str, int]
    endpoint_health: Dict[str, bool]
    last_routing: Dict[str, str]  # request_id -> endpoint


class InferenceOptimizationModule(BaseModule):
    """
    Production Inference Optimization Module
    
    Implements advanced optimization patterns for production LLM serving:
    - Semantic caching with deduplication
    - Dynamic request batching
    - Streaming response optimization
    - Latency profiling and optimization
    - Cost-aware inference routing
    
    Pattern from PDF: "Production inference requires multi-level optimization"
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        config = config or {}
        super().__init__(config)
        self.module_name = "InferenceOptimizationModule"
        self.description = (
            "Advanced inference optimization for production LLM serving "
            "with caching, batching, streaming, and cost optimization."
        )
        self.category = "llm_logic"
        self.tags = ["inference", "optimization", "caching", "batching", "production"]
        self.required_inputs = ["prompt"]
        
        # Cache management
        self.cache_strategy = CacheStrategy[config.get('cache_strategy', 'HYBRID')]
        self.cache: Dict[str, CacheEntry] = {}
        self.cache_max_size = config.get('cache_max_size', 1000)
        self.semantic_threshold = config.get('semantic_threshold', 0.85)
        
        # Batch processing
        self.batch_strategy = BatchStrategy[config.get('batch_strategy', 'DYNAMIC_TIMEOUT')]
        self.batch_queue: deque = deque()
        self.max_batch_size = config.get('max_batch_size', 32)
        self.batch_timeout_ms = config.get('batch_timeout_ms', 100)
        self.current_batch: Optional[BatchExecution] = None
        
        # Streaming configuration
        self.streaming_mode = StreamingMode[config.get('streaming_mode', 'DISABLED')]
        self.stream_chunk_size = config.get('stream_chunk_size', 5)
        
        # Optimization configuration
        self.optimization_goal = OptimizationGoal[config.get('optimization_goal', 'BALANCED')]
        self.target_latency_ms = config.get('target_latency_ms', 500)
        self.cost_per_token = config.get('cost_per_token', 0.00002)
        
        # Load balancing
        self.load_balancer = LoadBalancerState(
            endpoint_latencies=defaultdict(lambda: deque(maxlen=100)),
            endpoint_loads=defaultdict(int),
            endpoint_health={},
            last_routing={}
        )
        self.available_endpoints = config.get('endpoints', ['primary'])
        
        # Profiling and metrics
        self.latency_history: Dict[InferenceStage, deque] = defaultdict(
            lambda: deque(maxlen=1000)
        )
        self.request_history: deque = deque(maxlen=10000)
        
        # Statistics
        self.stats = {
            'total_requests': 0,
            'cache_hits': 0,
            'cache_misses': 0,
            'batches_processed': 0,
            'avg_batch_size': 0.0,
            'avg_latency_ms': 0.0,
            'p50_latency_ms': 0.0,
            'p95_latency_ms': 0.0,
            'p99_latency_ms': 0.0,
            'total_tokens': 0,
            'total_cost': 0.0,
            'throughput_rps': 0.0
        }
    
    # ========================================================================
    # CACHE MANAGEMENT
    # ========================================================================
    
    def check_cache(self, prompt: str, exact_match_only: bool = False) -> Optional[CacheEntry]:
        """
        Check cache for existing result
        
        Pattern from PDF: "Multi-level caching reduces inference costs by 60-80%"
        """
        if self.cache_strategy == CacheStrategy.EXACT_MATCH or exact_match_only:
            cache_key = self._generate_cache_key(prompt)
            entry = self.cache.get(cache_key)
            
            if entry and not entry.is_expired():
                entry.access_count += 1
                entry.last_accessed = datetime.now().isoformat()
                return entry
        
        elif self.cache_strategy == CacheStrategy.SEMANTIC_SIMILARITY:
            # Semantic similarity search (simplified - production uses embeddings)
            best_match = None
            best_similarity = 0.0
            
            for entry in self.cache.values():
                if entry.is_expired():
                    continue
                    
                similarity = self._calculate_similarity(prompt, entry.prompt)
                if similarity > best_similarity and similarity >= self.semantic_threshold:
                    best_similarity = similarity
                    best_match = entry
            
            if best_match:
                best_match.access_count += 1
                best_match.last_accessed = datetime.now().isoformat()
                return best_match
        
        elif self.cache_strategy == CacheStrategy.PREFIX_MATCH:
            # Check for prefix matches
            for entry in self.cache.values():
                if entry.is_expired():
                    continue
                    
                if prompt.startswith(entry.prompt) or entry.prompt.startswith(prompt):
                    entry.access_count += 1
                    entry.last_accessed = datetime.now().isoformat()
                    return entry
        
        return None
    
    def update_cache(
        self,
        prompt: str,
        response: str,
        tokens: int,
        latency_ms: float,
        ttl_seconds: int = 3600
    ):
        """Add or update cache entry"""
        cache_key = self._generate_cache_key(prompt)
        
        # Evict if cache is full
        if len(self.cache) >= self.cache_max_size:
            self._evict_cache_entry()
        
        entry = CacheEntry(
            key=cache_key,
            prompt=prompt,
            response=response,
            tokens_generated=tokens,
            latency_ms=latency_ms,
            created_at=datetime.now().isoformat(),
            access_count=0,
            last_accessed=datetime.now().isoformat(),
            ttl_seconds=ttl_seconds
        )
        
        self.cache[cache_key] = entry
    
    def _generate_cache_key(self, prompt: str) -> str:
        """Generate cache key from prompt"""
        normalized = prompt.strip().lower()
        hash_obj = hashlib.sha256(normalized.encode())
        return f"cache_{hash_obj.hexdigest()[:16]}"
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate text similarity (simplified Jaccard)"""
        tokens1 = set(text1.lower().split())
        tokens2 = set(text2.lower().split())
        
        if not tokens1 or not tokens2:
            return 0.0
        
        intersection = len(tokens1 & tokens2)
        union = len(tokens1 | tokens2)
        
        return intersection / union if union > 0 else 0.0
    
    def _evict_cache_entry(self):
        """Evict least valuable cache entry (LRU + access count)"""
        if not self.cache:
            return
        
        # Score = access_count / (age_in_hours + 1)
        scores = {}
        now = datetime.now()
        
        for key, entry in self.cache.items():
            created = datetime.fromisoformat(entry.created_at)
            age_hours = (now - created).total_seconds() / 3600
            score = entry.access_count / (age_hours + 1)
            scores[key] = score
        
        # Remove entry with lowest score
        min_key = min(scores, key=scores.get)
        del self.cache[min_key]
    
    # ========================================================================
    # REQUEST BATCHING
    # ========================================================================
    
    def add_to_batch(self, request: InferenceRequest) -> Optional[str]:
        """
        Add request to batch queue
        
        Pattern from PDF: "Dynamic batching increases throughput by 3-5x"
        """
        self.batch_queue.append(request)
        
        # Check if batch should be executed
        should_execute = False
        
        if self.batch_strategy == BatchStrategy.FIXED_SIZE:
            should_execute = len(self.batch_queue) >= self.max_batch_size
        
        elif self.batch_strategy == BatchStrategy.DYNAMIC_TIMEOUT:
            if len(self.batch_queue) >= self.max_batch_size:
                should_execute = True
            elif self.batch_queue:
                oldest = self.batch_queue[0]
                submitted = datetime.fromisoformat(oldest.submitted_at)
                age_ms = (datetime.now() - submitted).total_seconds() * 1000
                should_execute = age_ms >= self.batch_timeout_ms
        
        elif self.batch_strategy == BatchStrategy.PRIORITY_BASED:
            # Execute if high priority request present
            high_priority = any(r.priority > 5 for r in self.batch_queue)
            should_execute = high_priority or len(self.batch_queue) >= self.max_batch_size
        
        if should_execute:
            return self._execute_batch()
        
        return None
    
    def _execute_batch(self) -> str:
        """Execute queued batch"""
        if not self.batch_queue:
            return None
        
        # Create batch
        batch_size = min(len(self.batch_queue), self.max_batch_size)
        requests = [self.batch_queue.popleft() for _ in range(batch_size)]
        
        batch_id = f"batch_{int(time.time() * 1000)}"
        
        batch = BatchExecution(
            batch_id=batch_id,
            requests=requests,
            batch_size=batch_size,
            submitted_at=requests[0].submitted_at,
            started_at=datetime.now().isoformat()
        )
        
        self.current_batch = batch
        self.stats['batches_processed'] += 1
        
        # Update average batch size
        prev_avg = self.stats['avg_batch_size']
        batches = self.stats['batches_processed']
        self.stats['avg_batch_size'] = (
            (prev_avg * (batches - 1) + batch_size) / batches
        )
        
        return batch_id
    
    # ========================================================================
    # STREAMING OPTIMIZATION
    # ========================================================================
    
    def optimize_streaming(
        self,
        response_generator: Callable,
        chunk_size: Optional[int] = None
    ) -> List[str]:
        """
        Optimize streaming response delivery
        
        Pattern from PDF: "Streaming reduces perceived latency by 40-60%"
        """
        chunk_size = chunk_size or self.stream_chunk_size
        chunks = []
        
        if self.streaming_mode == StreamingMode.TOKEN_BY_TOKEN:
            # Stream each token immediately
            for token in response_generator:
                chunks.append(token)
        
        elif self.streaming_mode == StreamingMode.SENTENCE_BY_SENTENCE:
            # Buffer until sentence boundary
            buffer = []
            for token in response_generator:
                buffer.append(token)
                text = ''.join(buffer)
                if text.endswith(('.', '!', '?', '\n')):
                    chunks.append(text)
                    buffer = []
            
            if buffer:
                chunks.append(''.join(buffer))
        
        elif self.streaming_mode == StreamingMode.CHUNK_BASED:
            # Fixed-size chunks
            buffer = []
            for token in response_generator:
                buffer.append(token)
                if len(buffer) >= chunk_size:
                    chunks.append(''.join(buffer))
                    buffer = []
            
            if buffer:
                chunks.append(''.join(buffer))
        
        else:
            # No streaming - return full response
            full_response = ''.join(response_generator)
            chunks = [full_response]
        
        return chunks
    
    # ========================================================================
    # LATENCY PROFILING
    # ========================================================================
    
    def profile_inference(
        self,
        request: InferenceRequest,
        simulate: bool = True
    ) -> InferenceResult:
        """
        Profile inference with stage-level latency tracking
        
        Pattern from PDF: "Stage profiling identifies optimization opportunities"
        """
        latency_breakdown = {}
        start_time = time.time()
        
        # Preprocessing
        preprocess_start = time.time()
        preprocessed_prompt = self._preprocess_prompt(request.prompt)
        latency_breakdown[InferenceStage.PREPROCESSING] = (
            (time.time() - preprocess_start) * 1000
        )
        
        # Check cache
        cache_hit = False
        cached_result = None
        
        if request.cache_enabled:
            cached_result = self.check_cache(preprocessed_prompt)
            cache_hit = cached_result is not None
        
        if cache_hit:
            # Use cached result
            response = cached_result.response
            tokens = cached_result.tokens_generated
            
            # Zero latency for cached stages
            for stage in [InferenceStage.TOKENIZATION, InferenceStage.MODEL_FORWARD, 
                         InferenceStage.DECODING]:
                latency_breakdown[stage] = 0.0
            
            self.stats['cache_hits'] += 1
        
        else:
            # Tokenization
            token_start = time.time()
            tokens_count = self._tokenize(preprocessed_prompt)
            latency_breakdown[InferenceStage.TOKENIZATION] = (
                (time.time() - token_start) * 1000
            )
            
            # Model forward pass (simulated)
            forward_start = time.time()
            if simulate:
                # Simulate inference based on token count
                simulated_latency = self._simulate_inference_latency(
                    tokens_count, request.max_tokens
                )
                time.sleep(simulated_latency / 1000)  # Convert to seconds
                latency_breakdown[InferenceStage.MODEL_FORWARD] = simulated_latency
            else:
                # Actual inference would go here
                latency_breakdown[InferenceStage.MODEL_FORWARD] = (
                    (time.time() - forward_start) * 1000
                )
            
            # Decoding
            decode_start = time.time()
            tokens = request.max_tokens
            response = self._simulate_response(request.prompt, tokens)
            latency_breakdown[InferenceStage.DECODING] = (
                (time.time() - decode_start) * 1000
            )
            
            self.stats['cache_misses'] += 1
            
            # Update cache
            if request.cache_enabled:
                total_latency = sum(latency_breakdown.values())
                self.update_cache(
                    preprocessed_prompt, response, tokens, total_latency
                )
        
        # Postprocessing
        postprocess_start = time.time()
        final_response = self._postprocess_response(response)
        latency_breakdown[InferenceStage.POSTPROCESSING] = (
            (time.time() - postprocess_start) * 1000
        )
        
        # Calculate totals
        total_latency = sum(latency_breakdown.values())
        latency_breakdown[InferenceStage.TOTAL] = total_latency
        
        # Calculate cost
        cost = self._calculate_cost(tokens)
        
        # Update latency history
        for stage, latency in latency_breakdown.items():
            self.latency_history[stage].append(latency)
        
        # Update stats
        self.stats['total_requests'] += 1
        self.stats['total_tokens'] += tokens
        self.stats['total_cost'] += cost
        
        prev_avg = self.stats['avg_latency_ms']
        total = self.stats['total_requests']
        self.stats['avg_latency_ms'] = (
            (prev_avg * (total - 1) + total_latency) / total
        )
        
        # Update percentiles
        self._update_latency_percentiles()
        
        result = InferenceResult(
            request_id=request.id,
            response=final_response,
            tokens_generated=tokens,
            cache_hit=cache_hit,
            latency_breakdown=latency_breakdown,
            total_latency_ms=total_latency,
            cost_estimate=cost,
            timestamp=datetime.now().isoformat()
        )
        
        self.request_history.append(result)
        
        return result
    
    def _preprocess_prompt(self, prompt: str) -> str:
        """Preprocess prompt (normalization, etc.)"""
        return prompt.strip()
    
    def _tokenize(self, text: str) -> int:
        """Estimate token count (simplified)"""
        # Rough approximation: 1 token ≈ 4 characters
        return len(text) // 4
    
    def _simulate_inference_latency(self, input_tokens: int, output_tokens: int) -> float:
        """Simulate inference latency based on token counts"""
        # Base latency + per-token latency
        base_latency = 50  # ms
        input_latency = input_tokens * 0.5  # ms per token
        output_latency = output_tokens * 2.0  # ms per token (slower for generation)
        
        return base_latency + input_latency + output_latency
    
    def _simulate_response(self, prompt: str, tokens: int) -> str:
        """Simulate response generation"""
        return f"Generated response for: {prompt[:50]}... ({tokens} tokens)"
    
    def _postprocess_response(self, response: str) -> str:
        """Postprocess response"""
        return response.strip()
    
    def _calculate_cost(self, tokens: int) -> float:
        """Calculate inference cost"""
        return tokens * self.cost_per_token
    
    def _update_latency_percentiles(self):
        """Update latency percentile statistics"""
        total_latencies = list(self.latency_history[InferenceStage.TOTAL])
        
        if total_latencies:
            sorted_latencies = sorted(total_latencies)
            n = len(sorted_latencies)
            
            self.stats['p50_latency_ms'] = sorted_latencies[int(n * 0.50)]
            self.stats['p95_latency_ms'] = sorted_latencies[int(n * 0.95)]
            self.stats['p99_latency_ms'] = sorted_latencies[int(n * 0.99)]
    
    def generate_latency_profile(self) -> LatencyProfile:
        """
        Generate comprehensive latency profile
        
        Pattern from PDF: "Profiling reveals optimization bottlenecks"
        """
        stage_latencies = dict(self.latency_history)
        
        # Calculate percentiles for each stage
        percentiles = {}
        for stage, latencies in stage_latencies.items():
            if latencies:
                sorted_lat = sorted(latencies)
                n = len(sorted_lat)
                percentiles[f"{stage.value}_p50"] = sorted_lat[int(n * 0.50)]
                percentiles[f"{stage.value}_p95"] = sorted_lat[int(n * 0.95)]
        
        # Identify bottleneck stage
        avg_latencies = {
            stage: statistics.mean(lats) if lats else 0.0
            for stage, lats in stage_latencies.items()
            if stage != InferenceStage.TOTAL
        }
        bottleneck = max(avg_latencies, key=avg_latencies.get) if avg_latencies else InferenceStage.MODEL_FORWARD
        
        # Generate optimization suggestions
        suggestions = self._generate_optimization_suggestions(avg_latencies, bottleneck)
        
        return LatencyProfile(
            stage_latencies=stage_latencies,
            percentiles=percentiles,
            bottleneck_stage=bottleneck,
            optimization_suggestions=suggestions
        )
    
    def _generate_optimization_suggestions(
        self,
        avg_latencies: Dict[InferenceStage, float],
        bottleneck: InferenceStage
    ) -> List[str]:
        """Generate optimization suggestions"""
        suggestions = []
        
        if bottleneck == InferenceStage.MODEL_FORWARD:
            suggestions.append("Model forward pass is bottleneck - consider model quantization or distillation")
            suggestions.append("Evaluate smaller model variants for latency-sensitive requests")
        
        elif bottleneck == InferenceStage.DECODING:
            suggestions.append("Decoding is slow - consider speculative decoding or beam search optimization")
        
        elif bottleneck == InferenceStage.TOKENIZATION:
            suggestions.append("Tokenization overhead high - cache tokenized prompts")
        
        cache_hit_rate = (
            self.stats['cache_hits'] / max(1, self.stats['total_requests'])
        )
        
        if cache_hit_rate < 0.3:
            suggestions.append(f"Low cache hit rate ({cache_hit_rate:.1%}) - consider semantic caching")
        
        if self.stats['avg_batch_size'] < 8:
            suggestions.append(f"Small batch size ({self.stats['avg_batch_size']:.1f}) - increase batching")
        
        return suggestions
    
    # ========================================================================
    # LOAD BALANCING
    # ========================================================================
    
    def route_request(self, request: InferenceRequest) -> str:
        """
        Route request to optimal endpoint
        
        Pattern from PDF: "Intelligent routing reduces tail latencies"
        """
        if len(self.available_endpoints) == 1:
            return self.available_endpoints[0]
        
        # Calculate routing score for each endpoint
        scores = {}
        
        for endpoint in self.available_endpoints:
            # Skip unhealthy endpoints
            if not self.load_balancer.endpoint_health.get(endpoint, True):
                continue
            
            # Get average latency
            latencies = self.load_balancer.endpoint_latencies[endpoint]
            avg_latency = statistics.mean(latencies) if latencies else 100.0
            
            # Get current load
            load = self.load_balancer.endpoint_loads[endpoint]
            
            # Scoring based on optimization goal
            if self.optimization_goal == OptimizationGoal.MINIMIZE_LATENCY:
                score = 1.0 / (avg_latency + 1)
            elif self.optimization_goal == OptimizationGoal.MAXIMIZE_THROUGHPUT:
                score = 1.0 / (load + 1)
            else:  # BALANCED
                score = 1.0 / ((avg_latency * 0.5) + (load * 50) + 1)
            
            scores[endpoint] = score
        
        if not scores:
            return self.available_endpoints[0]
        
        # Select endpoint with highest score
        selected = max(scores, key=scores.get)
        
        # Update load
        self.load_balancer.endpoint_loads[selected] += 1
        self.load_balancer.last_routing[request.id] = selected
        
        return selected
    
    def update_endpoint_metrics(self, endpoint: str, latency_ms: float, success: bool):
        """Update endpoint performance metrics"""
        self.load_balancer.endpoint_latencies[endpoint].append(latency_ms)
        self.load_balancer.endpoint_health[endpoint] = success
        self.load_balancer.endpoint_loads[endpoint] = max(
            0, self.load_balancer.endpoint_loads[endpoint] - 1
        )
    
    # ========================================================================
    # EXECUTION
    # ========================================================================
    
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute inference with optimization"""
        operation = inputs.get('operation', 'infer')
        
        if operation == 'check_cache':
            prompt = inputs.get('prompt', '')
            entry = self.check_cache(prompt)
            
            if entry:
                return self.format_output({
                    'cache_hit': True,
                    'response': entry.response,
                    'tokens': entry.tokens_generated,
                    'latency_ms': entry.latency_ms,
                    'access_count': entry.access_count
                })
            else:
                return self.format_output({'cache_hit': False})
        
        elif operation == 'profile':
            profile = self.generate_latency_profile()
            return self.format_output({
                'bottleneck': profile.bottleneck_stage.value,
                'percentiles': {
                    k: round(v, 2) for k, v in profile.percentiles.items()
                },
                'suggestions': profile.optimization_suggestions
            })
        
        elif operation == 'stats':
            return self.format_output({
                'requests': self.stats['total_requests'],
                'cache_hit_rate': round(
                    self.stats['cache_hits'] / max(1, self.stats['total_requests']), 3
                ),
                'avg_latency_ms': round(self.stats['avg_latency_ms'], 2),
                'p95_latency_ms': round(self.stats['p95_latency_ms'], 2),
                'avg_batch_size': round(self.stats['avg_batch_size'], 2),
                'total_cost': round(self.stats['total_cost'], 6)
            })
        
        # Default: inference with profiling
        prompt = inputs.get('prompt', '')
        max_tokens = inputs.get('max_tokens', 100)
        temperature = inputs.get('temperature', 0.7)
        priority = inputs.get('priority', 1)
        cache_enabled = inputs.get('cache_enabled', True)
        
        request = InferenceRequest(
            id=f"req_{int(time.time() * 1000)}",
            prompt=prompt,
            max_tokens=max_tokens,
            temperature=temperature,
            priority=priority,
            submitted_at=datetime.now().isoformat(),
            cache_enabled=cache_enabled
        )
        
        # Route to endpoint
        endpoint = self.route_request(request)
        
        # Profile inference
        result = self.profile_inference(request)
        
        # Update endpoint metrics
        self.update_endpoint_metrics(endpoint, result.total_latency_ms, True)
        
        self.log_execution(inputs, result.to_dict())
        
        return self.format_output({
            'request_id': result.request_id,
            'response': result.response,
            'tokens': result.tokens_generated,
            'cache_hit': result.cache_hit,
            'latency_ms': round(result.total_latency_ms, 2),
            'latency_breakdown': {
                stage.value: round(ms, 2) 
                for stage, ms in result.latency_breakdown.items()
            },
            'cost': round(result.cost_estimate, 6),
            'endpoint': endpoint
        })
    
    def get_output_schema(self) -> Dict[str, Any]:
        return {
            'infer': {
                'request_id': 'str',
                'response': 'str',
                'tokens': 'int',
                'cache_hit': 'bool',
                'latency_ms': 'float',
                'cost': 'float'
            },
            'check_cache': {
                'cache_hit': 'bool'
            },
            'profile': {
                'bottleneck': 'str',
                'suggestions': 'list'
            }
        }
    
    # ========================================================================
    # CROSS-MODULE INTEGRATIONS
    # ========================================================================
    
    def integrate_with_model_manager(self) -> Dict[str, Any]:
        """Integration with model manager for routing"""
        return {
            'integration': 'model_manager',
            'handoff': 'ModelManager provides model selection based on latency/cost tradeoffs',
            'benefits': [
                'Cost-aware model routing',
                'Latency-optimized model selection',
                'A/B testing support'
            ]
        }
    
    def integrate_with_production_monitor(self) -> Dict[str, Any]:
        """Integration with production monitoring"""
        return {
            'integration': 'production_monitor',
            'handoff': 'ProductionMonitor tracks inference metrics and alerts',
            'benefits': [
                'Real-time latency monitoring',
                'Throughput tracking',
                'Cost anomaly detection'
            ]
        }
    
    def integrate_with_cost_optimization(self) -> Dict[str, Any]:
        """Integration with cost optimization"""
        return {
            'integration': 'cost_optimization',
            'handoff': 'CostOptimizationModule drives inference routing decisions',
            'benefits': [
                'Cost-aware caching policies',
                'Budget-constrained inference',
                'ROI optimization'
            ]
        }
    
    def integrate_with_tool_calling(self) -> Dict[str, Any]:
        """Integration with tool calling"""
        return {
            'integration': 'tool_calling',
            'handoff': 'ToolCallingModule orchestrates parallel inference',
            'benefits': [
                'Multi-model inference coordination',
                'Parallel request batching',
                'Tool-specific optimization'
            ]
        }
    
    def integrate_with_guardrails(self) -> Dict[str, Any]:
        """Integration with guardrails"""
        return {
            'integration': 'guardrails',
            'handoff': 'GuardrailsModule validates inference outputs',
            'benefits': [
                'Inference-time safety checks',
                'Output validation caching',
                'Early rejection optimization'
            ]
        }


__all__ = [
    'InferenceOptimizationModule',
    'CacheStrategy',
    'BatchStrategy',
    'StreamingMode',
    'OptimizationGoal',
    'InferenceStage',
    'CacheEntry',
    'InferenceRequest',
    'InferenceResult',
    'LatencyProfile'
]
