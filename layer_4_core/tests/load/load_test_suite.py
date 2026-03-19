"""
MaySkull Load Testing Suite
Performance and scalability testing for concurrent requests, memory, routing.
"""

import time
import asyncio
import statistics
from typing import List, Dict, Any, Callable
from dataclasses import dataclass
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


@dataclass
class LoadTestResult:
    """Results from a load test run"""
    test_name: str
    total_requests: int
    successful: int
    failed: int
    duration_seconds: float
    requests_per_second: float
    latencies: List[float]
    p50_latency: float
    p95_latency: float
    p99_latency: float
    max_latency: float
    min_latency: float
    errors: List[str]

    @classmethod
    def from_metrics(cls, test_name: str, metrics: Dict[str, Any]) -> 'LoadTestResult':
        """Create result from metrics dict"""
        latencies = metrics.get('latencies', [])
        
        if latencies:
            latencies_sorted = sorted(latencies)
            p50 = latencies_sorted[int(len(latencies) * 0.50)]
            p95 = latencies_sorted[int(len(latencies) * 0.95)]
            p99 = latencies_sorted[int(len(latencies) * 0.99)]
            max_lat = max(latencies)
            min_lat = min(latencies)
        else:
            p50 = p95 = p99 = max_lat = min_lat = 0.0
        
        return cls(
            test_name=test_name,
            total_requests=metrics['total'],
            successful=metrics['successful'],
            failed=metrics['failed'],
            duration_seconds=metrics['duration'],
            requests_per_second=metrics['rps'],
            latencies=latencies,
            p50_latency=p50,
            p95_latency=p95,
            p99_latency=p99,
            max_latency=max_lat,
            min_latency=min_lat,
            errors=metrics.get('errors', [])
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            'test_name': self.test_name,
            'total_requests': self.total_requests,
            'successful': self.successful,
            'failed': self.failed,
            'success_rate': round((self.successful / self.total_requests * 100) if self.total_requests > 0 else 0, 2),
            'duration_seconds': round(self.duration_seconds, 3),
            'requests_per_second': round(self.requests_per_second, 2),
            'latency': {
                'p50': round(self.p50_latency, 3),
                'p95': round(self.p95_latency, 3),
                'p99': round(self.p99_latency, 3),
                'max': round(self.max_latency, 3),
                'min': round(self.min_latency, 3)
            },
            'error_count': len(self.errors)
        }


class LoadTester:
    """
    Comprehensive load testing framework.
    
    Tests:
    - Concurrent request handling (100, 500, 1000 requests)
    - Memory scaling under load
    - Routing performance
    - Agent orchestration throughput
    - Database connection pooling
    """
    
    def __init__(self):
        self.results: List[LoadTestResult] = []

    async def _run_request(self, request_fn: Callable, request_id: int) -> Dict[str, Any]:
        """Run a single request and measure latency"""
        start_time = time.time()
        error = None
        
        try:
            await request_fn(request_id)
            success = True
        except Exception as e:
            success = False
            error = str(e)
            logger.debug(f"Request {request_id} failed: {e}")
        
        latency = time.time() - start_time
        
        return {
            'success': success,
            'latency': latency,
            'error': error
        }

    async def run_concurrent_test(
        self,
        test_name: str,
        request_fn: Callable,
        num_requests: int,
        concurrency: int = 10
    ) -> LoadTestResult:
        """
        Run concurrent load test.
        
        Args:
            test_name: Name of the test
            request_fn: Async function to call for each request
            num_requests: Total number of requests
            concurrency: Number of concurrent requests
        
        Returns:
            LoadTestResult
        """
        logger.info(f"Starting load test: {test_name} ({num_requests} requests, {concurrency} concurrent)")
        
        start_time = time.time()
        
        # Track metrics
        successful = 0
        failed = 0
        latencies = []
        errors = []
        
        # Create semaphore for concurrency control
        semaphore = asyncio.Semaphore(concurrency)
        
        async def bounded_request(req_id: int):
            async with semaphore:
                result = await self._run_request(request_fn, req_id)
                return result
        
        # Run requests
        tasks = [bounded_request(i) for i in range(num_requests)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Collect results
        for result in results:
            if isinstance(result, Exception):
                failed += 1
                errors.append(str(result))
            elif result['success']:
                successful += 1
                latencies.append(result['latency'])
            else:
                failed += 1
                if result['error']:
                    errors.append(result['error'])
        
        duration = time.time() - start_time
        rps = num_requests / duration if duration > 0 else 0
        
        # Create result
        test_result = LoadTestResult.from_metrics(
            test_name=test_name,
            metrics={
                'total': num_requests,
                'successful': successful,
                'failed': failed,
                'duration': duration,
                'rps': rps,
                'latencies': latencies,
                'errors': errors
            }
        )
        
        self.results.append(test_result)
        
        logger.info(f"Test complete: {test_name} - {test_result.requests_per_second:.2f} req/s, "
                   f"P95: {test_result.p95_latency:.3f}s")
        
        return test_result

    async def test_inference_requests(self, num_requests: int = 100) -> LoadTestResult:
        """Test concurrent inference requests"""
        
        async def inference_request(req_id: int):
            """Simulate inference request"""
            from mayskull.inference import InferenceHub
            
            hub = InferenceHub()
            
            result = await hub.generate(
                prompt=f"Test request {req_id}",
                model="test-model",
                max_tokens=50
            )
            
            if not result:
                raise Exception("Empty response")
        
        return await self.run_concurrent_test(
            test_name=f"Inference Requests ({num_requests})",
            request_fn=inference_request,
            num_requests=num_requests,
            concurrency=10
        )

    async def test_routing_performance(self, num_requests: int = 500) -> LoadTestResult:
        """Test router performance under load"""
        
        async def routing_request(req_id: int):
            """Simulate routing decision"""
            from mayskull.routing import AdaptiveRouter
            
            router = AdaptiveRouter()
            
            result = await router.select_model(
                prompt=f"Route test {req_id}",
                context={"test": True}
            )
            
            if not result:
                raise Exception("Routing failed")
        
        return await self.run_concurrent_test(
            test_name=f"Routing Performance ({num_requests})",
            request_fn=routing_request,
            num_requests=num_requests,
            concurrency=50
        )

    async def test_memory_scaling(self, num_requests: int = 1000) -> LoadTestResult:
        """Test memory system under high load"""
        
        async def memory_request(req_id: int):
            """Simulate memory operations"""
            from mayskull.memory import SemanticMemory
            
            memory = SemanticMemory()
            
            # Store
            await memory.store(
                content=f"Memory test {req_id}",
                metadata={"test_id": req_id}
            )
            
            # Retrieve
            results = await memory.search(
                query=f"test {req_id}",
                limit=5
            )
            
            if not results:
                raise Exception("Memory retrieval failed")
        
        return await self.run_concurrent_test(
            test_name=f"Memory Scaling ({num_requests})",
            request_fn=memory_request,
            num_requests=num_requests,
            concurrency=100
        )

    async def test_agent_orchestration(self, num_requests: int = 200) -> LoadTestResult:
        """Test multi-agent orchestration throughput"""
        
        async def agent_request(req_id: int):
            """Simulate agent orchestration"""
            from mayskull.agents.orchestration import AgentOrchestrator
            
            orchestrator = AgentOrchestrator()
            
            result = await orchestrator.execute_task(
                task=f"Test task {req_id}",
                agents=["agent1", "agent2"]
            )
            
            if not result:
                raise Exception("Orchestration failed")
        
        return await self.run_concurrent_test(
            test_name=f"Agent Orchestration ({num_requests})",
            request_fn=agent_request,
            num_requests=num_requests,
            concurrency=20
        )

    async def run_full_suite(self) -> Dict[str, Any]:
        """
        Run full load test suite.
        
        Returns:
            Comprehensive test results
        """
        logger.info("Running full load test suite...")
        
        suite_start = time.time()
        
        # Test 1: Inference (100 requests)
        result_100 = await self.test_inference_requests(100)
        
        # Test 2: Inference (500 requests)
        result_500 = await self.test_inference_requests(500)
        
        # Test 3: Inference (1000 requests)
        result_1000 = await self.test_inference_requests(1000)
        
        # Test 4: Routing
        routing_result = await self.test_routing_performance(500)
        
        # Test 5: Memory
        memory_result = await self.test_memory_scaling(1000)
        
        # Test 6: Agent orchestration
        agent_result = await self.test_agent_orchestration(200)
        
        suite_duration = time.time() - suite_start
        
        # Compile results
        suite_results = {
            'suite_name': 'MaySkull Full Load Test Suite',
            'executed_at': datetime.utcnow().isoformat(),
            'total_duration_seconds': round(suite_duration, 2),
            'tests': [
                result_100.to_dict(),
                result_500.to_dict(),
                result_1000.to_dict(),
                routing_result.to_dict(),
                memory_result.to_dict(),
                agent_result.to_dict()
            ],
            'summary': self._generate_summary()
        }
        
        logger.info(f"Load test suite complete in {suite_duration:.2f}s")
        
        return suite_results

    def _generate_summary(self) -> Dict[str, Any]:
        """Generate summary of all test results"""
        if not self.results:
            return {}
        
        total_requests = sum(r.total_requests for r in self.results)
        total_successful = sum(r.successful for r in self.results)
        total_failed = sum(r.failed for r in self.results)
        
        avg_rps = statistics.mean([r.requests_per_second for r in self.results])
        avg_p95 = statistics.mean([r.p95_latency for r in self.results])
        
        return {
            'total_tests': len(self.results),
            'total_requests': total_requests,
            'total_successful': total_successful,
            'total_failed': total_failed,
            'overall_success_rate': round((total_successful / total_requests * 100) if total_requests > 0 else 0, 2),
            'average_rps': round(avg_rps, 2),
            'average_p95_latency': round(avg_p95, 3)
        }

    def export_results(self, filename: str = "load_test_results.json"):
        """Export results to JSON file"""
        import json
        from pathlib import Path
        
        output_dir = Path("test_results")
        output_dir.mkdir(exist_ok=True)
        
        output_file = output_dir / filename
        
        data = {
            'generated_at': datetime.utcnow().isoformat(),
            'results': [r.to_dict() for r in self.results],
            'summary': self._generate_summary()
        }
        
        with open(output_file, 'w') as f:
            json.dump(data, f, indent=2)
        
        logger.info(f"Results exported to {output_file}")


async def main():
    """Run load tests"""
    tester = LoadTester()
    
    # Run full suite
    results = await tester.run_full_suite()
    
    # Export results
    tester.export_results()
    
    # Print summary
    print("\n" + "="*60)
    print("LOAD TEST RESULTS")
    print("="*60)
    print(f"Total Tests: {results['summary']['total_tests']}")
    print(f"Total Requests: {results['summary']['total_requests']}")
    print(f"Success Rate: {results['summary']['overall_success_rate']}%")
    print(f"Average RPS: {results['summary']['average_rps']:.2f}")
    print(f"Average P95 Latency: {results['summary']['average_p95_latency']:.3f}s")
    print("="*60)


if __name__ == "__main__":
    asyncio.run(main())
