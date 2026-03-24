"""
Phase 7: Integration Artifacts
Emit:
- JSON logic nodes
- JSON schemas
- API contracts
- LLM prompt wrappers
"""

from typing import Dict, List, Any
from datetime import datetime
from ..core.compiler import CompilationResult, CompilationPhase


class IntegrationPhase:
    """
    Phase 7: Integration Artifacts
    
    Generates integration-ready artifacts:
    - REST API contracts (OpenAPI spec)
    - LLM prompt templates
    - Deployment recipes
    - Configuration files
    - Documentation
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        
    def execute(self, codegen_artifacts: Dict[str, Any]) -> CompilationResult:
        """
        Execute integration phase
        
        Args:
            codegen_artifacts: Output from Phase 6
            
        Returns:
            Compilation result with integration artifacts
        """
        # Generate integration artifacts
        api_contracts = self._generate_api_contracts()
        recipes = self._generate_deployment_recipes()
        llm_prompts = self._generate_llm_prompts()
        config_files = self._generate_config_files()
        
        return CompilationResult(
            phase=CompilationPhase.INTEGRATION,
            status="complete",
            artifacts={
                "api_contracts": api_contracts,
                "recipes": recipes,
                "llm_prompts": llm_prompts,
                "config_files": config_files
            },
            gaps_detected=[],
            warnings=[],
            errors=[],
            timestamp=datetime.utcnow().isoformat()
        )
    
    def _generate_api_contracts(self) -> Dict[str, Any]:
        """Generate OpenAPI/REST API contracts"""
        return {
            "openapi": "3.0.0",
            "info": {
                "title": "ULSG Generated Logic System API",
                "version": "1.0.0",
                "description": "Auto-generated API for compiled logic system"
            },
            "servers": [
                {
                    "url": "http://localhost:8000/api/v1",
                    "description": "Development server"
                }
            ],
            "paths": {
                "/evaluate": {
                    "post": {
                        "summary": "Evaluate logic rules",
                        "description": "Submit data for logic evaluation",
                        "requestBody": {
                            "required": True,
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/EvaluationRequest"
                                    }
                                }
                            }
                        },
                        "responses": {
                            "200": {
                                "description": "Successful evaluation",
                                "content": {
                                    "application/json": {
                                        "schema": {
                                            "$ref": "#/components/schemas/EvaluationResponse"
                                        }
                                    }
                                }
                            },
                            "400": {
                                "description": "Invalid input"
                            },
                            "500": {
                                "description": "Server error"
                            }
                        }
                    }
                },
                "/score": {
                    "post": {
                        "summary": "Calculate score",
                        "description": "Calculate weighted score from components",
                        "requestBody": {
                            "required": True,
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/ScoreRequest"
                                    }
                                }
                            }
                        },
                        "responses": {
                            "200": {
                                "description": "Score calculated",
                                "content": {
                                    "application/json": {
                                        "schema": {
                                            "$ref": "#/components/schemas/ScoreResponse"
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "components": {
                "schemas": {
                    "EvaluationRequest": {
                        "type": "object",
                        "required": ["data"],
                        "properties": {
                            "data": {
                                "type": "object",
                                "description": "Input data to evaluate"
                            },
                            "rules": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "Optional: specific rules to evaluate"
                            }
                        }
                    },
                    "EvaluationResponse": {
                        "type": "object",
                        "properties": {
                            "result": {
                                "type": "boolean",
                                "description": "Evaluation result"
                            },
                            "matched_rules": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
                            "confidence": {
                                "type": "number",
                                "minimum": 0,
                                "maximum": 1
                            },
                            "metadata": {
                                "type": "object"
                            }
                        }
                    },
                    "ScoreRequest": {
                        "type": "object",
                        "required": ["components", "weights"],
                        "properties": {
                            "components": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "required": ["name", "value"],
                                    "properties": {
                                        "name": {"type": "string"},
                                        "value": {"type": "number"},
                                        "confidence": {"type": "number"}
                                    }
                                }
                            },
                            "weights": {
                                "type": "object",
                                "additionalProperties": {"type": "number"}
                            }
                        }
                    },
                    "ScoreResponse": {
                        "type": "object",
                        "properties": {
                            "score": {
                                "type": "number",
                                "minimum": 0,
                                "maximum": 1
                            },
                            "confidence": {
                                "type": "number"
                            },
                            "breakdown": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "component": {"type": "string"},
                                        "contribution": {"type": "number"}
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    
    def _generate_deployment_recipes(self) -> List[Dict[str, Any]]:
        """Generate deployment recipes for different platforms"""
        return [
            {
                "recipe_id": "deploy_docker",
                "name": "Docker Deployment",
                "platform": "Docker",
                "steps": [
                    {
                        "step": 1,
                        "action": "Create Dockerfile",
                        "content": """FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
"""
                    },
                    {
                        "step": 2,
                        "action": "Build image",
                        "command": "docker build -t ulsg-logic-system:latest ."
                    },
                    {
                        "step": 3,
                        "action": "Run container",
                        "command": "docker run -p 8000:8000 ulsg-logic-system:latest"
                    }
                ]
            },
            {
                "recipe_id": "deploy_aws_lambda",
                "name": "AWS Lambda Deployment",
                "platform": "AWS Lambda",
                "steps": [
                    {
                        "step": 1,
                        "action": "Package dependencies",
                        "command": "pip install -r requirements.txt -t package/"
                    },
                    {
                        "step": 2,
                        "action": "Create deployment package",
                        "command": "cd package && zip -r ../deployment.zip . && cd .. && zip -g deployment.zip *.py"
                    },
                    {
                        "step": 3,
                        "action": "Deploy to Lambda",
                        "command": "aws lambda create-function --function-name ulsg-logic --runtime python3.11 --handler lambda_function.lambda_handler --zip-file fileb://deployment.zip"
                    }
                ]
            },
            {
                "recipe_id": "deploy_fastapi",
                "name": "FastAPI Server Deployment",
                "platform": "FastAPI",
                "steps": [
                    {
                        "step": 1,
                        "action": "Create FastAPI app",
                        "content": """from fastapi import FastAPI
from generated_logic_system import LogicSystemExecutor

app = FastAPI(title="ULSG Logic System")
executor = LogicSystemExecutor()

@app.post("/evaluate")
async def evaluate(data: dict):
    result = executor.execute_with_failsafe(
        lambda: process_evaluation(data),
        fallback_value={"error": "Evaluation failed"}
    )
    return result

@app.get("/health")
async def health():
    return {"status": "healthy"}
"""
                    },
                    {
                        "step": 2,
                        "action": "Run server",
                        "command": "uvicorn main:app --reload"
                    }
                ]
            }
        ]
    
    def _generate_llm_prompts(self) -> Dict[str, Dict[str, Any]]:
        """Generate LLM prompt templates"""
        return {
            "rule_generation": {
                "template": """You are a logic rule generator. Generate a precise rule based on this requirement:

Requirement: {requirement}

Your rule must follow this structure:
- ID: A unique identifier
- Condition: An explicit IF statement
- Action: The THEN action to execute
- Priority: Integer 0-100 (higher = more important)
- Confidence: Float 0-1 (how certain you are)

Output Format (JSON):
{
  "id": "rule_001",
  "condition": "IF condition_here",
  "action": "THEN action_here",
  "priority": 75,
  "confidence": 0.85
}

Rule:""",
                "variables": ["requirement"],
                "output_format": "json"
            },
            "conflict_resolution": {
                "template": """You are a logic conflict resolver. Analyze these conflicting rules and recommend a resolution:

Rules in Conflict:
{rules}

Context:
{context}

Your analysis must include:
1. Nature of the conflict
2. Recommended resolution strategy
3. Risk assessment
4. Modified rules (if applicable)

Provide your analysis:""",
                "variables": ["rules", "context"],
                "output_format": "text"
            },
            "gap_detection": {
                "template": """You are a logic gap analyzer. Review this logic system and identify missing components:

Current Logic:
{logic_description}

Analyze for:
1. Missing error handling
2. Unhandled edge cases
3. Missing validation rules
4. Implicit assumptions
5. Security vulnerabilities

Identified Gaps:""",
                "variables": ["logic_description"],
                "output_format": "structured_list"
            },
            "scoring_design": {
                "template": """You are a scoring system designer. Create a weighted scoring formula for:

Goal: {goal}
Input Factors: {factors}
Constraints: {constraints}

Design a scoring formula that includes:
1. Weight for each factor (sum to 1.0)
2. Mathematical formula
3. Threshold values (high/medium/low)
4. Justification for weights

Scoring Design:""",
                "variables": ["goal", "factors", "constraints"],
                "output_format": "json"
            }
        }
    
    def _generate_config_files(self) -> Dict[str, str]:
        """Generate configuration files"""
        return {
            "requirements.txt": """# ULSG Generated Logic System Requirements
python>=3.11
pydantic>=2.0
fastapi>=0.104
uvicorn>=0.24
pytest>=7.4
""",
            "config.yaml": """# ULSG Logic System Configuration
system:
  name: "ulsg_generated_system"
  version: "1.0.0"
  
execution:
  timeout_ms: 5000
  max_retries: 3
  enable_failsafes: true
  
scoring:
  default_weight: 0.5
  normalization: "min_max"
  confidence_threshold: 0.7
  
logging:
  level: "INFO"
  format: "json"
  destination: "stdout"
  
monitoring:
  enabled: true
  metrics:
    - "execution_time"
    - "error_rate"
    - "throughput"
""",
            ".env.example": """# Environment Configuration
ENVIRONMENT=development
API_PORT=8000
LOG_LEVEL=INFO
ENABLE_CORS=true
MAX_WORKERS=4
TIMEOUT_SECONDS=30
""",
            "docker-compose.yml": """version: '3.8'

services:
  ulsg-logic-system:
    build: .
    ports:
      - "8000:8000"
    environment:
      - ENVIRONMENT=production
      - LOG_LEVEL=INFO
    volumes:
      - ./logs:/app/logs
    restart: unless-stopped
    
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
      
volumes:
  redis_data:
"""
        }
