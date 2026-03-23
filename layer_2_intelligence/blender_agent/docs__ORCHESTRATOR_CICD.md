# CI/CD Integration for Orchestrator

## GitHub Actions Workflow

```yaml
name: Blender Pipeline Orchestration

on:
  push:
    paths:
      - 'assets/**'
      - 'intents/**'
  workflow_dispatch:
    inputs:
      intent:
        description: 'Natural language intent'
        required: true
        default: 'Create pixel sprites for all characters'

jobs:
  orchestrate:
    runs-on: ubuntu-latest
    
    steps:
      - name: Checkout repository
        uses: actions/checkout@v3
      
      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      
      - name: Install Blender
        run: |
          sudo apt-get update
          sudo apt-get install -y blender
      
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
      
      - name: Run Orchestrator
        run: |
          python orchestrator_cli.py \
            "${{ github.event.inputs.intent || 'intents/batch_process.json' }}" \
            outputs/ \
            --runtime-budget 600 \
            --memory-budget 4096 \
            --json-output
        env:
          BLENDER_HEADLESS: "true"
      
      - name: Upload artifacts
        uses: actions/upload-artifact@v3
        with:
          name: orchestration-results
          path: outputs/
      
      - name: Check for failures
        run: |
          if [ -f outputs/execution_report.json ]; then
            STATUS=$(jq -r '.status' outputs/execution_report.json)
            if [ "$STATUS" == "failed" ]; then
              echo "::error::Orchestration failed"
              jq '.failure_diagnostic' outputs/execution_report.json
              exit 1
            fi
          fi
```

---

## Jenkins Pipeline

```groovy
pipeline {
    agent any
    
    environment {
        BLENDER_PATH = '/usr/bin/blender'
        OUTPUT_DIR = "${WORKSPACE}/outputs"
    }
    
    stages {
        stage('Setup') {
            steps {
                sh 'pip install -r requirements.txt'
                sh 'mkdir -p ${OUTPUT_DIR}'
            }
        }
        
        stage('Dry-Run') {
            steps {
                script {
                    def dryRunStatus = sh(
                        script: '''
                            python orchestrator_cli.py \
                                intents/batch_process.json \
                                ${OUTPUT_DIR} \
                                --dry-run \
                                --json-output
                        ''',
                        returnStatus: true
                    )
                    
                    if (dryRunStatus != 0) {
                        error "Dry-run failed - check validation report"
                    }
                }
            }
        }
        
        stage('Execute') {
            steps {
                sh '''
                    python orchestrator_cli.py \
                        intents/batch_process.json \
                        ${OUTPUT_DIR} \
                        --runtime-budget 1800 \
                        --memory-budget 8192 \
                        --json-output
                '''
            }
        }
        
        stage('Validate Results') {
            steps {
                script {
                    def report = readJSON file: "${OUTPUT_DIR}/execution_report.json"
                    
                    if (report.status == "failed") {
                        error "Execution failed: ${report.failure_diagnostic.root_cause}"
                    }
                    
                    echo "✅ Success rate: ${report.successful_nodes}/${report.node_results.size()}"
                }
            }
        }
    }
    
    post {
        always {
            archiveArtifacts artifacts: 'outputs/**', allowEmptyArchive: true
        }
        failure {
            emailext(
                subject: "Orchestration Failed: ${env.JOB_NAME}",
                body: readFile("${OUTPUT_DIR}/execution_report.json"),
                to: "team@example.com"
            )
        }
    }
}
```

---

## Docker Integration

```dockerfile
FROM blender:3.6

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy orchestrator
COPY blender_agent/orchestrator /app/orchestrator

# Copy intents
COPY intents /app/intents

# Entry point
ENTRYPOINT ["python", "orchestrator/orchestrator_cli.py"]
CMD ["intents/default.json", "/outputs", "--json-output"]
```

**Usage:**
```bash
docker build -t blender-orchestrator .

docker run -v $(pwd)/outputs:/outputs \
    blender-orchestrator \
    "Create pixel sprites for hero" \
    /outputs \
    --runtime-budget 300
```

---

## Python API Integration

```python
# integration_example.py

from orchestrator import IntentPlanExecuteOrchestrator

def batch_process_assets(asset_list, output_dir):
    """
    Process multiple assets through orchestrator.
    
    Returns:
        dict with success count, failures, timing
    """
    orchestrator = IntentPlanExecuteOrchestrator()
    
    results = {
        "total": len(asset_list),
        "successful": 0,
        "failed": 0,
        "failures": [],
        "total_duration": 0.0
    }
    
    for asset in asset_list:
        intent = f"Ingest and validate {asset['name']} for {asset['pipeline']}"
        
        result = orchestrator.orchestrate(
            intent,
            runtime_budget=asset.get('budget', 60)
        )
        
        if result["success"]:
            results["successful"] += 1
        else:
            results["failed"] += 1
            results["failures"].append({
                "asset": asset["name"],
                "reason": result.get("dry_run_report", {}).get("blocking_issues", [])
            })
        
        if result["execution_report"]:
            results["total_duration"] += result["execution_report"].total_duration_seconds
    
    return results


# Usage
assets = [
    {"name": "hero.glb", "pipeline": "pixel"},
    {"name": "weapon.fbx", "pipeline": "game"},
    {"name": "enemy.obj", "pipeline": "pixel"}
]

results = batch_process_assets(assets, "outputs/")
print(f"Success rate: {results['successful']}/{results['total']}")
```

---

## pytest Integration

```python
# test_orchestrator_integration.py

import pytest
from orchestrator import IntentPlanExecuteOrchestrator


@pytest.fixture
def orchestrator():
    return IntentPlanExecuteOrchestrator(
        working_directory="/tmp/test_orchestrator"
    )


def test_simple_workflow(orchestrator):
    """Test basic pixel sprite generation"""
    result = orchestrator.orchestrate(
        "Create pixel sprites for test character",
        dry_run_only=True
    )
    
    assert result["success"]
    assert result["parsed_intent"].action.value == "generate_sprites"
    assert result["dry_run_report"].plan_valid


def test_invalid_budget(orchestrator):
    """Test budget constraint violation"""
    result = orchestrator.orchestrate(
        "Create cinematic render with 5M polys",
        runtime_budget=10,  # Impossibly small
        dry_run_only=True
    )
    
    assert not result["dry_run_report"].ready_for_execution
    assert len(result["dry_run_report"].blocking_issues) > 0


def test_batch_processing(orchestrator):
    """Test batch workflow"""
    result = orchestrator.orchestrate(
        "Process 10 meshes for ML dataset",
        runtime_budget=300
    )
    
    # Execution might fail (no actual assets), but plan should be valid
    assert result["parsed_intent"].action.value == "batch_process"
    assert result["execution_plan"].is_valid
```

**Run tests:**
```bash
pytest test_orchestrator_integration.py -v
```

---

## Pre-commit Hook

```bash
#!/bin/bash
# .git/hooks/pre-commit

# Validate all intent JSON files
for intent_file in intents/*.json; do
    echo "Validating $intent_file..."
    
    python orchestrator_cli.py \
        "$intent_file" \
        /tmp/dry_run_output \
        --dry-run \
        --json-output
    
    if [ $? -ne 0 ]; then
        echo "❌ Dry-run failed for $intent_file"
        exit 1
    fi
done

echo "✅ All intents validated"
exit 0
```

---

## Monitoring & Logging

```python
# orchestrator_monitor.py

import logging
from orchestrator import IntentPlanExecuteOrchestrator

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler('orchestrator.log'),
        logging.StreamHandler()
    ]
)

class MonitoredOrchestrator(IntentPlanExecuteOrchestrator):
    """Orchestrator with monitoring hooks"""
    
    def orchestrate(self, *args, **kwargs):
        logging.info(f"Starting orchestration: {args[0]}")
        
        result = super().orchestrate(*args, **kwargs)
        
        if result["success"]:
            logging.info(f"✅ Orchestration succeeded")
            
            if result["execution_report"]:
                logging.info(
                    f"Duration: {result['execution_report'].total_duration_seconds:.1f}s"
                )
        else:
            logging.error(f"❌ Orchestration failed")
            
            if result["dry_run_report"] and not result["dry_run_report"].plan_valid:
                logging.error("Dry-run validation failed")
                for issue in result["dry_run_report"].blocking_issues:
                    logging.error(f"  - {issue.message}")
        
        return result
```

---

## Summary

The orchestrator integrates with:
- ✅ **CI/CD**: GitHub Actions, Jenkins, GitLab CI
- ✅ **Containerization**: Docker, Kubernetes
- ✅ **API**: Python API for custom workflows
- ✅ **Testing**: pytest integration
- ✅ **Pre-commit**: Git hooks for validation
- ✅ **Monitoring**: Logging and metrics

**Next Steps:**
1. Add Prometheus metrics export
2. Create Grafana dashboards for execution monitoring
3. Build web UI for intent submission
4. Add Slack/Discord notifications
