"""Memory and versioning service managing multi-session idea evolution."""

import uuid
import logging
from typing import Dict, List, Optional, Any

from models.schemas import UserProfile
from models.state import AgentState
from database.db import db_manager

logger = logging.getLogger(__name__)


class MemoryService:
    """Handles persistent idea storage and version branching (v1 -> v2)."""

    def persist_state(self, state: AgentState):
        """Save complete research state into SQLite tables."""
        db_manager.save_idea(
            idea_id=state.idea_id,
            title=state.user_goal,
            description=state.problem_statement or state.user_goal,
            problem_statement=state.problem_statement,
            target_users=state.target_users,
            version=state.version,
            parent_idea_id=state.parent_idea_id,
            selected_branch_id=state.selected_branch_id,
            final_confidence=state.final_confidence,
            final_report=state.final_report,
        )

        db_manager.save_user_profile(state.idea_id, state.user_profile)
        db_manager.save_claims(state.idea_id, state.claims)

    def load_state(self, idea_id: str) -> Optional[AgentState]:
        """Reconstruct full AgentState from SQLite database."""
        idea_row = db_manager.get_idea(idea_id)
        if not idea_row:
            return None

        profile = db_manager.get_user_profile(idea_id) or UserProfile()
        claims = db_manager.get_claims_for_idea(idea_id)
        evidence = db_manager.get_evidence_for_idea(idea_id)
        activity = db_manager.get_activity_logs(idea_id)

        state = AgentState(
            idea_id=idea_row["id"],
            version=idea_row["version"],
            parent_idea_id=idea_row["parent_idea_id"],
            user_goal=idea_row["title"],
            problem_statement=idea_row["problem_statement"] or "",
            target_users=idea_row["target_users"] or "",
            user_profile=profile,
            claims=claims,
            evidence_ledger=evidence,
            activity_log=activity,
            selected_branch_id=idea_row["selected_branch_id"],
            final_confidence=idea_row["final_confidence"] or 0.0,
            final_report=idea_row["final_report"],
            is_complete=bool(idea_row["final_report"]),
        )
        return state

    def branch_new_version(
        self,
        parent_state: AgentState,
        evolved_title: str,
        evolved_description: str,
    ) -> AgentState:
        """Create a version 2 state branching off previous findings and selected branch."""
        new_id = str(uuid.uuid4())[:8]
        new_state = AgentState(
            idea_id=new_id,
            version=parent_state.version + 1,
            parent_idea_id=parent_state.idea_id,
            user_goal=evolved_title,
            problem_statement=evolved_description,
            target_users=parent_state.target_users,
            user_profile=parent_state.user_profile,
            tool_budget_remaining=15,
        )

        # Log version branching event
        new_state.log_activity(
            "GOAL",
            "⚡",
            f"Evolved from Version {parent_state.version} (Parent: {parent_state.idea_id}). Historical evidence retained in memory.",
        )

        self.persist_state(new_state)
        return new_state

    def list_history(self) -> List[Dict[str, Any]]:
        """List all saved ideas ordered by recent activity."""
        return db_manager.list_all_ideas()


memory_service = MemoryService()
