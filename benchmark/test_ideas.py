"""Benchmark ideas dataset containing 25 diverse test concepts with known prior art."""

from typing import List, Dict, Any

BENCHMARK_IDEAS: List[Dict[str, Any]] = [
    {
        "id": "bench-01",
        "title": "Predict Student Dropout Using Attendance, CGPA and LMS Telemetry",
        "idea": "I want to build an AI system that predicts student dropout using attendance, CGPA and behavioral data.",
        "category": "Educational Data Mining",
        "expected_technologies": ["Python", "XGBoost", "PyTorch", "LMS API", "Streamlit"],
        "known_prior_art": [
            "https://doi.org/10.1016/j.compedu.2021.104250",
            "https://arxiv.org/abs/2301.04561",
            "https://github.com/edutech-ai/student-dropout-predictor",
        ],
    },
    {
        "id": "bench-02",
        "title": "Automated Plant Leaf Disease Detection via Mobile Vision",
        "idea": "A mobile application using Convolutional Neural Networks on smartphone cameras to detect crop foliar diseases and recommend treatments.",
        "category": "AgriTech & Computer Vision",
        "expected_technologies": ["TensorFlow Lite", "YOLOv8", "FastAPI", "React Native"],
        "known_prior_art": [
            "https://arxiv.org/abs/1911.07101",
            "https://github.com/spMohanty/PlantVillage-Dataset",
            "https://plantvillage.psu.edu/",
        ],
    },
    {
        "id": "bench-03",
        "title": "Smart Grid Energy Theft Detection via Smart Meter Time-Series",
        "idea": "Machine learning anomaly detection framework analyzing high-frequency electricity consumption readings to identify illegal tampering and bypass.",
        "category": "Smart Energy & IoT",
        "expected_technologies": ["Isolation Forest", "LSTM", "Apache Kafka", "InfluxDB"],
        "known_prior_art": [
            "https://doi.org/10.1109/TSG.2017.2764171",
            "https://github.com/henryRDlab/Electricity-Theft-Detection",
        ],
    },
    {
        "id": "bench-04",
        "title": "Early Sepsis Prediction in Intensive Care via Electronic Health Records",
        "idea": "Continuous real-time physiological risk monitoring using EHR vitals and lab results to alert ICU clinicians 4 hours prior to sepsis onset.",
        "category": "Healthcare & Clinical Informatics",
        "expected_technologies": ["MIMIC-IV", "XGBoost", "Temporal Convolutional Networks", "FHIR API"],
        "known_prior_art": [
            "https://physionet.org/content/challenge-2019/",
            "https://arxiv.org/abs/2007.03058",
        ],
    },
    {
        "id": "bench-05",
        "title": "Voice-Based Parkinson's Disease Early Screening",
        "idea": "Acoustic feature analysis of sustained vowel phonations to detect micro-tremors and vocal dysphonia indicative of early neurodegeneration.",
        "category": "Audio Signal Processing & Health",
        "expected_technologies": ["Librosa", "SVM", "Random Forest", "MFCC"],
        "known_prior_art": [
            "https://archive.ics.uci.edu/dataset/174/parkinsons",
            "https://arxiv.org/abs/2103.04874",
        ],
    },
    {
        "id": "bench-06",
        "title": "Fake Review and Astroturfing Detection on E-Commerce Platforms",
        "idea": "Semi-supervised Graph Neural Network combining text sentiment, reviewer purchase history, and IP clustering to flag coordinated fake reviews.",
        "category": "NLP & Trust Analytics",
        "expected_technologies": ["BERT", "PyTorch Geometric", "NetworkX", "Scikit-Learn"],
        "known_prior_art": [
            "https://arxiv.org/abs/2005.10150",
            "https://github.com/YingtongDou/Care-GNN",
        ],
    },
    {
        "id": "bench-07",
        "title": "Autonomous Drone Navigation in GPS-Denied Greenhouses",
        "idea": "Visual-Inertial Odometry and Monocular SLAM for autonomous indoor inspection of crop canopy growth without satellite signals.",
        "category": "Robotics & Spatial AI",
        "expected_technologies": ["ROS2", "ORB-SLAM3", "OpenCV", "PX4"],
        "known_prior_art": [
            "https://arxiv.org/abs/2007.11898",
            "https://github.com/UZ-SLAMLab/ORB_SLAM3",
        ],
    },
    {
        "id": "bench-08",
        "title": "Multilingual Hate Speech and Toxic Comment Moderation",
        "idea": "Cross-lingual transformer model with contrastive learning to identify code-mixed abusive comments across regional dialects in social media.",
        "category": "NLP & Content Moderation",
        "expected_technologies": ["mBERT", "XLM-RoBERTa", "Hugging Face", "PyTorch"],
        "known_prior_art": [
            "https://arxiv.org/abs/2004.06465",
            "https://github.com/unitaryai/detoxify",
        ],
    },
    {
        "id": "bench-09",
        "title": "Credit Card Fraud Detection on Imbalanced Streaming Transactions",
        "idea": "Cost-sensitive streaming ensemble with online SMOTE and drift detection to stop fraudulent financial card authorizations in milliseconds.",
        "category": "FinTech & Fraud Detection",
        "expected_technologies": ["River", "LightGBM", "Redis", "Kafka"],
        "known_prior_art": [
            "https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud",
            "https://arxiv.org/abs/2105.04112",
        ],
    },
    {
        "id": "bench-10",
        "title": "Traffic Congestion Forecasting Using Spatio-Temporal Graph Neural Networks",
        "idea": "Predicting metropolitan traffic bottle-necks 30 minutes in advance by modeling road network topology and inductive loop sensor velocity.",
        "category": "Smart Cities & Intelligent Transport",
        "expected_technologies": ["DCRNN", "STGCN", "PyTorch Geometric", "OpenStreetMap"],
        "known_prior_art": [
            "https://arxiv.org/abs/1707.01926",
            "https://github.com/liyaguang/DCRNN",
        ],
    },
    {
        "id": "bench-11",
        "title": "Automated Legal Contract Risk and Clause Extraction",
        "idea": "Fine-tuned domain LLM extracting indemnity clauses, termination liabilities, and governing law clauses from commercial vendor agreements.",
        "category": "LegalTech & Document AI",
        "expected_technologies": ["LegalBERT", "LangChain", "Vector DB", "FastAPI"],
        "known_prior_art": [
            "https://arxiv.org/abs/2010.02559",
            "https://github.com/TheAtticusProject/cuad",
        ],
    },
    {
        "id": "bench-12",
        "title": "Satellite Imagery Deforestation Alert System",
        "idea": "Semantic segmentation of Sentinel-2 multispectral satellite tiles to detect illegal logging clearings in protected national parks.",
        "category": "Remote Sensing & Climate Tech",
        "expected_technologies": ["U-Net", "Google Earth Engine", "Rasterio", "PyTorch"],
        "known_prior_art": [
            "https://globalforestwatch.org/",
            "https://arxiv.org/abs/1906.01255",
        ],
    },
    {
        "id": "bench-13",
        "title": "Personalized Diabetic Meal Recommendation via Blood Glucose Telemetry",
        "idea": "Reinforcement learning agent that optimizes dietary plans based on continuous glucose monitor readings and personal food log responses.",
        "category": "Digital Health & Nutrition",
        "expected_technologies": ["Contextual Bandits", "Flask", "Pandas", "Nightscout API"],
        "known_prior_art": [
            "https://doi.org/10.1038/s41746-020-0260-2",
        ],
    },
    {
        "id": "bench-14",
        "title": "Cybersecurity Phishing URL Detection via Lexical and DNS Graph Analysis",
        "idea": "Machine learning firewall analyzing domain age, homoglyph character substitutions, and DNS resolution graphs to block zero-day phishing sites.",
        "category": "Cybersecurity",
        "expected_technologies": ["Random Forest", "Whois API", "tldextract", "Scikit-Learn"],
        "known_prior_art": [
            "https://arxiv.org/abs/2009.11116",
            "https://github.com/phishbowl/phish-detection",
        ],
    },
    {
        "id": "bench-15",
        "title": "Sign Language to Spoken Text Translation Using Vision Hand Landmarks",
        "idea": "MediaPipe hand tracking combined with temporal GRU models to translate American Sign Language gestures into fluid synthesized audio.",
        "category": "Assistive Tech & Computer Vision",
        "expected_technologies": ["MediaPipe", "OpenCV", "TensorFlow", "gTTS"],
        "known_prior_art": [
            "https://arxiv.org/abs/2110.05877",
            "https://github.com/kinivi/hand-gesture-recognition-mediapipe",
        ],
    },
    {
        "id": "bench-16",
        "title": "Predictive Maintenance for Wind Turbine Gearbox Vibration",
        "idea": "Anomaly detection and Remaining Useful Life (RUL) estimation on high-frequency SCADA accelerometer data from offshore wind turbines.",
        "category": "Industrial AI & Renewable Energy",
        "expected_technologies": ["NASA C-MAPSS", "Autoencoders", "XGBoost", "SciPy"],
        "known_prior_art": [
            "https://doi.org/10.1016/j.renene.2020.08.064",
        ],
    },
    {
        "id": "bench-17",
        "title": "Automated Medical Prescription Handwriting Transcription",
        "idea": "Vision-Language OCR pipeline using TrOCR and medical terminology dictionaries to decipher illegible handwritten physician prescription notes.",
        "category": "Healthcare & OCR",
        "expected_technologies": ["TrOCR", "Hugging Face", "SymSpell", "PyMuPDF"],
        "known_prior_art": [
            "https://arxiv.org/abs/2109.10282",
            "https://github.com/microsoft/unilm/tree/master/trocr",
        ],
    },
    {
        "id": "bench-18",
        "title": "AI-Powered Microplastic Particle Identification in Water Samples",
        "idea": "Microscopic brightfield image classification using deep CNNs to quantify polymer types and concentration in wastewater effluent.",
        "category": "Environmental Science",
        "expected_technologies": ["ResNet50", "PyTorch", "OpenCV", "Streamlit"],
        "known_prior_art": [
            "https://doi.org/10.1021/acs.est.0c06874",
        ],
    },
    {
        "id": "bench-19",
        "title": "Multi-Agent Supply Chain Bullwhip Effect Mitigation",
        "idea": "Multi-agent reinforcement learning simulation optimizing inventory replenishment orders across retail, distributor, and factory tiers.",
        "category": "Logistics & MARL",
        "expected_technologies": ["Ray RLlib", "PettingZoo", "SimPy", "FastAPI"],
        "known_prior_art": [
            "https://arxiv.org/abs/2202.04652",
        ],
    },
    {
        "id": "bench-20",
        "title": "Zero-Shot Voice Cloning for Text-to-Speech Educational Avatars",
        "idea": "Diffusion-based few-shot speech synthesis from 3-second reference audio samples for hyper-realistic course lecture dubbing.",
        "category": "Audio AI & EdTech",
        "expected_technologies": ["Tortoise-TTS", "Bark", "PyTorch", "Gradio"],
        "known_prior_art": [
            "https://arxiv.org/abs/2301.02111",
            "https://github.com/neonbjb/tortoise-tts",
        ],
    },
    {
        "id": "bench-21",
        "title": "Real-Time Structural Health Monitoring for Concrete Bridges",
        "idea": "Wireless strain sensor vibration FFT analysis to identify micro-fractures in prestressed highway bridges before structural degradation.",
        "category": "Civil Engineering & IoT",
        "expected_technologies": ["SciPy FFT", "Random Forest", "MQTT", "Grafana"],
        "known_prior_art": [
            "https://doi.org/10.1016/j.engstruct.2019.109528",
        ],
    },
    {
        "id": "bench-22",
        "title": "Code Vulnerability and SQL Injection Detection via AST Graph Embedding",
        "idea": "Static code analysis converting Python/JavaScript source code into Abstract Syntax Trees and feeding Graph Neural Networks to pinpoint buffer overflows.",
        "category": "DevSecOps & Software Engineering",
        "expected_technologies": ["Tree-sitter", "CodeBERT", "PyTorch Geometric"],
        "known_prior_art": [
            "https://arxiv.org/abs/2002.08697",
            "https://github.com/vuln-detector/devign",
        ],
    },
    {
        "id": "bench-23",
        "title": "AI Soil Nutrient Optimization and Fertilizer Precision Dosing",
        "idea": "Predictive model combining NPK sensor readings, historical rainfall, and crop growth stages to calculate exact fertilizer dosages.",
        "category": "Smart Agriculture",
        "expected_technologies": ["XGBoost", "FastAPI", "Pandas", "IoT NodeMCU"],
        "known_prior_art": [
            "https://doi.org/10.1016/j.compag.2021.106297",
        ],
    },
    {
        "id": "bench-24",
        "title": "Autonomous Underwater Vehicle Fish Species Abundance Estimation",
        "idea": "Underwater object detection and multi-object tracking (DeepSORT) to survey coral reef biodiversity without human divers.",
        "category": "Marine Biology & CV",
        "expected_technologies": ["YOLOv8", "DeepSORT", "OpenCV", "PyTorch"],
        "known_prior_art": [
            "https://arxiv.org/abs/2004.04838",
            "https://github.com/mdeff/fma",
        ],
    },
    {
        "id": "bench-25",
        "title": "Solar Photovoltaic Panel Defect Detection via Drone Thermal Infrared",
        "idea": "YOLO convolutional detector scanning radiometric thermal infrared orthomosaics to identify hot-spots, bypass diode failures, and cracked PV cells.",
        "category": "CleanTech & Computer Vision",
        "expected_technologies": ["YOLOv8", "Thermal SDK", "OpenCV", "Flask"],
        "known_prior_art": [
            "https://doi.org/10.1016/j.solener.2020.06.012",
            "https://github.com/solar-ai/pv-defect-dataset",
        ],
    },
]
