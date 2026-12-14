"""Web page text extractor tool using BeautifulSoup."""

import logging
import re
import httpx
from bs4 import BeautifulSoup
from tools.base import BaseTool, ToolResult

logger = logging.getLogger(__name__)


class PageExtractorTool(BaseTool):
    """Tool for retrieving and sanitizing readable text from a URL."""

    name: str = "page_extractor"
    description: str = "Extract clean, readable text from a web URL to gather deep source evidence. Args: url (str)"

    def execute(self, url: str) -> ToolResult:
        if not url or not url.strip() or not url.startswith("http"):
            return ToolResult(
                success=False,
                data="",
                error=f"Invalid HTTP/HTTPS URL provided: {url}",
                source_tool=self.name,
            )

        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            }
            with httpx.Client(timeout=8.0, follow_redirects=True) as client:
                resp = client.get(url, headers=headers)
                if resp.status_code == 200:
                    clean_text = self._extract_clean_text(resp.text)
                    if clean_text:
                        return ToolResult(
                            success=True,
                            data={"url": url, "text": clean_text[:3000]},
                            source_tool=self.name,
                            is_simulated=False,
                        )
                    else:
                        return ToolResult(
                            success=False,
                            data="",
                            error="No extractable text content found on target page.",
                            source_tool=self.name,
                        )
                else:
                    return ToolResult(
                        success=False,
                        data="",
                        error=f"HTTP request returned status {resp.status_code}.",
                        source_tool=self.name,
                    )
        except Exception as e:
            logger.warning(f"Failed to extract URL {url}: {e}")
            return ToolResult(
                success=False,
                data="",
                error=f"Connection failure while reading URL: {str(e)}",
                source_tool=self.name,
            )

    def _extract_clean_text(self, html_content: str) -> str:
        """Strip HTML tags, scripts, and format whitespace."""
        soup = BeautifulSoup(html_content, "html.parser")

        # Strip uninformative elements
        for element in soup(["script", "style", "nav", "footer", "header", "aside", "noscript", "svg"]):
            element.decompose()

        text = soup.get_text(separator=" ")
        # Collapse multi-space and newlines
        clean = re.sub(r"\s+", " ", text).strip()
        return clean
