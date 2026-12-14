"""End-to-End integration test for NoveltyScout research loop and report generation."""

import pytest
from models.schemas import UserProfile
from models.state import AgentState
from services.research_service import research_service
from services.feasibility_service import feasibility_service
from services.evidence_service import evidence_service
from services.memory_service import memory_service
from services.report_service import report_service
from agents.critic import critic_agent


def test_student_dropout_e2e_lifecycle():
    """Execute complete end-to-end lifecycle for the student dropout case study."""
    # 1. Initialize Idea and State
    user_idea = "I want to build an AI system that predicts student dropout using attendance, CGPA and behavioral data."
    profile = UserProfile(
        skill_level="intermediate",
        available_time="3 weeks",
        hardware="Google Colab Free",
        budget="$0",
    )

    state = AgentState(
        user_goal=user_idea,
        problem_statement="Mitigating student attrition before mid-semester exams",
        target_users="Academic Counselors",
        user_profile=profile,
        is_demo_mode=True,
    )

    # 2. Step 1 & 2: Understand goal and decompose claims
    state = research_service.initialize_research(state)
    assert state.clarified_goal is not None
    assert len(state.claims) >= 3

    # 3. Simulate Human Checkpoint 1 confirmation
    state.checkpoint_1_confirmed = True

    # 4. Step 3-15: Run autonomous agentic research loop
    state = research_service.run_agentic_loop(state)
    assert len(state.evidence_ledger) > 0
    assert len(state.tool_history) > 0
    assert len(state.improvement_branches) == 3
    assert len(state.candidate_solutions) > 0

    # 5. Check Contradiction detection
    assert len(state.contradictions) > 0

    # 6. Simulate Human Checkpoint 2: Select Branch B (Balanced)
    selected_branch = state.improvement_branches[1]
    state.selected_branch_id = selected_branch.branch_id
    state.checkpoint_2_confirmed = True

    # 7. Step 16: Feasibility & Dataset availability check
    feas = feasibility_service.evaluate_branch_feasibility(selected_branch, state.user_profile)
    assert feas is not None
    assert len(feas.dataset_resources) > 0
    state.feasibility_result = feas

    # 8. Step 17: Independent Critic adversarial audit
    critic_rev = critic_agent.audit_research(
        user_goal=state.user_goal,
        claims=state.claims,
        evidence_ledger=state.evidence_ledger,
        contradictions=state.contradictions,
        selected_branch=selected_branch,
    )
    assert critic_rev is not None
    assert critic_rev.critic_score > 0
    state.critic_result = critic_rev

    # 9. Step 18: Multi-factor Evidence Confidence
    base_conf = evidence_service.compute_multi_factor_confidence(
        claims=state.claims,
        evidence_ledger=state.evidence_ledger,
        contradictions=state.contradictions,
    )
    state.final_confidence = round(max(0.10, base_conf + critic_rev.confidence_adjustment), 2)
    assert 0.30 <= state.final_confidence <= 0.95

    # 10. Step 19: Generate comprehensive 25-section report
    report_md = report_service.generate_report(state)
    assert "## 1. Original Idea" in report_md
    assert "## 11. Evidence Ledger" in report_md
    assert "## 12. Claim-by-Claim Verdict" in report_md
    assert "## 20. Independent Critic Review" in report_md
    assert "## 25. Evidence Quality Summary" in report_md
    assert "LEGAL & NOVELTY NOTICE" in report_md

    # 11. Step 20: Persist to SQLite Memory
    state.is_complete = True
    memory_service.persist_state(state)

    # 12. Verify reload from database
    reloaded = memory_service.load_state(state.idea_id)
    assert reloaded is not None
    assert reloaded.final_report is not None
