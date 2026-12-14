"""Evidence evaluation service: scoring, credibility assessment, contradiction detection, and multi-factor confidence."""

import logging
import uuid
from typing import Dict, List, Optional, Tuple, Any
from urllib.parse import urlparse

from models.schemas import (
    Claim,
    ClaimStatus,
    EvidenceItem,
    Contradiction,
    SourceCredibility,
    SourceType,
)
from database.db import db_manager

logger = logging.getLogger(__name__)


class EvidenceService:
    """Evaluates empirical evidence, detects contradictions, and computes confidence."""

    # High-credibility domains
    HIGH_CREDIBILITY_DOMAINS = {
        "arxiv.org", "doi.org", "sciencedirect.com", "springer.com", "ieee.org",
        "acm.org", "nature.com", "pnas.org", "mit.edu", "stanford.edu",
        "berkeley.edu", "cmu.edu", "harvard.edu", "purdue.edu", "educause.edu",
        "github.com", "huggingface.co", "kaggle.com", "paperswithcode.com",
    }

    # Medium-credibility domains
    MEDIUM_CREDIBILITY_DOMAINS = {
        "towardsdatascience.com", "medium.com", "dev.to", "substack.com",
        "techcrunch.com", "venturebeat.com", "kdnuggets.com", "analyticsvidhya.com",
    }

    def assess_source_credibility(self, url: str, source_type: SourceType) -> SourceCredibility:
        """Classify credibility into HIGH, MEDIUM, or LOW based on origin."""
        if source_type in (SourceType.PAPER, SourceType.GITHUB, SourceType.DATASET):
            return SourceCredibility.HIGH

        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            if domain.startswith("www."):
                domain = domain[4:]

            # Check domain rules
            for high_d in self.HIGH_CREDIBILITY_DOMAINS:
                if high_d in domain:
                    return SourceCredibility.HIGH

            for med_d in self.MEDIUM_CREDIBILITY_DOMAINS:
                if med_d in domain:
                    return SourceCredibility.MEDIUM

            if domain.endswith(".edu") or domain.endswith(".gov") or domain.endswith(".org"):
                return SourceCredibility.HIGH

            return SourceCredibility.LOW
        except Exception:
            return SourceCredibility.LOW

    def create_evidence_item(
        self,
        idea_id: str,
        claim_id: str,
        claim_statement: str,
        source_url: str,
        source_title: str,
        source_type: SourceType,
        retrieved_text: str,
        relevance_score: float = 0.80,
        credibility_override: Optional[SourceCredibility] = None,
        status: str = "RELEVANT",
    ) -> EvidenceItem:
        """Construct, score, and persist an evidence record."""
        credibility = credibility_override or self.assess_source_credibility(source_url, source_type)
        item = EvidenceItem(
            id=f"ev-{uuid.uuid4().hex[:6]}",
            claim_id=claim_id,
            claim_statement=claim_statement,
            source_url=source_url,
            source_title=source_title,
            source_type=source_type,
            retrieved_text=retrieved_text[:2500],
            relevance_score=max(0.0, min(1.0, relevance_score)),
            credibility_score=credibility,
            evidence_status=status,
        )
        db_manager.save_evidence_item(idea_id, item)
        return item

    def detect_contradiction(
        self,
        claim_id: str,
        claim_statement: str,
        new_text: str,
        new_url: str,
        existing_evidence: List[EvidenceItem],
    ) -> Optional[Contradiction]:
        """Check if newly retrieved evidence conflicts with previously collected evidence."""
        claim_evidence = [e for e in existing_evidence if e.claim_id == claim_id]
        if not claim_evidence:
            return None

        # Conflict heuristic keywords
        conflict_tokens = [
            ("widely used", "rarely"),
            ("high accuracy", "poor accuracy"),
            ("sufficient", "insufficient"),
            ("effective", "ineffective"),
            ("standard practice", "fails in practice"),
            ("predictive", "noise"),
            ("generalizable", "domain-specific"),
        ]

        new_lower = new_text.lower()
        for ev in claim_evidence:
            if ev.source_url == new_url:
                continue
            ev_lower = ev.retrieved_text.lower()
            for pos_tok, neg_tok in conflict_tokens:
                if (pos_tok in new_lower and neg_tok in ev_lower) or (neg_tok in new_lower and pos_tok in ev_lower):
                    logger.info(f"Contradiction detected for claim {claim_id}: '{pos_tok}' vs '{neg_tok}'")
                    return Contradiction(
                        claim_id=claim_id,
                        claim_statement=claim_statement,
                        source_a_url=ev.source_url,
                        source_a_statement=ev.retrieved_text[:200] + "...",
                        source_b_url=new_url,
                        source_b_statement=new_text[:200] + "...",
                        explanation=f"Conflicting assessments regarding '{pos_tok}' versus '{neg_tok}'. Requires targeted verification.",
                        resolved=False,
                    )
        return None

    def compute_multi_factor_confidence(
        self,
        claims: List[Claim],
        evidence_ledger: List[EvidenceItem],
        contradictions: List[Contradiction],
    ) -> float:
        """Calculate evidence-grounded confidence percentage. Never blindly claims 100%."""
        if not claims or not evidence_ledger:
            return 0.15

        # Factor 1: Source volume & diversity
        unique_urls = set(e.source_url for e in evidence_ledger)
        num_sources = len(unique_urls)
        source_count_factor = min(1.0, num_sources / 4.0)

        # Factor 2: Source Credibility ratio
        cred_weights = {
            SourceCredibility.HIGH: 1.0,
            SourceCredibility.MEDIUM: 0.7,
            SourceCredibility.LOW: 0.3,
        }
        cred_sum = sum(cred_weights.get(e.credibility_score, 0.5) for e in evidence_ledger)
        credibility_factor = cred_sum / max(1, len(evidence_ledger))

        # Factor 3: Average Relevance
        relevance_factor = sum(e.relevance_score for e in evidence_ledger) / max(1, len(evidence_ledger))

        # Factor 4: Claim Coverage
        covered_claims = set(e.claim_id for e in evidence_ledger if e.relevance_score >= 0.5)
        claim_coverage_factor = len(covered_claims) / max(1, len(claims))

        # Weighted raw confidence
        raw_score = (
            0.25 * source_count_factor
            + 0.25 * credibility_factor
            + 0.25 * relevance_factor
            + 0.25 * claim_coverage_factor
        )

        # Contradiction penalty
        unresolved_contradictions = [c for c in contradictions if not c.resolved]
        penalty = min(0.30, len(unresolved_contradictions) * 0.10)

        final_score = raw_score - penalty

        # Bounded between 0.20 and 0.92 (never claiming 100% certainty)
        return round(max(0.20, min(0.92, final_score)), 2)

    def determine_claim_status(
        self,
        claim: Claim,
        evidence_ledger: List[EvidenceItem],
        contradictions: List[Contradiction],
    ) -> Tuple[ClaimStatus, float, str]:
        """Evaluate status for a single claim based on collected evidence."""
        relevant_items = [e for e in evidence_ledger if e.claim_id == claim.id and e.relevance_score >= 0.5]
        if not relevant_items:
            return ClaimStatus.UNVERIFIED, 0.2, "Insufficient empirical evidence collected."

        has_unresolved_conflict = any(c.claim_id == claim.id and not c.resolved for c in contradictions)
        if has_unresolved_conflict:
            return ClaimStatus.CONTRADICTED, 0.45, "Flagged with unresolved conflicting literature."

        # High credibility support check
        high_cred = [e for e in relevant_items if e.credibility_score == SourceCredibility.HIGH]
        if len(high_cred) >= 1 or len(relevant_items) >= 2:
            return ClaimStatus.SUPPORTED, 0.85, f"Supported by {len(relevant_items)} empirical sources."

        return ClaimStatus.UNVERIFIED, 0.4, "Preliminary evidence found, but lacks independent peer confirmation."


evidence_service = EvidenceService()
