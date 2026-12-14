"""Orchestrator Agent: Main autonomous LLM reasoning agent for NoveltyScout."""

import logging
from typing import Dict, List, Tuple, Any, Optional

from config.settings import settings
from models.schemas import (
    Claim,
    ClaimStatus,
    UserProfile,
    EvidenceItem,
    CandidateSolution,
    InnovationGap,
    ImprovementBranch,
    ActivityEvent,
)
from agents.llm_client import llm_client
from agents.prompts import (
    ORCHESTRATOR_SYSTEM_PROMPT,
    CLAIM_DECOMPOSITION_PROMPT,
    NEXT_ACTION_DECISION_PROMPT,
    EVALUATE_OBSERVATION_PROMPT,
    INNOVATION_GAPS_AND_BRANCHES_PROMPT,
)

logger = logging.getLogger(__name__)


class OrchestratorAgent:
    """Primary reasoning engine driving the autonomous research and synthesis loop."""

    def __init__(self):
        self.system_prompt = ORCHESTRATOR_SYSTEM_PROMPT

    def understand_and_decompose(
        self,
        title: str,
        description: str,
        problem: str,
        users: str,
        technologies: List[str],
    ) -> Tuple[str, List[Claim], str]:
        """Decompose the user's initial idea into testable claims and a research strategy."""
        prompt = CLAIM_DECOMPOSITION_PROMPT.format(
            title=title,
            description=description,
            problem=problem,
            users=users,
            technologies=", ".join(technologies) if technologies else "Not specified",
        )

        response = llm_client.generate_json(
            prompt=prompt,
            system_prompt=self.system_prompt,
            temperature=0.2,
        )

        clarified_goal = response.get(
            "clarified_goal",
            f"Validate innovation potential for {title}: {description}",
        )
        raw_claims = response.get("claims", [])
        claims = []
        for i, c in enumerate(raw_claims):
            claims.append(
                Claim(
                    id=c.get("id", f"claim-{i+1}"),
                    statement=c.get("statement", ""),
                    status=ClaimStatus.UNVERIFIED,
                    confidence=0.0,
                    rationale=c.get("rationale", ""),
                    research_rounds=0,
                )
            )

        strategy = response.get(
            "research_strategy",
            "Multi-source investigation across academic literature, open-source repositories, and web prior art.",
        )
        return clarified_goal, claims, strategy

    def decide_next_action(
        self,
        claim: Claim,
        current_round: int,
        max_rounds: int,
        budget_remaining: int,
        previous_queries: List[str],
        recent_evidence: List[EvidenceItem],
    ) -> Dict[str, Any]:
        """Autonomous tool selection or stopping decision based on active observations."""
        ev_summary = "\n".join(
            [f"- [{e.source_type.value}] {e.source_title}: {e.retrieved_text[:150]}..." for e in recent_evidence[-4:]]
        ) or "None collected yet."

        prompt = NEXT_ACTION_DECISION_PROMPT.format(
            claim_id=claim.id,
            claim_statement=claim.statement,
            current_round=current_round,
            max_rounds=max_rounds,
            budget_remaining=budget_remaining,
            previous_queries="\n".join([f"- {q}" for q in previous_queries]) or "None",
            evidence_summary=ev_summary,
        )

        decision = llm_client.generate_json(
            prompt=prompt,
            system_prompt=self.system_prompt,
            temperature=0.1,
        )
        return decision

    def evaluate_observation(
        self,
        claim: Claim,
        source_title: str,
        source_url: str,
        source_type: str,
        content: str,
    ) -> Dict[str, Any]:
        """Evaluate factual relevance, credibility, and conflict in newly observed data."""
        prompt = EVALUATE_OBSERVATION_PROMPT.format(
            claim_statement=claim.statement,
            source_title=source_title,
            source_url=source_url,
            source_type=source_type,
            content_snippet=content[:1500],
        )

        eval_result = llm_client.generate_json(
            prompt=prompt,
            system_prompt=self.system_prompt,
            temperature=0.1,
        )
        return eval_result

    def generate_gaps_and_branches(
        self,
        user_goal: str,
        profile: UserProfile,
        evidence_ledger: List[EvidenceItem],
    ) -> Tuple[List[CandidateSolution], List[InnovationGap], List[ImprovementBranch]]:
        """Synthesize candidate solutions, gap analysis, and 3 personalized improvement branches."""
        ev_summary = "\n".join(
            [f"- [{e.source_type.value}] {e.source_title} ({e.source_url}): {e.retrieved_text[:150]}..." for e in evidence_ledger[:8]]
        )

        prompt = INNOVATION_GAPS_AND_BRANCHES_PROMPT.format(
            user_goal=user_goal,
            skill_level=profile.skill_level,
            python_knowledge=profile.python_knowledge,
            aiml_knowledge=profile.aiml_knowledge,
            available_time=profile.available_time,
            hardware=profile.hardware,
            budget=profile.budget,
            academic_constraints=profile.academic_constraints,
            evidence_summary=ev_summary or "No external evidence available.",
        )

        response = llm_client.generate_json(
            prompt=prompt,
            system_prompt=self.system_prompt,
            temperature=0.3,
        )

        # Parse Candidate Solutions
        candidates = []
        for cs in response.get("candidate_solutions", []):
            candidates.append(
                CandidateSolution(
                    title=cs.get("title", "Existing Work"),
                    source_url=cs.get("source_url", ""),
                    source_type=cs.get("source_type", "Prior Art"),
                    similarity_score=float(cs.get("similarity_score", 0.7)),
                    overlapping_features=cs.get("overlapping_features", []),
                    differentiating_factors=cs.get("differentiating_factors", []),
                    key_findings=cs.get("key_findings", ""),
                )
            )

        # Parse Innovation Gaps
        gaps = []
        for g in response.get("innovation_gaps", []):
            gaps.append(
                InnovationGap(
                    existing_feature=g.get("existing_feature", ""),
                    missing_feature=g.get("missing_feature", ""),
                    potential_opportunity=g.get("potential_opportunity", ""),
                    supporting_evidence=g.get("supporting_evidence", ""),
                )
            )

        # Parse Improvement Branches
        branches = []
        for b in response.get("improvement_branches", []):
            branches.append(
                ImprovementBranch(
                    branch_id=b.get("branch_id", "A"),
                    branch_name=b.get("branch_name", "Improvement Branch"),
                    title=b.get("title", ""),
                    description=b.get("description", ""),
                    innovation_score=float(b.get("innovation_score", 5.0)),
                    feasibility_score=float(b.get("feasibility_score", 7.0)),
                    required_skills=b.get("required_skills", []),
                    required_tools=b.get("required_tools", []),
                    estimated_complexity=b.get("estimated_complexity", "Moderate"),
                    advantages=b.get("advantages", []),
                    risks=b.get("risks", []),
                )
            )

        return candidates, gaps, branches


orchestrator = OrchestratorAgent()
