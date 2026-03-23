"""
Intent Router Module
===================

LLM plugin routing logic based on intent classification from Veritaxis documentation.
Library references serve as LLM plugin routing logic based on intent classification.
"""

from typing import Any, Dict, List, Optional, Union, Callable
import re

try:
    from ..base_module import BaseModule
except ImportError:
    try:
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from base_module import BaseModule
    except ImportError:
        try:
            from core.intelligence.base_module import BaseModule
        except ImportError:
            # Fallback with proper __init__
            class BaseModule:
                def __init__(self, name: str, version: str = "1.0.0", category: str = "general", config=None):
                    self.name = name
                    self.version = version
                    self.category = category
                    self.config = config or {}

class IntentRouterModule(BaseModule):
    """Intent classification and plugin routing for LLM ecosystem"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        config = config or {}
        super().__init__(
            name="intent_router",
            version=config.get('version', '1.0.0'),
            category="llm_logic"
        )
        self.description = "Intent classification and plugin routing for LLM ecosystem"
        self.required_inputs = ["input_text"]
        self.dependencies = []
        self.tags = ["intent", "routing", "classification", "llm", "plugins"]
        
        # Intent classification patterns
        self.intent_patterns = {
            "data_science": {
                "keywords": ["analyze", "data", "statistics", "correlation", "regression", "model", "dataset", "dataframe"],
                "patterns": [r"analyze.*data", r"statistical.*analysis", r"machine learning", r"data.*science"],
                "confidence_threshold": 0.6
            },
            "visualization": {
                "keywords": ["plot", "chart", "graph", "visualize", "display", "show", "diagram", "heatmap"],
                "patterns": [r"create.*plot", r"show.*chart", r"visualize.*data", r"generate.*graph"],
                "confidence_threshold": 0.7
            },
            "text_processing": {
                "keywords": ["text", "language", "nlp", "sentiment", "tokenize", "parse", "extract"],
                "patterns": [r"process.*text", r"natural language", r"text.*analysis", r"language.*processing"],
                "confidence_threshold": 0.6
            },
            "file_operations": {
                "keywords": ["file", "save", "load", "read", "write", "export", "import", "download"],
                "patterns": [r"save.*file", r"load.*data", r"export.*to", r"read.*from"],
                "confidence_threshold": 0.8
            },
            "calculation": {
                "keywords": ["calculate", "compute", "math", "formula", "equation", "solve", "numeric"],
                "patterns": [r"calculate.*", r"compute.*", r"solve.*equation", r"mathematical.*"],
                "confidence_threshold": 0.7
            },
            "generation": {
                "keywords": ["generate", "create", "build", "make", "produce", "synthesize", "construct"],
                "patterns": [r"generate.*", r"create.*", r"build.*", r"make.*"],
                "confidence_threshold": 0.5
            },
            "question_answering": {
                "keywords": ["what", "how", "why", "when", "where", "who", "explain", "describe"],
                "patterns": [r"what is", r"how to", r"why does", r"explain.*", r"describe.*"],
                "confidence_threshold": 0.6
            },
            "narrative_analysis": {
                "keywords": ["narrative", "story", "disinformation", "bias", "propaganda", "misinformation", "fact-check"],
                "patterns": [r"analyze.*narrative", r"fact.*check", r"disinformation.*", r"bias.*analysis"],
                "confidence_threshold": 0.8
            }
        }
        
        # Plugin routing mappings
        self.plugin_mappings = {
            "data_science": ["data_science.workflow_pipeline", "data_science.dataframe_operations", "data_science.array_operations"],
            "visualization": ["visualization.dynamic_visualizer", "visualization.plot_engine", "visualization.seaborn_plots"],
            "text_processing": ["llm_logic.prompt_processor", "llm_logic.quality_validator"],
            "narrative_analysis": ["narrative.nprs_engine", "narrative.entropy_calculator", "narrative.pose_analyzer"],
            "calculation": ["data_science.array_operations", "utils.math_operations"],
            "generation": ["llm_logic.prompt_processor", "utils.content_generator"],
            "question_answering": ["llm_logic.intent_router", "llm_logic.quality_validator"],
            "file_operations": ["utils.file_manager", "data_science.data_preprocessing"]
        }
        
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict] = None) -> Dict[str, Any]:
        """Execute intent classification and routing"""
        try:
            input_text = inputs["input_text"]
            config = config or {}
            
            # Classify intent
            intent_results = self._classify_intent(input_text, config)
            
            # Route to appropriate plugins
            routing_results = self._route_to_plugins(intent_results, config)
            
            # Generate routing confidence
            routing_confidence = self._calculate_routing_confidence(intent_results, routing_results)
            
            output = {
                "input_text": input_text,
                "intent_classification": intent_results,
                "plugin_routing": routing_results,
                "routing_confidence": routing_confidence,
                "execution_plan": self._create_execution_plan(routing_results),
                "fallback_options": self._get_fallback_options(intent_results)
            }
            
            self.log_execution(inputs, output, True)
            return self.format_output(output)
            
        except Exception as e:
            error_output = {"error": str(e), "step": "intent_routing"}
            self.log_execution(inputs, error_output, False)
            return self.format_output(error_output, "error")
    
    def _classify_intent(self, text: str, config: Dict) -> Dict[str, Any]:
        """Classify intent from input text"""
        text_lower = text.lower()
        classification_results = {}
        
        for intent_name, intent_config in self.intent_patterns.items():
            score = self._calculate_intent_score(text_lower, intent_config)
            
            classification_results[intent_name] = {
                "score": score,
                "confidence": score,
                "matches": self._get_intent_matches(text_lower, intent_config),
                "threshold_met": score >= intent_config["confidence_threshold"]
            }
        
        # Find primary intent
        primary_intent = max(classification_results.items(), key=lambda x: x[1]["score"])
        
        # Find secondary intents
        secondary_intents = [
            (intent, data) for intent, data in classification_results.items() 
            if data["threshold_met"] and intent != primary_intent[0]
        ]
        
        return {
            "primary_intent": {
                "intent": primary_intent[0],
                "confidence": primary_intent[1]["confidence"],
                "matches": primary_intent[1]["matches"]
            },
            "secondary_intents": [
                {"intent": intent, "confidence": data["confidence"], "matches": data["matches"]}
                for intent, data in secondary_intents
            ],
            "all_scores": {intent: data["score"] for intent, data in classification_results.items()},
            "classification_quality": self._assess_classification_quality(classification_results)
        }
    
    def _calculate_intent_score(self, text: str, intent_config: Dict) -> float:
        """Calculate intent score based on keywords and patterns"""
        score = 0.0
        
        # Keyword matching
        keywords = intent_config.get("keywords", [])
        keyword_matches = sum(1 for keyword in keywords if keyword in text)
        keyword_score = (keyword_matches / len(keywords)) * 0.6 if keywords else 0
        
        # Pattern matching
        patterns = intent_config.get("patterns", [])
        pattern_matches = sum(1 for pattern in patterns if re.search(pattern, text, re.IGNORECASE))
        pattern_score = (pattern_matches / len(patterns)) * 0.4 if patterns else 0
        
        score = keyword_score + pattern_score
        
        # Boost score for exact phrase matches
        for keyword in keywords:
            if keyword in text:
                # Check if it's a whole word match
                if re.search(r'\b' + re.escape(keyword) + r'\b', text, re.IGNORECASE):
                    score += 0.1
        
        return min(1.0, score)
    
    def _get_intent_matches(self, text: str, intent_config: Dict) -> Dict[str, List[str]]:
        """Get specific matches for an intent"""
        matches = {
            "keywords": [],
            "patterns": []
        }
        
        # Find keyword matches
        for keyword in intent_config.get("keywords", []):
            if keyword in text:
                matches["keywords"].append(keyword)
        
        # Find pattern matches
        for pattern in intent_config.get("patterns", []):
            if re.search(pattern, text, re.IGNORECASE):
                matches["patterns"].append(pattern)
        
        return matches
    
    def _route_to_plugins(self, intent_results: Dict, config: Dict) -> Dict[str, Any]:
        """Route to appropriate plugins based on intent"""
        routing_results = {
            "primary_plugins": [],
            "secondary_plugins": [],
            "execution_order": [],
            "plugin_configs": {}
        }
        
        # Route primary intent
        primary_intent = intent_results["primary_intent"]["intent"]
        if primary_intent in self.plugin_mappings:
            routing_results["primary_plugins"] = self.plugin_mappings[primary_intent].copy()
            routing_results["execution_order"].extend(routing_results["primary_plugins"])
        
        # Route secondary intents
        for secondary in intent_results["secondary_intents"]:
            intent = secondary["intent"]
            if intent in self.plugin_mappings:
                secondary_plugins = self.plugin_mappings[intent]
                routing_results["secondary_plugins"].extend(secondary_plugins)
                
                # Add to execution order if not already present
                for plugin in secondary_plugins:
                    if plugin not in routing_results["execution_order"]:
                        routing_results["execution_order"].append(plugin)
        
        # Generate plugin-specific configurations
        routing_results["plugin_configs"] = self._generate_plugin_configs(
            intent_results, config
        )
        
        # Add routing metadata
        routing_results["routing_metadata"] = {
            "total_plugins": len(routing_results["execution_order"]),
            "primary_intent": primary_intent,
            "routing_strategy": config.get("routing_strategy", "confidence_based")
        }
        
        return routing_results
    
    def _generate_plugin_configs(self, intent_results: Dict, config: Dict) -> Dict[str, Dict]:
        """Generate plugin-specific configurations"""
        plugin_configs = {}
        
        primary_intent = intent_results["primary_intent"]["intent"]
        
        # Data science plugins
        if primary_intent == "data_science":
            plugin_configs["data_science.workflow_pipeline"] = {
                "stages": ["data_collection", "data_cleaning", "exploratory_analysis"],
                "auto_advance": True
            }
            plugin_configs["data_science.dataframe_operations"] = {
                "operation": "auto_detect"
            }
        
        # Visualization plugins
        elif primary_intent == "visualization":
            plugin_configs["visualization.dynamic_visualizer"] = {
                "auto_select_plots": True,
                "generate_insights": True
            }
            plugin_configs["visualization.plot_engine"] = {
                "style": "seaborn",
                "figsize": (10, 6)
            }
        
        # Text processing plugins
        elif primary_intent == "text_processing":
            plugin_configs["llm_logic.prompt_processor"] = {
                "steps": ["clean", "extract_features", "analyze", "validate"],
                "optimize_for_llm": True
            }
        
        # Narrative analysis plugins
        elif primary_intent == "narrative_analysis":
            plugin_configs["narrative.nprs_engine"] = {
                "analyze_bias": True,
                "calculate_entropy": True,
                "pose_analysis": True
            }
        
        # Add global config overrides
        for plugin_name in plugin_configs:
            if config.get("plugin_overrides", {}).get(plugin_name):
                plugin_configs[plugin_name].update(config["plugin_overrides"][plugin_name])
        
        return plugin_configs
    
    def _calculate_routing_confidence(self, intent_results: Dict, routing_results: Dict) -> float:
        """Calculate overall routing confidence"""
        primary_confidence = intent_results["primary_intent"]["confidence"]
        
        # Factor in number of plugins
        plugin_count = len(routing_results["primary_plugins"])
        plugin_factor = min(1.0, plugin_count / 3)  # Optimal around 3 plugins
        
        # Factor in classification quality
        quality_factor = intent_results["classification_quality"]
        
        # Combined confidence
        routing_confidence = (primary_confidence * 0.6 + plugin_factor * 0.2 + quality_factor * 0.2)
        
        return min(1.0, max(0.0, routing_confidence))
    
    def _create_execution_plan(self, routing_results: Dict) -> Dict[str, Any]:
        """Create detailed execution plan"""
        execution_plan = {
            "phases": [],
            "dependencies": {},
            "estimated_duration": "unknown",
            "parallel_execution": []
        }
        
        plugins = routing_results["execution_order"]
        
        # Group plugins by category for parallel execution
        plugin_categories = {}
        for plugin in plugins:
            category = plugin.split('.')[0]
            if category not in plugin_categories:
                plugin_categories[category] = []
            plugin_categories[category].append(plugin)
        
        # Create execution phases
        phase_order = ["data_science", "visualization", "llm_logic", "narrative", "utils"]
        
        for phase_name in phase_order:
            if phase_name in plugin_categories:
                execution_plan["phases"].append({
                    "phase": phase_name,
                    "plugins": plugin_categories[phase_name],
                    "can_parallelize": len(plugin_categories[phase_name]) > 1
                })
        
        return execution_plan
    
    def _get_fallback_options(self, intent_results: Dict) -> List[Dict[str, Any]]:
        """Get fallback options if primary routing fails"""
        fallback_options = []
        
        # If primary intent confidence is low, suggest alternatives
        primary_confidence = intent_results["primary_intent"]["confidence"]
        
        if primary_confidence < 0.7:
            # Suggest general purpose plugins
            fallback_options.append({
                "type": "general_processing",
                "plugins": ["llm_logic.prompt_processor", "utils.text_analyzer"],
                "reason": "Low confidence in intent classification"
            })
        
        # If no secondary intents, suggest exploratory options
        if not intent_results["secondary_intents"]:
            fallback_options.append({
                "type": "exploratory",
                "plugins": ["data_science.data_preprocessing", "visualization.dynamic_visualizer"],
                "reason": "No clear secondary intents detected"
            })
        
        # Always provide manual override option
        fallback_options.append({
            "type": "manual_override",
            "plugins": "user_specified",
            "reason": "Allow manual plugin selection"
        })
        
        return fallback_options
    
    def _assess_classification_quality(self, classification_results: Dict) -> float:
        """Assess overall classification quality"""
        scores = [data["score"] for data in classification_results.values()]
        
        # Check for clear winner
        max_score = max(scores)
        second_max = sorted(scores, reverse=True)[1] if len(scores) > 1 else 0
        
        separation = max_score - second_max
        
        # Quality factors
        clear_winner = separation > 0.3
        multiple_candidates = sum(1 for score in scores if score > 0.5) > 1
        
        quality = 0.5  # Base quality
        
        if clear_winner:
            quality += 0.3
        if max_score > 0.7:
            quality += 0.2
        if not multiple_candidates:
            quality += 0.1
        else:
            quality -= 0.1
        
        return min(1.0, max(0.0, quality))
    
    def add_intent_pattern(self, intent_name: str, keywords: List[str], 
                          patterns: List[str], threshold: float = 0.6) -> bool:
        """Add new intent pattern"""
        try:
            self.intent_patterns[intent_name] = {
                "keywords": keywords,
                "patterns": patterns,
                "confidence_threshold": threshold
            }
            return True
        except Exception:
            return False
    
    def add_plugin_mapping(self, intent: str, plugins: List[str]) -> bool:
        """Add plugin mapping for intent"""
        try:
            if intent not in self.plugin_mappings:
                self.plugin_mappings[intent] = []
            self.plugin_mappings[intent].extend(plugins)
            return True
        except Exception:
            return False
    
    def get_available_intents(self) -> List[str]:
        """Get list of available intents"""
        return list(self.intent_patterns.keys())
    
    def get_available_plugins(self) -> List[str]:
        """Get list of all available plugins"""
        all_plugins = []
        for plugins in self.plugin_mappings.values():
            all_plugins.extend(plugins)
        return list(set(all_plugins))
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define expected output structure"""
        return {
            "type": "object",
            "properties": {
                "input_text": {"type": "string"},
                "intent_classification": {"type": "object"},
                "plugin_routing": {"type": "object"},
                "routing_confidence": {"type": "number", "minimum": 0, "maximum": 1},
                "execution_plan": {"type": "object"},
                "fallback_options": {"type": "array"}
            },
            "required": ["input_text", "intent_classification", "plugin_routing", "routing_confidence"]
        }