# AuraScreen: Intelligent AI Candidate Screening System

AuraScreen is a modern, full-stack Machine Learning and Natural Language Processing (NLP) web application designed to automate candidate screening and scoring. The system extracts relevant skills and contact details from resumes, parses requirements from job descriptions, and calculates detailed candidate matching scores using TF-IDF Vectorization and skill coverage heuristics.

## Tech Stack & Architecture

*   **Front-end**: HTML5 (Semantic Structure), CSS3 (Modern dark-themed layout with Glassmorphism, animations, and CSS custom properties), JavaScript (Asynchronous API orchestration via Fetch), and **Chart.js** for real-time score visualization.
*   **Back-end**: Python, **Flask** framework for routing and JSON API endpoints.
*   **NLP & ML Pipeline**:
    *   **PyMuPDF (`fitz`)**: For fast, in-memory PDF resume text extraction.
    *   **NLTK**: Clean tokenization, lowering, and stop-word filtration.
    *   **scikit-learn**: TF-IDF Vectorizer and Cosine Similarity computations.
    *   **Regular Expressions (Regex)**: For extracting emails, phone numbers, and portfolio/social links (GitHub, LinkedIn).

---

## How It Works

1.  **Text Preprocessing**: Both the resume and the job description texts are normalized (lowercased, punctuation/symbols stripped, and standard English stop words removed).
2.  **Skill & Keyword Spotting**: A compiled regex engine scans candidate profiles against a curated bank of **100+ industry skills** grouped into categories (Languages, ML/AI, Databases, Cloud, Web, Methodologies) to avoid false positives (e.g. matching "Go" inside "Google").
3.  **Job Profile Requirement Heuristics**: Required skills are parsed dynamically from the Job Description.
4.  **Composite Scoring**:
    *   **Skill Match Ratio (60% Weight)**: Evaluates what fraction of required skills from the job description are present in the candidate's resume.
    *   **TF-IDF Cosine Similarity (40% Weight)**: Measures structural semantic similarity between the candidate's background and the job requirements.
    *   **Composite Formula**: `Match Score = (0.6 * SkillMatchRatio) + (0.4 * TfidfSimilarity)`
5.  **Gap Analysis**: Missing critical skills are highlighted as candidate gaps, helping recruiters identify areas needing training or checks.

---

## Installation & Setup

### Prerequisites
Make sure Python 3.10+ is installed on your system.

### 1. Clone or Move to Workspace
Open your terminal and navigate to the project root directory:
```bash
cd c:\Users\peketi\OneDrive\Desktop\task3
```

### 2. Install Dependencies
Install all required Python packages listed in `requirements.txt`:
```bash
pip install -r requirements.txt
```

### 3. Generate Test Dataset
Run the helper script to create the sample resumes (both PDF and Text formats) and job descriptions:
```bash
python dataset_generator.py
```
This generates:
*   `sample_resumes/`: Includes resumes for Alice Smith (Data Scientist), Bob Jones (Full Stack Developer), David Miller (DevOps), and others.
*   `sample_job_descriptions/`: Contains job requirements for Data Scientist, Web Developer, and Frontend roles.

---

## Running the Application

Start the Flask development server:
```bash
python app.py
```

Open your browser and navigate to:
```
http://127.0.0.1:5000/
```

### How to Test the Screening Dashboard:
1.  **Option A (One-Click Sample Mode)**:
    *   Select a profile from the **"Load Sample Job Profile"** dropdown (e.g., "Data Scientist"). The JD text will fill automatically.
    *   Click the **"Screen Sample Resumes"** button.
    *   The app will instantly process the generated PDFs and display candidate standings, average metrics, gap tables, and dynamic Chart.js visualizations.
2.  **Option B (Custom Upload Mode)**:
    *   Paste your own Job Description.
    *   Drag and drop or browse PDF/TXT resumes into the dropzone.
    *   Click **"Start Screening"**.
3.  Click the **View Details (Arrow Icon)** button on any table row to see full contact details, matched/missing skills, TF-IDF breakdowns, and a resume text preview snippet.
