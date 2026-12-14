"""Unit tests for deterministic similarity service."""

import pytest
from tools.similarity import SimilarityService


def test_similarity_identical_texts():
    """Identical texts should yield high similarity."""
    sim = SimilarityService()
    text = "Machine learning system predicting student dropout using attendance records."
    score = sim.compute_similarity(text, text)
    assert score >= 0.95


def test_similarity_unrelated_texts():
    """Unrelated texts should yield near-zero similarity."""
    sim = SimilarityService()
    text_a = "Student retention prediction using grades and attendance."
    text_b = "Quantum chromodynamics and gluonic particle collisions in high energy physics."
    score = sim.compute_similarity(text_a, text_b)
    assert score < 0.20


def test_similarity_empty_input():
    """Empty inputs should return error in ToolResult."""
    sim = SimilarityService()
    res = sim.execute(text_a="", text_b="Some content")
    assert not res.success
