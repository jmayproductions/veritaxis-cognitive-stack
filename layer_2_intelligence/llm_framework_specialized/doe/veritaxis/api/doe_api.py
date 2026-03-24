# -*- coding: utf-8 -*-
"""
DOE API Blueprint - Flask API Integration for Veritaxis DOE
"""

from flask import Blueprint, request, jsonify
import time
import logging
from typing import Dict, Any, Optional

# Import DOE components
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from doe.DOEManager import DOEManager
from metrics.doe_metrics import emit_metrics

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(asctime)s - %(name)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create Flask blueprint
doe_bp = Blueprint('doe', __name__, url_prefix='/api/doe')

# Initialize DOE Manager (singleton)
_doe_manager: Optional[DOEManager] = None


def get_doe_manager() -> DOEManager:
    """Get or create DOE Manager instance"""
    global _doe_manager
    if _doe_manager is None:
        _doe_manager = DOEManager()
    return _doe_manager


@doe_bp.route('/analyze', methods=['POST'])
def analyze():
    """
    POST /api/doe/analyze
    
    Run DOE analysis on user query
    
    Request body:
    {
        "query": "string (required)",
        "mode": "string (optional: 'standard', 'minimal', 'full')",
        "constraints": {
            "module_constraints": {},
            "time_bounds": {},
            "risk_threshold": float,
            "resource_constraints": {}
        }
    }
    
    Response:
    {
        "status": "success" | "error",
        "result": {DOE output},
        "execution_time": float,
        "timestamp": string
    }
    """
    start_time = time.time()
    
    try:
        # Parse request
        data = request.get_json()
        
        if not data or 'query' not in data:
            return jsonify({
                'status': 'error',
                'error': 'Missing required field: query',
                'timestamp': time.time()
            }), 400
        
        user_query = data['query']
        mode = data.get('mode', 'standard')
        constraints = data.get('constraints', {})
        
        logger.info(f"[INFO] DOE analyze request: mode={mode}, query_len={len(user_query)}")
        
        # Extract constraints
        module_constraints = constraints.get('module_constraints')
        time_bounds = constraints.get('time_bounds')
        risk_threshold = constraints.get('risk_threshold', 0.15)
        resource_constraints = constraints.get('resource_constraints')
        
        # Adjust constraints based on mode
        if mode == 'minimal':
            module_constraints = module_constraints or {}
            module_constraints['allowed_modules'] = ['SecurityGateway', 'VeritaxisRAG', 'NPRS', 'Politigon']
        elif mode == 'full':
            # No constraints
            pass
        
        # Run DOE analysis
        manager = get_doe_manager()
        
        result = manager.analyze(
            user_query=user_query,
            evidence_set=data.get('evidence_set'),
            module_constraints=module_constraints,
            time_bounds=time_bounds,
            risk_threshold=risk_threshold,
            resource_constraints=resource_constraints
        )
        
        # Emit metrics
        emit_metrics(result)
        
        # Add to investigations DB (placeholder)
        _add_to_investigations_db(result)
        
        execution_time = time.time() - start_time
        
        response = {
            'status': result.get('status', 'success'),
            'result': result,
            'execution_time': round(execution_time, 3),
            'timestamp': result.get('timestamp', time.time())
        }
        
        logger.info(f"[OK] DOE analysis completed in {execution_time:.3f}s")
        
        return jsonify(response), 200
        
    except Exception as e:
        logger.error(f"[ERROR] DOE analysis failed: {e}")
        
        return jsonify({
            'status': 'error',
            'error': str(e),
            'execution_time': time.time() - start_time,
            'timestamp': time.time()
        }), 500


@doe_bp.route('/validate', methods=['POST'])
def validate():
    """
    POST /api/doe/validate
    
    Validate a DOE result
    
    Request body:
    {
        "doe_output": {DOE output to validate}
    }
    
    Response:
    {
        "valid": bool,
        "violations": [list of validation violations],
        "timestamp": string
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'doe_output' not in data:
            return jsonify({
                'valid': False,
                'error': 'Missing required field: doe_output',
                'timestamp': time.time()
            }), 400
        
        doe_output = data['doe_output']
        
        # Validate
        manager = get_doe_manager()
        is_valid = manager.validate_result(doe_output)
        
        # Collect violations
        violations = []
        exec_summary = doe_output.get('execution_summary', {})
        
        if exec_summary.get('total_execution_time_sec', 99) > 9.0:
            violations.append('Execution time exceeded 9 seconds')
        
        if doe_output.get('contradiction_map', {}).get('contradiction_rate', 0) > 0.20:
            violations.append('Contradiction rate above threshold')
        
        if doe_output.get('bias_profile', {}).get('bias_spread', 0) > 0.25:
            violations.append('Bias spread above limit')
        
        response = {
            'valid': is_valid,
            'violations': violations,
            'timestamp': time.time()
        }
        
        return jsonify(response), 200
        
    except Exception as e:
        logger.error(f"[ERROR] Validation failed: {e}")
        
        return jsonify({
            'valid': False,
            'error': str(e),
            'timestamp': time.time()
        }), 500


@doe_bp.route('/summary/<audit_ref>', methods=['GET'])
def get_summary(audit_ref: str):
    """
    GET /api/doe/summary/<audit_ref>
    
    Get human-readable summary of DOE analysis by audit trail reference
    
    Response:
    {
        "status": "success" | "error",
        "summary": "string (formatted summary)",
        "timestamp": string
    }
    """
    try:
        # Load result from disk
        from pathlib import Path
        import json
        
        results_path = Path("veritaxis/db/doe_results")
        result_file = results_path / f"{audit_ref}.json"
        
        if not result_file.exists():
            return jsonify({
                'status': 'error',
                'error': f'Audit trail not found: {audit_ref}',
                'timestamp': time.time()
            }), 404
        
        with open(result_file, 'r', encoding='utf-8') as f:
            full_audit = json.load(f)
        
        doe_output = full_audit.get('executive_output', {})
        
        # Generate summary
        manager = get_doe_manager()
        summary = manager.get_summary(doe_output)
        
        response = {
            'status': 'success',
            'summary': summary,
            'audit_ref': audit_ref,
            'timestamp': time.time()
        }
        
        return jsonify(response), 200
        
    except Exception as e:
        logger.error(f"[ERROR] Failed to get summary: {e}")
        
        return jsonify({
            'status': 'error',
            'error': str(e),
            'timestamp': time.time()
        }), 500


@doe_bp.route('/metrics', methods=['GET'])
def get_metrics():
    """
    GET /api/doe/metrics
    
    Get DOE performance metrics
    
    Response:
    {
        "status": "success",
        "metrics": {summary statistics},
        "timestamp": string
    }
    """
    try:
        from metrics.doe_metrics import get_metrics_emitter
        
        emitter = get_metrics_emitter()
        summary = emitter.get_summary()
        
        response = {
            'status': 'success',
            'metrics': summary,
            'timestamp': time.time()
        }
        
        return jsonify(response), 200
        
    except Exception as e:
        logger.error(f"[ERROR] Failed to get metrics: {e}")
        
        return jsonify({
            'status': 'error',
            'error': str(e),
            'timestamp': time.time()
        }), 500


@doe_bp.route('/health', methods=['GET'])
def health_check():
    """
    GET /api/doe/health
    
    Health check endpoint
    
    Response:
    {
        "status": "healthy",
        "components": {
            "directive": bool,
            "orchestrative": bool,
            "executive": bool
        },
        "timestamp": string
    }
    """
    try:
        manager = get_doe_manager()
        
        # Check if all components are initialized
        components = {
            'directive': manager.directive is not None,
            'orchestrative': manager.orchestrative is not None,
            'executive': manager.executive is not None
        }
        
        all_healthy = all(components.values())
        
        response = {
            'status': 'healthy' if all_healthy else 'degraded',
            'components': components,
            'timestamp': time.time()
        }
        
        return jsonify(response), 200 if all_healthy else 503
        
    except Exception as e:
        logger.error(f"[ERROR] Health check failed: {e}")
        
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': time.time()
        }), 500


def _add_to_investigations_db(result: Dict[str, Any]):
    """
    Add DOE result to investigations database
    
    Args:
        result: DOE analysis result
    """
    try:
        import json
        from pathlib import Path
        from datetime import datetime
        
        if result.get('status') != 'success':
            return
        
        investigations_path = Path("veritaxis/db/investigations")
        investigations_path.mkdir(parents=True, exist_ok=True)
        
        doe_output = result.get('doe_output', {})
        audit_ref = doe_output.get('audit_trail_ref', '')
        
        investigation_entry = {
            'investigation_id': audit_ref,
            'type': 'doe_analysis',
            'timestamp': datetime.now().isoformat(),
            'query': result.get('directive_summary', {}).get('mission_intent', ''),
            'final_score': doe_output.get('final_score', 0.0),
            'modules_used': result.get('directive_summary', {}).get('modules_selected', []),
            'execution_time': result.get('total_analysis_time_sec', 0.0),
            'audit_trail_ref': audit_ref
        }
        
        # Append to investigations log
        log_file = investigations_path / "doe_investigations.jsonl"
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(investigation_entry) + '\n')
        
        logger.info(f"[OK] Added to investigations DB: {audit_ref[:16]}...")
        
    except Exception as e:
        logger.warning(f"[WARN] Failed to add to investigations DB: {e}")


# Blueprint registration helper
def register_doe_blueprint(app):
    """
    Register DOE blueprint with Flask app
    
    Args:
        app: Flask application instance
    """
    app.register_blueprint(doe_bp)
    logger.info("[OK] DOE blueprint registered")


if __name__ == "__main__":
    # Test the API endpoints (requires Flask app)
    print("=" * 80)
    print("VERITAXIS DOE - API BLUEPRINT")
    print("=" * 80)
    print("\nEndpoints:")
    print("  POST   /api/doe/analyze")
    print("  POST   /api/doe/validate")
    print("  GET    /api/doe/summary/<audit_ref>")
    print("  GET    /api/doe/metrics")
    print("  GET    /api/doe/health")
    print("\n[INFO] Use with Flask app: app.register_blueprint(doe_bp)")
    print("=" * 80)
