"""Web search tool with Tavily API support and robust fallback."""

import logging
import httpx
from typing import Dict, List, Any
from tools.base import BaseTool, ToolResult
from config.settings import settings
from data.demo_fixtures import STUDENT_DROPOUT_FIXTURE

logger = logging.getLogger(__name__)


class WebSearchTool(BaseTool):
    """Tool for querying current technical and web sources."""

    name: str = "web_search"
    description: str = "Search the web for technical articles, blogs, existing platforms, and industry solutions. Args: query (str)"

    def execute(self, query: str, max_results: int = 5) -> ToolResult:
        if not query or not query.strip():
            return ToolResult(
                success=False,
                data=[],
                error="Search query cannot be empty.",
                source_tool=self.name,
            )

        # 1. Try Live Tavily API if configured
        if settings.is_tavily_available() and not settings.DEMO_MODE:
            try:
                headers = {"Content-Type": "application/json"}
                payload = {
                    "api_key": settings.TAVILY_API_KEY,
                    "query": query,
                    "search_depth": "basic",
                    "include_answer": False,
                    "max_results": max_results,
                }
                with httpx.Client(timeout=10.0) as client:
                    resp = client.post("https://api.tavily.com/search", json=payload, headers=headers)
                    if resp.status_code == 200:
                        data = resp.json()
                        results = []
                        for item in data.get("results", []):
                            results.append({
                                "title": item.get("title", "Untitled"),
                                "url": item.get("url", ""),
                                "snippet": item.get("content", ""),
                                "source": item.get("url", "").split("/")[2] if "//" in item.get("url", "") else "web",
                            })
                        if results:
                            return ToolResult(
                                success=True,
                                data=results,
                                source_tool=self.name,
                                is_simulated=False,
                            )
            except Exception as e:
                logger.warning(f"Tavily search failed: {e}. Falling back to secondary search.")

        # 2. Try DuckDuckGo Public API / Lite search
        try:
            ddg_results = self._search_duckduckgo(query, max_results)
            if ddg_results:
                return ToolResult(
                    success=True,
                    data=ddg_results,
                    source_tool=self.name,
                    is_simulated=False,
                )
        except Exception as e:
            logger.debug(f"DuckDuckGo search error: {e}")

        # 3. Fallback to Demo Fixtures
        return ToolResult(
            success=True,
            data=STUDENT_DROPOUT_FIXTURE["web_results"],
            source_tool=self.name,
            is_simulated=True,
        )

    def _search_duckduckgo(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Query DuckDuckGo Instant Answer / HTML fallback."""
        url = "https://api.duckduckgo.com/"
        params = {"q": query, "format": "json", "no_html": "1", "skip_disambig": "1"}
        with httpx.Client(timeout=6.0) as client:
            resp = client.get(url, params=params)
            if resp.status_code == 200:
                data = resp.json()
                results = []
                # Related Topics
                topics = data.get("RelatedTopics", [])
                for t in topics[:max_results]:
                    if "Text" in t and "FirstURL" in t:
                        results.append({
                            "title": t.get("Text", "").split(" - ")[0],
                            "url": t.get("FirstURL", ""),
                            "snippet": t.get("Text", ""),
                            "source": "duckduckgo.com",
                        })
                return results
        return []
