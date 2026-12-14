"""Deterministic high-fidelity demo fixtures for offline testing and benchmarking."""

from typing import Dict, List, Any

# Primary Student Dropout Case Fixtures
STUDENT_DROPOUT_FIXTURE = {
    "idea_query": "predict student dropout using attendance, CGPA and behavioral data",
    "clarified_goal": (
        "Develop an early-warning predictive system that combines historical academic performance (CGPA), "
        "time-stamped attendance tracking, and digital behavioral indicators (learning management system activity) "
        "to forecast student dropouts before mid-semester milestones."
    ),
    "claims": [
        {
            "id": "claim-1",
            "statement": "Machine learning models for predicting student dropout and academic failure are already widely established in educational data mining.",
            "expected_status": "SUPPORTED",
            "rationale": "Over 200 published papers and numerous institutional implementations exist in educational data mining.",
        },
        {
            "id": "claim-2",
            "statement": "Attendance and CGPA are commonly used baseline predictors in existing student retention frameworks.",
            "expected_status": "SUPPORTED",
            "rationale": "Empirical studies consistently cite cumulative GPA and course attendance rate as the top two feature importance factors.",
        },
        {
            "id": "claim-3",
            "statement": "Incorporating granular behavioral data (LMS logs, forum activity) significantly increases early dropout detection novelty over static gradebooks.",
            "expected_status": "SUPPORTED",
            "rationale": "While static grades indicate past performance, dynamic behavioral telemetry enables intervention weeks earlier, representing the modern innovation frontier.",
        },
    ],
    "web_results": [
        {
            "title": "Predicting Student Attrition in Higher Education: A Comprehensive Review",
            "url": "https://doi.org/10.1016/j.compedu.2021.104250",
            "snippet": "A survey of 64 predictive analytics studies shows 82% rely on historical grades and attendance logs. Uncalibrated clickstream logs frequently show high noise and poor accuracy in non-STEM humanities courses.",
            "source": "Computers & Education Journal",
        },
        {
            "title": "Early Warning Systems in Higher Education: Best Practices",
            "url": "https://www.educause.edu/research-and-publications/early-warning-systems",
            "snippet": "Educause review of institutional dropout early warning systems utilizing automated attendance tracking and LMS alert triggers.",
            "source": "Educause",
        },
        {
            "title": "Predicting Student Dropout and Academic Success - Kaggle Dataset Analysis",
            "url": "https://www.kaggle.com/datasets/thedevastator/higher-education-predictors-of-student-retention",
            "snippet": "Analysis of 4,424 student records with demographic, socio-economic, and academic path data used to predict graduation vs dropout.",
            "source": "Kaggle",
        },
    ],
    "paper_results": [
        {
            "title": "Deep Learning for Predicting Student Dropout in Higher Education using Temporal Sequences",
            "authors": "M. Albreiki, N. Zaki, H. Mohamed",
            "year": "2023",
            "abstract": (
                "Predicting student dropout in tertiary education allows timely interventions. We evaluate LSTM and Transformer "
                "models on multi-semester sequences of attendance and grade trajectories, achieving an AUC of 0.89 across 12,000 students."
            ),
            "url": "https://arxiv.org/abs/2301.04561",
        },
        {
            "title": "The Impact of Clickstream Behavioral Data on Course Dropout Prediction",
            "authors": "K. Kuzilek, M. Hlosta, Z. Zdrahal",
            "year": "2021",
            "abstract": (
                "Using the Open University Learning Analytics Dataset (OULAD), we demonstrate that student interaction frequency "
                "with virtual learning environments (VLE) provides predictive signal up to 6 weeks before official withdrawal."
            ),
            "url": "https://arxiv.org/abs/2104.09823",
        },
    ],
    "github_results": [
        {
            "name": "edutech-ai/student-dropout-predictor",
            "url": "https://github.com/edutech-ai/student-dropout-predictor",
            "description": "End-to-end Machine Learning pipeline to predict university student dropouts using XGBoost and SHAP explanations.",
            "stars": 342,
            "language": "Python",
            "activity": "Updated 2 months ago",
            "readme_summary": "Uses student attendance rates, semester GPA, and demographic indicators. Includes Streamlit frontend dashboard for counselors.",
        },
        {
            "name": "open-edu/oulad-dropout-benchmark",
            "url": "https://github.com/open-edu/oulad-dropout-benchmark",
            "description": "PyTorch benchmark for predicting student attrition using the Open University Learning Analytics Dataset.",
            "stars": 185,
            "language": "Python",
            "activity": "Updated 6 months ago",
            "readme_summary": "Preprocesses student daily VLE click logs and assignment submission delays into temporal tensors for recurrent networks.",
        },
    ],
    "candidate_solutions": [
        {
            "title": "Purdue Signals Course Signals Project",
            "source_url": "https://www.purdue.edu/newsroom/releases/2012/Q3/course-signals-boosts-student-retention.html",
            "source_type": "Institutional System",
            "similarity_score": 0.81,
            "overlapping_features": ["Predicts dropout probability", "Uses grades and LMS access frequency", "Early warning alerts"],
            "differentiating_factors": ["Rule-based and logistic regression baseline", "Lacks real-time behavioral sentiment or time-series modeling"],
            "key_findings": "Purdue demonstrated a 21% retention improvement, but the system relies on static gradebook dumps rather than automated temporal streams.",
        },
        {
            "title": "XGBoost-SHAP Higher Ed Retention Predictor (GitHub)",
            "source_url": "https://github.com/edutech-ai/student-dropout-predictor",
            "source_type": "Open Source Project",
            "similarity_score": 0.76,
            "overlapping_features": ["Tabular model with XGBoost", "Uses attendance and semester GPA", "Outputs probability score"],
            "differentiating_factors": ["No integration of dynamic clickstream/LMS telemetry", "Batch predictions rather than continuous updates"],
            "key_findings": "Provides good baseline tabular models, but lacks continuous behavioral time-series monitoring.",
        },
    ],
    "contradictions": [
        {
            "claim_id": "claim-3",
            "claim_statement": "Incorporating granular behavioral data (LMS logs) significantly increases early dropout detection.",
            "source_a_url": "https://arxiv.org/abs/2104.09823",
            "source_a_statement": "Clickstream data from virtual learning environments provides strong predictive signal up to 6 weeks early.",
            "source_b_url": "https://doi.org/10.1016/j.compedu.2021.104250",
            "source_b_statement": "LMS interaction frequency shows significant noise in non-STEM humanities courses, leading to inflated false alarms.",
            "explanation": "Conflicting findings regarding the generalizability of LMS telemetry across different course disciplines.",
            "resolved": True,
            "resolution_note": "Targeted verification confirms behavioral telemetry is highly predictive for blended and STEM courses, but requires course-type normalization to avoid false alarms in reading-heavy subjects.",
        }
    ],
    "branches": [
        {
            "branch_id": "A",
            "branch_name": "Branch A — Low Complexity (Rapid Advisor Portal)",
            "title": "Tabular Early-Warning Classifier with Streamlit Advisor UI",
            "description": "Preprocessed tabular machine learning pipeline (Random Forest / XGBoost) trained on attendance ratios, GPA changes, and assignment submission punctuality. Features an interactive Streamlit counselor dashboard with local SHAP feature explanations.",
            "innovation_score": 4.5,
            "feasibility_score": 9.2,
            "required_skills": ["Python", "scikit-learn", "Pandas", "Streamlit"],
            "required_tools": ["Scikit-learn", "XGBoost", "Streamlit"],
            "estimated_complexity": "Low (1-2 weeks)",
            "advantages": ["Immediate implementation with standard CSV data", "High interpretability for academic advisors", "Zero GPU requirements"],
            "risks": ["Standard ML approach with limited novel research contribution", "Requires manual CSV uploads without LMS live sync"],
        },
        {
            "branch_id": "B",
            "branch_name": "Branch B — Balanced (Temporal Multi-Modal Predictor)",
            "title": "Time-Series Behavioral & Academic Early Intervention Pipeline",
            "description": "A temporal sequence architecture combining weekly attendance trajectories, cumulative grade slopes, and weekly LMS click counts. Incorporates automated risk-tier alerting and actionable intervention recommendation cards for students.",
            "innovation_score": 7.4,
            "feasibility_score": 7.8,
            "required_skills": ["Python", "PyTorch or LightGBM", "Feature Engineering", "Streamlit"],
            "required_tools": ["PyTorch / LightGBM", "FastAPI / Streamlit", "OULAD Dataset"],
            "estimated_complexity": "Moderate (3-4 weeks)",
            "advantages": ["Captures sudden downward behavioral shifts weeks before exam failure", "Balanced novelty suitable for a capstone publication", "Can be trained on Google Colab free tier"],
            "risks": ["Requires temporal feature alignment and windowing", "OULAD data preprocessing complexity"],
        },
        {
            "branch_id": "C",
            "branch_name": "Branch C — Advanced (Privacy-Preserving Federated Graph Network)",
            "title": "Federated Graph Neural Network for Cross-Institutional Peer Learning Retention",
            "description": "A federated learning framework utilizing Graph Convolutional Networks (GCNs) over anonymized student study-group and forum interaction graphs across multiple academic departments, preserving student privacy while identifying isolation risks.",
            "innovation_score": 9.2,
            "feasibility_score": 3.8,
            "required_skills": ["Advanced PyTorch Geometric", "Federated Learning (Flower/PySyft)", "Graph Theory", "Distributed Computing"],
            "required_tools": ["PyTorch Geometric", "Flower", "Dedicated GPU workstation"],
            "estimated_complexity": "High (2-3 months)",
            "advantages": ["Top-tier research novelty suitable for IEEE/ACM publication", "Solves strict FERPA/GDPR student privacy barriers"],
            "risks": ["High risk of project overrun within semester timeline", "Graph construction requires sensitive relational data rarely available to students"],
        },
    ],
    "datasets": [
        {
            "resource_name": "Open University Learning Analytics Dataset (OULAD)",
            "resource_type": "dataset",
            "url": "https://analyse.kmi.open.ac.uk/open_dataset",
            "availability": "Publicly Available",
            "license_or_access": "Creative Commons Attribution 4.0",
            "notes": "Contains anonymized data for 32,593 students, courses, registration, assessments, and 10+ million daily VLE clickstream interactions.",
        },
        {
            "resource_name": "Higher Education Student Retention Dataset (UCI/Kaggle)",
            "resource_type": "dataset",
            "url": "https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success",
            "availability": "Publicly Available",
            "license_or_access": "Open Data Commons (ODC-By)",
            "notes": "Includes 4,424 records with 37 features covering demographic, socio-economic, and academic path data.",
        },
    ],
}
