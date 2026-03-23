# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Web Tools
# ═══════════════════════════════════════════════════════════════════════════════
# Tools for web fetching and search operations.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, ClassVar, Dict, List, Optional, Set

from ..core import (
    BaseTool,
    ToolSchema,
    ToolParameter,
    ToolResult,
    ToolCategory,
    ToolRiskLevel,
    Result,
    Ok,
    Err,
    CoreException,
)


# ═══════════════════════════════════════════════════════════════════════════════
# WEB FETCH TOOL
# ═══════════════════════════════════════════════════════════════════════════════

class WebFetchTool(BaseTool):
    """
    Fetch content from a URL.
    
    Example:
        tool = WebFetchTool()
        result = await tool.execute({"url": "https://example.com"})
    """
    
    MODULE_NAME: ClassVar[str] = "WebFetchTool"
    SCHEMA: ClassVar[ToolSchema] = ToolSchema(
        name="web_fetch",
        description="Fetch the content of a web page. Returns the text content of the page.",
        parameters=[
            ToolParameter(
                name="url",
                type="string",
                description="The URL to fetch",
                required=True,
            ),
            ToolParameter(
                name="max_length",
                type="integer",
                description="Maximum characters to return (default: 10000)",
                required=False,
                default=10000,
            ),
        ],
        category=ToolCategory.WEB,
        risk_level=ToolRiskLevel.LOW,
    )
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"tool", "web", "fetch"}
    
    async def _execute(
        self,
        url: str,
        max_length: int = 10000,
        **kwargs,
    ) -> Result[ToolResult, Exception]:
        """Fetch content from URL."""
        try:
            import httpx
            
            async with httpx.AsyncClient(
                timeout=30.0,
                follow_redirects=True,
            ) as client:
                response = await client.get(url)
                response.raise_for_status()
                
                content = response.text
                
                # Try to extract main content
                content = self._extract_text(content)
                
                # Truncate if needed
                if len(content) > max_length:
                    content = content[:max_length] + "...[truncated]"
                
                return Ok(ToolResult(
                    success=True,
                    output=content,
                    metadata={
                        "url": str(response.url),
                        "status_code": response.status_code,
                        "content_length": len(content),
                    },
                ))
                
        except ImportError:
            return Err(CoreException("httpx not installed. Install with: pip install httpx"))
        except Exception as e:
            return Ok(ToolResult(
                success=False,
                output=None,
                error=str(e),
            ))
    
    def _extract_text(self, html: str) -> str:
        """Extract readable text from HTML."""
        # Remove script and style elements
        html = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL)
        html = re.sub(r'<style[^>]*>.*?</style>', '', html, flags=re.DOTALL)
        
        # Remove HTML comments
        html = re.sub(r'<!--.*?-->', '', html, flags=re.DOTALL)
        
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', ' ', html)
        
        # Clean up whitespace
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        
        return text


# ═══════════════════════════════════════════════════════════════════════════════
# WEB SEARCH TOOL
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class SearchResult:
    """A single search result."""
    title: str
    url: str
    snippet: str


class WebSearchTool(BaseTool):
    """
    Search the web using a search API.
    
    Requires either:
    - Serper API key (SERPER_API_KEY)
    - Or another configured search backend
    
    Example:
        tool = WebSearchTool(api_key="...")
        result = await tool.execute({"query": "Python async tutorials"})
    """
    
    MODULE_NAME: ClassVar[str] = "WebSearchTool"
    SCHEMA: ClassVar[ToolSchema] = ToolSchema(
        name="web_search",
        description="Search the web for information. Returns a list of relevant results with titles, URLs, and snippets.",
        parameters=[
            ToolParameter(
                name="query",
                type="string",
                description="The search query",
                required=True,
            ),
            ToolParameter(
                name="num_results",
                type="integer",
                description="Number of results to return (default: 5, max: 10)",
                required=False,
                default=5,
            ),
        ],
        category=ToolCategory.WEB,
        risk_level=ToolRiskLevel.LOW,
    )
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"tool", "web", "search"}
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        search_engine: str = "serper",  # serper, google, bing
        **kwargs,
    ):
        """
        Initialize web search tool.
        
        Args:
            api_key: API key for search service
            search_engine: Which search engine to use
            **kwargs: Additional BaseTool arguments
        """
        super().__init__(**kwargs)
        self._api_key = api_key
        self._search_engine = search_engine
    
    async def _execute(
        self,
        query: str,
        num_results: int = 5,
        **kwargs,
    ) -> Result[ToolResult, Exception]:
        """Execute web search."""
        num_results = min(num_results, 10)
        
        try:
            if self._search_engine == "serper":
                results = await self._search_serper(query, num_results)
            else:
                return Ok(ToolResult(
                    success=False,
                    output=None,
                    error=f"Unsupported search engine: {self._search_engine}",
                ))
            
            # Format results
            formatted = []
            for r in results:
                formatted.append({
                    "title": r.title,
                    "url": r.url,
                    "snippet": r.snippet,
                })
            
            return Ok(ToolResult(
                success=True,
                output=formatted,
                metadata={
                    "query": query,
                    "result_count": len(results),
                },
            ))
            
        except Exception as e:
            return Ok(ToolResult(
                success=False,
                output=None,
                error=str(e),
            ))
    
    async def _search_serper(
        self,
        query: str,
        num_results: int,
    ) -> List[SearchResult]:
        """Search using Serper API."""
        if not self._api_key:
            import os
            self._api_key = os.environ.get("SERPER_API_KEY")
        
        if not self._api_key:
            raise ValueError("Serper API key not configured")
        
        import httpx
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                "https://google.serper.dev/search",
                headers={
                    "X-API-KEY": self._api_key,
                    "Content-Type": "application/json",
                },
                json={
                    "q": query,
                    "num": num_results,
                },
            )
            response.raise_for_status()
            data = response.json()
        
        results = []
        for item in data.get("organic", [])[:num_results]:
            results.append(SearchResult(
                title=item.get("title", ""),
                url=item.get("link", ""),
                snippet=item.get("snippet", ""),
            ))
        
        return results
