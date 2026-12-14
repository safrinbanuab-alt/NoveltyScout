"""Central registry and dispatcher for all agent tools."""

import logging
from typing import Dict, List, Any, Optional
from tools.base import BaseTool, ToolResult
from tools.web_search import WebSearchTool
from tools.paper_search import PaperSearchTool
from tools.github_search import GithubSearchTool
from tools.page_extractor import PageExtractorTool
from tools.similarity import SimilarityService
from tools.dataset_checker import DatasetCheckerTool
from tools.user_profile import UserProfileStore

logger = logging.getLogger(__name__)


class ToolRegistry:
    """Registry managing available tools and safe execution dispatching."""

    def __init__(self):
        self._tools: Dict[str, BaseTool] = {}
        self._register_default_tools()

    def _register_default_tools(self):
        """Instantiate and register standard tools."""
        self.register(WebSearchTool())
        self.register(PaperSearchTool())
        self.register(GithubSearchTool())
        self.register(PageExtractorTool())
        self.register(SimilarityService())
        self.register(DatasetCheckerTool())
        self.register(UserProfileStore())

    def register(self, tool: BaseTool):
        """Register a new tool instance."""
        self._tools[tool.name] = tool
        logger.debug(f"Registered tool: {tool.name}")

    def get_tool(self, tool_name: str) -> Optional[BaseTool]:
        """Fetch tool by name."""
        return self._tools.get(tool_name)

    def list_tools(self) -> List[Dict[str, Any]]:
        """Return schema list for LLM planning."""
        return [tool.get_schema() for tool in self._tools.values()]

    def execute(self, tool_name: str, **kwargs) -> ToolResult:
        """Safely execute a registered tool by name with exception protection."""
        tool = self.get_tool(tool_name)
        if not tool:
            return ToolResult(
                success=False,
                data=None,
                error=f"Tool '{tool_name}' is not registered.",
                source_tool=tool_name,
            )

        try:
            return tool.execute(**kwargs)
        except Exception as e:
            logger.error(f"Execution error in tool '{tool_name}': {e}", exc_info=True)
            return ToolResult(
                success=False,
                data=None,
                error=f"Unhandled error executing tool '{tool_name}': {str(e)}",
                source_tool=tool_name,
            )


# Global singleton registry
tool_registry = ToolRegistry()
