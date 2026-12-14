"""Unit tests for SQLite persistence, state reconstruction, and version branching."""

import pytest
from models.schemas import UserProfile
from models.state import AgentState
from services.memory_service import memory_service
from services.research_service import research_service


def test_memory_persistence_and_reload():
    """Verify state can be saved to SQLite and accurately reconstructed."""
    state = AgentState(
        user_goal="Dropout prediction with attendance and CGPA",
        problem_statement="High attrition rate in universities",
        target_users="Counselors",
        user_profile=UserProfile(),
        is_demo_mode=True,
    )
    state = research_service.initialize_research(state)
    memory_service.persist_state(state)

    loaded = memory_service.load_state(state.idea_id)
    assert loaded is not None
    assert loaded.idea_id == state.idea_id
    assert loaded.user_goal == state.user_goal
    assert len(loaded.claims) == len(state.claims)


def test_version_branching():
    """Verify version 2 can be branched from version 1 with parent reference."""
    state_v1 = AgentState(
        user_goal="Base Dropout Predictor",
        user_profile=UserProfile(),
        version=1,
    )
    memory_service.persist_state(state_v1)

    state_v2 = memory_service.branch_new_version(
        parent_state=state_v1,
        evolved_title="Evolved Multimodal Dropout Predictor",
        evolved_description="Now using temporal LMS sequences",
    )

    assert state_v2.version == 2
    assert state_v2.parent_idea_id == state_v1.idea_id
    assert state_v2.user_goal == "Evolved Multimodal Dropout Predictor"
