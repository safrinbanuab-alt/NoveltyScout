"""Deterministic similarity calculation service using TF-IDF and Cosine Similarity."""

import logging
from typing import List, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from tools.base import BaseTool, ToolResult

logger = logging.getLogger(__name__)


class SimilarityService(BaseTool):
    """Deterministic semantic similarity calculator between ideas and candidate solutions."""

    name: str = "similarity_service"
    description: str = "Calculate deterministic semantic overlap between user idea and candidate solution. Args: text_a (str), text_b (str)"

    def execute(self, text_a: str, text_b: str) -> ToolResult:
        if not text_a or not text_b:
            return ToolResult(
                success=False,
                data=0.0,
                error="Both text inputs must be non-empty for similarity calculation.",
                source_tool=self.name,
            )

        score = self.compute_similarity(text_a, text_b)
        return ToolResult(
            success=True,
            data={
                "similarity_score": round(score, 3),
                "interpretation": self._interpret_score(score),
                "disclaimer": "Deterministic lexical/semantic overlap score. High similarity indicates strong prior art, but does not alone assess novelty.",
            },
            source_tool=self.name,
        )

    def compute_similarity(self, text_a: str, text_b: str) -> float:
        """Compute cosine similarity over TF-IDF vectors."""
        try:
            vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
            tfidf_matrix = vectorizer.fit_transform([text_a, text_b])
            matrix_sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
            score = float(matrix_sim[0][0])
            return max(0.0, min(1.0, score))
        except Exception as e:
            logger.error(f"Error computing similarity: {e}")
            return 0.0

    def batch_compare(self, user_idea_text: str, candidate_texts: List[str]) -> List[float]:
        """Compute similarity scores for a list of candidate solutions against the user's idea."""
        if not candidate_texts:
            return []
        scores = []
        for cand in candidate_texts:
            scores.append(self.compute_similarity(user_idea_text, cand))
        return scores

    def _interpret_score(self, score: float) -> str:
        if score >= 0.70:
            return "HIGH — Extensive conceptual and technical overlap with existing prior art."
        elif score >= 0.40:
            return "MODERATE — Shares core methodology or problem framing, with potential differentiation."
        else:
            return "LOW — Substantial distinction in problem statement, methodology, or feature combinations."


# Global similarity singleton
similarity_service = SimilarityService()
