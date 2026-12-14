"""SQLite database manager and repository for NoveltyScout."""

import json
import sqlite3
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime

from config.settings import settings
from models.schemas import (
    UserProfile,
    Claim,
    ClaimStatus,
    EvidenceItem,
    SourceType,
    SourceCredibility,
    ActivityEvent,
)


class DatabaseManager:
    """Manages SQLite connection and data operations."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or settings.DATABASE_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_db()

    def get_connection(self) -> sqlite3.Connection:
        """Create a connection with row factory enabled."""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def init_db(self):
        """Execute schema.sql to ensure tables exist."""
        schema_file = Path(__file__).resolve().parent / "schema.sql"
        if not schema_file.exists():
            return

        with self.get_connection() as conn:
            with open(schema_file, "r", encoding="utf-8") as f:
                conn.executescript(f.read())
            conn.commit()

    # --- Idea Persistence ---

    def save_idea(
        self,
        idea_id: str,
        title: str,
        description: str,
        problem_statement: str,
        target_users: str,
        version: int = 1,
        parent_idea_id: Optional[str] = None,
        selected_branch_id: Optional[str] = None,
        final_confidence: float = 0.0,
        final_report: Optional[str] = None,
    ):
        """Insert or update an idea record."""
        now = datetime.now().isoformat()
        with self.get_connection() as conn:
            conn.execute(
                """
                INSERT INTO ideas (
                    id, version, parent_idea_id, title, description,
                    problem_statement, target_users, selected_branch_id,
                    final_confidence, final_report, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    title=excluded.title,
                    description=excluded.description,
                    problem_statement=excluded.problem_statement,
                    target_users=excluded.target_users,
                    selected_branch_id=excluded.selected_branch_id,
                    final_confidence=excluded.final_confidence,
                    final_report=excluded.final_report,
                    updated_at=excluded.updated_at
                """,
                (
                    idea_id,
                    version,
                    parent_idea_id,
                    title,
                    description,
                    problem_statement,
                    target_users,
                    selected_branch_id,
                    final_confidence,
                    final_report,
                    now,
                    now,
                ),
            )
            conn.commit()

    def get_idea(self, idea_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve an idea by its ID."""
        with self.get_connection() as conn:
            cursor = conn.execute("SELECT * FROM ideas WHERE id = ?", (idea_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def list_all_ideas(self) -> List[Dict[str, Any]]:
        """Retrieve list of all ideas, ordered by most recently updated."""
        with self.get_connection() as conn:
            cursor = conn.execute("SELECT * FROM ideas ORDER BY updated_at DESC")
            return [dict(r) for r in cursor.fetchall()]

    def list_idea_versions(self, base_id: str) -> List[Dict[str, Any]]:
        """Retrieve all versions associated with a root idea."""
        with self.get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT * FROM ideas 
                WHERE id = ? OR parent_idea_id = ? 
                ORDER BY version ASC
                """,
                (base_id, base_id),
            )
            return [dict(r) for r in cursor.fetchall()]

    def _ensure_idea_exists(self, conn: sqlite3.Connection, idea_id: str):
        """Ensure an idea entry exists to satisfy foreign key constraints."""
        cursor = conn.execute("SELECT 1 FROM ideas WHERE id = ?", (idea_id,))
        if not cursor.fetchone():
            now = datetime.now().isoformat()
            conn.execute(
                """
                INSERT INTO ideas (id, version, title, description, created_at, updated_at)
                VALUES (?, 1, 'In-Progress Idea', 'Autonomous Research Initialized', ?, ?)
                """,
                (idea_id, now, now),
            )

    # --- User Profile Persistence ---

    def save_user_profile(self, idea_id: str, profile: UserProfile):
        """Save user constraints associated with an idea."""
        pref_tech_str = json.dumps(profile.preferred_technology)
        with self.get_connection() as conn:
            self._ensure_idea_exists(conn, idea_id)
            conn.execute(
                """
                INSERT OR REPLACE INTO user_profiles (
                    idea_id, skill_level, python_knowledge, aiml_knowledge,
                    web_knowledge, available_time, budget, hardware,
                    academic_constraints, preferred_technology
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    idea_id,
                    profile.skill_level,
                    profile.python_knowledge,
                    profile.aiml_knowledge,
                    profile.web_knowledge,
                    profile.available_time,
                    profile.budget,
                    profile.hardware,
                    profile.academic_constraints,
                    pref_tech_str,
                ),
            )
            conn.commit()

    def get_user_profile(self, idea_id: str) -> Optional[UserProfile]:
        """Fetch user profile for an idea."""
        with self.get_connection() as conn:
            cursor = conn.execute("SELECT * FROM user_profiles WHERE idea_id = ?", (idea_id,))
            row = cursor.fetchone()
            if not row:
                return None
            data = dict(row)
            pref_tech = json.loads(data.get("preferred_technology") or "[]")
            return UserProfile(
                skill_level=data["skill_level"],
                python_knowledge=data["python_knowledge"],
                aiml_knowledge=data["aiml_knowledge"],
                web_knowledge=data["web_knowledge"],
                available_time=data["available_time"],
                budget=data["budget"],
                hardware=data["hardware"],
                academic_constraints=data["academic_constraints"],
                preferred_technology=pref_tech,
            )

    # --- Claims Persistence ---

    def save_claims(self, idea_id: str, claims: List[Claim]):
        """Save decomposed claims for an idea."""
        with self.get_connection() as conn:
            self._ensure_idea_exists(conn, idea_id)
            for c in claims:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO claims (
                        id, idea_id, statement, status, confidence, rationale, research_rounds
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        c.id,
                        idea_id,
                        c.statement,
                        c.status.value,
                        c.confidence,
                        c.rationale,
                        c.research_rounds,
                    ),
                )
            conn.commit()

    def get_claims_for_idea(self, idea_id: str) -> List[Claim]:
        """Retrieve claims for an idea."""
        with self.get_connection() as conn:
            cursor = conn.execute("SELECT * FROM claims WHERE idea_id = ?", (idea_id,))
            rows = cursor.fetchall()
            claims = []
            for r in rows:
                claims.append(
                    Claim(
                        id=r["id"],
                        statement=r["statement"],
                        status=ClaimStatus(r["status"]),
                        confidence=r["confidence"],
                        rationale=r["rationale"] or "",
                        research_rounds=r["research_rounds"] or 0,
                    )
                )
            return claims

    # --- Evidence Persistence ---

    def save_evidence_item(self, idea_id: str, item: EvidenceItem):
        """Save a single evidence record in the ledger."""
        with self.get_connection() as conn:
            self._ensure_idea_exists(conn, idea_id)
            conn.execute(
                """
                INSERT OR REPLACE INTO evidence (
                    id, idea_id, claim_id, source_url, source_title,
                    source_type, retrieved_text, relevance_score,
                    credibility_score, evidence_status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item.id,
                    idea_id,
                    item.claim_id,
                    item.source_url,
                    item.source_title,
                    item.source_type.value,
                    item.retrieved_text,
                    item.relevance_score,
                    item.credibility_score.value,
                    item.evidence_status,
                    item.timestamp,
                ),
            )
            conn.commit()

    def get_evidence_for_idea(self, idea_id: str) -> List[EvidenceItem]:
        """Fetch all evidence items for an idea."""
        with self.get_connection() as conn:
            cursor = conn.execute(
                "SELECT e.*, c.statement as claim_stmt FROM evidence e LEFT JOIN claims c ON e.claim_id = c.id WHERE e.idea_id = ? ORDER BY e.created_at ASC",
                (idea_id,),
            )
            rows = cursor.fetchall()
            items = []
            for r in rows:
                items.append(
                    EvidenceItem(
                        id=r["id"],
                        claim_id=r["claim_id"],
                        claim_statement=r["claim_stmt"] or "",
                        source_url=r["source_url"],
                        source_title=r["source_title"],
                        source_type=SourceType(r["source_type"]),
                        retrieved_text=r["retrieved_text"],
                        relevance_score=r["relevance_score"],
                        credibility_score=SourceCredibility(r["credibility_score"]),
                        timestamp=r["created_at"],
                        evidence_status=r["evidence_status"],
                    )
                )
            return items

    # --- Activity Logs Persistence ---

    def log_activity(self, idea_id: str, event: ActivityEvent):
        """Append an event to the activity log table."""
        with self.get_connection() as conn:
            self._ensure_idea_exists(conn, idea_id)
            details_json = json.dumps(event.details) if event.details else None
            now = datetime.now().isoformat()
            conn.execute(
                """
                INSERT INTO activity_logs (
                    idea_id, event_type, status_icon, message, details_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (idea_id, event.event_type, event.status_icon, event.message, details_json, now),
            )
            conn.commit()

    def get_activity_logs(self, idea_id: str) -> List[ActivityEvent]:
        """Retrieve activity timeline events for an idea."""
        with self.get_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM activity_logs WHERE idea_id = ? ORDER BY id ASC",
                (idea_id,),
            )
            rows = cursor.fetchall()
            events = []
            for r in rows:
                details = json.loads(r["details_json"]) if r["details_json"] else None
                events.append(
                    ActivityEvent(
                        timestamp=r["created_at"].split("T")[-1][:8] if "T" in r["created_at"] else r["created_at"],
                        event_type=r["event_type"],
                        status_icon=r["status_icon"],
                        message=r["message"],
                        details=details,
                    )
                )
            return events


# Global database manager singleton
db_manager = DatabaseManager()
