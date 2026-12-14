"""Independent Critic Agent: Adversarial reviewer that audits claims against the evidence ledger."""

import logging
from typing import Dict, List, Optional, Any

from config.settings import settings
from models.schemas import (
    Claim,
    EvidenceItem,
    Contradiction,
    ImprovementBranch,
    CriticReview,
)
from agents.llm_client import llm_client
from agents.prompts import CRITIC_SYSTEM_PROMPT, CRITIC_AUDIT_PROMPT

logger = logging.getLogger(__name__)


class CriticAgent:
    """Independent auditor verifying empirical fidelity and applying confidence downgrades."""

    def __init__(self):
        self.system_prompt = CRITIC_SYSTEM_PROMPT
        self.model = settings.CRITIC_MODEL

    def audit_research(
        self,
        user_goal: str,
        claims: List[Claim],
        evidence_ledger: List[EvidenceItem],
        contradictions: List[Contradiction],
        selected_branch: Optional[ImprovementBranch],
    ) -> CriticReview:
        """Execute adversarial evaluation of orchestrator conclusions."""
        claims_summary = "\n".join(
            [f"- Claim {c.id}: \"{c.statement}\" -> Verdict: {c.status.value} (Confidence: {c.confidence})" for c in claims]
        )

        ledger_summary = "\n".join(
            [f"- [{e.source_type.value}] {e.source_title} ({e.source_url}): \"{e.retrieved_text[:120]}...\" (Relevance: {e.relevance_score}, Cred: {e.credibility_score.value})" for e in evidence_ledger]
        ) or "No evidence items recorded in ledger."

        contra_summary = "\n".join(
            [f"- Conflict on {c.claim_id}: {c.explanation} (Resolved: {c.resolved})" for c in contradictions]
        ) or "No contradictions recorded."

        branch_info = (
            f"Branch {selected_branch.branch_id}: {selected_branch.title}\n{selected_branch.description}\nComplexity: {selected_branch.estimated_complexity}"
            if selected_branch
            else "No branch selected yet."
        )

        prompt = CRITIC_AUDIT_PROMPT.format(
            user_goal=user_goal,
            selected_branch_info=branch_info,
            claims_verdicts=claims_summary,
            evidence_ledger=ledger_summary,
            contradictions=contra_summary,
        )

        # Call critic with separate model configuration / lower temperature
        audit = llm_client.generate_json(
            prompt=prompt,
            system_prompt=self.system_prompt,
            model=self.model,
            temperature=0.05,
        )

        # Enforce deterministic checks: check if any claim has ZERO evidence in ledger
        unsupported = list(audit.get("unsupported_claims", []))
        for claim in claims:
            matching_ev = [e for e in evidence_ledger if e.claim_id == claim.id]
            if not matching_ev and f"Claim {claim.id}" not in str(unsupported):
                unsupported.append(f"Claim {claim.id} (\"{claim.statement[:40]}...\") has 0 supporting records in ledger.")

        # Determine confidence penalty
        penalty = float(audit.get("confidence_adjustment", 0.0))
        if unsupported and penalty >= 0.0:
            penalty = -0.10 * min(3, len(unsupported))

        return CriticReview(
            critic_score=float(audit.get("critic_score", 8.0)),
            unsupported_claims=unsupported,
            detected_hallucinations=list(audit.get("detected_hallucinations", [])),
            contradictions_flagged=list(audit.get("contradictions_flagged", [])),
            confidence_adjustment=round(penalty, 2),
            critic_verdict=audit.get(
                "critic_verdict",
                "Empirical evidence has been verified against the ledger. Unsupported claims have been downgraded accordingly.",
            ),
            recommended_corrections=list(audit.get("recommended_corrections", [])),
        )


critic_agent = CriticAgent()
