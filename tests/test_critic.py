"""Unit tests for the independent Critic agent."""

import pytest
from agents.critic import critic_agent
from models.schemas import Claim, ClaimStatus, SourceType, SourceCredibility, EvidenceItem


def test_critic_flags_unsupported_claims():
    """Critic should flag any claim that lacks empirical records in ledger."""
    claims = [
        Claim(id="c1", statement="Dropout prediction exists in ML.", status=ClaimStatus.SUPPORTED),
        Claim(id="c2", statement="Attendance is standard feature.", status=ClaimStatus.SUPPORTED),
        Claim(id="c3", statement="Untested hypothetical assertion.", status=ClaimStatus.SUPPORTED),
    ]

    # Only provide evidence for c1 and c2, leave c3 empty
    ledger = [
        EvidenceItem(
            id="e1",
            claim_id="c1",
            claim_statement="Statement 1",
            source_url="https://arxiv.org/abs/2301.04561",
            source_title="Paper 1",
            source_type=SourceType.PAPER,
            retrieved_text="Deep learning for predicting student dropout.",
            relevance_score=0.9,
            credibility_score=SourceCredibility.HIGH,
        ),
        EvidenceItem(
            id="e2",
            claim_id="c2",
            claim_statement="Statement 2",
            source_url="https://github.com/edutech/predictor",
            source_title="GitHub Repo",
            source_type=SourceType.GITHUB,
            retrieved_text="Predicting student dropout with attendance.",
            relevance_score=0.85,
            credibility_score=SourceCredibility.HIGH,
        ),
    ]

    review = critic_agent.audit_research(
        user_goal="Predict student dropout",
        claims=claims,
        evidence_ledger=ledger,
        contradictions=[],
        selected_branch=None,
    )

    assert review.critic_score > 0.0
    # c3 should be detected as unsupported
    assert any("c3" in uc.lower() for uc in review.unsupported_claims)
    assert review.confidence_adjustment <= 0.0
