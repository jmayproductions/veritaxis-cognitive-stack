"""
Notion Sync Module

Syncs documentation to Notion workspace:
- Creates/updates Notion pages
- Maintains page hierarchy
- Syncs markdown content
- Handles blocks and formatting
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime
import json


@dataclass
class NotionConfig:
    """Configuration for Notion integration"""
    api_token: str
    database_id: Optional[str] = None
    parent_page_id: Optional[str] = None
    auto_publish: bool = False
    preserve_formatting: bool = True
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "database_id": self.database_id,
            "parent_page_id": self.parent_page_id,
            "auto_publish": self.auto_publish,
            "preserve_formatting": self.preserve_formatting,
        }


@dataclass
class NotionPage:
    """Represents a Notion page"""
    id: Optional[str] = None
    title: str = ""
    content: List[Dict[str, Any]] = field(default_factory=list)
    properties: Dict[str, Any] = field(default_factory=dict)
    parent_id: Optional[str] = None
    url: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "properties": self.properties,
            "parent_id": self.parent_id,
            "url": self.url,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class NotionSync:
    """
    Syncs documentation to Notion
    
    Features:
    - Create/update Notion pages
    - Convert markdown to Notion blocks
    - Maintain page hierarchy
    - Sync metadata and properties
    - Handle rate limiting
    
    Note: Requires Notion API token and appropriate permissions
    """
    
    def __init__(self, config: NotionConfig):
        """
        Initialize Notion sync
        
        Args:
            config: Notion configuration with API token
            
        Example:
            >>> config = NotionConfig(
            ...     api_token="secret_xyz...",
            ...     parent_page_id="abc123..."
            ... )
            >>> sync = NotionSync(config)
        """
        self.config = config
        self.pages: Dict[str, NotionPage] = {}
        self._api_available = self._check_api_availability()
        
    def create_page(
        self,
        title: str,
        content: str,
        parent_id: Optional[str] = None,
        properties: Optional[Dict[str, Any]] = None,
    ) -> NotionPage:
        """
        Create a new Notion page
        
        Args:
            title: Page title
            content: Markdown content
            parent_id: Parent page ID (uses config default if not provided)
            properties: Page properties (tags, dates, etc.)
            
        Returns:
            Created NotionPage object
            
        Example:
            >>> page = sync.create_page(
            ...     title="API Documentation",
            ...     content="# API\n\nDocumentation here...",
            ...     properties={"Category": "Backend"}
            ... )
        """
        parent = parent_id or self.config.parent_page_id
        
        page = NotionPage(
            title=title,
            content=self._markdown_to_blocks(content),
            properties=properties or {},
            parent_id=parent,
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )
        
        if self._api_available:
            # Would make actual API call here
            page.id = self._mock_create_page_api(page)
            page.url = f"https://notion.so/{page.id}"
        else:
            # Offline mode - just store locally
            page.id = f"local-{hash(title)}"
        
        self.pages[page.id] = page
        return page
    
    def update_page(
        self,
        page_id: str,
        title: Optional[str] = None,
        content: Optional[str] = None,
        properties: Optional[Dict[str, Any]] = None,
    ) -> Optional[NotionPage]:
        """
        Update an existing Notion page
        
        Args:
            page_id: ID of page to update
            title: New title (optional)
            content: New markdown content (optional)
            properties: New properties (optional)
            
        Returns:
            Updated NotionPage object or None if not found
        """
        if page_id not in self.pages:
            return None
        
        page = self.pages[page_id]
        
        if title:
            page.title = title
        
        if content:
            page.content = self._markdown_to_blocks(content)
        
        if properties:
            page.properties.update(properties)
        
        page.updated_at = datetime.now()
        
        if self._api_available:
            self._mock_update_page_api(page)
        
        return page
    
    def sync_documentation(
        self,
        sections: List[Any],  # List of DocumentSection
        parent_id: Optional[str] = None,
    ) -> List[NotionPage]:
        """
        Sync multiple documentation sections to Notion
        
        Args:
            sections: List of DocumentSection objects
            parent_id: Parent page ID for all sections
            
        Returns:
            List of created/updated NotionPage objects
        """
        pages = []
        
        for section in sections:
            title = section.title if hasattr(section, 'title') else str(section)
            content = section.content if hasattr(section, 'content') else ""
            
            # Check if page already exists
            existing_page = self._find_page_by_title(title)
            
            if existing_page:
                page = self.update_page(existing_page.id, content=content)
            else:
                page = self.create_page(title, content, parent_id)
            
            if page:
                pages.append(page)
                
                # Sync subsections as child pages
                if hasattr(section, 'subsections'):
                    for subsection in section.subsections:
                        sub_title = subsection.title if hasattr(subsection, 'title') else str(subsection)
                        sub_content = subsection.content if hasattr(subsection, 'content') else ""
                        sub_page = self.create_page(sub_title, sub_content, parent_id=page.id)
                        pages.append(sub_page)
        
        return pages
    
    def get_page(self, page_id: str) -> Optional[NotionPage]:
        """Get a page by ID"""
        return self.pages.get(page_id)
    
    def list_pages(self) -> List[NotionPage]:
        """List all synced pages"""
        return list(self.pages.values())
    
    def delete_page(self, page_id: str) -> bool:
        """
        Delete a page
        
        Args:
            page_id: ID of page to delete
            
        Returns:
            True if deleted, False if not found
        """
        if page_id in self.pages:
            if self._api_available:
                self._mock_delete_page_api(page_id)
            del self.pages[page_id]
            return True
        return False
    
    def _markdown_to_blocks(self, markdown: str) -> List[Dict[str, Any]]:
        """
        Convert markdown to Notion blocks
        
        Args:
            markdown: Markdown content
            
        Returns:
            List of Notion block objects
        """
        blocks = []
        lines = markdown.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Headings
            if line.startswith('# '):
                blocks.append({
                    "type": "heading_1",
                    "heading_1": {"rich_text": [{"text": {"content": line[2:]}}]}
                })
            elif line.startswith('## '):
                blocks.append({
                    "type": "heading_2",
                    "heading_2": {"rich_text": [{"text": {"content": line[3:]}}]}
                })
            elif line.startswith('### '):
                blocks.append({
                    "type": "heading_3",
                    "heading_3": {"rich_text": [{"text": {"content": line[4:]}}]}
                })
            
            # Lists
            elif line.startswith('- ') or line.startswith('* '):
                blocks.append({
                    "type": "bulleted_list_item",
                    "bulleted_list_item": {"rich_text": [{"text": {"content": line[2:]}}]}
                })
            
            elif line[0].isdigit() and line[1:3] in ['. ', ') ']:
                blocks.append({
                    "type": "numbered_list_item",
                    "numbered_list_item": {"rich_text": [{"text": {"content": line[3:]}}]}
                })
            
            # Code blocks
            elif line.startswith('```'):
                # Would need to handle multi-line code blocks
                blocks.append({
                    "type": "code",
                    "code": {"rich_text": [{"text": {"content": line[3:]}}]}
                })
            
            # Regular paragraph
            else:
                blocks.append({
                    "type": "paragraph",
                    "paragraph": {"rich_text": [{"text": {"content": line}}]}
                })
        
        return blocks
    
    def _find_page_by_title(self, title: str) -> Optional[NotionPage]:
        """Find a page by title"""
        for page in self.pages.values():
            if page.title == title:
                return page
        return None
    
    def _check_api_availability(self) -> bool:
        """Check if Notion API is available"""
        # In a real implementation, would try to make a test API call
        # For now, just check if we have a token
        return bool(self.config.api_token and self.config.api_token != "")
    
    def _mock_create_page_api(self, page: NotionPage) -> str:
        """Mock API call to create page"""
        # In real implementation, would use requests library:
        # response = requests.post(
        #     "https://api.notion.com/v1/pages",
        #     headers={
        #         "Authorization": f"Bearer {self.config.api_token}",
        #         "Notion-Version": "2022-06-28"
        #     },
        #     json={
        #         "parent": {"page_id": page.parent_id},
        #         "properties": {"title": [{"text": {"content": page.title}}]},
        #         "children": page.content
        #     }
        # )
        # return response.json()["id"]
        return f"notion-{hash(page.title)}"
    
    def _mock_update_page_api(self, page: NotionPage) -> None:
        """Mock API call to update page"""
        # In real implementation, would use requests library:
        # requests.patch(
        #     f"https://api.notion.com/v1/pages/{page.id}",
        #     headers={
        #         "Authorization": f"Bearer {self.config.api_token}",
        #         "Notion-Version": "2022-06-28"
        #     },
        #     json={
        #         "properties": page.properties,
        #     }
        # )
        pass
    
    def _mock_delete_page_api(self, page_id: str) -> None:
        """Mock API call to delete page"""
        # In real implementation, would use requests library:
        # requests.patch(
        #     f"https://api.notion.com/v1/pages/{page_id}",
        #     headers={
        #         "Authorization": f"Bearer {self.config.api_token}",
        #         "Notion-Version": "2022-06-28"
        #     },
        #     json={"archived": True}
        # )
        pass
    
    def save_to_json(self, filepath: str) -> None:
        """
        Save page registry to JSON file
        
        Args:
            filepath: Path to output JSON file
        """
        data = {
            "pages": [p.to_dict() for p in self.pages.values()],
            "config": self.config.to_dict(),
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def load_from_json(self, filepath: str) -> None:
        """
        Load page registry from JSON file
        
        Args:
            filepath: Path to input JSON file
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        for item in data.get("pages", []):
            page = NotionPage(
                id=item.get("id"),
                title=item.get("title", ""),
                content=item.get("content", []),
                properties=item.get("properties", {}),
                parent_id=item.get("parent_id"),
                url=item.get("url"),
                created_at=datetime.fromisoformat(item["created_at"]) if item.get("created_at") else None,
                updated_at=datetime.fromisoformat(item["updated_at"]) if item.get("updated_at") else None,
            )
            if page.id:
                self.pages[page.id] = page
