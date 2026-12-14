-- SQLite Database Schema for NoveltyScout

CREATE TABLE IF NOT EXISTS ideas (
    id TEXT PRIMARY KEY,
    version INTEGER NOT NULL DEFAULT 1,
    parent_idea_id TEXT,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    problem_statement TEXT,
    target_users TEXT,
    selected_branch_id TEXT,
    final_confidence REAL DEFAULT 0.0,
    final_report TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS user_profiles (
    idea_id TEXT PRIMARY KEY,
    skill_level TEXT,
    python_knowledge TEXT,
    aiml_knowledge TEXT,
    web_knowledge TEXT,
    available_time TEXT,
    budget TEXT,
    hardware TEXT,
    academic_constraints TEXT,
    preferred_technology TEXT,
    FOREIGN KEY (idea_id) REFERENCES ideas (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS claims (
    id TEXT PRIMARY KEY,
    idea_id TEXT NOT NULL,
    statement TEXT NOT NULL,
    status TEXT NOT NULL,
    confidence REAL DEFAULT 0.0,
    rationale TEXT,
    research_rounds INTEGER DEFAULT 0,
    FOREIGN KEY (idea_id) REFERENCES ideas (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS evidence (
    id TEXT PRIMARY KEY,
    idea_id TEXT NOT NULL,
    claim_id TEXT NOT NULL,
    source_url TEXT NOT NULL,
    source_title TEXT NOT NULL,
    source_type TEXT NOT NULL,
    retrieved_text TEXT NOT NULL,
    relevance_score REAL NOT NULL,
    credibility_score TEXT NOT NULL,
    evidence_status TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (idea_id) REFERENCES ideas (id) ON DELETE CASCADE,
    FOREIGN KEY (claim_id) REFERENCES claims (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS activity_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    idea_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    status_icon TEXT NOT NULL,
    message TEXT NOT NULL,
    details_json TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (idea_id) REFERENCES ideas (id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_ideas_parent ON ideas(parent_idea_id);
CREATE INDEX IF NOT EXISTS idx_claims_idea ON claims(idea_id);
CREATE INDEX IF NOT EXISTS idx_evidence_idea ON evidence(idea_id);
CREATE INDEX IF NOT EXISTS idx_evidence_claim ON evidence(claim_id);
CREATE INDEX IF NOT EXISTS idx_activity_idea ON activity_logs(idea_id);
