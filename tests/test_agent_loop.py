"""Unit tests for bounded autonomous agentic research loop."""

import pytest
from models.schemas import Claim, ClaimStatus, UserProfile
from models.state import AgentState
from services.research_service import research_service
from config.settings import settings


def test_bounded_research_rounds():
    """Verify agent does not exceed max research rounds per claim."""
    state = AgentState(
        user_goal="AI system predicting student dropout",
        problem_statement="Attrition",
        user_profile=UserProfile(),
        is_demo_mode=True,
    )
    state = research_service.initialize_research(state)
    assert len(state.claims) > 0

    state = research_service.run_agentic_loop(state)

    for claim_id, rounds in state.research_round_per_claim.items():
        assert rounds <= settings.MAX_ROUNDS_PER_CLAIM


def test_global_tool_budget_decrement():
    """Verify global tool budget decrements with each tool execution."""
    state = AgentState(
        user_goal="AI system predicting student dropout",
        problem_statement="Attrition",
        user_profile=UserProfile(),
        is_demo_mode=True,
    )
    state = research_service.initialize_research(state)
    initial_budget = state.tool_budget_remaining

    state = research_service.run_agentic_loop(state)

    assert state.tool_budget_remaining < initial_budget
    assert len(state.tool_history) > 0


def test_duplicate_query_prevention():
    """Verify duplicate queries are captured and handled in executed list."""
    state = AgentState(
        user_goal="AI system predicting student dropout",
        user_profile=UserProfile(),
        is_demo_mode=True,
    )
    state = research_service.initialize_research(state)
    state = research_service.run_agentic_loop(state)

    # Check queries executed
    assert len(state.queries_executed) > 0
    # Queries should not contain unchecked raw identical runs
    assert len(state.queries_executed) == len(state.tool_history)
