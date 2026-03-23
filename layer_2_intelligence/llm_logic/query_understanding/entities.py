"""
Entity Recognition

Extract entities from queries.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set
from enum import Enum
import re


class EntityType(Enum):
    """Types of entities in queries"""
    # Technical
    TECH_TERM = "tech_term"  # Technology, framework, library
    FUNCTION = "function"  # Function/method name
    CLASS = "class_name"  # Class name
    FILE = "file"  # File/path
    URL = "url"  # URL
    
    # Semantic
    PERSON = "person"  # Person name
    ORGANIZATION = "organization"  # Company, org
    LOCATION = "location"  # Place
    
    # Temporal
    DATE = "date"  # Date/time
    VERSION = "version"  # Version number
    
    # Data
    NUMBER = "number"  # Numeric value
    MEASUREMENT = "measurement"  # Value with unit
    
    # Other
    KEYWORD = "keyword"  # Important keyword
    UNKNOWN = "unknown"


class EntityRelation(Enum):
    """Relations between entities"""
    PART_OF = "part_of"
    INSTANCE_OF = "instance_of"
    SIMILAR_TO = "similar_to"
    DEPENDS_ON = "depends_on"
    USED_BY = "used_by"


@dataclass
class QueryEntity:
    """An entity extracted from a query"""
    text: str
    entity_type: EntityType
    start_pos: int  # Position in query
    end_pos: int
    confidence: float = 1.0
    metadata: Dict = field(default_factory=dict)
    
    def __str__(self) -> str:
        return f"{self.text} ({self.entity_type.value})"
    
    def __hash__(self):
        return hash((self.text, self.entity_type, self.start_pos))


class EntityRecognizer:
    """
    Extract entities from queries.
    
    Uses pattern matching and heuristics to identify important entities.
    
    Example:
        recognizer = EntityRecognizer()
        
        entities = recognizer.extract("How to configure Redis on Ubuntu 22.04?")
        
        for entity in entities:
            print(entity)
        # Redis (tech_term)
        # Ubuntu (tech_term)
        # 22.04 (version)
    """
    
    def __init__(self):
        """Initialize entity recognizer"""
        self.tech_terms = self._load_tech_terms()
        self.patterns = self._build_patterns()
    
    def _load_tech_terms(self) -> Set[str]:
        """Load common technical terms"""
        # In production, load from knowledge base
        return {
            # Languages
            'python', 'javascript', 'java', 'c++', 'rust', 'go', 'ruby',
            'typescript', 'kotlin', 'swift', 'scala',
            
            # Frameworks
            'react', 'vue', 'angular', 'django', 'flask', 'fastapi',
            'spring', 'express', 'nestjs', 'nextjs',
            
            # Databases
            'postgres', 'postgresql', 'mysql', 'mongodb', 'redis',
            'elasticsearch', 'cassandra', 'dynamodb',
            
            # Cloud/Infra
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'k8s',
            'terraform', 'ansible', 'nginx', 'apache',
            
            # Tools
            'git', 'github', 'gitlab', 'jenkins', 'vscode',
            'intellij', 'pycharm', 'vim', 'emacs',
            
            # Concepts
            'api', 'rest', 'graphql', 'websocket', 'http', 'https',
            'jwt', 'oauth', 'ssl', 'tls', 'dns', 'cdn',
        }
    
    def _build_patterns(self) -> Dict[EntityType, List[re.Pattern]]:
        """Build entity detection patterns"""
        return {
            EntityType.VERSION: [
                re.compile(r'\b\d+\.\d+(?:\.\d+)?(?:\.\d+)?\b'),  # 1.0, 1.2.3
                re.compile(r'\bv\d+\.\d+\b', re.I),  # v1.0
            ],
            
            EntityType.URL: [
                re.compile(r'https?://[^\s]+'),
                re.compile(r'www\.[^\s]+'),
            ],
            
            EntityType.FILE: [
                re.compile(r'\b[\w/\\]+\.\w{2,4}\b'),  # file.txt, /path/to/file.py
                re.compile(r'\b[\w/\\]+/[\w/\\]+\b'),  # paths
            ],
            
            EntityType.DATE: [
                re.compile(r'\b\d{4}-\d{2}-\d{2}\b'),  # 2024-01-15
                re.compile(r'\b\d{1,2}/\d{1,2}/\d{2,4}\b'),  # 1/15/2024
                re.compile(r'\b(january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{1,2}', re.I),
            ],
            
            EntityType.NUMBER: [
                re.compile(r'\b\d+\b'),  # Any number
            ],
            
            EntityType.MEASUREMENT: [
                re.compile(r'\b\d+\s*(gb|mb|kb|tb|ms|sec|min|hour)\b', re.I),
            ],
            
            EntityType.FUNCTION: [
                re.compile(r'\b[a-z_][a-z0-9_]*\(\)', re.I),  # functionName()
                re.compile(r'\bfunction\s+[a-z_][a-z0-9_]*\b', re.I),
            ],
            
            EntityType.CLASS: [
                re.compile(r'\b[A-Z][a-zA-Z0-9]*(?:Error|Exception|Class|Service|Controller)\b'),
            ],
        }
    
    def extract(self, query: str) -> List[QueryEntity]:
        """
        Extract entities from query.
        
        Args:
            query: Query string
            
        Returns:
            List of extracted entities
        """
        entities = []
        seen_spans = set()  # Track positions to avoid overlaps
        
        # Extract by patterns
        for entity_type, patterns in self.patterns.items():
            for pattern in patterns:
                for match in pattern.finditer(query):
                    start, end = match.span()
                    
                    # Skip if overlaps with existing entity
                    if any(start < e < end or start < s < end 
                           for s, e in seen_spans):
                        continue
                    
                    entities.append(QueryEntity(
                        text=match.group(),
                        entity_type=entity_type,
                        start_pos=start,
                        end_pos=end,
                        confidence=0.9
                    ))
                    
                    seen_spans.add((start, end))
        
        # Extract technical terms
        words = query.lower().split()
        pos = 0
        for word in words:
            # Remove punctuation
            clean_word = re.sub(r'[^\w]', '', word)
            
            if clean_word in self.tech_terms:
                # Find position in original query
                idx = query.lower().find(word, pos)
                if idx != -1:
                    start = idx
                    end = idx + len(word)
                    
                    # Check overlap
                    if not any(start < e < end or start < s < end 
                              for s, e in seen_spans):
                        entities.append(QueryEntity(
                            text=word,
                            entity_type=EntityType.TECH_TERM,
                            start_pos=start,
                            end_pos=end,
                            confidence=0.95
                        ))
                        seen_spans.add((start, end))
                    
                    pos = end
        
        # Extract capitalized words (potential proper nouns)
        for match in re.finditer(r'\b[A-Z][a-z]+\b', query):
            start, end = match.span()
            
            if any(start < e < end or start < s < end 
                   for s, e in seen_spans):
                continue
            
            # Could be person, org, location - mark as unknown for now
            entities.append(QueryEntity(
                text=match.group(),
                entity_type=EntityType.UNKNOWN,
                start_pos=start,
                end_pos=end,
                confidence=0.5
            ))
            seen_spans.add((start, end))
        
        # Sort by position
        entities.sort(key=lambda e: e.start_pos)
        
        return entities
    
    def extract_keywords(self, query: str) -> List[str]:
        """
        Extract important keywords from query.
        
        Args:
            query: Query string
            
        Returns:
            List of keywords
        """
        # Remove stopwords
        stopwords = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at',
            'to', 'for', 'of', 'with', 'by', 'from', 'as', 'is', 'are',
            'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had',
            'do', 'does', 'did', 'will', 'would', 'should', 'could',
            'may', 'might', 'must', 'can', 'this', 'that', 'these', 'those',
            'i', 'you', 'he', 'she', 'it', 'we', 'they', 'what', 'which',
            'who', 'when', 'where', 'why', 'how'
        }
        
        words = query.lower().split()
        keywords = [w for w in words if w not in stopwords and len(w) > 2]
        
        return keywords
    
    def get_entity_context(self, entity: QueryEntity, query: str, window: int = 5) -> str:
        """
        Get context around entity.
        
        Args:
            entity: Entity to get context for
            query: Original query
            window: Number of words on each side
            
        Returns:
            Context string
        """
        words = query.split()
        
        # Find entity in words
        entity_words = entity.text.split()
        entity_len = len(entity_words)
        
        # Find start position in word list
        start_word = 0
        for i in range(len(words) - entity_len + 1):
            if ' '.join(words[i:i+entity_len]) == entity.text:
                start_word = i
                break
        
        # Get context window
        context_start = max(0, start_word - window)
        context_end = min(len(words), start_word + entity_len + window)
        
        context_words = words[context_start:context_end]
        
        return ' '.join(context_words)
    
    def find_relations(self, entities: List[QueryEntity]) -> List[tuple[QueryEntity, EntityRelation, QueryEntity]]:
        """
        Find relations between entities.
        
        Args:
            entities: List of entities
            
        Returns:
            List of (entity1, relation, entity2) triples
        """
        relations = []
        
        for i, e1 in enumerate(entities):
            for e2 in entities[i+1:]:
                # Version relation
                if e1.entity_type == EntityType.TECH_TERM and e2.entity_type == EntityType.VERSION:
                    if e2.start_pos - e1.end_pos < 5:  # Close proximity
                        relations.append((e1, EntityRelation.INSTANCE_OF, e2))
                
                # File relation
                if e1.entity_type == EntityType.TECH_TERM and e2.entity_type == EntityType.FILE:
                    if e2.text.endswith(('.py', '.js', '.java', '.cpp')):
                        relations.append((e1, EntityRelation.USED_BY, e2))
        
        return relations
