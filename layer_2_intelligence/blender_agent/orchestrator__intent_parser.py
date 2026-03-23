"""
INTENT-PLAN-EXECUTE ORCHESTRATOR: Intent Parsing System
Converts natural language and structured commands into ParsedIntent objects.

This module handles Phase 1 of orchestration:
- Natural language understanding
- Entity extraction
- Constraint parsing
- Module selection
- Confidence scoring
"""

from typing import List, Dict, Optional, Tuple
from orchestrator_schemas import (
    ParsedIntent, ActionType, PipelineType, IntentConstraint,
    ConstraintType, ExecutionStrategy
)
import re


# ============================================================================
# INTENT PARSER
# ============================================================================

class IntentParser:
    """
    Parses natural language or structured JSON into ParsedIntent objects.
    
    Handles:
    - Action verb extraction (create, validate, export, etc.)
    - Entity identification (character, weapon, environment)
    - Constraint extraction (style, engine, budget)
    - Pipeline classification (pixel, game, ml, cinematic)
    - Module selection (which modules needed?)
    """
    
    # Action patterns
    ACTION_PATTERNS = {
        ActionType.GENERATE_SPRITES: [
            r"create\s+sprites?",
            r"generate\s+sprites?",
            r"make\s+sprites?",
            r"render\s+sprites?",
        ],
        ActionType.VALIDATE_ASSET: [
            r"validate\s+asset",
            r"check\s+asset",
            r"lint\s+asset",
            r"verify\s+asset",
        ],
        ActionType.INGEST_MESH: [
            r"ingest\s+mesh",
            r"import\s+mesh",
            r"load\s+mesh",
            r"sanitize\s+mesh",
        ],
        ActionType.BATCH_PROCESS: [
            r"batch\s+process",
            r"process\s+\d+",
            r"bulk\s+import",
        ],
        ActionType.EXPORT_ASSET: [
            r"export\s+asset",
            r"save\s+asset",
            r"output\s+asset",
        ],
        ActionType.OPTIMIZE_MESH: [
            r"optimize\s+mesh",
            r"reduce\s+polys?",
            r"simplify\s+mesh",
        ],
    }
    
    # Pipeline patterns
    PIPELINE_PATTERNS = {
        PipelineType.PIXEL: [
            r"pixel",
            r"gamemaker",
            r"retro",
            r"2d",
        ],
        PipelineType.GAME: [
            r"game",
            r"unity",
            r"unreal",
            r"godot",
            r"3d",
        ],
        PipelineType.ML: [
            r"ml",
            r"machine\s+learning",
            r"dataset",
            r"training",
        ],
        PipelineType.CINEMATIC: [
            r"cinematic",
            r"film",
            r"render",
            r"high\s+quality",
        ],
    }
    
    # Module mappings
    MODULE_MAPPINGS = {
        ActionType.INGEST_MESH: ["ExternalMeshIngestModule"],
        ActionType.VALIDATE_ASSET: ["AssetQALintModule"],
        ActionType.GENERATE_SPRITES: [
            "ExternalMeshIngestModule",
            "AssetQALintModule",
            "PixelSynthCaptureModule"
        ],
        ActionType.EXPORT_ASSET: ["ExportModule"],
        ActionType.OPTIMIZE_MESH: ["MeshOptimizerModule"],
    }
    
    PIPELINE_MODULE_MAPPINGS = {
        PipelineType.PIXEL: ["GameEngineValidationAgent"],
        PipelineType.GAME: ["GameEngineValidationAgent"],
    }
    
    def __init__(self):
        self.confidence_threshold = 0.8
    
    def parse(
        self,
        raw_intent: str,
        structured_intent: Optional[Dict] = None
    ) -> ParsedIntent:
        """
        Parse raw intent (natural language or JSON) into ParsedIntent.
        
        Args:
            raw_intent: Natural language description
            structured_intent: Optional pre-structured JSON
        
        Returns:
            ParsedIntent object
        """
        if structured_intent:
            return self._parse_structured(structured_intent)
        else:
            return self._parse_natural_language(raw_intent)
    
    def _parse_natural_language(self, text: str) -> ParsedIntent:
        """Parse natural language intent"""
        text_lower = text.lower()
        
        # Extract action
        action, action_confidence = self._extract_action(text_lower)
        
        # Extract pipeline
        pipeline, pipeline_confidence = self._extract_pipeline(text_lower)
        
        # Extract entities
        entities = self._extract_entities(text)
        
        # Extract constraints
        constraints = self._extract_constraints(text_lower)
        
        # Select modules
        modules = self._select_modules(action, pipeline)
        
        # Calculate overall confidence
        confidence = (action_confidence + pipeline_confidence) / 2.0
        
        # Identify ambiguities
        ambiguities = []
        if action_confidence < self.confidence_threshold:
            ambiguities.append(f"Uncertain action: {action.value} (confidence: {action_confidence:.2f})")
        if pipeline_confidence < self.confidence_threshold:
            ambiguities.append(f"Uncertain pipeline: {pipeline.value} (confidence: {pipeline_confidence:.2f})")
        if not entities:
            ambiguities.append("No entities identified - may need clarification")
        
        return ParsedIntent(
            action=action,
            target_pipeline=pipeline,
            entities=entities,
            constraints=constraints,
            modules_required=modules,
            raw_intent=text,
            confidence=confidence,
            ambiguities=ambiguities
        )
    
    def _parse_structured(self, data: Dict) -> ParsedIntent:
        """Parse structured JSON intent"""
        return ParsedIntent(
            action=ActionType(data["action"]),
            target_pipeline=PipelineType(data.get("pipeline", "generic")),
            entities=data.get("entities", []),
            constraints=[
                IntentConstraint(
                    constraint_type=ConstraintType(c.get("type", "custom")),
                    key=c["key"],
                    value=c["value"],
                    required=c.get("required", True)
                )
                for c in data.get("constraints", [])
            ],
            execution_strategy=ExecutionStrategy(data.get("strategy", "deterministic")),
            max_runtime_seconds=data.get("max_runtime_seconds"),
            max_memory_mb=data.get("max_memory_mb"),
            modules_required=data.get("modules_required", []),
            modules_forbidden=data.get("modules_forbidden", []),
            raw_intent=data.get("raw_intent"),
            confidence=1.0  # Structured intents are high confidence
        )
    
    def _extract_action(self, text: str) -> Tuple[ActionType, float]:
        """Extract action verb from text"""
        matches = []
        
        for action_type, patterns in self.ACTION_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, text):
                    matches.append(action_type)
                    break
        
        if not matches:
            # Default fallback
            return ActionType.CUSTOM, 0.5
        
        # Return first match with high confidence
        return matches[0], 0.9
    
    def _extract_pipeline(self, text: str) -> Tuple[PipelineType, float]:
        """Extract target pipeline from text"""
        matches = []
        
        for pipeline_type, patterns in self.PIPELINE_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, text):
                    matches.append(pipeline_type)
                    break
        
        if not matches:
            # Default fallback
            return PipelineType.GENERIC, 0.6
        
        # Return first match
        return matches[0], 0.9
    
    def _extract_entities(self, text: str) -> List[str]:
        """
        Extract entity names from text.
        
        Looks for:
        - Proper nouns (capitalized words)
        - Common entity types (character, weapon, environment)
        - Quoted strings
        """
        entities = []
        
        # Find quoted strings
        quoted = re.findall(r'"([^"]+)"', text)
        entities.extend(quoted)
        
        # Find proper nouns (capitalized words)
        words = text.split()
        for word in words:
            # Skip if first word or after punctuation
            if word[0].isupper() and word.lower() not in ["create", "generate", "make", "for"]:
                entities.append(word)
        
        # Find common entity patterns
        entity_patterns = [
            r"(character|hero|villain|npc)",
            r"(weapon|sword|gun|axe)",
            r"(environment|level|scene|world)",
            r"(vehicle|car|ship|tank)",
        ]
        
        for pattern in entity_patterns:
            matches = re.findall(pattern, text.lower())
            entities.extend(matches)
        
        # Deduplicate while preserving order
        seen = set()
        unique_entities = []
        for e in entities:
            e_lower = e.lower()
            if e_lower not in seen:
                seen.add(e_lower)
                unique_entities.append(e)
        
        return unique_entities
    
    def _extract_constraints(self, text: str) -> List[IntentConstraint]:
        """Extract constraints from text"""
        constraints = []
        
        # Poly budget
        poly_match = re.search(r"(\d+)k?\s*(poly|triangle|vert)", text)
        if poly_match:
            value = int(poly_match.group(1))
            if "k" in text[poly_match.start():poly_match.end()]:
                value *= 1000
            constraints.append(IntentConstraint(
                constraint_type=ConstraintType.POLY_BUDGET,
                key="max_triangles",
                value=value
            ))
        
        # Runtime budget
        runtime_match = re.search(r"(\d+)\s*(second|minute|hour)", text)
        if runtime_match:
            value = int(runtime_match.group(1))
            unit = runtime_match.group(2)
            if "minute" in unit:
                value *= 60
            elif "hour" in unit:
                value *= 3600
            constraints.append(IntentConstraint(
                constraint_type=ConstraintType.RUNTIME_BUDGET,
                key="max_runtime_seconds",
                value=value
            ))
        
        # Style
        style_patterns = {
            "pixel": r"pixel|retro|8bit|16bit",
            "realistic": r"realistic|photorealistic|cinematic",
            "stylized": r"stylized|cartoon|anime",
        }
        for style, pattern in style_patterns.items():
            if re.search(pattern, text):
                constraints.append(IntentConstraint(
                    constraint_type=ConstraintType.STYLE,
                    key="style",
                    value=style
                ))
                break
        
        # Engine
        engine_patterns = {
            "gamemaker": r"gamemaker",
            "unity": r"unity",
            "unreal": r"unreal",
            "godot": r"godot",
        }
        for engine, pattern in engine_patterns.items():
            if re.search(pattern, text):
                constraints.append(IntentConstraint(
                    constraint_type=ConstraintType.ENGINE,
                    key="target_engine",
                    value=engine
                ))
                break
        
        return constraints
    
    def _select_modules(
        self,
        action: ActionType,
        pipeline: PipelineType
    ) -> List[str]:
        """Select required modules based on action and pipeline"""
        modules = []
        
        # Add action-specific modules
        if action in self.MODULE_MAPPINGS:
            modules.extend(self.MODULE_MAPPINGS[action])
        
        # Add pipeline-specific modules
        if pipeline in self.PIPELINE_MODULE_MAPPINGS:
            modules.extend(self.PIPELINE_MODULE_MAPPINGS[pipeline])
        
        # Deduplicate
        return list(set(modules))


# ============================================================================
# ENTITY EXTRACTOR
# ============================================================================

class EntityExtractor:
    """Advanced entity extraction (can be extended with NLP models)"""
    
    def __init__(self):
        self.entity_types = [
            "character", "weapon", "vehicle", "environment",
            "prop", "furniture", "architecture", "creature"
        ]
    
    def extract(self, text: str) -> List[Dict[str, str]]:
        """
        Extract entities with types.
        
        Returns:
            List of {"name": "...", "type": "..."}
        """
        entities = []
        text_lower = text.lower()
        
        for entity_type in self.entity_types:
            # Pattern: "TYPE named NAME" or "NAME TYPE"
            patterns = [
                rf"{entity_type}\s+named\s+([A-Za-z_]+)",
                rf"([A-Z][a-z]+)\s+{entity_type}",
            ]
            
            for pattern in patterns:
                matches = re.findall(pattern, text)
                for match in matches:
                    entities.append({
                        "name": match,
                        "type": entity_type
                    })
        
        return entities


# ============================================================================
# CONSTRAINT RESOLVER
# ============================================================================

class ConstraintResolver:
    """Resolves conflicting constraints and applies defaults"""
    
    DEFAULT_CONSTRAINTS = {
        PipelineType.PIXEL: {
            "max_triangles": 10000,
            "max_runtime_seconds": 60,
            "max_memory_mb": 1024,
        },
        PipelineType.GAME: {
            "max_triangles": 50000,
            "max_runtime_seconds": 300,
            "max_memory_mb": 2048,
        },
        PipelineType.ML: {
            "max_triangles": 100000,
            "max_runtime_seconds": 600,
            "max_memory_mb": 4096,
        },
        PipelineType.CINEMATIC: {
            "max_triangles": 1000000,
            "max_runtime_seconds": 3600,
            "max_memory_mb": 8192,
        },
    }
    
    def resolve(
        self,
        constraints: List[IntentConstraint],
        pipeline: PipelineType
    ) -> List[IntentConstraint]:
        """
        Resolve constraints by:
        1. Removing duplicates (last wins)
        2. Applying pipeline defaults
        3. Validating ranges
        """
        # Build constraint dict
        constraint_dict = {}
        for c in constraints:
            constraint_dict[c.key] = c
        
        # Apply defaults
        if pipeline in self.DEFAULT_CONSTRAINTS:
            for key, value in self.DEFAULT_CONSTRAINTS[pipeline].items():
                if key not in constraint_dict:
                    constraint_dict[key] = IntentConstraint(
                        constraint_type=self._infer_type(key),
                        key=key,
                        value=value,
                        required=False
                    )
        
        return list(constraint_dict.values())
    
    def _infer_type(self, key: str) -> ConstraintType:
        """Infer constraint type from key"""
        if "poly" in key or "triangle" in key:
            return ConstraintType.POLY_BUDGET
        elif "runtime" in key or "time" in key:
            return ConstraintType.RUNTIME_BUDGET
        elif "memory" in key:
            return ConstraintType.MEMORY_BUDGET
        elif "style" in key:
            return ConstraintType.STYLE
        elif "engine" in key:
            return ConstraintType.ENGINE
        else:
            return ConstraintType.CUSTOM


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def parse_intent(raw_intent: str) -> ParsedIntent:
    """Quick intent parsing"""
    parser = IntentParser()
    return parser.parse(raw_intent)


def parse_structured_intent(data: Dict) -> ParsedIntent:
    """Parse structured JSON intent"""
    parser = IntentParser()
    return parser.parse("", structured_intent=data)
