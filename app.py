"""NoveltyScout: Evidence-Grounded AI Agent for Innovation Validation and Idea Enhancement.

Main Streamlit Application Dashboard.
"""

import os
import streamlit as st
from config.settings import settings
from ui.styles import CUSTOM_CSS
from ui.components import (
    render_metric_header,
    render_activity_timeline,
    render_evidence_ledger_table,
    render_claims_verdict_table,
    render_candidate_solutions,
    render_innovation_gaps,
    render_improvement_branches,
    render_feasibility_panel,
    render_critic_panel,
)
from models.schemas import UserProfile
from models.state import AgentState
from services.research_service import research_service
from services.evidence_service import evidence_service
from services.feasibility_service import feasibility_service
from services.memory_service import memory_service
from services.report_service import report_service
from agents.critic import critic_agent
from benchmark.evaluator import evaluator
from data.demo_fixtures import STUDENT_DROPOUT_FIXTURE

# 1. Page Configuration
st.set_page_config(
    page_title="NoveltyScout | Innovation Validation Agent",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Inject Custom CSS
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# 2. Session State Initialization
if "agent_state" not in st.session_state:
    st.session_state.agent_state = None
if "is_researching" not in st.session_state:
    st.session_state.is_researching = False
if "demo_mode" not in st.session_state:
    st.session_state.demo_mode = settings.DEMO_MODE or not settings.is_gemini_available()

# 3. Sidebar Controls
with st.sidebar:
    st.title("🧭 NoveltyScout")
    st.caption("Evidence-Grounded AI Agent for Innovation Validation & Idea Enhancement")

    st.markdown("---")
    st.subheader("⚙️ System Status")

    gemini_live = settings.is_gemini_available()
    tavily_live = settings.is_tavily_available()

    col_s1, col_s2 = st.columns(2)
    with col_s1:
        st.write("Gemini API:")
        st.write("Tavily API:")
    with col_s2:
        st.markdown(f"**{'🟢 Active' if gemini_live else '🟡 Offline'}**")
        st.markdown(f"**{'🟢 Active' if tavily_live else '🟡 Offline'}**")

    st.session_state.demo_mode = st.toggle(
        "Force Demo Mode (Offline Fixtures)",
        value=st.session_state.demo_mode,
        help="Use deterministic offline fixtures instead of live API queries.",
    )

    if st.session_state.demo_mode:
        st.warning("DEMO MODE — Results are simulated/local test data.")

    st.markdown("---")
    st.subheader("💡 Quick Examples")
    if st.button("Load Student Dropout Idea", use_container_width=True):
        st.session_state.example_title = "Predict student dropout using attendance, CGPA and behavioral data"
        st.session_state.example_desc = (
            "I want to build an AI system that predicts student dropout using attendance, CGPA and behavioral data."
        )
        st.session_state.example_problem = "Universities face high dropout rates before mid-semester interventions can occur."
        st.session_state.example_users = "Academic advisors, university administration, and students."

    st.markdown("---")
    st.subheader("🔄 Idea Evolution (v1 → v2)")
    if st.session_state.agent_state and st.session_state.agent_state.is_complete:
        cur_v = st.session_state.agent_state.version
        if st.button(f"Branch Next Version (v{cur_v + 1})", use_container_width=True):
            parent = st.session_state.agent_state
            new_title = f"{parent.user_goal} [Enhanced v{cur_v + 1}]"
            new_desc = (
                f"Enhanced iteration focusing on {parent.selected_branch_id or 'temporal sequences'} "
                f"with explainable alerts."
            )
            evolved_state = memory_service.branch_new_version(parent, new_title, new_desc)
            st.session_state.agent_state = evolved_state
            st.rerun()

# 4. Main Header
state: AgentState = st.session_state.agent_state

if state:
    render_metric_header(
        idea_id=state.idea_id,
        version=state.version,
        confidence=state.final_confidence,
        budget_remaining=state.tool_budget_remaining,
        is_demo=state.is_demo_mode,
    )
    st.markdown("---")

# 5. Primary Application Tabs
tabs = st.tabs([
    "💡 1. New Idea",
    "🤖 2. Agent Activity",
    "📚 3. Evidence Ledger",
    "⚖️ 4. Claims Verdict",
    "🔍 5. Prior Art & Gaps",
    "🚀 6. Improvement Branches",
    "🛠️ 7. Feasibility",
    "🛡️ 8. Critic Review",
    "📄 9. Final Report",
    "🕰️ 10. History",
    "📊 11. Benchmark & Ablations",
])

# ==============================================================================
# TAB 1: New Idea & Checkpoint 1
# ==============================================================================
with tabs[0]:
    st.subheader("Submit Project or Innovation Concept")
    st.markdown(
        "Enter your project idea below. NoveltyScout will autonomously decompose it into testable claims, "
        "search arXiv and GitHub, detect literature contradictions, and synthesize actionable improvement branches."
    )

    with st.form("idea_submission_form"):
        col_f1, col_f2 = st.columns([2, 1])

        with col_f1:
            idea_title = st.text_input(
                "Idea Title / One-Liner",
                value=st.session_state.get(
                    "example_title",
                    "AI system that predicts student dropout using attendance, CGPA and behavioral data",
                ),
            )
            idea_description = st.text_area(
                "Detailed Description",
                value=st.session_state.get(
                    "example_desc",
                    "I want to build an AI system that predicts student dropout using attendance, CGPA and behavioral data.",
                ),
                height=110,
            )
            col_sub1, col_sub2 = st.columns(2)
            with col_sub1:
                problem_stmt = st.text_input(
                    "Problem Statement",
                    value=st.session_state.get(
                        "example_problem",
                        "High higher-education attrition before midterm intervention windows.",
                    ),
                )
            with col_sub2:
                target_users = st.text_input(
                    "Target Users",
                    value=st.session_state.get("example_users", "Academic advisors and college counselors"),
                )

        with col_f2:
            st.markdown("##### 👤 Student / Developer Constraints")
            skill_lvl = st.selectbox("Skill Level", ["beginner", "intermediate", "advanced"], index=1)
            time_avail = st.selectbox("Time Available", ["1 week (Hackathon)", "3 weeks (Sprint)", "2 months (Capstone)"], index=1)
            hardware_val = st.selectbox("Hardware", ["Standard Laptop CPU", "Free Google Colab", "Dedicated RTX GPU"], index=1)
            budget_val = st.selectbox("Budget", ["$0 (Free Tier Only)", "$50 - $100", "$500+"], index=0)
            academic_req = st.text_input("Academic Scope", value="3rd Year AI & DS Capstone")

        submit_btn = st.form_submit_button("🚀 Start Autonomous Validation", use_container_width=True)

    if submit_btn:
        # Create and initialize AgentState
        profile = UserProfile(
            skill_level=skill_lvl,
            available_time=time_avail,
            hardware=hardware_val,
            budget=budget_val,
            academic_constraints=academic_req,
        )

        new_state = AgentState(
            user_goal=idea_title,
            problem_statement=problem_stmt,
            target_users=target_users,
            user_profile=profile,
            is_demo_mode=st.session_state.demo_mode,
        )

        with st.spinner("Orchestrator Agent: Understanding goal and decomposing testable claims..."):
            new_state = research_service.initialize_research(new_state)

        st.session_state.agent_state = new_state
        st.success("Checkpoint 1 Reached: Goal understood and testable claims decomposed.")
        st.rerun()

    # Human Checkpoint 1 (Clarification / Confirmation)
    if state and not state.checkpoint_1_confirmed and not state.is_complete:
        st.markdown("---")
        st.info("✋ **Human Checkpoint 1**: Please verify the Orchestrator's interpretation of your goal.")

        clarified_input = st.text_area(
            "Clarified Goal Formulation (Edit if necessary):",
            value=state.clarified_goal or state.user_goal,
            height=90,
        )

        col_c1, col_c2 = st.columns([1, 4])
        with col_c1:
            if st.button("✓ Confirm & Launch Agentic Loop", type="primary", use_container_width=True):
                state.clarified_goal = clarified_input
                state.checkpoint_1_confirmed = True

                progress_bar = st.progress(0, text="Launching autonomous research loop...")

                def update_progress(phase: str, detail: str):
                    progress_bar.progress(50, text=f"{phase}: {detail}")

                with st.spinner("Agentic Loop in Progress: Selecting tools, searching literature, evaluating evidence..."):
                    state = research_service.run_agentic_loop(state, progress_callback=update_progress)

                progress_bar.progress(100, text="Autonomous research completed!")
                st.session_state.agent_state = state
                st.rerun()

# ==============================================================================
# TAB 2: Agent Activity Stream
# ==============================================================================
with tabs[1]:
    if state:
        render_activity_timeline(state.activity_log)
    else:
        st.info("No active agent. Enter an idea in the 'New Idea' tab to begin.")

# ==============================================================================
# TAB 3: Evidence Ledger
# ==============================================================================
with tabs[2]:
    if state:
        render_evidence_ledger_table(state.evidence_ledger)
    else:
        st.info("Evidence ledger is empty.")

# ==============================================================================
# TAB 4: Claims Verdict
# ==============================================================================
with tabs[3]:
    if state:
        render_claims_verdict_table(state.claims)
    else:
        st.info("No claims available.")

# ==============================================================================
# TAB 5: Prior Art & Innovation Gaps
# ==============================================================================
with tabs[4]:
    if state:
        col_pa1, col_pa2 = st.columns(2)
        with col_pa1:
            render_candidate_solutions(state.candidate_solutions)
        with col_pa2:
            render_innovation_gaps(state.innovation_gaps)
    else:
        st.info("No prior art analysis available.")

# ==============================================================================
# TAB 6: Improvement Branches (Checkpoint 2)
# ==============================================================================
with tabs[5]:
    if state:
        def on_branch_selected(branch_id: str):
            state.selected_branch_id = branch_id
            state.checkpoint_2_confirmed = True
            state.log_activity("DECISION", "✓", f"Human selected Branch {branch_id}. Proceeding to feasibility check.")

            # Trigger Feasibility Evaluation
            selected_branch = next((b for b in state.improvement_branches if b.branch_id == branch_id), None)
            if selected_branch:
                feas = feasibility_service.evaluate_branch_feasibility(selected_branch, state.user_profile)
                state.feasibility_result = feas

            # Trigger Independent Critic Audit
            critic_rev = critic_agent.audit_research(
                user_goal=state.user_goal,
                claims=state.claims,
                evidence_ledger=state.evidence_ledger,
                contradictions=state.contradictions,
                selected_branch=selected_branch,
            )
            state.critic_result = critic_rev

            # Compute Multi-factor Confidence
            base_conf = evidence_service.compute_multi_factor_confidence(
                claims=state.claims,
                evidence_ledger=state.evidence_ledger,
                contradictions=state.contradictions,
            )
            state.final_confidence = round(max(0.10, base_conf + critic_rev.confidence_adjustment), 2)

            # Generate Final Report
            report_service.generate_report(state)
            state.is_complete = True

            # Save in Memory/DB
            memory_service.persist_state(state)
            st.session_state.agent_state = state
            st.rerun()

        render_improvement_branches(
            branches=state.improvement_branches,
            selected_branch_id=state.selected_branch_id,
            on_select_callback=on_branch_selected,
        )
    else:
        st.info("Improvement branches not yet generated.")

# ==============================================================================
# TAB 7: Feasibility & Resources
# ==============================================================================
with tabs[6]:
    if state:
        render_feasibility_panel(state.feasibility_result)
    else:
        st.info("Feasibility data will appear after branch selection.")

# ==============================================================================
# TAB 8: Critic Review
# ==============================================================================
with tabs[7]:
    if state:
        render_critic_panel(state.critic_result)
    else:
        st.info("Critic review pending completion.")

# ==============================================================================
# TAB 9: Final Report & Export
# ==============================================================================
with tabs[8]:
    if state and state.final_report:
        st.markdown(state.final_report)
        st.markdown("---")
        col_exp1, col_exp2 = st.columns(2)
        with col_exp1:
            st.download_button(
                "📥 Download Report (Markdown)",
                data=state.final_report,
                file_name=f"NoveltyScout_Report_{state.idea_id}.md",
                mime="text/markdown",
                use_container_width=True,
            )
        with col_exp2:
            html_content = f"<html><body><pre>{state.final_report}</pre></body></html>"
            st.download_button(
                "📥 Download Report (HTML)",
                data=html_content,
                file_name=f"NoveltyScout_Report_{state.idea_id}.html",
                mime="text/html",
                use_container_width=True,
            )
    else:
        st.info("The complete 25-section report will be generated once an improvement branch is selected.")

# ==============================================================================
# TAB 10: Idea History & Version Evolution
# ==============================================================================
with tabs[9]:
    st.subheader("Saved Ideas & Version Evolution (SQLite Memory)")
    history_items = memory_service.list_history()

    if not history_items:
        st.info("No prior ideas recorded in local database.")
    else:
        for item in history_items:
            with st.expander(f"📌 {item['title']} (v{item['version']}) — ID: {item['id']}"):
                st.write(f"**Updated**: {item['updated_at']}")
                st.write(f"**Confidence**: {int((item['final_confidence'] or 0) * 100)}%")
                st.write(f"**Selected Branch**: {item['selected_branch_id'] or 'None'}")
                if st.button("Reopen This Idea", key=f"reopen_{item['id']}"):
                    loaded_state = memory_service.load_state(item["id"])
                    if loaded_state:
                        st.session_state.agent_state = loaded_state
                        st.success(f"Loaded idea {item['id']} successfully!")
                        st.rerun()

# ==============================================================================
# TAB 11: Benchmark & Ablation Study
# ==============================================================================
with tabs[10]:
    st.subheader("Scientific Evaluation Benchmark & Ablation Study")
    st.markdown(
        "Compare performance across **Mode 1 (Plain LLM)**, **Mode 2 (Single Search Pipeline)**, "
        "and **Mode 3 (NoveltyScout Agent)** across 25+ real-world innovation concepts."
    )

    bench_list = evaluator.get_benchmark_ideas_list()
    selected_idx = st.selectbox(
        "Select Benchmark Test Idea:",
        range(len(bench_list)),
        format_func=lambda i: f"[{bench_list[i]['category']}] {bench_list[i]['title']}",
    )

    chosen_bench = bench_list[selected_idx]
    st.markdown(f"**Idea Statement:** *\"{chosen_bench['idea']}\"*")
    st.markdown(f"**Known Ground-Truth Prior Art:**")
    for pa in chosen_bench["known_prior_art"]:
        st.markdown(f"- `{pa}`")

    if st.button("Run Comparative Ablation Study", type="primary"):
        with st.spinner("Executing 3 ablation modes and computing metrics..."):
            ablation_results = evaluator.run_ablation_comparison(chosen_bench)

        st.success("Ablation Study Completed!")

        # Side-by-side comparison table
        modes_data = ablation_results["modes"]
        comp_rows = []
        for m_name, m_metrics in modes_data.items():
            comp_rows.append({
                "Ablation Mode": m_name,
                "Prior-Art Recall": f"{int(m_metrics['prior_art_recall'] * 100)}%",
                "Unsupported Claim Rate": f"{int(m_metrics['unsupported_claim_rate'] * 100)}%",
                "Tool Calls": m_metrics["tool_calls"],
                "Self-Correction Rate": f"{int(m_metrics['self_correction_rate'] * 100)}%",
                "Confidence": f"{int(m_metrics['confidence_score'] * 100)}%",
                "Critic Score": f"{m_metrics['critic_score']}/10",
            })

        st.table(comp_rows)

        st.markdown("#### Mode Qualitative Insights")
        for m_name, m_metrics in modes_data.items():
            st.markdown(f"- **{m_name}**: {m_metrics['summary']}")
