"""Unit tests for tool registry and individual tools."""

import pytest
from tools.tool_registry import tool_registry
from tools.web_search import WebSearchTool
from tools.paper_search import PaperSearchTool
from tools.github_search import GithubSearchTool
from tools.page_extractor import PageExtractorTool
from tools.similarity import SimilarityService
from tools.dataset_checker import DatasetCheckerTool


def test_tool_registry_registration():
    """Verify standard tools are properly registered."""
    tools = tool_registry.list_tools()
    tool_names = [t["name"] for t in tools]
    assert "web_search" in tool_names
    assert "paper_search" in tool_names
    assert "github_search" in tool_names
    assert "page_extractor" in tool_names
    assert "similarity_service" in tool_names
    assert "check_dataset" in tool_names
    assert "user_profile_store" in tool_names


def test_web_search_empty_input():
    """Verify tool handles empty queries gracefully."""
    tool = WebSearchTool()
    res = tool.execute(query="")
    assert not res.success
    assert "empty" in res.error.lower()


def test_web_search_valid():
    """Verify web search returns valid structured results."""
    tool = WebSearchTool()
    res = tool.execute(query="machine learning student dropout prediction")
    assert res.success
    assert len(res.data) > 0
    assert "title" in res.data[0]
    assert "url" in res.data[0]


def test_paper_search_valid():
    """Verify paper search returns publication fields."""
    tool = PaperSearchTool()
    res = tool.execute(query="student dropout educational data mining")
    assert res.success
    assert len(res.data) > 0
    paper = res.data[0]
    assert "title" in paper
    assert "abstract" in paper
    assert "url" in paper


def test_github_search_valid():
    """Verify GitHub search returns repository fields."""
    tool = GithubSearchTool()
    res = tool.execute(query="student dropout python")
    assert res.success
    assert len(res.data) > 0
    repo = res.data[0]
    assert "name" in repo
    assert "url" in repo


def test_page_extractor_invalid_url():
    """Verify page extractor rejects non-HTTP URLs."""
    tool = PageExtractorTool()
    res = tool.execute(url="ftp://invalid-url.com")
    assert not res.success


def test_dataset_checker():
    """Verify dataset checker identifies resources."""
    tool = DatasetCheckerTool()
    res = tool.execute(resource_name="student dropout")
    assert res.success
    assert len(res.data) > 0
    assert "resource_name" in res.data[0]
