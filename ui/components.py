"""Reusable UI presentation components for Streamlit dashboard."""

import streamlit as st
import pandas as pd
from typing import List, Optional
from models.schemas import (
    Claim,
    EvidenceItem,
    CandidateSolution,
    InnovationGap,
    ImprovementBranch,
    FeasibilityReport,
    CriticReview,
    ActivityEvent,
)


def render_metric_header(
    idea_id: str,
    version: int,
    confidence: float,
    budget_remaining: int,
    is_demo: bool,
):
    """Render top overview metrics in a clean row."""
    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.markdown(
            f'<div class="metric-box"><div class="metric-label">Idea ID</div><div class="metric-number" style="font-size:1.3rem;">{idea_id}</div></div>',
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f'<div class="metric-box"><div class="metric-label">Version</div><div class="metric-number">v{version}</div></div>',
            unsafe_allow_html=True,
        )
    with col3:
        conf_pct = int(confidence * 100)
        color = "#10b981" if conf_pct >= 70 else "#f59e0b" if conf_pct >= 40 else "#ef4444"
        st.markdown(
            f'<div class="metric-box"><div class="metric-label">Confidence</div><div class="metric-number" style="color:{color};">{conf_pct}%</div></div>',
            unsafe_allow_html=True,
        )
    with col4:
        st.markdown(
            f'<div class="metric-box"><div class="metric-label">Tool Budget</div><div class="metric-number">{budget_remaining}</div></div>',
            unsafe_allow_html=True,
        )
    with col5:
        mode_text = "DEMO" if is_demo else "LIVE"
        mode_color = "#f59e0b" if is_demo else "#10b981"
        st.markdown(
            f'<div class="metric-box"><div class="metric-label">Engine Mode</div><div class="metric-number" style="font-size:1.2rem; color:{mode_color};">{mode_text}</div></div>',
            unsafe_allow_html=True,
        )


def render_activity_timeline(activity_log: List[ActivityEvent]):
    """Render dynamic event log representing the agentic reasoning loop."""
    st.markdown("### 🤖 Autonomous Agent Activity Stream")
    st.caption("Real-time trace of LLM tool selection, query reformulation, and observation evaluation.")

    if not activity_log:
        st.info("No active agent events recorded yet. Start validation to begin the research loop.")
        return

    # Display events in reverse or chronological order
    with st.container():
        for event in reversed(activity_log[-20:]):
            icon = event.status_icon
            icon_color = "#10b981" if icon == "✓" else "#f59e0b" if icon == "⚠" else "#3b82f6"
            st.markdown(
                f"""
                <div class="activity-event">
                    <span class="activity-timestamp">[{event.timestamp}]</span>
                    <strong style="color:{icon_color}; margin-right:6px;">{icon} [{event.event_type}]</strong>
                    <span>{event.message}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_evidence_ledger_table(evidence_ledger: List[EvidenceItem]):
    """Render interactive evidence ledger table."""
    st.markdown("### 📚 Empirical Evidence Ledger")
    st.caption("Stored empirical proof retrieved across arXiv papers, GitHub repositories, and verified web sources.")

    if not evidence_ledger:
        st.info("Evidence ledger is currently empty. Execute research to populate.")
        return

    records = []
    for e in evidence_ledger:
        records.append({
            "Claim ID": e.claim_id,
            "Source Title": e.source_title,
            "Type": e.source_type.value,
            "Relevance": f"{int(e.relevance_score * 100)}%",
            "Credibility": e.credibility_score.value,
            "Status": e.evidence_status,
            "URL": e.source_url,
            "Snippet": e.retrieved_text[:160] + "...",
        })

    df = pd.DataFrame(records)
    st.dataframe(
        df,
        column_config={
            "URL": st.column_config.LinkColumn("Source URL"),
        },
        use_container_width=True,
        hide_index=True,
    )


def render_claims_verdict_table(claims: List[Claim]):
    """Render claim-by-claim status and verdict."""
    st.markdown("### ⚖️ Claim-by-Claim Verdicts")

    if not claims:
        st.info("No claims generated.")
        return

    for c in claims:
        badge_cls = (
            "badge-supported"
            if c.status.value == "SUPPORTED"
            else "badge-contradicted"
            if c.status.value == "CONTRADICTED"
            else "badge-unverified"
        )
        st.markdown(
            f"""
            <div class="scout-card">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <strong>Claim {c.id}: {c.statement}</strong>
                    <span class="{badge_cls}">{c.status.value} ({int(c.confidence * 100)}%)</span>
                </div>
                <p style="color:#475569; font-size:0.9rem; margin-top:8px; margin-bottom:4px;">
                    <em>Rationale:</em> {c.rationale}
                </p>
                <small style="color:#64748b;">Research Rounds: {c.research_rounds}</small>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_candidate_solutions(candidates: List[CandidateSolution]):
    """Render prior art candidate cards."""
    st.markdown("### 🔍 Prior Art & Candidate Solutions")

    if not candidates:
        st.info("No candidate solutions discovered.")
        return

    for cs in candidates:
        st.markdown(
            f"""
            <div class="scout-card">
                <h4>{cs.title} ({cs.source_type})</h4>
                <p><strong>URL:</strong> <a href="{cs.source_url}" target="_blank">{cs.source_url}</a> | <strong>Similarity:</strong> <code>{int(cs.similarity_score * 100)}%</code></p>
                <p><strong>Overlapping Features:</strong> {', '.join(cs.overlapping_features)}</p>
                <p><strong>Differentiating Factors:</strong> {', '.join(cs.differentiating_factors)}</p>
                <p><em>Findings:</em> {cs.key_findings}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_innovation_gaps(gaps: List[InnovationGap]):
    """Render innovation whitespace matrix."""
    st.markdown("### 💡 Identified Innovation Gaps")

    if not gaps:
        st.info("No innovation gaps analyzed yet.")
        return

    for i, g in enumerate(gaps, 1):
        st.markdown(
            f"""
            <div class="scout-card">
                <h5>Gap {i}: {g.potential_opportunity}</h5>
                <p><strong>Existing Practice:</strong> {g.existing_feature}</p>
                <p><strong>Missing Capability:</strong> {g.missing_feature}</p>
                <small style="color:#475569;"><strong>Evidence Grounding:</strong> {g.supporting_evidence}</small>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_improvement_branches(
    branches: List[ImprovementBranch],
    selected_branch_id: Optional[str],
    on_select_callback,
):
    """Render interactive A/B/C improvement branch cards with selection buttons."""
    st.markdown("### 🚀 Improvement Branches (Checkpoint 2)")
    st.caption("Select one tailored branch to proceed with constraint feasibility analysis and critic audit.")

    if not branches:
        st.info("No branches generated yet.")
        return

    cols = st.columns(len(branches))

    for i, b in enumerate(branches):
        with cols[i]:
            card_class = (
                "branch-card-a"
                if b.branch_id == "A"
                else "branch-card-b"
                if b.branch_id == "B"
                else "branch-card-c"
            )
            is_selected = selected_branch_id == b.branch_id

            st.markdown(
                f"""
                <div class="{card_class}">
                    <h4>{b.branch_name}</h4>
                    <h5>{b.title}</h5>
                    <p style="font-size:0.88rem;">{b.description}</p>
                    <hr style="margin:8px 0;"/>
                    <p style="font-size:0.85rem;"><strong>Innovation:</strong> {b.innovation_score}/10 | <strong>Feasibility:</strong> {b.feasibility_score}/10</p>
                    <p style="font-size:0.85rem;"><strong>Complexity:</strong> {b.estimated_complexity}</p>
                    <p style="font-size:0.82rem;"><strong>Required Skills:</strong> {', '.join(b.required_skills)}</p>
                    <p style="font-size:0.82rem;"><strong>Advantages:</strong> {', '.join(b.advantages[:2])}</p>
                    <p style="font-size:0.82rem; color:#dc2626;"><strong>Key Risks:</strong> {', '.join(b.risks[:1])}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            btn_label = "✓ Selected" if is_selected else f"Select Branch {b.branch_id}"
            if st.button(btn_label, key=f"btn_branch_{b.branch_id}", disabled=is_selected):
                on_select_callback(b.branch_id)


def render_feasibility_panel(feasibility: Optional[FeasibilityReport]):
    """Render feasibility and dataset availability panel."""
    st.markdown("### 🛠️ Feasibility & Resource Availability")

    if not feasibility:
        st.info("Feasibility report pending branch selection.")
        return

    status_str = "FEASIBLE" if feasibility.overall_feasible else "CONSTRAINED"
    status_color = "#10b981" if feasibility.overall_feasible else "#f59e0b"

    st.markdown(
        f"""
        <div class="scout-card">
            <h4>Overall Verdict: <span style="color:{status_color};">{status_str}</span> ({int(feasibility.feasibility_score * 100)}%)</h4>
            <ul>
                <li><strong>Skill Alignment:</strong> {feasibility.skill_match}</li>
                <li><strong>Timeline Feasibility:</strong> {feasibility.time_match}</li>
                <li><strong>Hardware Alignment:</strong> {feasibility.hardware_match}</li>
                <li><strong>Budget:</strong> {feasibility.budget_match}</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if feasibility.dataset_resources:
        st.markdown("#### 📂 Verified Datasets & APIs")
        for ds in feasibility.dataset_resources:
            st.markdown(
                f"- **[{ds.resource_name}]({ds.url})** (`{ds.availability}`) — {ds.notes} *(License: {ds.license_or_access})*"
            )

    if feasibility.key_risks:
        st.markdown("#### ⚠ Key Risks & Mitigations")
        for r in feasibility.key_risks:
            st.warning(r)

    if feasibility.recommendations:
        st.markdown("#### 💡 Tactical Recommendations")
        for rec in feasibility.recommendations:
            st.info(rec)


def render_critic_panel(critic: Optional[CriticReview]):
    """Render independent critic adversarial review box."""
    st.markdown("### 🛡️ Independent Critic Audit")

    if not critic:
        st.info("Critic review pending completion.")
        return

    st.markdown(
        f"""
        <div class="scout-card" style="border-left: 4px solid #ef4444;">
            <h4>Critic Audit Score: <code>{critic.critic_score} / 10</code> | Confidence Adjustment: <code>{critic.confidence_adjustment:+.2f}</code></h4>
            <p><strong>Auditor Verdict:</strong> {critic.critic_verdict}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if critic.unsupported_claims:
        st.error("Flagged Unsupported Claims:")
        for uc in critic.unsupported_claims:
            st.write(f"- {uc}")

    if critic.recommended_corrections:
        st.warning("Recommended Adjustments:")
        for rc in critic.recommended_corrections:
            st.write(f"- {rc}")
