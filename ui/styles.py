"""CSS styles and aesthetic configurations for NoveltyScout Streamlit app."""

CUSTOM_CSS = """
<style>
/* Main typography and container spacing */
.main {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
}

/* Card container */
.scout-card {
    background-color: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 1.2rem;
    margin-bottom: 1rem;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}

/* Branch cards */
.branch-card-a {
    border-left: 4px solid #10b981;
    background-color: #f8fafc;
    border-radius: 8px;
    padding: 1.2rem;
    margin-bottom: 1rem;
}

.branch-card-b {
    border-left: 4px solid #3b82f6;
    background-color: #f8fafc;
    border-radius: 8px;
    padding: 1.2rem;
    margin-bottom: 1rem;
}

.branch-card-c {
    border-left: 4px solid #8b5cf6;
    background-color: #f8fafc;
    border-radius: 8px;
    padding: 1.2rem;
    margin-bottom: 1rem;
}

/* Badges */
.badge-supported {
    background-color: #d1fae5;
    color: #065f46;
    font-weight: 600;
    padding: 3px 8px;
    border-radius: 4px;
    font-size: 0.82rem;
}

.badge-contradicted {
    background-color: #fee2e2;
    color: #991b1b;
    font-weight: 600;
    padding: 3px 8px;
    border-radius: 4px;
    font-size: 0.82rem;
}

.badge-unverified {
    background-color: #fef3c7;
    color: #92400e;
    font-weight: 600;
    padding: 3px 8px;
    border-radius: 4px;
    font-size: 0.82rem;
}

/* Timeline Activity Item */
.activity-event {
    border-left: 2px solid #cbd5e1;
    padding-left: 12px;
    margin-bottom: 10px;
    font-size: 0.92rem;
}

.activity-timestamp {
    color: #64748b;
    font-size: 0.78rem;
    font-family: monospace;
}

/* Metric banner */
.metric-box {
    text-align: center;
    background-color: #f1f5f9;
    border-radius: 6px;
    padding: 10px;
}

.metric-number {
    font-size: 1.8rem;
    font-weight: 700;
    color: #0f172a;
}

.metric-label {
    font-size: 0.82rem;
    color: #475569;
    text-transform: uppercase;
}
</style>
"""
