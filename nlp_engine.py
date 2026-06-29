import re
import fitz  # PyMuPDF
import nltk
import numpy as np
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Ensure NLTK data is downloaded
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords', quiet=True)
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)

# Comprehensive Skill Bank grouped by categories
SKILL_BANK = {
    "Programming Languages": [
        "Python", "Java", "JavaScript", "C++", "C#", "C", "Ruby", "Go", "Golang", 
        "Rust", "PHP", "Swift", "TypeScript", "Scala", "HTML", "CSS", "SQL", "R", "Bash", "Shell"
    ],
    "Machine Learning & AI": [
        "Machine Learning", "Deep Learning", "Artificial Intelligence", "AI", "NLP", 
        "Natural Language Processing", "Computer Vision", "TensorFlow", "PyTorch", 
        "Keras", "Scikit-Learn", "Sklearn", "Pandas", "NumPy", "SciPy", "Hugging Face", 
        "LLM", "LLMs", "LangChain", "OpenCV", "Neural Networks", "Data Science", 
        "Predictive Modeling", "Supervised Learning", "Unsupervised Learning", "Reinforcement Learning"
    ],
    "Data & Databases": [
        "PostgreSQL", "MySQL", "MongoDB", "Redis", "SQLite", "Oracle", "SQL Server", 
        "Cassandra", "Apache Spark", "Spark", "Hadoop", "Data Engineering", "ETL", 
        "Data Warehousing", "Tableau", "PowerBI", "Data Visualization", "Elasticsearch"
    ],
    "Cloud & DevOps": [
        "AWS", "Amazon Web Services", "Azure", "GCP", "Google Cloud", "Docker", 
        "Kubernetes", "CI/CD", "Git", "GitHub", "Jenkins", "Terraform", "Ansible", 
        "Linux", "Unix", "Serverless", "Cloud Computing"
    ],
    "Web & Mobile": [
        "React", "React.js", "Angular", "Vue.js", "Vue", "Node.js", "Express", "Express.js", 
        "Flask", "Django", "FastAPI", "ASP.NET", "Spring Boot", "Spring", "Android", 
        "iOS", "Flutter", "React Native", "TailwindCSS", "Tailwind", "Bootstrap", "REST API", "GraphQL"
    ],
    "Soft Skills & Methodologies": [
        "Agile", "Scrum", "Kanban", "Project Management", "Product Management", 
        "Communication", "Leadership", "Problem Solving", "Teamwork", "Collaboration", 
        "Critical Thinking", "Time Management", "SDLC", "Software Development Life Cycle"
    ]
}

# Flatten skill list for general matching
ALL_SKILLS = [skill for sublist in SKILL_BANK.values() for skill in sublist]

class ResumeParser:
    """Handles text extraction from PDF and TXT resumes."""
    
    @staticmethod
    def extract_text_from_pdf(pdf_path):
        """Extracts plain text from a PDF file using PyMuPDF."""
        try:
            doc = fitz.open(pdf_path)
            text = ""
            for page in doc:
                text += page.get_text()
            return text
        except Exception as e:
            print(f"Error reading PDF {pdf_path}: {e}")
            return ""

    @staticmethod
    def extract_text(file_path):
        """Extracts text based on file extension."""
        if file_path.lower().endswith('.pdf'):
            return ResumeParser.extract_text_from_pdf(file_path)
        else:
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    return f.read()
            except Exception as e:
                print(f"Error reading text file {file_path}: {e}")
                return ""

class NLPEngine:
    """Contains text preprocessing, metadata extraction, and scoring algorithms."""
    
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        
    def clean_text(self, text):
        """Cleans text for vectorization: lowercase, remove punctuation, numbers, and stop words."""
        if not text:
            return ""
        # Lowercase
        text = text.lower()
        # Remove emails and URLs so they don't interfere with keywords
        text = re.sub(r'\S+@\S+', ' ', text)
        text = re.sub(r'http\S+|www\S+', ' ', text)
        # Keep alphabetic characters, spaces, and signs like ++, # for C++/C#
        text = re.sub(r'[^a-zA-Z\s+#]', ' ', text)
        # Tokenize
        tokens = word_tokenize(text)
        # Filter stop words
        cleaned_tokens = [w for w in tokens if w not in self.stop_words]
        return " ".join(cleaned_tokens)

    def extract_contact_info(self, text):
        """Extracts email, phone number, and links/websites from the raw text."""
        contact = {"email": "N/A", "phone": "N/A", "links": []}
        if not text:
            return contact
            
        # Email matching
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
        if email_match:
            contact["email"] = email_match.group(0)
            
        # Phone number matching (covers various formats like +1 234-567-8901, (123) 456 7890, etc.)
        phone_match = re.search(r'(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b', text)
        if phone_match:
            contact["phone"] = phone_match.group(0)
            
        # Links matching (LinkedIn, GitHub, Portfolios)
        links = re.findall(r'(?:https?://)?(?:www\.)?(?:linkedin\.com/in/|github\.com/)[\w\.-]+', text, re.IGNORECASE)
        contact["links"] = list(set(links))
        
        return contact

    def _compile_skill_regex(self, skill):
        """Helper to compile regex for a skill, respecting boundaries for C++, C#, etc."""
        escaped = re.escape(skill)
        # Handle word boundary prefix
        start_boundary = r'\b' if skill[0].isalnum() else r'(?:^|\s)'
        # Handle word boundary suffix (e.g. for C++, C#)
        if skill[-1].isalnum():
            end_boundary = r'\b'
        else:
            # Enforce space or boundary for special characters
            end_boundary = r'(?=\s|$|[,.;!\)])'
        return re.compile(rf"{start_boundary}{escaped}{end_boundary}", re.IGNORECASE)

    def extract_skills(self, text):
        """Extracts skills matching our comprehensive skill bank from the text."""
        matched_skills = []
        if not text:
            return matched_skills
            
        # Match each skill using compiled regex
        for skill in ALL_SKILLS:
            pattern = self._compile_skill_regex(skill)
            if pattern.search(text):
                # Standardize spelling (e.g., Golang -> Go)
                standardized = skill
                if skill.lower() in ["golang", "go"]:
                    standardized = "Go"
                elif skill.lower() in ["react.js", "react"]:
                    standardized = "React"
                elif skill.lower() in ["vue.js", "vue"]:
                    standardized = "Vue"
                elif skill.lower() in ["express.js", "express"]:
                    standardized = "Express"
                elif skill.lower() in ["sklearn", "scikit-learn"]:
                    standardized = "Scikit-Learn"
                elif skill.lower() in ["llm", "llms"]:
                    standardized = "LLMs"
                elif skill.lower() in ["aws", "amazon web services"]:
                    standardized = "AWS"
                elif skill.lower() in ["gcp", "google cloud"]:
                    standardized = "GCP"
                    
                if standardized not in matched_skills:
                    matched_skills.append(standardized)
                    
        return matched_skills

    def calculate_match_score(self, resume_text, job_desc_text, resume_skills, job_skills):
        """Calculates candidate matching metrics: TF-IDF similarity, skill match ratio, and composite score."""
        metrics = {
            "tfidf_similarity": 0.0,
            "skill_match_ratio": 0.0,
            "composite_score": 0.0,
            "match_category": "Low"
        }
        
        # 1. TF-IDF Cosine Similarity
        cleaned_resume = self.clean_text(resume_text)
        cleaned_job = self.clean_text(job_desc_text)
        
        if cleaned_resume and cleaned_job:
            try:
                vectorizer = TfidfVectorizer()
                tfidf_matrix = vectorizer.fit_transform([cleaned_job, cleaned_resume])
                sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
                metrics["tfidf_similarity"] = float(sim[0][0])
            except Exception as e:
                print(f"Error computing TF-IDF: {e}")
                metrics["tfidf_similarity"] = 0.0
                
        # 2. Skill Match Ratio
        if job_skills:
            matched_required = set(resume_skills).intersection(set(job_skills))
            metrics["skill_match_ratio"] = len(matched_required) / len(job_skills)
        else:
            # If no skills are extracted from the Job Description, fall back to TF-IDF similarity or matching against any skill
            metrics["skill_match_ratio"] = 1.0 if not job_skills else 0.0
            
        # 3. Composite Score
        # We weight Skill Match at 60% and TF-IDF Similarity at 40%
        # Skill Match directly reflects exact requirement fit, while TF-IDF captures context/experience depth
        if job_skills:
            metrics["composite_score"] = (0.6 * metrics["skill_match_ratio"]) + (0.4 * metrics["tfidf_similarity"])
        else:
            metrics["composite_score"] = metrics["tfidf_similarity"]
            
        # Standardize score to percentage 0-100
        metrics["composite_score"] = round(metrics["composite_score"] * 100, 1)
        metrics["tfidf_similarity"] = round(metrics["tfidf_similarity"] * 100, 1)
        metrics["skill_match_ratio"] = round(metrics["skill_match_ratio"] * 100, 1)
        
        # Match Category Thresholds
        if metrics["composite_score"] >= 70:
            metrics["match_category"] = "High"
        elif metrics["composite_score"] >= 40:
            metrics["match_category"] = "Medium"
        else:
            metrics["match_category"] = "Low"
            
        return metrics

    def analyze_gaps(self, resume_skills, job_skills):
        """Identifies skills required by the job but missing in the resume."""
        missing = [skill for skill in job_skills if skill not in resume_skills]
        matched = [skill for skill in job_skills if skill in resume_skills]
        return {
            "matched_skills": matched,
            "missing_skills": missing
        }

    def process_candidate(self, resume_path, job_desc_text, job_skills):
        """Parses a resume, extracts features, and calculates scores against a job description."""
        raw_text = ResumeParser.extract_text(resume_path)
        contact = self.extract_contact_info(raw_text)
        resume_skills = self.extract_skills(raw_text)
        
        # Calculate matching scores
        scores = self.calculate_match_score(raw_text, job_desc_text, resume_skills, job_skills)
        
        # Analyze skill gaps
        gaps = self.analyze_gaps(resume_skills, job_skills)
        
        # Extract candidate name (typically on the first 1-2 lines of text)
        name = "Unknown Candidate"
        lines = [line.strip() for line in raw_text.split('\n') if line.strip()]
        if lines:
            # Simple heuristic: clean names shouldn't be too long, shouldn't contain email/phone, etc.
            for line in lines[:3]:
                if len(line) < 40 and not any(char in line for char in ['@', ':', '/', '\\']) and not re.search(r'\d{4}', line):
                    name = line
                    break
        
        return {
            "name": name,
            "contact": contact,
            "skills": resume_skills,
            "scores": scores,
            "gaps": gaps,
            "raw_snippet": raw_text[:350] + "..." if len(raw_text) > 350 else raw_text
        }
