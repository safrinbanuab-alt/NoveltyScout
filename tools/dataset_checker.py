"""Dataset and external API availability checker tool."""

import logging
import urllib.parse
import httpx
from typing import Dict, List, Any
from tools.base import BaseTool, ToolResult
from config.settings import settings
from data.demo_fixtures import STUDENT_DROPOUT_FIXTURE

logger = logging.getLogger(__name__)


class DatasetCheckerTool(BaseTool):
    """Tool for checking the availability and licensing of public datasets and APIs."""

    name: str = "check_dataset"
    description: str = "Check availability, license, and URLs of public datasets or APIs for an idea. Args: resource_name (str)"

    def execute(self, resource_name: str) -> ToolResult:
        if not resource_name or not resource_name.strip():
            return ToolResult(
                success=False,
                data=[],
                error="Resource name query cannot be empty.",
                source_tool=self.name,
            )

        if not settings.DEMO_MODE:
            try:
                # 1. Search Hugging Face Datasets API
                hf_results = self._search_huggingface(resource_name)
                if hf_results:
                    return ToolResult(
                        success=True,
                        data=hf_results,
                        source_tool=self.name,
                        is_simulated=False,
                    )
            except Exception as e:
                logger.warning(f"Hugging Face dataset search failed: {e}")

        # 2. Return high-quality known academic/open benchmark dataset fixtures
        return ToolResult(
            success=True,
            data=STUDENT_DROPOUT_FIXTURE["datasets"],
            source_tool=self.name,
            is_simulated=True,
        )

    def _search_huggingface(self, query: str) -> List[Dict[str, Any]]:
        """Query Hugging Face Datasets public API."""
        encoded = urllib.parse.quote(query)
        url = f"https://huggingface.co/api/datasets?search={encoded}&limit=3"
        with httpx.Client(timeout=6.0) as client:
            resp = client.get(url)
            if resp.status_code == 200:
                items = resp.json()
                results = []
                for item in items:
                    ds_id = item.get("id", "")
                    results.append({
                        "resource_name": ds_id,
                        "resource_type": "dataset",
                        "url": f"https://huggingface.co/datasets/{ds_id}",
                        "availability": "Publicly Available",
                        "license_or_access": item.get("license") or "Open / HuggingFace License",
                        "notes": f"Downloads: {item.get('downloads', 0)}, Likes: {item.get('likes', 0)}",
                    })
                return results
        return []
