"""Agent state representation tracking the complete research lifecycle."""

import uuid
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field

from models.schemas import (
    UserProfile,
    Claim,
    EvidenceItem,
    Contradiction,
    CandidateSolution,
    InnovationGap,
    ImprovementBranch,
    FeasibilityReport,
    CriticReview,
    ActivityEvent,
)


class AgentState(BaseModel):
    """Primary state machine object for NoveltyScout."""
    idea_id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    version: int = 1
    parent_idea_id: Optional[str] = None

    # Goal & Human Checkpoint 1
    user_goal: str
    problem_statement: str = ""
    target_users: str = ""
    clarified_goal: Optional[str] = None
    checkpoint_1_confirmed: bool = False

    # User Profile & Constraints
    user_profile: UserProfile = Field(default_factory=UserProfile)

    # Decomposed Claims & Plan
    claims: List[Claim] = Field(default_factory=list)
    research_plan: List[str] = Field(default_factory=list)
    current_claim_index: int = 0

    # Tool Execution & Tracking
    tool_history: List[Dict[str, Any]] = Field(default_factory=list)
    queries_executed: List[str] = Field(default_factory=list)
    urls_visited: List[str] = Field(default_factory=list)
    research_round_per_claim: Dict[str, int] = Field(default_factory=dict)
    tool_budget_remaining: int = 15

    # Evidence & Audit
    evidence_ledger: List[EvidenceItem] = Field(default_factory=list)
    contradictions: List[Contradiction] = Field(default_factory=list)

    # Comparative Prior Art & Gaps
    candidate_solutions: List[CandidateSolution] = Field(default_factory=list)
    innovation_gaps: List[InnovationGap] = Field(default_factory=list)

    # Improvement Branches & Human Checkpoint 2
    improvement_branches: List[ImprovementBranch] = Field(default_factory=list)
    selected_branch_id: Optional[str] = None
    checkpoint_2_confirmed: bool = False

    # Feasibility & Critic Review
    feasibility_result: Optional[FeasibilityReport] = None
    critic_result: Optional[CriticReview] = None

    # Assessment & Final Outputs
    final_confidence: float = 0.0
    final_assessment: Optional[str] = None
    final_report: Optional[str] = None

    # Event Stream
    activity_log: List[ActivityEvent] = Field(default_factory=list)
    is_complete: bool = False
    is_demo_mode: bool = False

    def log_activity(self, event_type: str, icon: str, message: str, details: Optional[Dict[str, Any]] = None):
        """Append an event to the real-time agent activity log."""
        event = ActivityEvent(
            event_type=event_type,
            status_icon=icon,
            message=message,
            details=details,
        )
        self.activity_log.append(event)
