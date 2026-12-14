"""GitHub repository search tool for finding open-source implementations."""

import logging
import urllib.parse
import httpx
from typing import Dict, List, Any
from tools.base import BaseTool, ToolResult
from config.settings import settings
from data.demo_fixtures import STUDENT_DROPOUT_FIXTURE

logger = logging.getLogger(__name__)


class GithubSearchTool(BaseTool):
    """Tool for querying open-source GitHub repositories."""

    name: str = "github_search"
    description: str = "Search GitHub for existing open-source codebases, libraries, and implementations. Args: query (str)"

    def execute(self, query: str, max_results: int = 5) -> ToolResult:
        if not query or not query.strip():
            return ToolResult(
                success=False,
                data=[],
                error="GitHub search query cannot be empty.",
                source_tool=self.name,
            )

        if not settings.DEMO_MODE:
            try:
                clean_query = " ".join([w for w in query.split() if len(w) > 2])
                encoded = urllib.parse.quote(clean_query)
                gh_url = f"https://api.github.com/search/repositories?q={encoded}&sort=stars&order=desc&per_page={max_results}"

                headers = {
                    "User-Agent": "NoveltyScout-Agent/1.0",
                    "Accept": "application/vnd.github.v3+json",
                }
                if settings.GITHUB_TOKEN:
                    headers["Authorization"] = f"token {settings.GITHUB_TOKEN}"

                with httpx.Client(timeout=8.0) as client:
                    resp = client.get(gh_url, headers=headers)
                    if resp.status_code == 200:
                        data = resp.json()
                        repos = []
                        for item in data.get("items", [])[:max_results]:
                            repos.append({
                                "name": item.get("full_name", ""),
                                "url": item.get("html_url", ""),
                                "description": item.get("description", "No description provided"),
                                "stars": item.get("stargazers_count", 0),
                                "language": item.get("language", "Unknown"),
                                "activity": f"Updated {item.get('updated_at', '')[:10]}",
                                "readme_summary": (item.get("description") or "")[:200],
                            })
                        if repos:
                            return ToolResult(
                                success=True,
                                data=repos,
                                source_tool=self.name,
                                is_simulated=False,
                            )
            except Exception as e:
                logger.warning(f"Live GitHub search failed: {e}. Falling back to demo repositories.")

        # Fallback to demo fixture repositories
        return ToolResult(
            success=True,
            data=STUDENT_DROPOUT_FIXTURE["github_results"],
            source_tool=self.name,
            is_simulated=True,
        )
