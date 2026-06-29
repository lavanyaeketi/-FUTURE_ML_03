import os
from flask import Flask, request, jsonify, render_template
from nlp_engine import NLPEngine, ResumeParser

app = Flask(__name__)

# Initialize NLP Engine
nlp_engine = NLPEngine()

# Ensure folders exist
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Supported file extensions
ALLOWED_EXTENSIONS = {'txt', 'pdf'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Renders the main dashboard page."""
    return render_template('index.html')

@app.route('/api/samples', methods=['GET'])
def get_samples():
    """Lists available sample job descriptions and resumes."""
    # Run the dataset generator if the folders are missing
    if not os.path.exists('sample_resumes') or not os.path.exists('sample_job_descriptions'):
        import subprocess
        try:
            subprocess.run(['python', 'dataset_generator.py'], check=True)
        except Exception as e:
            return jsonify({"error": f"Failed to generate datasets: {str(e)}"}), 500
            
    jds = []
    if os.path.exists('sample_job_descriptions'):
        jds = [f for f in os.listdir('sample_job_descriptions') if f.endswith('.txt')]
        
    resumes = []
    if os.path.exists('sample_resumes'):
        # Just return PDF version for premium feel
        resumes = [f for f in os.listdir('sample_resumes') if f.endswith('.pdf')]
        
    return jsonify({
        "job_descriptions": jds,
        "resumes": resumes
    })

@app.route('/api/load_sample_jd/<filename>', methods=['GET'])
def load_sample_jd(filename):
    """Loads a specific sample job description text."""
    path = os.path.join('sample_job_descriptions', filename)
    if os.path.exists(path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            return jsonify({"content": content})
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    return jsonify({"error": "File not found"}), 404

@app.route('/api/screen', methods=['POST'])
def screen_resumes():
    """Screens, scores, and ranks uploaded resumes against a job description."""
    # 1. Get job description
    job_desc = request.form.get('job_description', '').strip()
    if not job_desc:
        return jsonify({"error": "Job description is required"}), 400
        
    # Extract skills from job description
    job_skills = nlp_engine.extract_skills(job_desc)
    
    candidates = []
    
    # 2. Check if loading samples instead of file upload
    use_samples = request.form.get('use_samples', 'false').lower() == 'true'
    
    if use_samples:
        sample_dir = 'sample_resumes'
        if not os.path.exists(sample_dir):
            return jsonify({"error": "Sample resumes not found. Run dataset generator."}), 400
            
        sample_files = [f for f in os.listdir(sample_dir) if f.endswith('.pdf')]
        for filename in sample_files:
            file_path = os.path.join(sample_dir, filename)
            try:
                candidate_data = nlp_engine.process_candidate(file_path, job_desc, job_skills)
                candidate_data["filename"] = filename
                candidates.append(candidate_data)
            except Exception as e:
                print(f"Error processing sample {filename}: {e}")
    else:
        # Check files in request
        if 'resumes' not in request.files:
            return jsonify({"error": "No resumes uploaded"}), 400
            
        files = request.files.getlist('resumes')
        if not files or files[0].filename == '':
            return jsonify({"error": "No files selected"}), 400
            
        for file in files:
            if file and allowed_file(file.filename):
                filename = file.filename
                # Read bytes and process in memory to avoid writing files to disk
                file_bytes = file.read()
                
                try:
                    # Determine text extraction based on file type
                    if filename.lower().endswith('.pdf'):
                        # Process in-memory PDF
                        doc = fitz.open(stream=file_bytes, filetype="pdf")
                        raw_text = ""
                        for page in doc:
                            raw_text += page.get_text()
                        doc.close()
                    else:
                        # Process text file
                        raw_text = file_bytes.decode('utf-8', errors='ignore')
                        
                    # Process text with NLP
                    contact = nlp_engine.extract_contact_info(raw_text)
                    resume_skills = nlp_engine.extract_skills(raw_text)
                    scores = nlp_engine.calculate_match_score(raw_text, job_desc, resume_skills, job_skills)
                    gaps = nlp_engine.analyze_gaps(resume_skills, job_skills)
                    
                    # Extract name
                    name = filename.rsplit('.', 1)[0].replace('_', ' ')
                    lines = [line.strip() for line in raw_text.split('\n') if line.strip()]
                    if lines:
                        for line in lines[:3]:
                            if len(line) < 40 and not any(char in line for char in ['@', ':', '/', '\\']) and not re.search(r'\d{4}', line):
                                name = line
                                break
                                
                    candidates.append({
                        "name": name,
                        "filename": filename,
                        "contact": contact,
                        "skills": resume_skills,
                        "scores": scores,
                        "gaps": gaps,
                        "raw_snippet": raw_text[:350] + "..." if len(raw_text) > 350 else raw_text
                    })
                except Exception as e:
                    print(f"Error screening uploaded file {filename}: {e}")
                    # Include standard fallback
                    candidates.append({
                        "name": filename.rsplit('.', 1)[0],
                        "filename": filename,
                        "contact": {"email": "Error", "phone": "Error", "links": []},
                        "skills": [],
                        "scores": {"tfidf_similarity": 0.0, "skill_match_ratio": 0.0, "composite_score": 0.0, "match_category": "Error"},
                        "gaps": {"matched_skills": [], "missing_skills": []},
                        "raw_snippet": f"Error parsing file: {str(e)}"
                    })
                    
    # Sort candidates by composite score in descending order
    candidates.sort(key=lambda x: x["scores"]["composite_score"], reverse=True)
    
    # Structure response
    response_data = {
        "job_skills": job_skills,
        "candidate_count": len(candidates),
        "candidates": candidates
    }
    
    return jsonify(response_data)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
