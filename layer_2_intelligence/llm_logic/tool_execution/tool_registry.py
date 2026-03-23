"""
Tool Registry

Centralized tool management and discovery.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class ToolCategory(Enum):
    """Tool categories"""
    SEARCH = "search"
    CALCULATION = "calculation"
    DATA_ACCESS = "data_access"
    TEXT_PROCESSING = "text_processing"
    FILE_OPERATION = "file_operation"
    API_CALL = "api_call"
    CUSTOM = "custom"


@dataclass
class ToolMetadata:
    """Metadata for a tool"""
    tool_id: str
    version: str
    author: str
    created_at: datetime
    tags: List[str] = field(default_factory=list)
    examples: List[Dict[str, Any]] = field(default_factory=list)
    documentation_url: Optional[str] = None


class ToolRegistry:
    """
    Centralized registry for tool management.
    
    Features:
    - Tool discovery and search
    - Category-based organization
    - Version management
    - Usage tracking
    """
    
    def __init__(self):
        self.tools: Dict[str, Any] = {}
        self.metadata: Dict[str, ToolMetadata] = {}
        self.categories: Dict[ToolCategory, List[str]] = {
            category: [] for category in ToolCategory
        }
    
    def register(
        self,
        tool_id: str,
        tool: Any,
        category: ToolCategory,
        metadata: Optional[ToolMetadata] = None
    ) -> None:
        """Register a tool in the registry"""
        self.tools[tool_id] = tool
        
        if metadata:
            self.metadata[tool_id] = metadata
        
        # Add to category
        if tool_id not in self.categories[category]:
            self.categories[category].append(tool_id)
    
    def get_tool(self, tool_id: str) -> Optional[Any]:
        """Get tool by ID"""
        return self.tools.get(tool_id)
    
    def get_by_category(self, category: ToolCategory) -> List[Any]:
        """Get all tools in category"""
        tool_ids = self.categories.get(category, [])
        return [self.tools[tid] for tid in tool_ids if tid in self.tools]
    
    def search_tools(
        self,
        query: str,
        category: Optional[ToolCategory] = None
    ) -> List[str]:
        """Search tools by name or description"""
        results = []
        
        # Filter by category if specified
        search_pool = []
        if category:
            search_pool = self.categories.get(category, [])
        else:
            search_pool = list(self.tools.keys())
        
        # Simple string matching
        query_lower = query.lower()
        for tool_id in search_pool:
            tool = self.tools.get(tool_id)
            if hasattr(tool, 'name') and query_lower in tool.name.lower():
                results.append(tool_id)
            elif hasattr(tool, 'description') and query_lower in tool.description.lower():
                results.append(tool_id)
        
        return results
    
    def get_metadata(self, tool_id: str) -> Optional[ToolMetadata]:
        """Get tool metadata"""
        return self.metadata.get(tool_id)
    
    def list_all_tools(self) -> List[str]:
        """List all registered tool IDs"""
        return list(self.tools.keys())
    
    def get_stats(self) -> Dict[str, Any]:
        """Get registry statistics"""
        return {
            'total_tools': len(self.tools),
            'by_category': {
                category.value: len(tool_ids)
                for category, tool_ids in self.categories.items()
            }
        }
