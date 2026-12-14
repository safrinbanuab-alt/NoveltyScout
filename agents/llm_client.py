"""Google GenAI LLM Client wrapper with error resilience, JSON parsing, and demo fallbacks."""

import re
import json
import logging
from typing import Dict, List, Optional, Any
from config.settings import settings
from data.demo_fixtures import STUDENT_DROPOUT_FIXTURE

logger = logging.getLogger(__name__)


class LLMClient:
    """Wrapper for Google GenAI with fallback support."""

    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.is_live = settings.is_gemini_available() and not settings.DEMO_MODE
        self._client = None

        if self.is_live:
            try:
                from google import genai
                self._client = genai.Client(api_key=self.api_key)
                logger.info("Initialized Google GenAI client successfully.")
            except Exception as e:
                logger.warning(f"Failed to initialize GenAI client: {e}. Falling back to demo mode.")
                self.is_live = False

    def generate_text(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.2,
    ) -> str:
        """Generate text using Gemini or fallback."""
        model_name = model or settings.DEFAULT_MODEL

        if self.is_live and self._client:
            try:
                from google.genai import types
                config = types.GenerateContentConfig(
                    temperature=temperature,
                    system_instruction=system_prompt if system_prompt else None,
                )
                response = self._client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=config,
                )
                if response and response.text:
                    return response.text.strip()
            except Exception as e:
                logger.error(f"GenAI text generation error: {e}. Using deterministic fallback.")

        # Fallback response
        return self._fallback_text(prompt, system_prompt)

    def generate_json(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.1,
    ) -> Dict[str, Any]:
        """Generate and parse structured JSON response."""
        model_name = model or settings.DEFAULT_MODEL

        if self.is_live and self._client:
            try:
                from google.genai import types
                json_system = (
                    (system_prompt or "")
                    + "\nYou must respond strictly with valid, parseable JSON. Do not include markdown preamble outside the JSON."
                )
                config = types.GenerateContentConfig(
                    temperature=temperature,
                    response_mime_type="application/json",
                    system_instruction=json_system.strip(),
                )
                response = self._client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=config,
                )
                if response and response.text:
                    parsed = self._extract_json(response.text)
                    if parsed:
                        return parsed
            except Exception as e:
                logger.error(f"GenAI JSON generation error: {e}. Falling back to deterministic JSON.")

        # Fallback JSON
        return self._fallback_json(prompt)

    def _extract_json(self, text: str) -> Optional[Dict[str, Any]]:
        """Extract and parse JSON from raw text or markdown fences."""
        text = text.strip()
        # Direct parse
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # Code fences regex
        code_fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
        if code_fence_match:
            try:
                return json.loads(code_fence_match.group(1).strip())
            except json.JSONDecodeError:
                pass

        # Match first { to last }
        curly_match = re.search(r"(\{[\s\S]*\})", text)
        if curly_match:
            try:
                return json.loads(curly_match.group(1).strip())
            except json.JSONDecodeError:
                pass

        return None

    def _fallback_text(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Deterministic text generator for offline/demo operation."""
        return (
            "[DEMO / FALLBACK] Generated synthesis based on empirical prior art: "
            "The proposed innovation combines historical academic metrics with real-time "
            "behavioral telemetry. Existing solutions primarily leverage static gradebooks, "
            "leaving high-frequency LMS clickstream tracking as a viable differentiation vector."
        )

    def _fallback_json(self, prompt: str) -> Dict[str, Any]:
        """Context-aware fallback JSON generator based on prompt keywords."""
        p_lower = prompt.lower()

        # 1. Claim Decomposition
        if "decompose" in p_lower or "testable claims" in p_lower:
            return {
                "clarified_goal": STUDENT_DROPOUT_FIXTURE["clarified_goal"],
                "claims": [
                    {
                        "id": c["id"],
                        "statement": c["statement"],
                        "rationale": c["rationale"],
                    }
                    for c in STUDENT_DROPOUT_FIXTURE["claims"]
                ],
                "research_strategy": "Conduct multi-source investigation spanning peer-reviewed educational data mining papers, open-source retention models, and benchmark datasets.",
            }

        # 2. Next Action Decision
        if "next_action" in p_lower or "autonomous research loop" in p_lower:
            is_claim_3 = "claim-3" in p_lower or "behavioral" in p_lower
            if "rounds on this claim so far: 1" in p_lower or "round: 1" in p_lower:
                return {
                    "action": "SELECT_TOOL",
                    "tool_name": "paper_search",
                    "tool_input": "clickstream behavioral data course dropout prediction" if is_claim_3 else "predict student dropout attendance machine learning",
                    "reasoning": "Investigating academic literature baseline to establish research prior art.",
                }
            elif "rounds on this claim so far: 2" in p_lower or "round: 2" in p_lower:
                return {
                    "action": "SELECT_TOOL",
                    "tool_name": "web_search" if is_claim_3 else "github_search",
                    "tool_input": "LMS telemetry student retention survey noise" if is_claim_3 else "student dropout predictor python github",
                    "reasoning": "Investigating web survey findings and potential empirical contradictions." if is_claim_3 else "Searching GitHub for existing open-source repositories.",
                }
            else:
                return {
                    "action": "CLAIM_SUFFICIENT",
                    "tool_name": None,
                    "tool_input": None,
                    "reasoning": "Multiple authoritative sources retrieved with high relevance and credibility; claim verdict verified.",
                }

        # 3. Evaluate Observation
        if "evaluate this newly retrieved observation" in p_lower:
            conflict = "reading-heavy" in p_lower or "discipline" in p_lower or "humanities" in p_lower
            return {
                "relevance_score": 0.88,
                "credibility_score": "HIGH",
                "evidence_status": "SUPPORTED",
                "extracted_fact": "Literature demonstrates that attendance and academic records provide 80%+ predictive baseline, while clickstream telemetry adds early detection lead time.",
                "conflict_detected": conflict,
                "conflict_explanation": "Some sources indicate behavioral features add noise in non-STEM courses unless normalized." if conflict else None,
            }

        # 4. Gaps and Branches
        if "candidate existing solutions" in p_lower or "improvement branches" in p_lower:
            return {
                "candidate_solutions": STUDENT_DROPOUT_FIXTURE["candidate_solutions"],
                "innovation_gaps": [
                    {
                        "existing_feature": "Batch static prediction from term-end grades",
                        "missing_feature": "Continuous time-series tracking of digital LMS engagement",
                        "potential_opportunity": "Multi-modal temporal sequence prediction with explainable alerts",
                        "supporting_evidence": "arXiv:2301.04561 and Educause benchmarks demonstrate lack of continuous time-series models in open-source systems.",
                    },
                    {
                        "existing_feature": "High false-alarm rates in generic models",
                        "missing_feature": "Discipline-aware and cohort-calibrated risk scoring",
                        "potential_opportunity": "Context-sensitive alert thresholds that account for student major and course type",
                        "supporting_evidence": "Computers & Education survey notes 40% noise in uncalibrated humanities LMS telemetry.",
                    },
                ],
                "improvement_branches": STUDENT_DROPOUT_FIXTURE["branches"],
            }

        # 5. Critic Audit
        if "adversarial audit" in p_lower or "critic" in p_lower:
            return {
                "critic_score": 8.5,
                "unsupported_claims": [],
                "detected_hallucinations": [],
                "contradictions_flagged": ["Discipline-dependent predictive power of LMS telemetry requires course normalization."],
                "confidence_adjustment": -0.05,
                "critic_verdict": "The research findings are well-grounded in empirical papers and open-source repositories. The selected improvement is realistic and addresses an identified gap without exaggerating novelty.",
                "recommended_corrections": [
                    "Clarify in the final report that behavioral features require course-type normalization to maintain high precision."
                ],
            }

        # Default fallback
        return {
            "status": "success",
            "message": "Generic structured response from fallback engine.",
        }


# Singleton LLM client
llm_client = LLMClient()
