"""Base tool interface for NoveltyScout."""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from pydantic import BaseModel


class ToolResult(BaseModel):
    """Standardized result returned by any tool execution."""
    success: bool
    data: Any
    error: Optional[str] = None
    source_tool: str
    is_simulated: bool = False


class BaseTool(ABC):
    """Abstract base class for all agent tools."""

    name: str
    description: str

    @abstractmethod
    def execute(self, **kwargs) -> ToolResult:
        """Execute the tool with given arguments and return a ToolResult."""
        pass

    def get_schema(self) -> Dict[str, Any]:
        """Return metadata schema for LLM reasoning and planning."""
        return {
            "name": self.name,
            "description": self.description,
        }
