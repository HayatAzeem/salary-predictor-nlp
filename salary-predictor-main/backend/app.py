from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import pandas as pd
from langdetect import detect
from googletrans import Translator
import re

app = Flask(__name__)
CORS(app)

# Load your existing models
model = joblib.load("model/salary_model.pkl")
ohe = joblib.load("model/encoder.pkl")

# Initialize translator for NLP
translator = Translator()

# Database of job titles and their skills for NLP matching
job_skills_map = {
    "Software Engineer": ["python", "java", "javascript", "c++", "sql", "git", "software", "developer", "programming", "web", "app"],
    "Data Scientist": ["python", "r", "machine learning", "statistics", "sql", "pandas", "numpy", "data", "analysis", "ai", "artificial intelligence"],
    "Data Analyst": ["excel", "sql", "tableau", "analysis", "data", "visualization", "reporting"],
    "Marketing Manager": ["marketing", "strategy", "seo", "social media", "analytics", "campaign", "digital", "brand"],
    "Sales Manager": ["sales", "negotiation", "customer", "crm", "communication", "client", "business"],
    "Financial Analyst": ["finance", "excel", "accounting", "modeling", "analysis", "financial", "investment"],
    "DevOps Engineer": ["aws", "docker", "kubernetes", "jenkins", "linux", "ci/cd", "cloud", "deployment"],
    "Product Manager": ["product", "strategy", "management", "team", "development", "roadmap", "user"],
    "HR Manager": ["hr", "human resources", "recruitment", "training", "employee", "hiring"],
    "Business Analyst": ["business", "analysis", "requirements", "process", "documentation", "client"]
}

def analyze_job_description(description):
    """
    NLP function to:
    1. Detect if language is Indian regional language
    2. Translate to English
    3. Extract key skills
    4. Suggest best matching job title
    """
    try:
        # Step 1: Detect Language
        lang = detect(description)
        indian_languages = ['hi', 'ml', 'ta', 'te', 'kn', 'mr', 'bn', 'gu', 'pa', 'or', 'as']
        
        if lang not in indian_languages:
            return {"error": "Please enter text in an Indian regional language (e.g., Hindi, Malayalam, Tamil, etc.)"}

        # Step 2: Translate to English
        translated = translator.translate(description, src=lang, dest='en')
        english_text = translated.text

        # Step 3: Extract skills from translated text
        extracted_skills = []
        all_skills = set([skill for skills in job_skills_map.values() for skill in skills])
        
        for skill in all_skills:
            if re.search(r'\b' + re.escape(skill) + r'\b', english_text.lower()):
                extracted_skills.append(skill)

        # Step 4: Suggest Job Title based on skill matching
        job_scores = {}
        for job_title, skills in job_skills_map.items():
            # Score based on number of matching skills
            matching_skills = set(extracted_skills) & set(skills)
            job_scores[job_title] = len(matching_skills)

        # Get job title with highest score
        suggested_job = max(job_scores, key=job_scores.get) if job_scores and max(job_scores.values()) > 0 else "Professional"

        return {
            "detected_language": lang,
            "translated_text": english_text,
            "extracted_skills": extracted_skills,
            "suggested_job_title": suggested_job
        }

    except Exception as e:
        return {"error": f"An error occurred during processing: {str(e)}"}

# Your existing prediction route - FIXED VERSION WITH JOB MAPPING
@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json()
        print("Received data:", data)  # Debug line
        
        # Check if all required fields are present
        required_fields = ['experience', 'education_level', 'job_title', 'industry', 'location']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing field: {field}'}), 400
        
        # IMPROVED JOB TITLE MAPPING SYSTEM
        job_mapping = {
            # Engineering roles -> Engineer
            'software engineer': 'Engineer',
            'software developer': 'Engineer', 
            'web developer': 'Engineer',
            'frontend developer': 'Engineer',
            'backend developer': 'Engineer',
            'full stack developer': 'Engineer',
            'devops engineer': 'Engineer',
            'systems engineer': 'Engineer',
            'mobile developer': 'Engineer',
            'game developer': 'Engineer',
            
            # Data roles -> Scientist
            'data scientist': 'Scientist',
            'data analyst': 'Scientist',
            'machine learning engineer': 'Scientist',
            'ai engineer': 'Scientist',
            'business analyst': 'Scientist',
            'research scientist': 'Scientist',
            
            # Management roles -> Manager
            'manager': 'Manager',
            'marketing manager': 'Manager',
            'sales manager': 'Manager',
            'product manager': 'Manager',
            'project manager': 'Manager',
            'hr manager': 'Manager',
            'finance manager': 'Manager',
            'operations manager': 'Manager',
            'account manager': 'Manager',
            
            # Direct mappings (model knows these)
            'engineer': 'Engineer',
            'scientist': 'Scientist'
        }
        
        # Store original job title for response
        original_job = data['job_title']
        
        # Normalize and map job title
        user_job = data['job_title'].lower().strip()
        mapped_job = 'Engineer'  # Default fallback
        
        # Find the best matching job title
        for job_key, job_value in job_mapping.items():
            if job_key in user_job:
                mapped_job = job_value
                break
        
        # Update data with mapped job title
        data['job_title'] = mapped_job
        
        print(f"Job mapping: '{original_job}' -> '{mapped_job}'")
        
        # Convert to DataFrame
        df = pd.DataFrame([data])
        
        # One-hot encoding for categorical variables
        encoded = pd.DataFrame(
            ohe.transform(df[['education_level', 'job_title', 'industry', 'location']]),
            columns=ohe.get_feature_names_out()
        )
        
        # Combine with numerical features
        features = pd.concat([df[['experience']], encoded], axis=1)
        
        # Make prediction
        prediction = model.predict(features)[0]
        
        return jsonify({
            "predicted_salary": round(prediction, 2),
            "original_job_title": original_job,
            "mapped_job_title": mapped_job,
            "message": f"Note: '{original_job}' was mapped to '{mapped_job}' for model compatibility"
        })
    
    except Exception as e:
        print(f"Prediction error: {str(e)}")  # Debug line
        return jsonify({'error': f'Prediction failed: {str(e)}'}), 500

# NEW NLP Route for job description analysis
@app.route("/analyze_job_desc", methods=["POST"])
def analyze_job_desc():
    try:
        data = request.get_json()
        job_description = data.get('job_description', '').strip()
        
        if not job_description:
            return jsonify({'error': 'Job description is required.'})
        
        if len(job_description) < 10:
            return jsonify({'error': 'Please enter a longer description for better analysis.'})

        result = analyze_job_description(job_description)
        return jsonify(result)

    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'})

# Health check route
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Salary Prediction API with NLP is running!",
        "endpoints": {
            "predict": "/predict (POST)",
            "analyze_job_desc": "/analyze_job_desc (POST)"
        }
    })

if __name__ == "__main__":
    print("🚀 Salary Prediction API with NLP started!")
    print("📝 Available endpoints:")
    print("   POST /predict - Predict salary based on features")
    print("   POST /analyze_job_desc - Analyze job description in Indian languages")
    print("\n🎯 Test with these job titles:")
    print("   - Software Engineer, Data Scientist, Marketing Manager")
    print("   - Web Developer, Product Manager, Data Analyst")
    app.run(debug=True)