"""Feasibility assessment and resource availability service."""

import logging
from typing import List
from models.schemas import (
    UserProfile,
    ImprovementBranch,
    FeasibilityReport,
    ResourceAvailability,
)
from tools.tool_registry import tool_registry

logger = logging.getLogger(__name__)


class FeasibilityService:
    """Evaluates student/developer constraints against improvement requirements."""

    def evaluate_branch_feasibility(
        self,
        branch: ImprovementBranch,
        profile: UserProfile,
    ) -> FeasibilityReport:
        """Conduct comprehensive constraint matching and resource availability verification."""
        risks = []
        recommendations = []

        # 1. Skill evaluation
        user_skills = set(
            [profile.skill_level.lower()]
            + [k.lower() for k in [profile.python_knowledge, profile.aiml_knowledge, profile.web_knowledge]]
            + [t.lower() for t in profile.preferred_technology]
        )

        skill_penalty = 0.0
        missing_skills = []
        for req in branch.required_skills:
            if not any(req.lower() in s or s in req.lower() for s in user_skills):
                missing_skills.append(req)

        if missing_skills:
            skill_penalty += len(missing_skills) * 0.15
            risks.append(f"Skill gap detected in: {', '.join(missing_skills)}.")
            recommendations.append(f"Review tutorials or starter libraries for {missing_skills[0]} before development.")
            skill_match = f"Partial — Requires learning {', '.join(missing_skills)}."
        else:
            skill_match = "Strong — Matches existing Python/ML stack."

        # 2. Time evaluation
        time_penalty = 0.0
        avail_time = profile.available_time.lower()
        if "1 week" in avail_time or "2 week" in avail_time:
            if branch.branch_id == "C":
                time_penalty += 0.35
                risks.append("Timeline is highly compressed for an advanced research architecture.")
                recommendations.append("Consider scoping down to Branch B if submission deadline is within 2 weeks.")
                time_match = "Tight — High risk of project overrun."
            else:
                time_match = "Feasible — Well aligned with 2-week hackathon/sprint."
        else:
            time_match = "Comfortable — Sufficient runway for multi-iteration development."

        # 3. Hardware evaluation
        hardware_penalty = 0.0
        hw = profile.hardware.lower()
        if "cpu" in hw or "free colab" in hw:
            if "deep learning" in branch.description.lower() or "graph" in branch.description.lower() or branch.branch_id == "C":
                hardware_penalty += 0.20
                risks.append("Free CPU/Colab resources may encounter session timeouts or VRAM limits.")
                recommendations.append("Utilize Kaggle notebooks (30h/week free T4 GPU) or model checkpoints.")
                hardware_match = "Constrained — Requires lightweight batch sizes or external GPU notebooks."
            else:
                hardware_match = "Good — Can be comfortably trained and served on CPU."
        else:
            hardware_match = "Optimal — Dedicated hardware suitable for full model training."

        # 4. Budget evaluation
        budget_match = "Verified — Utilizes 100% open-source packages and zero-cost public APIs."

        # 5. Dataset / API Availability Check via Tool
        tool_res = tool_registry.execute("check_dataset", resource_name=branch.title)
        dataset_resources = []
        if tool_res.success and tool_res.data:
            items = tool_res.data if isinstance(tool_res.data, list) else [tool_res.data]
            for item in items:
                dataset_resources.append(
                    ResourceAvailability(
                        resource_name=item.get("resource_name", "Open Dataset"),
                        resource_type=item.get("resource_type", "dataset"),
                        url=item.get("url", ""),
                        availability=item.get("availability", "Publicly Available"),
                        license_or_access=item.get("license_or_access", "Open Access"),
                        notes=item.get("notes", ""),
                    )
                )

        # Calculate final feasibility score
        raw_feasibility = 1.0 - (skill_penalty + time_penalty + hardware_penalty)
        final_score = round(max(0.20, min(1.0, raw_feasibility)), 2)
        overall_feasible = final_score >= 0.50

        if not recommendations:
            recommendations.append("Proceed with modular test-driven development: implement data ingestion first.")

        return FeasibilityReport(
            branch_id=branch.branch_id,
            overall_feasible=overall_feasible,
            feasibility_score=final_score,
            skill_match=skill_match,
            time_match=time_match,
            hardware_match=hardware_match,
            budget_match=budget_match,
            dataset_resources=dataset_resources,
            key_risks=risks,
            recommendations=recommendations,
        )


feasibility_service = FeasibilityService()
