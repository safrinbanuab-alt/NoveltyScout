"""Unit tests for evidence scoring, contradiction detection, and confidence calculation."""

import pytest
from services.evidence_service import evidence_service
from models.schemas import (
    Claim,
    ClaimStatus,
    SourceCredibility,
    SourceType,
    EvidenceItem,
    Contradiction,
)


def test_credibility_assessment():
    """Verify domain classification for high and medium sources."""
    arxiv_cred = evidence_service.assess_source_credibility("https://arxiv.org/abs/2301.04561", SourceType.PAPER)
    assert arxiv_cred == SourceCredibility.HIGH

    github_cred = evidence_service.assess_source_credibility("https://github.com/edutech/predictor", SourceType.GITHUB)
    assert github_cred == SourceCredibility.HIGH

    random_cred = evidence_service.assess_source_credibility("https://unverified-blog.xyz/post", SourceType.WEB)
    assert random_cred == SourceCredibility.LOW


def test_contradiction_detection():
    """Verify that conflicting statements are flagged as contradictions."""
    existing_ev = [
        EvidenceItem(
            id="ev-1",
            claim_id="claim-1",
            claim_statement="LMS clickstream is widely used for dropout prediction.",
            source_url="https://source-a.org",
            source_title="Study A",
            source_type=SourceType.PAPER,
            retrieved_text="LMS telemetry is widely used and provides standard practice in educational mining.",
            relevance_score=0.9,
            credibility_score=SourceCredibility.HIGH,
        )
    ]

    new_text = "LMS telemetry is rarely adopted and fails in practice due to noisy logs."
    new_url = "https://source-b.org"

    contra = evidence_service.detect_contradiction(
        claim_id="claim-1",
        claim_statement="LMS clickstream is widely used for dropout prediction.",
        new_text=new_text,
        new_url=new_url,
        existing_evidence=existing_ev,
    )
    assert contra is not None
    assert contra.claim_id == "claim-1"


def test_multi_factor_confidence():
    """Verify confidence formula bounds and penalties."""
    claims = [
        Claim(id="c1", statement="ML dropout prediction exists.", status=ClaimStatus.SUPPORTED)
    ]
    evidence = [
        EvidenceItem(
            id="e1",
            claim_id="c1",
            claim_statement="Statement",
            source_url="https://arxiv.org/paper1",
            source_title="Paper 1",
            source_type=SourceType.PAPER,
            retrieved_text="Evidence text",
            relevance_score=0.9,
            credibility_score=SourceCredibility.HIGH,
        ),
        EvidenceItem(
            id="e2",
            claim_id="c1",
            claim_statement="Statement",
            source_url="https://github.com/repo1",
            source_title="Repo 1",
            source_type=SourceType.GITHUB,
            retrieved_text="Evidence text",
            relevance_score=0.85,
            credibility_score=SourceCredibility.HIGH,
        ),
    ]

    conf_clean = evidence_service.compute_multi_factor_confidence(claims, evidence, [])
    assert 0.50 <= conf_clean <= 0.92

    # With contradiction penalty
    contradictions = [
        Contradiction(
            claim_id="c1",
            claim_statement="Statement",
            source_a_url="a",
            source_a_statement="a",
            source_b_url="b",
            source_b_statement="b",
            explanation="Unresolved dispute",
            resolved=False,
        )
    ]
    conf_penalized = evidence_service.compute_multi_factor_confidence(claims, evidence, contradictions)
    assert conf_penalized < conf_clean
