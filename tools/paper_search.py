"""Research paper search tool using official arXiv API."""

import logging
import urllib.parse
import xml.etree.ElementTree as ET
import httpx
from typing import Dict, List, Any
from tools.base import BaseTool, ToolResult
from config.settings import settings
from data.demo_fixtures import STUDENT_DROPOUT_FIXTURE

logger = logging.getLogger(__name__)


class PaperSearchTool(BaseTool):
    """Tool for querying scientific publications on arXiv."""

    name: str = "paper_search"
    description: str = "Search academic research papers and literature via arXiv. Args: query (str)"

    def execute(self, query: str, max_results: int = 5) -> ToolResult:
        if not query or not query.strip():
            return ToolResult(
                success=False,
                data=[],
                error="Paper search query cannot be empty.",
                source_tool=self.name,
            )

        if not settings.DEMO_MODE:
            try:
                # Clean query keywords
                clean_query = " ".join([w for w in query.split() if len(w) > 2])
                encoded_query = urllib.parse.quote(clean_query)
                arxiv_url = f"http://export.arxiv.org/api/query?search_query=all:{encoded_query}&start=0&max_results={max_results}"

                with httpx.Client(timeout=8.0) as client:
                    resp = client.get(arxiv_url)
                    if resp.status_code == 200:
                        papers = self._parse_arxiv_atom(resp.text)
                        if papers:
                            return ToolResult(
                                success=True,
                                data=papers,
                                source_tool=self.name,
                                is_simulated=False,
                            )
            except Exception as e:
                logger.warning(f"Live arXiv query failed: {e}. Falling back to demo papers.")

        # Fallback to demo fixture papers
        return ToolResult(
            success=True,
            data=STUDENT_DROPOUT_FIXTURE["paper_results"],
            source_tool=self.name,
            is_simulated=True,
        )

    def _parse_arxiv_atom(self, xml_text: str) -> List[Dict[str, Any]]:
        """Parse arXiv Atom XML response into structured paper records."""
        papers = []
        try:
            root = ET.fromstring(xml_text)
            ns = {"atom": "http://www.w3.org/2005/Atom"}
            for entry in root.findall("atom:entry", ns):
                title_elem = entry.find("atom:title", ns)
                title = title_elem.text.strip().replace("\n", " ") if title_elem is not None and title_elem.text else "Untitled"

                summary_elem = entry.find("atom:summary", ns)
                abstract = summary_elem.text.strip().replace("\n", " ") if summary_elem is not None and summary_elem.text else ""

                id_elem = entry.find("atom:id", ns)
                url = id_elem.text.strip() if id_elem is not None and id_elem.text else ""

                published_elem = entry.find("atom:published", ns)
                year = published_elem.text[:4] if published_elem is not None and published_elem.text else "Recent"

                author_names = []
                for author in entry.findall("atom:author", ns):
                    name_elem = author.find("atom:name", ns)
                    if name_elem is not None and name_elem.text:
                        author_names.append(name_elem.text.strip())

                papers.append({
                    "title": title,
                    "authors": ", ".join(author_names[:3]) + (" et al." if len(author_names) > 3 else ""),
                    "year": year,
                    "abstract": abstract[:500] + ("..." if len(abstract) > 500 else ""),
                    "url": url,
                })
        except Exception as e:
            logger.error(f"Error parsing arXiv XML: {e}")
        return papers
