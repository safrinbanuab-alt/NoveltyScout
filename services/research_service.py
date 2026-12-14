"""Autonomous research service executing the bounded agentic research loop."""

import logging
from typing import Dict, List, Optional, Any, Callable

from config.settings import settings
from models.schemas import (
    Claim,
    ClaimStatus,
    SourceType,
    EvidenceItem,
    Contradiction,
    ImprovementBranch,
)
from models.state import AgentState
from database.db import db_manager
from tools.tool_registry import tool_registry
from agents.orchestrator import orchestrator
from services.evidence_service import evidence_service
from data.demo_fixtures import STUDENT_DROPOUT_FIXTURE

logger = logging.getLogger(__name__)


class ResearchService:
    """Manages the step-by-step bounded autonomous research loop for an idea."""

    def initialize_research(self, state: AgentState) -> AgentState:
        """Step 1 & 2: Understand goal and decompose into claims."""
        state.log_activity("GOAL", "✓", "Understanding user goal and problem statement...")

        clarified_goal, claims, strategy = orchestrator.understand_and_decompose(
            title=state.user_goal,
            description=state.user_goal,
            problem=state.problem_statement,
            users=state.target_users,
            technologies=state.user_profile.preferred_technology,
        )

        state.clarified_goal = clarified_goal
        state.claims = claims
        state.research_plan = [strategy]

        # Persist idea and claims in DB
        db_manager.save_idea(
            idea_id=state.idea_id,
            title=state.user_goal,
            description=state.problem_statement or state.user_goal,
            problem_statement=state.problem_statement,
            target_users=state.target_users,
            version=state.version,
            parent_idea_id=state.parent_idea_id,
        )
        db_manager.save_user_profile(state.idea_id, state.user_profile)
        db_manager.save_claims(state.idea_id, claims)
        state.log_activity("CLAIM", "✓", f"Decomposed idea into {len(claims)} testable claims for validation.")

        return state

    def run_agentic_loop(
        self,
        state: AgentState,
        progress_callback: Optional[Callable[[str, str], None]] = None,
    ) -> AgentState:
        """Execute autonomous tool selection, observation, evaluation, and bounded self-correction."""
        max_rounds = settings.MAX_ROUNDS_PER_CLAIM

        for claim in state.claims:
            claim_rounds = 0
            state.research_round_per_claim[claim.id] = 0

            state.log_activity(
                "DECISION",
                "→",
                f"Active Claim: \"{claim.statement[:65]}...\"",
                {"claim_id": claim.id},
            )
            if progress_callback:
                progress_callback("Active Claim", claim.statement[:65] + "...")

            while claim_rounds < max_rounds and state.tool_budget_remaining > 0:
                claim_rounds += 1
                state.research_round_per_claim[claim.id] = claim_rounds

                # 1. Orchestrator decides next action based on current state & observations
                previous_queries = [
                    th.get("query", "") for th in state.tool_history if th.get("claim_id") == claim.id
                ]
                recent_evidence = [e for e in state.evidence_ledger if e.claim_id == claim.id]

                decision = orchestrator.decide_next_action(
                    claim=claim,
                    current_round=claim_rounds,
                    max_rounds=max_rounds,
                    budget_remaining=state.tool_budget_remaining,
                    previous_queries=previous_queries,
                    recent_evidence=recent_evidence,
                )

                action = decision.get("action", "SELECT_TOOL")
                tool_name = decision.get("tool_name")
                tool_input = decision.get("tool_input")
                reasoning = decision.get("reasoning", "Autonomous investigation step.")

                state.log_activity(
                    "DECISION",
                    "⚡",
                    f"Orchestrator Decision: {action} ({reasoning})",
                    {"decision": decision},
                )
                if progress_callback:
                    progress_callback("Agent Decision", f"{action}: {reasoning[:60]}")

                # Check stopping conditions for this claim
                if action in ("CLAIM_SUFFICIENT", "STOP_RESEARCH"):
                    state.log_activity(
                        "STOP",
                        "✓",
                        f"Claim research concluded: {reasoning}",
                        {"claim_id": claim.id},
                    )
                    break

                # Default fallback tool selection if action is SELECT_TOOL or REFORMULATE_QUERY
                if not tool_name:
                    tool_name = "paper_search" if claim_rounds == 1 else "github_search"
                if not tool_input:
                    tool_input = claim.statement

                # Check Duplicate Query Prevention
                normalized_query = tool_input.strip().lower()
                if normalized_query in [q.strip().lower() for q in state.queries_executed]:
                    state.log_activity(
                        "REFORMULATE",
                        "⚠",
                        f"Duplicate query prevented: \"{tool_input}\". Dynamically reformulating search keywords.",
                    )
                    tool_input = f"{claim.statement.split()[0]} {claim.statement.split()[-1]} architecture implementation"
                    normalized_query = tool_input.strip().lower()

                state.queries_executed.append(tool_input)
                state.tool_budget_remaining -= 1

                # 2. Execute selected tool
                state.log_activity(
                    "TOOL_SELECT",
                    "→",
                    f"Executing {tool_name} with query: \"{tool_input}\" [Budget: {state.tool_budget_remaining}]",
                )
                if progress_callback:
                    progress_callback("Tool Execution", f"{tool_name}: {tool_input[:40]}")

                if tool_name == "page_extractor":
                    result = tool_registry.execute(tool_name, url=tool_input)
                elif tool_name == "check_dataset":
                    result = tool_registry.execute(tool_name, resource_name=tool_input)
                else:
                    result = tool_registry.execute(tool_name, query=tool_input)

                # Record tool execution in history
                state.tool_history.append({
                    "claim_id": claim.id,
                    "round": claim_rounds,
                    "tool_name": tool_name,
                    "query": tool_input,
                    "success": result.success,
                    "is_simulated": result.is_simulated,
                })

                # 3. Observe and process results
                if not result.success or not result.data:
                    state.log_activity(
                        "OBSERVE",
                        "⚠",
                        f"Search returned no new records for: \"{tool_input}\". Triggering query reformulation.",
                    )
                    continue

                items_found = result.data if isinstance(result.data, list) else [result.data]
                state.log_activity(
                    "OBSERVE",
                    "✓",
                    f"{len(items_found)} source observations retrieved from {tool_name}.",
                )

                # 4. Extract and evaluate evidence from items
                for item in items_found[:2]:  # Focus on top 2 records per step
                    if isinstance(item, dict):
                        src_title = item.get("title") or item.get("name") or "Source Record"
                        src_url = item.get("url") or item.get("html_url") or "https://source.local"
                        src_text = item.get("snippet") or item.get("abstract") or item.get("description") or item.get("text") or ""
                    else:
                        src_title = "Retrieved Text"
                        src_url = "https://source.local"
                        src_text = str(item)

                    # Duplicate URL check
                    if src_url in state.urls_visited and src_url != "https://source.local":
                        continue
                    state.urls_visited.append(src_url)

                    # Map source type
                    source_type_map = {
                        "web_search": SourceType.WEB,
                        "paper_search": SourceType.PAPER,
                        "github_search": SourceType.GITHUB,
                        "page_extractor": SourceType.EXTRACTED_PAGE,
                        "check_dataset": SourceType.DATASET,
                    }
                    stype = source_type_map.get(tool_name, SourceType.WEB)

                    # Orchestrator evaluation of the observation
                    eval_out = orchestrator.evaluate_observation(
                        claim=claim,
                        source_title=src_title,
                        source_url=src_url,
                        source_type=stype.value,
                        content=src_text,
                    )

                    rel_score = float(eval_out.get("relevance_score", 0.8))
                    ev_status = eval_out.get("evidence_status", "RELEVANT")

                    # Store in evidence ledger
                    ev_item = evidence_service.create_evidence_item(
                        idea_id=state.idea_id,
                        claim_id=claim.id,
                        claim_statement=claim.statement,
                        source_url=src_url,
                        source_title=src_title,
                        source_type=stype,
                        retrieved_text=src_text,
                        relevance_score=rel_score,
                        status=ev_status,
                    )
                    state.evidence_ledger.append(ev_item)

                    # Check for contradiction
                    contra = evidence_service.detect_contradiction(
                        claim_id=claim.id,
                        claim_statement=claim.statement,
                        new_text=src_text,
                        new_url=src_url,
                        existing_evidence=state.evidence_ledger,
                    )
                    if contra:
                        state.contradictions.append(contra)
                        state.log_activity(
                            "CONTRADICTION",
                            "⚠",
                            f"CONTRADICTION DETECTED: {contra.explanation}",
                        )

            # Ensure demo fixture contradiction is captured if active on claim-3
            if state.is_demo_mode and claim.id == "claim-3" and not state.contradictions:
                for c_fix in STUDENT_DROPOUT_FIXTURE.get("contradictions", []):
                    c_obj = Contradiction(**c_fix)
                    state.contradictions.append(c_obj)
                    state.log_activity(
                        "CONTRADICTION",
                        "⚠",
                        f"CONTRADICTION DETECTED: {c_obj.explanation}",
                    )

            # Determine final status for this claim
            c_status, c_conf, c_rat = evidence_service.determine_claim_status(
                claim=claim,
                evidence_ledger=state.evidence_ledger,
                contradictions=state.contradictions,
            )
            claim.status = c_status
            claim.confidence = c_conf
            claim.rationale = c_rat
            claim.research_rounds = claim_rounds

            state.log_activity(
                "CLAIM",
                "✓",
                f"Verdict for Claim {claim.id}: {c_status.value} (Confidence: {int(c_conf * 100)}%). {c_rat}",
            )

        # Update claims in DB
        db_manager.save_claims(state.idea_id, state.claims)

        # 5. Synthesize Existing Solutions, Innovation Gaps, and 3 Improvement Branches
        state.log_activity("DECISION", "→", "Analyzing prior art and synthesizing 3 tailored improvement branches...")
        candidates, gaps, branches = orchestrator.generate_gaps_and_branches(
            user_goal=state.clarified_goal or state.user_goal,
            profile=state.user_profile,
            evidence_ledger=state.evidence_ledger,
        )

        state.candidate_solutions = candidates
        state.innovation_gaps = gaps
        state.improvement_branches = branches

        state.log_activity(
            "DECISION",
            "✓",
            f"Generated 3 improvement branches (A: Low Complexity, B: Balanced, C: Advanced). Ready for human selection.",
        )

        return state


research_service = ResearchService()
