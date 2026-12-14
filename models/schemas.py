"""Pydantic data schemas representing the core domain models."""

from enum import Enum
from typing import Dict, List, Optional, Any
from datetime import datetime
from pydantic import BaseModel, Field


class ClaimStatus(str, Enum):
    SUPPORTED = "SUPPORTED"
    CONTRADICTED = "CONTRADICTED"
    UNVERIFIED = "UNVERIFIED"


class SourceCredibility(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class SourceType(str, Enum):
    WEB = "WEB"
    PAPER = "PAPER"
    GITHUB = "GITHUB"
    EXTRACTED_PAGE = "EXTRACTED_PAGE"
    DATASET = "DATASET"


class UserProfile(BaseModel):
    """User technical profile and constraints."""
    skill_level: str = "intermediate"  # beginner, intermediate, advanced
    python_knowledge: str = "intermediate"  # basic, intermediate, expert
    aiml_knowledge: str = "intermediate"  # basic, intermediate, expert
    web_knowledge: str = "basic"  # basic, intermediate, expert
    available_time: str = "3 weeks"  # e.g. "2 weeks", "2 months"
    budget: str = "$0 (Free tier only)"
    hardware: str = "Standard Laptop (CPU / Free Colab)"
    academic_constraints: str = "Undergraduate AI Capstone Project"
    preferred_technology: List[str] = Field(default_factory=lambda: ["Python", "PyTorch", "Streamlit"])


class IdeaInput(BaseModel):
    """Initial idea provided by the user."""
    title: str
    description: str
    problem_statement: str
    target_users: str
    technologies: List[str] = Field(default_factory=list)
    profile: UserProfile = Field(default_factory=UserProfile)


class Claim(BaseModel):
    """A testable claim decomposed from the user's idea."""
    id: str
    statement: str
    status: ClaimStatus = ClaimStatus.UNVERIFIED
    confidence: float = 0.0  # 0.0 to 1.0
    rationale: str = ""
    evidence_ids: List[str] = Field(default_factory=list)
    research_rounds: int = 0


class EvidenceItem(BaseModel):
    """An empirical piece of evidence stored in the evidence ledger."""
    id: str
    claim_id: str
    claim_statement: str
    source_url: str
    source_title: str
    source_type: SourceType
    retrieved_text: str
    relevance_score: float = 0.0  # 0.0 to 1.0
    credibility_score: SourceCredibility = SourceCredibility.MEDIUM
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    evidence_status: str = "RELEVANT"  # RELEVANT, WEAK, CONTRADICTORY, CONFIRMATORY


class Contradiction(BaseModel):
    """A conflict flagged between two sources regarding a claim."""
    claim_id: str
    claim_statement: str
    source_a_url: str
    source_a_statement: str
    source_b_url: str
    source_b_statement: str
    explanation: str
    resolved: bool = False
    resolution_note: Optional[str] = None


class CandidateSolution(BaseModel):
    """An existing solution or publication related to the user's idea."""
    title: str
    source_url: str
    source_type: str
    similarity_score: float  # 0.0 to 1.0
    overlapping_features: List[str]
    differentiating_factors: List[str]
    key_findings: str


class InnovationGap(BaseModel):
    """Identified white space or innovation opportunity."""
    existing_feature: str
    missing_feature: str
    potential_opportunity: str
    supporting_evidence: str


class ImprovementBranch(BaseModel):
    """One of three tailored improvement branches (A, B, C)."""
    branch_id: str  # "A", "B", "C"
    branch_name: str  # "Branch A — Low Complexity", "Branch B — Balanced", "Branch C — Advanced"
    title: str
    description: str
    innovation_score: float  # 1.0 - 10.0
    feasibility_score: float  # 1.0 - 10.0
    required_skills: List[str]
    required_tools: List[str]
    estimated_complexity: str
    advantages: List[str]
    risks: List[str]


class ResourceAvailability(BaseModel):
    """Availability status of external dataset or API."""
    resource_name: str
    resource_type: str  # "dataset" | "api" | "model"
    url: str
    availability: str  # "Publicly Available", "Restricted", "Requires API Key", "Not Found"
    license_or_access: str
    notes: str


class FeasibilityReport(BaseModel):
    """Feasibility evaluation for a chosen improvement branch."""
    branch_id: str
    overall_feasible: bool
    feasibility_score: float  # 0.0 to 1.0
    skill_match: str
    time_match: str
    hardware_match: str
    budget_match: str
    dataset_resources: List[ResourceAvailability] = Field(default_factory=list)
    key_risks: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)


class CriticReview(BaseModel):
    """Adversarial evaluation from the independent Critic agent."""
    critic_score: float  # 1.0 - 10.0
    unsupported_claims: List[str] = Field(default_factory=list)
    detected_hallucinations: List[str] = Field(default_factory=list)
    contradictions_flagged: List[str] = Field(default_factory=list)
    confidence_adjustment: float = 0.0  # -0.30 to 0.0
    critic_verdict: str
    recommended_corrections: List[str] = Field(default_factory=list)


class ActivityEvent(BaseModel):
    """Trace event captured for real-time Agent Activity timeline."""
    timestamp: str = Field(default_factory=lambda: datetime.now().strftime("%H:%M:%S"))
    event_type: str  # GOAL, CLAIM, TOOL_SELECT, EXECUTE, OBSERVE, EVALUATE, DECISION, REFORMULATE, CONTRADICTION, STOP
    status_icon: str  # "✓", "→", "⚠", "⚡", "⏹"
    message: str
    details: Optional[Dict[str, Any]] = None
