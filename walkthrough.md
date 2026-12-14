# Walkthrough: NoveltyScout — Evidence-Grounded Innovation Validation Agent

We have designed, built, and verified **NoveltyScout**, a production-grade, student-friendly Agentic AI system that validates innovation and enhances project ideas using empirical, tool-retrieved evidence.

---

## 1. Accomplishments & Architecture

Unlike fixed retrieval pipelines or standard chatbots, NoveltyScout implements a genuine, bounded agentic loop driven by autonomous tool selection, observation evaluation, query reformulation, and independent adversarial criticism.

### Project Layout
```
Agen_AI/
├── app.py                     # Interactive Streamlit Dashboard
├── requirements.txt           # Verified dependencies
├── .env.example               # Template environment variables
├── .gitignore                 # Standard Python/Windows gitignore
├── README.md                  # Comprehensive student-friendly documentation
│
├── config/
│   ├── __init__.py
│   └── settings.py            # Pydantic Settings & environment variables
│
├── models/
│   ├── __init__.py
│   ├── schemas.py             # Pydantic models (Claims, Evidence, Branches, etc.)
│   └── state.py               # AgentState tracking complete lifecycle
│
├── database/
│   ├── __init__.py
│   ├── schema.sql             # SQLite schema (ideas, claims, evidence, logs)
│   └── db.py                  # DatabaseManager CRUD repository
│
├── tools/
│   ├── __init__.py
│   ├── base.py                # BaseTool and ToolResult abstractions
│   ├── web_search.py          # Tavily API with DuckDuckGo fallback
│   ├── paper_search.py        # arXiv XML Atom API search (zero key needed)
│   ├── github_search.py       # GitHub REST API search (stars, repos, language)
│   ├── page_extractor.py      # BeautifulSoup clean readable text extractor
│   ├── similarity.py          # Deterministic TF-IDF Cosine Similarity service
│   ├── dataset_checker.py     # Hugging Face & Open Data availability checker
│   ├── user_profile.py        # SQLite User Profile constraint store
│   └── tool_registry.py       # Central tool registry and dispatcher
│
├── agents/
│   ├── __init__.py
│   ├── llm_client.py          # Google GenAI wrapper with error resilience & fallback
│   ├── prompts.py             # Orchestrator, Critic, & Task Prompts
│   ├── orchestrator.py        # Main Agentic Researcher (Decomposition, Actions, Gaps)
│   └── critic.py              # Independent Adversarial Critic (Audits Ledger & Penalties)
│
├── services/
│   ├── __init__.py
│   ├── research_service.py    # Bounded agent loop (rounds, budget, reformulations)
│   ├── evidence_service.py    # Credibility, Contradictions, Multi-factor Confidence
│   ├── feasibility_service.py # User constraints & dataset verification
│   ├── memory_service.py      # SQLite Multi-Version Idea Evolution (v1 -> v2)
│   └── report_service.py      # 25-section transparent report generator
│
├── ui/
│   ├── __init__.py
│   ├── styles.py              # Clean, professional CSS
│   └── components.py          # Reusable UI cards, tables, badges & activity stream
│
├── benchmark/
│   ├── __init__.py
│   ├── test_ideas.py          # 25 diverse real-world benchmark ideas
│   └── evaluator.py           # Scientific Ablation Runner (Mode 1 vs Mode 2 vs Mode 3)
│
├── tests/
│   ├── test_tools.py          # Unit tests for all tools
│   ├── test_evidence.py       # Evidence scoring & contradiction tests
│   ├── test_similarity.py     # Deterministic similarity tests
│   ├── test_agent_loop.py     # Bounded loop & self-correction tests
│   ├── test_critic.py         # Critic verification tests
│   ├── test_memory.py         # SQLite persistence & versioning tests
│   └── test_e2e.py            # End-to-end mocked lifecycle test
│
└── data/
    └── demo_fixtures.py       # Deterministic empirical fixtures for offline testing
```

---

## 2. Core Agentic Capabilities Demonstrated

1. **Autonomous Tool Selection**: The Orchestrator analyzes active observations and chooses dynamically between `paper_search`, `github_search`, `web_search`, and `page_extractor`.
2. **Dynamic Query Reformulation**: If prior search terms return weak evidence, the agent reformulates keywords autonomously.
3. **Bounded Self-Correction**:
   - Enforces a maximum of 3 research rounds per claim.
   - Enforces a global tool-call budget (default 15).
   - Filters duplicate search queries and visited URLs.
4. **Contradiction Detection**: Flags conflicting evidence across sources (e.g. generalizability of LMS telemetry across STEM vs reading-heavy humanities).
5. **Human-in-the-Loop**:
   - *Checkpoint 1*: User reviews and confirms/edits the Orchestrator's clarified goal interpretation.
   - *Checkpoint 2*: User reviews Improvement Branches (A: Low Complexity, B: Balanced, C: Advanced) and selects one branch.
6. **Independent Critic Verification**: Agent 2 (Adversarial Critic) cross-references claims against the evidence ledger, flags unsupported assertions, and enforces confidence downgrades.
7. **Empirical Multi-Factor Confidence**: Calculated via formula combining independent source count, credibility ratios, relevance, and lack of contradictions (bounded between $20\%$ and $92\%$; never claims $100\%$).
8. **Persistent Memory & Evolution**: SQLite stores all ideas, versions, claims, and evidence. Users can evolve Idea v1 into Idea v2 while preserving historical research.

---

## 3. Test Verification & Results

We ran the automated test suite using `pytest`:

```powershell
py -m pytest tests/ -v
```

### Result: 20 passed in 10.91s

```
tests/test_agent_loop.py::test_bounded_research_rounds PASSED            [  5%]
tests/test_agent_loop.py::test_global_tool_budget_decrement PASSED       [ 10%]
tests/test_agent_loop.py::test_duplicate_query_prevention PASSED         [ 15%]
tests/test_critic.py::test_critic_flags_unsupported_claims PASSED        [ 20%]
tests/test_e2e.py::test_student_dropout_e2e_lifecycle PASSED             [ 25%]
tests/test_evidence.py::test_credibility_assessment PASSED               [ 30%]
tests/test_evidence.py::test_contradiction_detection PASSED              [ 35%]
tests/test_evidence.py::test_multi_factor_confidence PASSED              [ 40%]
tests/test_memory.py::test_memory_persistence_and_reload PASSED          [ 45%]
tests/test_memory.py::test_version_branching PASSED                      [ 50%]
tests/test_similarity.py::test_similarity_identical_texts PASSED         [ 55%]
tests/test_similarity.py::test_similarity_unrelated_texts PASSED         [ 60%]
tests/test_similarity.py::test_similarity_empty_input PASSED             [ 65%]
tests/test_tools.py::test_tool_registry_registration PASSED              [ 70%]
tests/test_tools.py::test_web_search_empty_input PASSED                  [ 75%]
tests/test_tools.py::test_web_search_valid PASSED                        [ 80%]
tests/test_tools.py::test_paper_search_valid PASSED                      [ 85%]
tests/test_tools.py::test_github_search_valid PASSED                     [ 90%]
tests/test_tools.py::test_page_extractor_invalid_url PASSED              [ 95%]
tests/test_tools.py::test_dataset_checker PASSED                         [100%]

============================= 20 passed in 10.91s =============================
```

---

## 4. How to Launch and Test

To start the dashboard on Windows:
```powershell
streamlit run app.py
```

### Acceptance Test Case:
1. Load idea: *"I want to build an AI system that predicts student dropout using attendance, CGPA and behavioral data."*
2. Confirm Checkpoint 1.
3. Observe real-time Agent Activity stream: tool execution, observations, and contradiction detection.
4. Inspect Evidence Ledger with source URLs and credibility tags.
5. Select **Branch B (Balanced)** at Checkpoint 2.
6. Inspect the Feasibility report, Dataset availability check, Critic audit, and complete 25-section Final Report.
