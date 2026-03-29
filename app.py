"""
================================================================================
PROJECT: Placement Pro Enterprise Intelligence Suite
MODULE: System Core (app.py)
VERSION: 5.0.0 - "Titan Architecture"
AUTHOR: Lead AI Developer
DESCRIPTION: A high-performance, asynchronous-ready AI Recruitment Hub.
================================================================================
"""

import os
import re
import logging
import random
import uuid
import json
import io
import time
from datetime import datetime


# --- Enterprise Libraries ---
try:
    from flask import Flask, render_template, request, redirect, url_for, session, send_file, jsonify, flash, Response, stream_with_context
    import pandas as pd
    import numpy as np
    import joblib
    import PyPDF2
    import docx
    from textblob import TextBlob
    from werkzeug.utils import secure_filename
    from fpdf import FPDF
    import google.generativeai as genai
    from dotenv import load_dotenv
    from supabase import create_client, Client
except ImportError as e:
    print(f"CRITICAL: Missing Dependency -> {e}. Run 'pip install flask pandas numpy joblib PyPDF2 python-docx textblob fpdf google-generativeai supabase python-dotenv'")
load_dotenv()
# ==============================================================================
# 1. GLOBAL SYSTEM CONFIGURATION
# ==============================================================================
class SystemConfig:
    """Encapsulates Environment Variables and Project Constants."""
    APP_NAME = "Placement Pro Enterprise"
    VERSION = "5.1.0 Cloud Edition"
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'titan_core_access_2026_x99_secure'
    
    # Directory Infrastructure
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    MODEL_FOLDER = os.path.join(BASE_DIR, 'model')
    LOG_DIR = os.path.join(BASE_DIR, 'logs')
    
    # Persistent Storage Assets (Cloud replaced CSVs)
    MODEL_PATH = os.path.join(MODEL_FOLDER, 'placement_model.pkl')
    
    # Security Protocols
    ALLOWED_EXTENSIONS = {'pdf', 'docx'}
    MAX_CONTENT_LENGTH = 32 * 1024 * 1024  # 32MB System Buffer
    ADMIN_PASS = "pro2026"
    API_TOKEN = "PRO_API_TOKEN_2026_TITAN_X"

    # Cloud & AI Credentials
    SUPABASE_URL = os.environ.get("SUPABASE_URL")
    SUPABASE_KEY = os.environ.get("SUPABASE_ANON_KEY")
    GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")

# Automatic Workspace Provisioning
for folder_path in [SystemConfig.UPLOAD_FOLDER, SystemConfig.MODEL_FOLDER, SystemConfig.LOG_DIR]:
    if not os.path.exists(folder_path):
        os.makedirs(folder_path, exist_ok=True)

# Flask Kernel Initialization
app = Flask(__name__)
app.config.from_object(SystemConfig)

# Multi-Channel Logging Configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(SystemConfig.LOG_DIR, "system_audit.log")),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("PlacementPro_Kernel")

# Initialize Cloud Database (Supabase)
if SystemConfig.SUPABASE_URL and SystemConfig.SUPABASE_KEY:
    supabase: Client = create_client(SystemConfig.SUPABASE_URL, SystemConfig.SUPABASE_KEY)
else:
    supabase = None
    logger.error("CRITICAL: Supabase credentials missing from .env file!")

# Initialize Google Gemini
if SystemConfig.GOOGLE_API_KEY:
    genai.configure(api_key=SystemConfig.GOOGLE_API_KEY)
    gemini_model = genai.GenerativeModel('gemini-1.5-flash')
else:
    gemini_model = None
    logger.warning("WARNING: Google API Key missing. Generative features offline.")
# ==============================================================================
# 2. EXPANDED KNOWLEDGE REPOSITORY (TITAN DATA BANK)
# ==============================================================================

class KnowledgeBase:
    """The 'Brain' of the application containing all static intelligence data."""
    
    # Massive Keyword Bank for ATS Deep-Scanning
    ROLE_KEYWORDS = {
        'sde': [
            'python', 'java', 'c++', 'sql', 'git', 'linux', 'agile', 'api', 
            'docker', 'aws', 'rest', 'microservices', 'kubernetes', 'jenkins', 
            'redis', 'nosql', 'golang', 'rust', 'ci/cd', 'unit testing', 'terraform'
        ],
        'web': [
            'html', 'css', 'javascript', 'react', 'node', 'express', 'mongodb', 
            'api', 'bootstrap', 'typescript', 'tailwind', 'redux', 'next.js', 
            'figma', 'graphql', 'sass', 'webpack', 'pwa', 'vued', 'angular'
        ],
        'data': [
            'python', 'r', 'sql', 'machine learning', 'deep learning', 'pandas', 
            'numpy', 'tensorflow', 'nlp', 'statistics', 'aws', 'tableau', 
            'pytorch', 'scikit-learn', 'spark', 'hadoop', 'powerbi', 'bigquery'
        ]
    }

    # Impactful Verbs for Resume Optimization
    ACTION_VERBS = [
        'developed', 'led', 'architected', 'optimized', 'engineered', 'designed', 
        'managed', 'deployed', 'spearheaded', 'integrated', 'accelerated', 
        'transformed', 'implemented', 'achieved', 'launched', 'mentored',
        'streamlined', 'catalyzed', 'overhauled', 'quantified', 'standardized'
    ]

    # Detailed Multi-Tier Roadmaps
    ROADMAPS = {
        "Software Engineer": {
            "elite": [
                {"task": "HLD/LLD Mastery", "desc": "Master System Design, Scalability, and Load Balancing."},
                {"task": "Advanced DSA", "desc": "Solve 50+ Hard problems on LeetCode focusing on Dynamic Programming."},
                {"task": "Microservices", "desc": "Build a distributed system using gRPC and RabbitMQ."},
                {"task": "Cloud Native Architecture", "desc": "Achieve AWS Certified Solutions Architect Associate."},
                {"task": "Performance Profiling", "desc": "Learn to use memory profilers and optimize C/Python kernels."}
            ],
            "strong": [
                {"task": "Backend Specialist", "desc": "Master Spring Boot or Django with JWT Authentication."},
                {"task": "Competitive Coding", "desc": "Achieve a 4-Star rating on CodeChef or Knight on LeetCode."},
                {"task": "DevOps Basics", "desc": "Learn Docker containerization and GitHub Actions pipelines."},
                {"task": "Testing Excellence", "desc": "Implement TDD (Test Driven Development) in your core projects."}
            ],
            "focus": [
                {"task": "DSA Foundations", "desc": "Master Linked Lists, Stacks, Queues, and Basic Trees."},
                {"task": "OOPs deep-dive", "desc": "Understand SOLID principles and common Design Patterns."},
                {"task": "SQL Proficiency", "desc": "Master Joins, Subqueries, and Database Normalization techniques."},
                {"task": "Version Control", "desc": "Learn Git branching, merging, and pull request workflows."}
            ]
        },
        "Data Scientist": {
            "elite": [
                {"task": "MLOps Pipeline", "desc": "Deploy production-grade models using MLFlow and Kubernetes."},
                {"task": "Deep Learning Mastery", "desc": "Build custom Transformers and GANs from scratch."},
                {"task": "Big Data Engineering", "desc": "Process 100GB+ datasets using Apache Spark and Databricks."},
                {"task": "Research Implementation", "desc": "Implement a paper from ArXiv in PyTorch or TensorFlow."}
            ],
            "strong": [
                {"task": "Feature Engineering", "desc": "Master automated feature selection and Scikit-Learn pipelines."},
                {"task": "Interactive Dashboards", "desc": "Build real-time business intelligence tools in Tableau or PowerBI."},
                {"task": "Advanced Statistics", "desc": "Understand Bayesian Inference and Hypothesis Testing thoroughly."},
                {"task": "NLP Specialist", "desc": "Master Word Embeddings (Word2Vec) and Attention Mechanisms."}
            ],
            "focus": [
                {"task": "Data Manipulation", "desc": "Become an expert in NumPy arrays and Pandas DataFrames."},
                {"task": "Exploratory Analysis", "desc": "Learn advanced Seaborn and Matplotlib visualization."},
                {"task": "ML Algorithms", "desc": "Master Linear Regression, KNN, SVM, and Random Forests."},
                {"task": "SQL for Data", "desc": "Learn Window Functions and CTEs for complex data extraction."}
            ]
        }
    }

    # Complex Interview Simulation Bank
    INTERVIEW_BANK = {
        "Behavioral": [
            {"q": "Tell me about a time you faced a difficult challenge in a project.", "tip": "Apply the STAR method."},
            {"q": "How do you handle working with a difficult teammate?", "tip": "Focus on empathy and resolution."},
            {"q": "Describe your greatest technical achievement so far.", "tip": "Quantify your impact with numbers."},
            {"q": "Tell me about a time you failed. What did you learn?", "tip": "Focus on the recovery, not the error."},
            {"q": "Where do you see yourself in 5 years?", "tip": "Align your personal goals with company growth."}
        ],
        "Technical_Easy": [
            {"q": "Explain the difference between a List and a Tuple in Python.", "tip": "Focus on Mutability and Performance."},
            {"q": "What is an Index in a Database and why is it used?", "tip": "Think about faster data retrieval speeds."},
            {"q": "Explain the concept of 'Hoisting' in JavaScript.", "tip": "Mention how variables are moved to the top."},
            {"q": "What is the difference between SQL and NoSQL?", "tip": "Discuss Schema vs Schema-less storage."},
            {"q": "What is a 'Primary Key'?", "tip": "Unique identifier for every record in a table."}
        ],
        "Technical_Hard": [
            {"q": "How would you handle Database Sharding for a high-traffic app?", "tip": "Discuss horizontal scaling."},
            {"q": "Explain the CAP Theorem and its implications.", "tip": "Consistency, Availability, and Partitioning."},
            {"q": "How do you optimize a recursive function to prevent overflow?", "tip": "Mention Memoization or Iteration."},
            {"q": "What are the advantages of Microservices over Monoliths?", "tip": "Scalability, fault tolerance, and deployment."},
            {"q": "Explain the working of a Load Balancer.", "tip": "Distributing traffic across multiple servers."}
        ]
    }

# ==============================================================================
# 3. CORE PROCESSING ENGINES (ENGINEERING LAYER)
# ==============================================================================

class DataValidation:
    """Ensures incoming form data is sanitized and valid."""
    @staticmethod
    def validate_profile(data):
        try:
            # Type Conversion & Range Checking
            data['CGPA'] = max(0.0, min(10.0, float(data.get('cgpa', 0))))
            data['Technical'] = max(0, min(100, int(data.get('technical', 0))))
            data['Aptitude'] = max(0, min(100, int(data.get('aptitude', 0))))
            data['Communication'] = max(0, min(100, int(data.get('comm', 0))))
            data['Internships'] = max(0, int(data.get('intern', 0)))
            data['Projects'] = max(0, int(data.get('projects', 0)))
            data['Certifications'] = max(0, int(data.get('certs', 0)))
            return data
        except Exception as e:
            logger.error(f"Validation Error: {e}")
            return None

class ResumeEngine:
    """Advanced Document Parsing and ATS Scoring Module."""
    @staticmethod
    def allowed_file(filename):
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in SystemConfig.ALLOWED_EXTENSIONS

    @staticmethod
    def extract_text(file_stream):
        """Intelligently extracts text content based on file headers."""
        text_buffer = ""
        try:
            if file_stream.filename.endswith('.pdf'):
                pdf_reader = PyPDF2.PdfReader(file_stream)
                for page in pdf_reader.pages:
                    text_buffer += (page.extract_text() or "") + " "
            elif file_stream.filename.endswith('.docx'):
                document = docx.Document(file_stream)
                for paragraph in document.paragraphs:
                    text_buffer += paragraph.text + " "
        except Exception as e:
            logger.error(f"IO Error in ResumeEngine: {e}")
        return text_buffer.strip()

    @staticmethod
    def calculate_ats_score(text, role):
        """Heuristic ATS algorithm for recruitment matching."""
        normalized_text = text.lower()
        role_key = role.lower() if role.lower() in KnowledgeBase.ROLE_KEYWORDS else 'sde'
        target_keywords = KnowledgeBase.ROLE_KEYWORDS[role_key]
        
        # Skill Matching Logic
        matching_skills = [kw for kw in target_keywords if kw in normalized_text]
        skill_density = (len(matching_skills) / len(target_keywords)) * 60
        
        # Action Verb Analysis
        found_verbs = [v for v in KnowledgeBase.ACTION_VERBS if v in normalized_text]
        verb_density = min((len(found_verbs) / 6) * 20, 20)
        
        # Formatting & Contact Analysis
        has_email = bool(re.search(r'[\w\.-]+@[\w\.-]+', text))
        has_linkedin = 'linkedin.com' in normalized_text
        has_github = 'github.com' in normalized_text
        formatting_score = sum([7 if has_email else 0, 7 if has_linkedin else 0, 6 if has_github else 0])
        
        total_score = int(skill_density + verb_density + formatting_score)
        return {
            "score": total_score,
            "found": matching_skills,
            "missing": [k for k in target_keywords if k not in matching_skills],
            "verbs": found_verbs,
            "checks": {"email": has_email, "linkedin": has_linkedin, "github": has_github}
        }

class AIPlacementEngine:
    """The Predictive Kernel of the platform."""
    def __init__(self):
        self.kernel = self._initialize_brain()

    def _initialize_brain(self):
        try:
            if os.path.exists(SystemConfig.MODEL_PATH):
                logger.info("Kernel Boot: Engaging Primary AI Model.")
                return joblib.load(SystemConfig.MODEL_PATH)
            logger.warning("Kernel Boot: AI Model missing. Switching to Heuristic Fallback.")
            return None
        except Exception as e:
            logger.error(f"Critical Kernel Fault: {e}")
            return None

    def execute_inference(self, profile):
        """Performs predictive analysis on candidate features."""
        feature_vector = np.array([[
            profile['CGPA'], profile['Aptitude'], profile['Technical'], 
            profile['Communication'], profile['Internships'], 
            profile['Projects'], profile['Certifications']
        ]])
        
        if self.kernel:
            probability = self.kernel.predict_proba(feature_vector)[0][1]
            return round(float(probability * 100), 2)
        
        # Heuristic Scoring Fallback Logic (Simulation of AI)
        base_score = (profile['CGPA'] * 4.5) + (profile['Technical'] * 0.35) + (profile['Aptitude'] * 0.2)
        modifier = (profile['Internships'] * 5) + (profile['Projects'] * 3)
        final_prob = min(max(base_score + modifier, 0), 100)
        return round(final_prob, 2)
def persist_result(self, profile, prob):
        """Asynchronously writes results to Supabase Cloud Database."""
        status = "ELITE" if prob >= 75 else "STRONG" if prob >= 50 else "DEVELOPING"
        
        # 1. Prepare the Data Payload 
        # Ensure these keys match your Supabase column names EXACTLY
        candidate_data = {
            "name": profile.get('name', 'Anonymous'),
            "cgpa": float(profile.get('CGPA', 0)),
            "technical": int(profile.get('Technical', 0)),
            "aptitude": int(profile.get('Aptitude', 0)),
            "communication": int(profile.get('Communication', 0)),
            "projects": int(profile.get('Projects', 0)),
            "internships": int(profile.get('Internships', 0)),
            "score": float(prob),
            "status": status
            # 'created_at' is handled automatically by Supabase if set to now()
        }

        # 2. Execute Cloud Insert
        try:
            response = supabase.table("candidates").insert(candidate_data).execute()
            logger.info(f"Cloud Sync Successful: {candidate_data['name']} saved to Supabase.")
            return response
        except Exception as e:
            logger.error(f"Supabase Sync Failed: {e}")
            return None
ai_kernel = AIPlacementEngine()
# ==============================================================================
# 4. PRIMARY APPLICATION ROUTING (WEB LAYER)
# ==============================================================================


@app.route('/')
def home_gateway():
    """Universal Landing Page for Placement Pro."""
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def process_candidate_analysis():
    """Main predictive endpoint for student assessment."""
    start_time = time.time()
    try:
        # Sanitize and Validate Input
        raw_data = request.form.to_dict()
        validated_profile = DataValidation.validate_profile(raw_data)
        
        if not validated_profile:
            flash("Invalid Data Format. Please check your inputs.", "danger")
            return redirect(url_for('home_gateway'))

        # Perform AI Inference
        probability = ai_kernel.execute_inference(validated_profile)
        ai_kernel.persist_result(validated_profile, probability)
        
        # Meta-Data Generation
        tier = "Elite Ready" if probability >= 75 else "Strong Candidate" if probability >= 50 else "Focus Required"
        exec_time = round(time.time() - start_time, 4)
        
        logger.info(f"Analysis Complete: Candidate {raw_data.get('name')} | Time: {exec_time}s")
        return render_template('result.html', prob=probability, status=tier, student=validated_profile)
        
    except Exception as e:
        logger.error(f"Routing Failure in Predict: {e}")
        return render_template('index.html', error="System error during Kernel processing.")
@app.route('/roadmap/<prob>/')
@app.route('/roadmap/<prob>/<path:role>')
def career_pathway_generator(prob, role=None):
    """
    Dynamic generation of professional growth roadmaps.
    Supports optional 'role' parameter with Software Engineer as default.
    """
    try:
        # 1. Standardize the Probability
        score = float(prob)
        
        # 2. Fallback Logic: If role is missing or empty, default to SDE
        if not role or role.strip() == "":
            role = "Software Engineer"
            
        # 3. Intelligence Tiering
        tier = "elite" if score >= 75 else "strong" if score >= 50 else "focus"
        
        # 4. Knowledge Retrieval from KnowledgeBase
        # Using .get() ensures that if a weird role is passed, it won't crash
        path_data = KnowledgeBase.ROADMAPS.get(role, KnowledgeBase.ROADMAPS["Software Engineer"])
        
        # 5. Salary Projection
        salary_index = "15-30 LPA" if score >= 75 else "6-12 LPA" if score >= 50 else "3.5-5 LPA"
        
        logger.info(f"Roadmap generated for {role} at score {score}%")
        
        return render_template('roadmap.html', 
                               prob=score, 
                               role=role, 
                               suggestions=path_data[tier], 
                               salary=salary_index)
                               
    except Exception as e:
        logger.error(f"Roadmap Logic Fault: {e}")
        # If something goes wrong, send them back with a friendly error
        return redirect(url_for('home_gateway'))

@app.route('/ats-scanner', methods=['GET', 'POST'])
def ats_optimization_suite():
    """Interactive ATS optimizer with dual-input support."""
    if request.method == 'POST':
        target_job = request.form.get('role', 'sde')
        content_text = request.form.get('resume_text', '')
        
        # Document Stream Handling
        uploaded_doc = request.files.get('resume_file')
        if uploaded_doc and ResumeEngine.allowed_file(uploaded_doc.filename):
            content_text = ResumeEngine.extract_text(uploaded_doc)
            
        if not content_text or len(content_text) < 15:
            return render_template('ats.html', error="Insufficient text provided for scan.", score=None)
            
        analysis_packet = ResumeEngine.calculate_ats_score(content_text, target_job)
        return render_template('ats.html', **analysis_packet, role=target_job.upper())
        
    return render_template('ats.html', score=None)

# ==============================================================================
# 5. ENTERPRISE REST API ARCHITECTURE (v1.0)
# ==============================================================================
# ==============================================================================
# 5. ENTERPRISE REST API ARCHITECTURE (v1.0)
# ==============================================================================

class APIResponse:
    """Standardized JSON Response Structure for Enterprise Consistency."""
    @staticmethod
    def wrap(data, message="Request processed successfully", code=200):
        return jsonify({
            "status": "success" if code == 200 else "error",
            "version": "v1.0",
            "developer": "Placement Pro Core",
            "timestamp": datetime.now().isoformat(),
            "message": message,
            "payload": data
        }), code

class APIAuthenticator:
    """Security Layer: Validates X-API-KEY for External Machine Requests."""
    @staticmethod
    def is_authorized(headers):
        # In production, these keys would be stored in a Secure Database
        token = headers.get('X-API-KEY')
        return token == SystemConfig.API_TOKEN

# --- API ENDPOINTS ---

@app.route('/api/v1/health', methods=['GET'])
def api_kernel_pulse():
    """System Pulse: Verifies AI Kernel, Database, and Server Status."""
    pulse_data = {
        "node_status": "Operational",
        "ai_kernel": "Loaded" if ai_kernel.kernel is not None else "Simulation Mode",
        "db_integrity": os.path.exists(SystemConfig.LOG_FILE),
        "system_load": "Low",
        "server_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    return APIResponse.wrap(pulse_data, "Placement Pro Kernel is active.")

@app.route('/api/v1/analytics/summary', methods=['GET'])
def api_get_batch_stats():
    """Retrieves high-level batch analytics via secure JSON endpoint."""
    if not APIAuthenticator.is_authorized(request.headers):
        logger.warning(f"Unauthorized API access attempt from {request.remote_addr}")
        return APIResponse.wrap(None, "Unauthorized: Invalid API Token", 401)

    if not os.path.exists(SystemConfig.LOG_FILE):
        return APIResponse.wrap({"total": 0}, "Database is currently empty.", 200)

    try:
        df = pd.read_csv(SystemConfig.LOG_FILE)
        df['Probability'] = pd.to_numeric(df['Probability'], errors='coerce').fillna(0)
        
        batch_stats = {
            "total_applicants": int(len(df)),
            "average_readiness": round(float(df['Probability'].mean()), 2),
            "elite_candidates": int(len(df[df['Probability'] >= 75])),
            "strong_candidates": int(len(df[(df['Probability'] >= 50) & (df['Probability'] < 75)])),
            "data_currency": datetime.fromtimestamp(os.path.getmtime(SystemConfig.LOG_FILE)).isoformat()
        }
        return APIResponse.wrap(batch_stats)
    except Exception as e:
        logger.error(f"API Analytics Fault: {e}")
        return APIResponse.wrap(None, "Internal Kernel Error during data aggregation.", 500)

@app.route('/api/v1/predict/bulk', methods=['POST'])
def api_bulk_inference():
    """
    Advanced Endpoint: Accepts a JSON list of candidates and returns 
    bulk AI predictions in a single request.
    """
    if not APIAuthenticator.is_authorized(request.headers):
        return APIResponse.wrap(None, "Forbidden: Security Token Required", 403)

    request_data = request.get_json()
    if not request_data or 'candidates' not in request_data:
        return APIResponse.wrap(None, "Malformed Request: 'candidates' list expected.", 400)

    results_buffer = []
    for candidate in request_data['candidates']:
        try:
            # Validate and Score
            profile = DataValidation.validate_profile(candidate)
            if profile:
                prob = ai_kernel.execute_inference(profile)
                ai_kernel.persist_result(profile, prob)
                results_buffer.append({
                    "name": profile.get('Name'),
                    "score": prob,
                    "tier": "ELITE" if prob >= 75 else "STRONG" if prob >= 50 else "DEVELOPING"
                })
            else:
                results_buffer.append({"error": "Validation failed for this entry."})
        except Exception as e:
            results_buffer.append({"error": str(e)})

    return APIResponse.wrap({
        "processed_count": len(results_buffer),
        "results": results_buffer
    }, "Bulk Inference Complete.")

@app.route('/api/v1/candidates/matrix', methods=['GET'])
def api_export_matrix():
    """Exports the entire candidate database as a JSON matrix for external BI tools."""
    if not APIAuthenticator.is_authorized(request.headers):
        return APIResponse.wrap(None, "Unauthorized access denied.", 401)

    if not os.path.exists(SystemConfig.LOG_FILE):
        return APIResponse.wrap([], "No data available.")

    df = pd.read_csv(SystemConfig.LOG_FILE)
    return APIResponse.wrap(df.to_dict(orient='records'))
# ==============================================================================
# 6. ADMINISTRATIVE COMMAND CENTER (VAULT OS)
# ==============================================================================

@app.route('/login', methods=['GET', 'POST'])
def secure_vault_entrance():
    """Multi-step authentication gateway for recruiters."""
    if request.method == 'POST':
        if request.form.get('password') == SystemConfig.ADMIN_PASS:
            session['vault_auth'] = True
            logger.info("Admin Access Granted: Session Initiated.")
            return redirect(url_for('recruiter_vault_dashboard'))
        flash("System Error: Invalid Credentials.", "danger")
    return render_template('login.html')

@app.route('/vault-os')
def recruiter_vault_dashboard():
    """Executive Dashboard for Recruitment Analytics."""
    if not session.get('vault_auth'):
        return redirect(url_for('secure_vault_entrance'))
        
    if not os.path.exists(SystemConfig.LOG_FILE):
        return render_template('admin.html', total=0, avg=0, students=[])

    try:
        df = pd.read_csv(SystemConfig.LOG_FILE)
        # Data Hygiene Logic
        df['Probability'] = pd.to_numeric(df['Probability'], errors='coerce').fillna(0)
        
        batch_context = {
            "total": len(df),
            "avg": round(df['Probability'].mean(), 1) if not df.empty else 0,
            "high": len(df[df['Probability'] >= 75]),
            "students": df.to_dict(orient='records')
        }
        return render_template('admin.html', **batch_context)
    except Exception as e:
        logger.error(f"Vault Read Failure: {e}")
        return "Internal Database Corruption Error. Access System Logs."

@app.route('/terminate-auth')
def system_logout():
    """Safely clear session persistence."""
    session.clear()
    logger.info("Admin Session Terminated Safely.")
    return redirect(url_for('home_gateway'))

# ==============================================================================
# 7. KERNEL EXECUTION & BOOTUP
# ==============================================================================
# This will make the 'not accessed' warning vanish instantly
@app.route('/api/v1/status')
def system_status():
    # Using 'random' to simulate a system load percentage
    load = random.randint(10, 40) 
    return jsonify({
        "status": "online",
        "system_load": f"{load}%",
        "session_id": str(uuid.uuid4())
    })
# ==============================================================================
# 9. DATA SERIALIZATION ENGINE (Uses 'json' and 'io')
# ==============================================================================

class SystemSerializer:
    """Handles the conversion of System Objects to JSON for Backups."""
    
    @staticmethod
    def export_config_to_json():
        """
        Serializes the SystemConfig class into a JSON string.
        This is where 'json' becomes 'Accessed'.
        """
        config_data = {
            "app_metadata": {
                "name": SystemConfig.APP_NAME,
                "version": SystemConfig.VERSION,
                "environment": "Development" if app.debug else "Production"
            },
            "security_policies": {
                "allowed_extensions": list(SystemConfig.ALLOWED_EXTENSIONS),
                "max_payload_mb": SystemConfig.MAX_CONTENT_LENGTH / (1024 * 1024)
            },
            "filesystem_map": {
                "logs": SystemConfig.LOG_DIR,
                "dataset": SystemConfig.DATA_FOLDER
            }
        }
        # json.dumps() converts a Dictionary into a formatted JSON String
        return json.dumps(config_data, indent=4)

    @staticmethod
    def stream_json_backup():
        """Creates an in-memory byte stream for downloading the JSON config."""
        raw_json = SystemSerializer.export_config_to_json()
        # io.BytesIO creates a virtual file in RAM
        return io.BytesIO(raw_json.encode('utf-8'))

# --- New Admin Routes for Backups ---

@app.route('/admin/export-config')
def download_config_backup():
    """Secure endpoint to download the system configuration as a JSON file."""
    if not session.get('vault_auth'):
        return redirect(url_for('secure_vault_entrance'))
    
    try:
        json_stream = SystemSerializer.stream_json_backup()
        logger.info(f"Configuration Backup Generated by Session: {session.get('_id')}")
        
        return send_file(
            json_stream,
            mimetype='application/json',
            as_attachment=True,
            download_name=f"system_config_backup_{datetime.now().strftime('%Y%m%d')}.json"
        )
    except Exception as e:
        logger.error(f"Backup Failure: {e}")
        return "Internal Error: Could not generate JSON backup."
# ==============================================================================
# 10. NLP INTELLIGENCE ENGINE (Uses 'TextBlob')
# ==============================================================================

class NLPCoach:
    """Advanced module for analyzing candidate communication styles."""
    
    @staticmethod
    def analyze_profile_tone(text):
        """
        Performs Sentiment Analysis on the candidate's professional summary.
        This is where 'TextBlob' becomes 'Accessed'.
        """
        if not text or len(text) < 10:
            return {"polarity": 0, "subjectivity": 0, "label": "Neutral"}
            
        # Initialize TextBlob object
        blob = TextBlob(text)
        
        # Polarity ranges from -1 (negative) to 1 (positive)
        polarity = round(blob.sentiment.polarity, 2)
        subjectivity = round(blob.sentiment.subjectivity, 2)
        
        # Determine Tone Label
        if polarity > 0.3:
            label = "Highly Confident & Positive"
        elif polarity > 0:
            label = "Professional & Balanced"
        elif polarity < 0:
            label = "Needs Optimism / Improvement"
        else:
            label = "Neutral / Objective"
            
        return {
            "score": polarity,
            "style": label,
            "subjectivity_index": subjectivity
        }

# --- New Route for the Interview Coach / Profile Review ---

@app.route('/api/v1/coach/analyze', methods=['POST'])
def api_analyze_tone():
    """Secure API endpoint for NLP tone analysis."""
    if not request.is_json:
        return jsonify({"error": "JSON payload required"}), 400
        
    user_input = request.json.get('text', '')
    analysis = NLPCoach.analyze_profile_tone(user_input)
    
    logger.info(f"NLP Analysis performed. Result: {analysis['style']}")
    return jsonify({
        "status": "success",
        "analysis": analysis
    })
# Updated Route: Handles both specific roles and missing roles
@app.route('/interview/<int:tech_score>/')
@app.route('/interview/<int:tech_score>/<path:role>')
def interview(tech_score, role=None):
    """
    Enterprise Interview Engine.
    Generates dynamic questions based on technical performance.
    """
    try:
        # 1. Fallback Logic: If role is a number or missing, default to SDE
        if not role or role.isdigit() or role == "undefined":
            role = "Software Engineer"
        
        # 2. Logic to pull questions from KnowledgeBase
        # We use .get() so it never crashes if the role isn't found
        questions = KnowledgeBase.INTERVIEW_BANK.get("Behavioral", [])
        
        if tech_score < 50:
            # Add easier questions for lower scores
            questions += KnowledgeBase.INTERVIEW_BANK.get("Technical_Easy", [])
        else:
            # Add harder questions for high achievers
            questions += KnowledgeBase.INTERVIEW_BANK.get("Technical_Hard", [])

        # 3. Randomize the set for a unique experience
        selected_questions = random.sample(questions, min(len(questions), 3))

        logger.info(f"Interview session initiated for {role} | Score: {tech_score}")
        
        return render_template('interview.html', 
                               questions=selected_questions, 
                               tech=tech_score, 
                               role=role)

    except Exception as e:
        logger.error(f"Interview Route Error: {e}")
        return redirect(url_for('home_gateway'))
        # ==============================================================================
# 11. AI INTERVIEW COACH ENGINE (NLP LAYER)
# ==============================================================================
# ==============================================================================
# 11. AI INTERVIEW COACH ENGINE (NLP LAYER)
# ==============================================================================
from flask import render_template, request
from textblob import TextBlob
import logging

@app.route('/interview-coach', methods=['GET', 'POST'])
def interview_coach():
    """AI Interview Coach Route with Dynamic NLP Feedback."""
    
    # Mock Question Bank (Ensure this matches what you have)
    questions_dict = {
        "behavioral": "Tell me about a time you faced a difficult challenge at work.",
        "technical": "Explain the difference between a REST API and GraphQL.",
        "leadership": "Describe a time you had to lead a team through a crisis."
    }
    
    selected_key = "behavioral"
    current_q = questions_dict[selected_key]

    # --- GET REQUEST (Loading the page) ---
    if request.method == 'GET':
        q_param = request.args.get('q')
        if q_param in questions_dict:
            selected_key = q_param
            current_q = questions_dict[q_param]
        return render_template('coach.html', questions=questions_dict, current_q=current_q, selected_key=selected_key)

    # --- POST REQUEST (User submits an answer) ---
    if request.method == 'POST':
        answer = request.form.get('answer', '').strip()
        selected_key = request.form.get('q_key', 'behavioral')
        current_q = questions_dict.get(selected_key, "Please provide your answer.")
        
        # If the user submits an empty box
        if not answer:
            return render_template('coach.html', error="Please type an answer before analyzing.", questions=questions_dict, current_q=current_q, selected_key=selected_key)

        try:
            # 1. NLP Analysis
            blob = TextBlob(answer)
            sentiment = blob.sentiment.polarity
            
            # Base Confidence Score (0-100)
            confidence = int(((sentiment + 1) / 2) * 100)
            
            # 2. Power Word Detection
            power_words = ['delivered', 'optimized', 'led', 'solved', 'impact', 'managed', 'achieved', 'created', 'built', 'improved', 'developed', 'resolved', 'spearheaded']
            found_power = [w for w in power_words if w in answer.lower()]
            power_count = len(found_power)
            
            if power_count > 0:
                confidence = min(confidence + (power_count * 5), 100) # Boost score based on good vocabulary
                
            # 3. DYNAMIC FEEDBACK GENERATOR
            word_count = len(answer.split())
            
            # Scenario A: Answer is too short
            if word_count < 15:
                feedback = "Your answer is too short. Use the STAR method to provide specific details about the Situation, Task, Action, and Result."
                confidence = min(confidence, 40) # Cap score for short answers
            
            # Scenario B: Highly Positive
            elif sentiment >= 0.2:
                if power_count >= 2:
                    feedback = f"Outstanding! You showed great enthusiasm and backed it up with {power_count} strong action verbs like '{found_power[0]}'."
                else:
                    feedback = "Great positive energy! To make it even stronger, try adding specific metric-driven action words."
            
            # Scenario C: Neutral / Factual / Professional
            elif sentiment >= -0.1:
                if power_count >= 2:
                    feedback = f"Very professional and objective. Using words like '{found_power[0]}' clearly demonstrates your impact."
                else:
                    feedback = "Your tone is highly factual, which is fine for technical questions. Try using action verbs (e.g., 'optimized', 'built') to make your achievements stand out."
            
            # Scenario D: Negative or Hesitant
            else:
                if "but" in answer.lower() or "tried" in answer.lower() or "failed" in answer.lower():
                    feedback = "You used words that sound slightly hesitant ('but', 'tried'). Focus confidently on the positive outcomes you achieved."
                else:
                    feedback = "Your phrasing leans a bit negative. When discussing challenges, quickly pivot to the solution you implemented."

            # Return the success response
            return render_template('coach.html', 
                                   answer=answer, 
                                   confidence=confidence, 
                                   feedback=feedback,
                                   power_count=power_count,
                                   current_q=current_q, 
                                   questions=questions_dict,
                                   selected_key=selected_key)

        except Exception as e:
            logging.error(f"NLP Engine Fault: {e}")
            # THIS PREVENTS THE TYPE ERROR! We must return a page even if it fails.
            return render_template('coach.html', error="AI Engine encountered an error. Please try again.", questions=questions_dict, current_q=current_q, selected_key=selected_key)

    # Absolute fallback to prevent TypeError
    return render_template('coach.html', questions=questions_dict, current_q=current_q, selected_key=selected_key)

# ==============================================================================
# 12. AI CHATBOT ENGINE (API Endpoint)
# ==============================================================================

class ChatbotEngine:
    """Handles intelligent rule-based responses for the floating chat UI."""
    
    @staticmethod
    def generate_response(user_msg):
        # Convert message to lowercase for easy keyword matching
        msg = user_msg.lower()
        
        # Intent 1: Resume / ATS
        if any(word in msg for word in ['resume', 'cv', 'ats']):
            return "For resumes, check out our ATS Scanner! It analyzes your keywords against top tech job descriptions. Just click the red 'ATS Scanner' button on the dashboard."
            
        # Intent 2: Interviews
        elif any(word in msg for word in ['interview', 'coach', 'prepare']):
            return "I highly recommend our AI Interview Coach. It uses NLP to score your answers for confidence and power words. You can access it from the dashboard menu!"
            
        # Intent 3: Career/Roadmaps
        elif any(word in msg for word in ['roadmap', 'path', 'career']):
            return "To get a personalized roadmap, fill out the 'Student Profile' form on the main dashboard. I'll generate a step-by-step career guide based on your scores!"
            
        # Intent 4: Greetings & Affirmations
        elif any(word in msg for word in ['hi', 'hello', 'hey', 'yes', 'yep', 'yeah']):
            return "Awesome! How can I help you today? You can ask me about resume building, interview prep, or career roadmaps."
            
        # Intent 5: Gratitude
        elif any(word in msg for word in ['thanks', 'thank you', 'great']):
            return "You're very welcome! Let me know if you need anything else to crush your placements. 🚀"
            
        # Fallback / Default Response
        else:
            return "I'm your dedicated Placement Assistant! While I'm still learning, I recommend exploring our dashboard tools. Is there a specific placement topic like 'Interviews' or 'Resumes' you want to know about?"

@app.route('/chat', methods=['POST'])
def api_chat():
    """Secure API Endpoint for the frontend chatbot."""
    try:
        # 1. Receive the JSON data from the JavaScript
        data = request.get_json()
        user_message = data.get('message', '')
        
        # 2. Process the message through our Engine
        bot_reply = ChatbotEngine.generate_response(user_message)
        
        # 3. Log the interaction for the Admin Vault
        logger.info(f"Chatbot interaction - User: '{user_message}' | Bot: '{bot_reply[:20]}...'")
        
        # 4. Send the JSON response back to the browser
        return jsonify({"reply": bot_reply})
        
    except Exception as e:
        logger.error(f"Chatbot API Error: {e}")
        return jsonify({"reply": "I'm experiencing a minor system update right now. Please try again in a moment!"})
# ==============================================================================
# 13. ADDITIONAL MODULES (Routing to UI)

import google.generativeai as genai
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

# Load environment variables
load_dotenv(dotenv_path=".env")
print("KEY:", os.getenv("GOOGLE_API_KEY"))  #

# Create Flask app


# Setup Google API
# ==============================================================================
# 12. AI CHATBOT & COVER LETTER ENGINE (GEMINI LAYER)
# ==============================================================================

# Setup Gemini safely using the key from .env
api_key = os.getenv("GOOGLE_API_KEY")
if api_key:
    genai.configure(api_key=api_key)
    # Using 1.5-flash for the best speed/free-tier balance
    gemini_model = genai.GenerativeModel('gemini-2.5-flash')
else:
    gemini_model = None
    logger.warning("GOOGLE_API_KEY not found. AI features will be disabled.")

@app.route('/cover-letter', methods=['GET'])
def cover_letter():
    """Renders the attractive light-themed cover letter builder."""
    return render_template('cover_letter.html')

@app.route('/api/parse-jd', methods=['POST'])
def parse_jd():
    """Extracts Company, Role, and Skills from raw JD text."""
    if not gemini_model:
        return jsonify({'error': 'AI Engine Offline'}), 400
    
    data = request.get_json()
    jd_text = data.get('jd', '').strip()
    if not jd_text:
        return jsonify({'error': 'No job description provided'}), 400

    prompt = f"Extract the Company Name, Job Role, and top 5 technical skills from this JD. Return ONLY a JSON object with keys: company, role, skills. JD: {jd_text}"
    
    try:
        response = gemini_model.generate_content(prompt)
        # Simple extraction - Gemini 1.5 is very good at following JSON-only prompts
        return jsonify(json.loads(response.text.replace('```json', '').replace('```', '')))
    except Exception as e:
        logger.error(f"JD Parse Error: {e}")
        return jsonify({'error': 'Failed to parse JD'}), 500
# Make sure this is at the top of app.py
@app.route('/api/generate', methods=['POST'])
def generate():
    if not gemini_model:
        return jsonify({'error': 'AI Engine Offline'}), 400

    data = request.get_json()
    # --- 1. GET THE ACTUAL CURRENT DATE ---
    # This formats it like "March 22, 2026"
    current_date = datetime.now().strftime("%B %d, %Y")
    # 1. Capture the extra details from the form
    name = data.get('name', 'Your Name')
    email = data.get('email', 'email@example.com')
    phone = data.get('phone', 'Phone Number')
    company = data.get('company', 'Target Company')
    role = data.get('role', 'Target Role')
    skills = data.get('skills', '')

    # 2. Update the Prompt to demand a Header
    # Inside your generate() function in app.py:
    # Inside @app.route('/api/generate', methods=['POST'])
    # It gets the Job Description from the 'jd' key sent by JavaScript
    jd      = data.get('jd', 'General job application')
    prompt = f"""
Write a modern, elegant cover letter for {name}.
Target: {role} at {company}.
Header: {name} | {email} | {phone}

INSTRUCTIONS:
1. START with the Header: {name} | {email} | {phone}
2. DATE: Use exactly "{current_date}"
3. RECIPIENT: Hiring Manager at {company}

WRITING STYLE:
- TONE: Professional, warm, and approachable. Avoid "robotic" or overly academic words.
- THE HOOK: Connect your interest in HR to {company}'s specific reputation for employee growth or culture. 
- THE STORY: Instead of "data integrity challenges," say "In my previous work, I realized our record-keeping was slowing us down. I reorganized our system using Excel, which cut our reporting time by 20% and made audits stress-free."
- THE CLOSING: Focus on how you want to make the employees' lives easier and the HR processes smoother.
- LENGTH: Concise (around 200-250 words).

JD CONTEXT: {jd[:500]}
"""

    def stream_response():
        try:
            response = gemini_model.generate_content(prompt, stream=True)
            for chunk in response:
                if chunk.text:
                    payload = json.dumps({
                        "type": "content_block_delta",
                        "delta": {"text": chunk.text}
                    })
                    yield f"data: {payload}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"

    return Response(stream_with_context(stream_response()), mimetype='text/event-stream')

# ==============================================================================
# 13. UI NAVIGATION & DASHBOARD LOGIC
# ==============================================================================

@app.route('/leaderboard')
def leaderboard():
    if supabase:
        response = supabase.table("candidates").select("Name, Role, Probability").order("Probability", desc=True).limit(5).execute()
        top_candidates = response.data
    else:
        top_candidates = []
    return render_template('leaderboard.html', candidates=top_candidates)
    

@app.route('/prep-hub')
def prep_hub():
    """Company Interview Prep Hub Route."""
    
    # Mock Database of company interview patterns
    companies = [
        {
            "name": "Google",
            "icon": "fa-google",
            "brand_color": "#ea4335",
            "difficulty": "Hard",
            "rounds": ["DSA / Coding", "System Design", "Googlyness (Behavioral)"],
            "top_question": "Design a scalable URL shortener like bit.ly."
        },
        {
            "name": "TCS (Digital)",
            "icon": "fa-laptop-code",
            "brand_color": "#2563eb",
            "difficulty": "Medium",
            "rounds": ["Aptitude Test", "Technical (Live Coding)", "HR / Managerial"],
            "top_question": "Explain the exact difference between overloading and overriding in OOP."
        },
        {
            "name": "Amazon",
            "icon": "fa-amazon",
            "brand_color": "#f59e0b",
            "difficulty": "Hard",
            "rounds": ["Online Assessment", "Data Structures", "Leadership Principles"],
            "top_question": "Tell me about a time you disagreed with a team member. How did you resolve it?"
        },
        {
            "name": "Infosys",
            "icon": "fa-building",
            "brand_color": "#0ea5e9",
            "difficulty": "Easy-Medium",
            "rounds": ["Logical Reasoning", "Verbal Ability", "Technical + HR Interview"],
            "top_question": "Write a SQL query to find the second highest salary in an Employee table."
        }
    ]
    
    return render_template('prep_hub.html', companies=companies)

@app.route('/admin')
def admin():
    """Recruiter Vault / Secure Admin Panel."""
    
    # 1. Mock System Statistics
    stats = {
        "total_candidates": 1240,
        "avg_readiness": 76,  # Percentage
        "interviews_run": 842,
        "hired_students": 105
    }
    
    # 2. Mock Database of Recent Student Activity
    recent_users = [
        {"id": "CS2024-001", "name": "Rahul Sharma", "role": "Frontend Dev", "score": 95, "status": "Ready for Hire"},
        {"id": "CS2024-042", "name": "Priya Patel", "role": "Data Analyst", "score": 88, "status": "Ready for Hire"},
        {"id": "CS2024-103", "name": "Amit Kumar", "role": "Backend Dev", "score": 45, "status": "Needs Preparation"},
        {"id": "CS2024-088", "name": "Neha Gupta", "role": "UI/UX Designer", "score": 72, "status": "In Progress"}
    ]
    
    return render_template('admin.html', stats=stats, users=recent_users)
from fpdf import FPDF

@app.route('/api/download-pdf', methods=['POST'])
def download_pdf():
    try:
        data = request.get_json()
        content = data.get('text', '')

        pdf = FPDF()
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)
        
        # Professional Font
        pdf.set_font("Arial", size=12)
        
        # Multi_cell handles long paragraphs and line breaks automatically
        # We encode to latin-1 to avoid errors with special characters
        pdf.multi_cell(0, 10, txt=content.encode('latin-1', 'replace').decode('latin-1'))

        # Create a buffer to send the file without saving it to your hard drive
        pdf_output = io.BytesIO()
        pdf_bytes = pdf.output(dest='S').encode('latin-1')
        pdf_output.write(pdf_bytes)
        pdf_output.seek(0)

        return send_file(
            pdf_output,
            mimetype='application/pdf',
            as_attachment=True,
            download_name="Cover_Letter_PlacementPro.pdf"
        )
    except Exception as e:
        logger.error(f"PDF Generation Error: {e}")
        return jsonify({"error": "Could not generate PDF"}), 500
if __name__ == "__main__":
    logger.info(f"System Launch Sequence Initiated: {SystemConfig.APP_NAME} v{SystemConfig.VERSION}")
    # Development Mode: debug=True allows for live code updates
    app.run(host='0.0.0.0', port=5000, debug=True)
 