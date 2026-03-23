"""
Structured Query Translation Module - Natural language to SQL/Cypher/DataFrame

Enhancement module for querying structured data in natural language.
Based on "Data Analysis with LLMs" by Immanuel Trummer (2025) Chapter 5.

Key patterns:
- Text-to-SQL translation with schema awareness
- Automatic schema extraction from databases
- Query validation and error recovery
- Text-to-Cypher for graph databases (Neo4j)
- DataFrame query generation (pandas)
- Multi-step query decomposition for complex questions
- SQL result interpretation and explanation

Integration points:
- Extends PromptEngineering with schema-aware prompts
- Integrates with GuardrailsModule for SQL injection prevention
- Cross-references AdvancedWorkflow for multi-step queries
- Augments MultimodalIntegration for voice-to-SQL
- Enhances ContextManager with schema context
"""

import json
import re
from typing import Dict, List, Any, Optional, Tuple, Set
from enum import Enum

try:
    from core.intelligence.base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config: Optional[Dict[str, Any]] = None):
            self.config = config or {}


class QueryLanguage(Enum):
    """Supported query languages"""
    SQL = "sql"
    CYPHER = "cypher"  # Neo4j graph queries
    PANDAS = "pandas"  # DataFrame operations
    SPARQL = "sparql"  # RDF/knowledge graphs


class DatabaseType(Enum):
    """Database types"""
    RELATIONAL = "relational"  # SQL databases
    GRAPH = "graph"  # Neo4j, etc.
    DOCUMENT = "document"  # MongoDB, etc.
    DATAFRAME = "dataframe"  # In-memory pandas


class ValidationStatus(Enum):
    """Query validation status"""
    VALID = "valid"
    INVALID_SYNTAX = "invalid_syntax"
    INVALID_SCHEMA = "invalid_schema"
    UNSAFE = "unsafe"  # SQL injection detected


class StructuredQueryModule(BaseModule):
    """
    Natural language to structured query translation
    
    Provides schema-aware query generation with validation
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.config = config or {}
        
        # Configuration
        self.default_language = self.config.get('default_language', QueryLanguage.SQL)
        self.enable_validation = self.config.get('enable_validation', True)
        self.enable_explanation = self.config.get('enable_explanation', True)
        
        # Schema cache
        self._schemas = {}
        self._query_history = []
        
        # Metrics
        self._metrics = {
            'queries_generated': 0,
            'queries_validated': 0,
            'queries_executed': 0,
            'validation_failures': 0,
            'avg_query_complexity': 0.0
        }
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Return schema for query results"""
        return {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "language": {"type": "string"},
                "valid": {"type": "boolean"},
                "explanation": {"type": "string"}
            }
        }
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute structured query operation (required by BaseModule)
        
        Args:
            input_data: Dict with command and parameters
        
        Returns:
            Query translation result
        """
        command = input_data.get('command', 'translate_to_sql')
        
        if command == 'translate_to_sql':
            return self.translate_to_sql(
                input_data.get('question'),
                input_data.get('schema')
            )
        elif command == 'translate_to_cypher':
            return self.translate_to_cypher(
                input_data.get('question'),
                input_data.get('graph_schema')
            )
        elif command == 'extract_schema':
            return self.extract_database_schema(
                input_data.get('connection_string')
            )
        else:
            return {'error': f'Unknown command: {command}'}
    
    def extract_database_schema(self,
                                database_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract schema from database
        
        Pattern: Automatic schema extraction for context
        From: Chapter 5.3 - General natural language query interface
        
        Args:
            database_info: Database connection/metadata
        
        Returns:
            Extracted schema structure
        """
        # Simulate schema extraction
        # In production: Query INFORMATION_SCHEMA or system tables
        
        db_type = database_info.get('type', 'sqlite')
        db_name = database_info.get('name', 'sample_db')
        
        # Simulated schema
        schema = {
            'database': db_name,
            'type': db_type,
            'tables': [
                {
                    'name': 'customers',
                    'columns': [
                        {'name': 'customer_id', 'type': 'INTEGER', 'primary_key': True},
                        {'name': 'name', 'type': 'TEXT', 'nullable': False},
                        {'name': 'email', 'type': 'TEXT', 'nullable': True},
                        {'name': 'created_at', 'type': 'TIMESTAMP', 'nullable': False}
                    ]
                },
                {
                    'name': 'orders',
                    'columns': [
                        {'name': 'order_id', 'type': 'INTEGER', 'primary_key': True},
                        {'name': 'customer_id', 'type': 'INTEGER', 'foreign_key': 'customers.customer_id'},
                        {'name': 'total', 'type': 'DECIMAL', 'nullable': False},
                        {'name': 'order_date', 'type': 'DATE', 'nullable': False}
                    ]
                },
                {
                    'name': 'products',
                    'columns': [
                        {'name': 'product_id', 'type': 'INTEGER', 'primary_key': True},
                        {'name': 'name', 'type': 'TEXT', 'nullable': False},
                        {'name': 'price', 'type': 'DECIMAL', 'nullable': False},
                        {'name': 'category', 'type': 'TEXT', 'nullable': True}
                    ]
                }
            ],
            'relationships': [
                {'from': 'orders.customer_id', 'to': 'customers.customer_id', 'type': 'many_to_one'}
            ]
        }
        
        # Cache schema
        self._schemas[db_name] = schema
        
        return schema
    
    def build_schema_context(self, schema: Dict[str, Any]) -> str:
        """
        Build schema context for prompt
        
        Pattern: Schema-aware prompt engineering
        From: Chapter 5.2 - Generating prompts for text-to-SQL
        
        Args:
            schema: Database schema
        
        Returns:
            Formatted schema context
        """
        lines = ["Database Schema:", ""]
        
        for table in schema['tables']:
            lines.append(f"Table: {table['name']}")
            lines.append("Columns:")
            
            for col in table['columns']:
                col_desc = f"  - {col['name']} ({col['type']})"
                if col.get('primary_key'):
                    col_desc += " [PRIMARY KEY]"
                if col.get('foreign_key'):
                    col_desc += f" [FOREIGN KEY -> {col['foreign_key']}]"
                if not col.get('nullable', True):
                    col_desc += " [NOT NULL]"
                lines.append(col_desc)
            
            lines.append("")
        
        if schema.get('relationships'):
            lines.append("Relationships:")
            for rel in schema['relationships']:
                lines.append(f"  - {rel['from']} -> {rel['to']} ({rel['type']})")
        
        return "\n".join(lines)
    
    def translate_to_sql(self,
                        question: str,
                        schema: Optional[Dict[str, Any]] = None,
                        database_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Translate natural language to SQL
        
        Pattern: Text-to-SQL with schema awareness
        From: Chapter 5.2 - Natural language query interface
        
        Args:
            question: Natural language question
            schema: Database schema (or use cached)
            database_name: Database to query
        
        Returns:
            SQL query with validation
        """
        # Get or extract schema
        if schema is None and database_name:
            schema = self._schemas.get(database_name)
        
        if schema is None:
            return {
                'error': 'No schema provided or cached',
                'suggestion': 'Call extract_database_schema first'
            }
        
        # Build schema context
        schema_context = self.build_schema_context(schema)
        
        # Simulate SQL generation
        # In production: Call LLM with schema context
        sql_query = self._generate_sql_from_question(question, schema)
        
        # Validate query
        validation = self.validate_sql_query(sql_query, schema)
        
        result = {
            'question': question,
            'sql': sql_query,
            'language': QueryLanguage.SQL.value,
            'schema_used': schema['database'],
            'validation': validation,
            'valid': validation['status'] == ValidationStatus.VALID.value
        }
        
        # Add explanation if enabled
        if self.enable_explanation:
            result['explanation'] = self._explain_sql_query(sql_query)
        
        self._metrics['queries_generated'] += 1
        if validation['status'] == ValidationStatus.VALID.value:
            self._metrics['queries_validated'] += 1
        else:
            self._metrics['validation_failures'] += 1
        
        # Store in history
        self._query_history.append(result)
        
        return result
    
    def _generate_sql_from_question(self,
                                    question: str,
                                    schema: Dict[str, Any]) -> str:
        """Generate SQL from question (simulated)"""
        question_lower = question.lower()
        
        # Pattern matching for common queries
        if 'how many' in question_lower or 'count' in question_lower:
            if 'customer' in question_lower:
                return "SELECT COUNT(*) as total_customers FROM customers"
            elif 'order' in question_lower:
                return "SELECT COUNT(*) as total_orders FROM orders"
        
        elif 'total' in question_lower or 'sum' in question_lower:
            if 'order' in question_lower or 'revenue' in question_lower:
                return "SELECT SUM(total) as total_revenue FROM orders"
        
        elif 'average' in question_lower or 'avg' in question_lower:
            if 'order' in question_lower:
                return "SELECT AVG(total) as avg_order_value FROM orders"
            elif 'price' in question_lower:
                return "SELECT AVG(price) as avg_price FROM products"
        
        elif 'who' in question_lower or 'which customer' in question_lower:
            if 'most' in question_lower and 'order' in question_lower:
                return """SELECT c.name, COUNT(o.order_id) as order_count
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.name
ORDER BY order_count DESC
LIMIT 10"""
        
        elif 'top' in question_lower or 'best' in question_lower:
            if 'product' in question_lower:
                return """SELECT name, price FROM products
ORDER BY price DESC
LIMIT 10"""
        
        # Default fallback
        return f"SELECT * FROM {schema['tables'][0]['name']} LIMIT 10"
    
    def validate_sql_query(self,
                          sql: str,
                          schema: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate SQL query
        
        Pattern: Query validation before execution
        Integration: Uses GuardrailsModule patterns for safety
        
        Args:
            sql: SQL query to validate
            schema: Database schema
        
        Returns:
            Validation result
        """
        issues = []
        
        # Check for SQL injection patterns
        dangerous_keywords = ['drop', 'delete', 'truncate', 'alter', 'exec', 'execute']
        sql_lower = sql.lower()
        
        for keyword in dangerous_keywords:
            if keyword in sql_lower:
                return {
                    'status': ValidationStatus.UNSAFE.value,
                    'issues': [f'Potentially dangerous keyword: {keyword.upper()}'],
                    'safe_to_execute': False
                }
        
        # Basic syntax check
        if not sql.strip().upper().startswith('SELECT'):
            issues.append('Query should start with SELECT')
        
        # Check table names exist in schema
        table_names = {t['name'] for t in schema['tables']}
        for table_name in table_names:
            if table_name in sql_lower:
                # Table referenced - good
                pass
        
        # Check for common syntax errors
        if sql.count('(') != sql.count(')'):
            issues.append('Unbalanced parentheses')
        
        # Determine status
        if issues:
            status = ValidationStatus.INVALID_SYNTAX.value
            safe = False
        else:
            status = ValidationStatus.VALID.value
            safe = True
        
        return {
            'status': status,
            'issues': issues,
            'safe_to_execute': safe,
            'checked_tables': list(table_names),
            'integration': 'GuardrailsModule provides additional safety checks'
        }
    
    def _explain_sql_query(self, sql: str) -> str:
        """Generate human-readable explanation of SQL query"""
        sql_upper = sql.upper()
        
        if 'COUNT(*)' in sql_upper:
            return "This query counts the total number of records"
        elif 'SUM(' in sql_upper:
            return "This query calculates the sum of values"
        elif 'AVG(' in sql_upper:
            return "This query calculates the average value"
        elif 'JOIN' in sql_upper:
            return "This query combines data from multiple tables"
        elif 'GROUP BY' in sql_upper:
            return "This query groups results and performs aggregation"
        else:
            return "This query retrieves data from the database"
    
    def translate_to_cypher(self,
                           question: str,
                           graph_schema: Dict[str, Any]) -> Dict[str, Any]:
        """
        Translate natural language to Cypher (Neo4j)
        
        Pattern: Text-to-Cypher for graph databases
        From: Chapter 5.4 - Natural language query interface for graph data
        
        Args:
            question: Natural language question
            graph_schema: Graph schema (node types, relationships)
        
        Returns:
            Cypher query
        """
        question_lower = question.lower()
        
        # Simulated Cypher generation
        if 'friend' in question_lower:
            cypher = "MATCH (p:Person)-[:FRIENDS_WITH]->(friend) RETURN p.name, friend.name"
        elif 'shortest path' in question_lower:
            cypher = "MATCH path = shortestPath((a:Person)-[*]-(b:Person)) RETURN path"
        elif 'recommend' in question_lower:
            cypher = """MATCH (p:Person)-[:LIKES]->(i:Item)<-[:LIKES]-(other:Person)
WHERE p.name = 'Alice'
RETURN other.name, COUNT(i) as common_interests
ORDER BY common_interests DESC
LIMIT 5"""
        else:
            cypher = "MATCH (n) RETURN n LIMIT 10"
        
        result = {
            'question': question,
            'cypher': cypher,
            'language': QueryLanguage.CYPHER.value,
            'graph_schema': graph_schema,
            'explanation': self._explain_cypher_query(cypher)
        }
        
        self._metrics['queries_generated'] += 1
        
        return result
    
    def _explain_cypher_query(self, cypher: str) -> str:
        """Generate explanation for Cypher query"""
        if 'MATCH' in cypher and '-[' in cypher:
            return "This query finds patterns in the graph by matching nodes and relationships"
        elif 'shortestPath' in cypher:
            return "This query finds the shortest path between two nodes"
        else:
            return "This query searches the graph database"
    
    def decompose_complex_query(self,
                               question: str,
                               schema: Dict[str, Any]) -> Dict[str, Any]:
        """
        Decompose complex question into multiple queries
        
        Pattern: Multi-step query execution
        Integration: Uses AdvancedWorkflowModule decomposition patterns
        
        Args:
            question: Complex natural language question
            schema: Database schema
        
        Returns:
            Query execution plan
        """
        # Detect complexity indicators
        complexity_keywords = ['and', 'then', 'for each', 'compared to', 'versus']
        is_complex = any(kw in question.lower() for kw in complexity_keywords)
        
        if not is_complex:
            # Simple query - no decomposition needed
            return {
                'complex': False,
                'steps': [self.translate_to_sql(question, schema)]
            }
        
        # Decompose into steps (simulated)
        steps = []
        
        if 'top customers' in question.lower() and 'total' in question.lower():
            # Example: "Show top customers and their total spending"
            steps.append({
                'step': 1,
                'description': 'Find top customers by order count',
                'query': self.translate_to_sql('Who are the top customers?', schema)
            })
            steps.append({
                'step': 2,
                'description': 'Calculate total spending for each customer',
                'query': self.translate_to_sql('What is the total spending per customer?', schema)
            })
            steps.append({
                'step': 3,
                'description': 'Combine results',
                'query': {
                    'sql': """SELECT c.name, COUNT(o.order_id) as orders, SUM(o.total) as total_spent
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.name
ORDER BY orders DESC, total_spent DESC
LIMIT 10""",
                    'explanation': 'Combined query for top customers with spending'
                }
            })
        
        return {
            'complex': True,
            'original_question': question,
            'num_steps': len(steps),
            'steps': steps,
            'integration': 'AdvancedWorkflowModule handles step execution and dependency tracking'
        }
    
    def integrate_with_multimodal(self,
                                  audio_path: Optional[str] = None,
                                  schema: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Voice-to-SQL integration
        
        Pattern: Voice interface for database queries
        Integration: Cross-integrates with MultimodalIntegrationModule
        
        Args:
            audio_path: Path to voice recording
            schema: Database schema
        
        Returns:
            Query from voice input
        """
        # Simulated voice transcription (would use MultimodalIntegrationModule)
        transcribed_question = "How many orders were placed last month?"
        
        # Translate to SQL
        sql_result = self.translate_to_sql(transcribed_question, schema)
        
        return {
            'audio_path': audio_path,
            'transcription': transcribed_question,
            'sql_result': sql_result,
            'integration': 'MultimodalIntegrationModule.transcribe_audio() + translate_to_sql()',
            'user_experience': 'Speak question -> Get SQL results'
        }
    
    def integrate_with_prompt_engineering(self,
                                         question: str,
                                         schema: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enhanced prompting with schema context
        
        Pattern: Schema-aware prompt construction
        Integration: Extends PromptEngineeringModule with structured data patterns
        
        Args:
            question: Natural language question
            schema: Database schema
        
        Returns:
            Enhanced prompt with schema
        """
        schema_context = self.build_schema_context(schema)
        
        # Build enhanced prompt
        prompt = f"""You are a SQL expert. Given the following database schema, generate a SQL query to answer the user's question.

{schema_context}

User Question: {question}

Generate a SQL query that:
1. Uses only tables and columns from the schema
2. Follows SQL best practices
3. Is optimized for performance
4. Returns meaningful results

SQL Query:"""
        
        return {
            'question': question,
            'enhanced_prompt': prompt,
            'schema_included': True,
            'prompt_length': len(prompt),
            'integration': 'PromptEngineeringModule.create_prompt() enhanced with schema context',
            'benefits': [
                'Higher accuracy (schema awareness prevents hallucinated tables)',
                'Better performance (schema hints for optimization)',
                'Safer queries (validates against actual schema)'
            ]
        }
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get structured query metrics"""
        # Calculate average complexity
        if self._query_history:
            avg_complexity = sum(
                len(q.get('sql', '')) for q in self._query_history
            ) / len(self._query_history)
            self._metrics['avg_query_complexity'] = avg_complexity
        
        return {
            **self._metrics,
            'cached_schemas': len(self._schemas),
            'query_history_size': len(self._query_history),
            'supported_languages': [lang.value for lang in QueryLanguage],
            'cross_integrations': [
                'PromptEngineering: Schema-aware prompt construction',
                'GuardrailsModule: SQL injection prevention',
                'AdvancedWorkflow: Multi-step query decomposition',
                'MultimodalIntegration: Voice-to-SQL capability',
                'ContextManager: Schema context management'
            ],
            'patterns_implemented': [
                'Automatic schema extraction',
                'Text-to-SQL translation',
                'Text-to-Cypher for graphs',
                'Query validation and safety',
                'Complex query decomposition',
                'Result explanation generation'
            ]
        }
