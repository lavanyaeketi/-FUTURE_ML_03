import os
import fitz

# Define dataset directory paths
RESUMES_DIR = "sample_resumes"
JDS_DIR = "sample_job_descriptions"

# Define Resume Content
RESUMES = {
    "Alice_Smith_Data_Scientist": """Alice Smith
Email: alice.smith@email.com | Phone: 123-456-7890 | LinkedIn: linkedin.com/in/alicesmith
Seattle, WA | github.com/alicesmith-data

PROFESSIONAL SUMMARY
Senior Data Scientist with 6+ years of experience building scalable Machine Learning pipelines and AI-driven solutions. Proven expertise in Predictive Modeling, Deep Learning, and NLP. Skilled at transforming raw data into actionable business strategies.

TECHNICAL SKILLS
- Programming: Python, R, SQL, Bash
- ML/AI: Machine Learning, Deep Learning, TensorFlow, PyTorch, Scikit-Learn, Pandas, NumPy, SciPy, NLP
- Data & Cloud: PostgreSQL, Spark, AWS, Amazon Web Services, Tableau
- DevOps & Tools: Git, GitHub, Docker

PROFESSIONAL EXPERIENCE
Senior Data Scientist | CloudTech Solutions (2022 - Present)
- Developed and deployed a customer churn prediction model using Scikit-Learn and PyTorch, reducing churn by 18%.
- Built a custom NLP text summarization engine using Hugging Face Transformers deployed on AWS.
- Led a team of 3 junior data scientists to orchestrate data pipelines using Spark and SQL.

Data Scientist | Analytics Corp (2020 - 2022)
- Designed anomaly detection algorithms for financial transactions using unsupervised machine learning.
- Visualized complex model outputs using Tableau and presented findings to senior stakeholders.
- Optimized PostgreSQL queries, speeding up data extraction pipelines by 40%.

EDUCATION
- M.S. in Computer Science (Data Science specialization) | University of Washington
- B.S. in Statistics | Boston University
""",

    "Bob_Jones_Full_Stack_Developer": """Bob Jones
Email: bob.jones@devmail.net | Phone: 987-654-3210 | GitHub: github.com/bobjonesdev
Austin, TX | linkedin.com/in/bobjones

PROFESSIONAL SUMMARY
Dynamic Full Stack Developer with 4 years of experience building responsive web applications. Expert in Python backend development with Django and modern React frontends. Proficient in database optimization and cloud deployment.

TECHNICAL SKILLS
- Languages: Python, JavaScript, HTML, CSS, SQL, TypeScript
- Frameworks: Django, Flask, React, Node.js, Express
- Databases: PostgreSQL, MySQL, Redis, MongoDB
- DevOps/Tools: Docker, Git, AWS, REST API, Agile

PROFESSIONAL EXPERIENCE
Full Stack Engineer | WebCraft Tech (2022 - Present)
- Engineered responsive user interfaces using React and TypeScript, improving user engagement by 25%.
- Built secure, scalable REST APIs using Python and Django with PostgreSQL database backends.
- Containerized development and production environments using Docker, streamlining CI/CD pipelines.

Software Developer | AppStart Inc (2021 - 2022)
- Maintained web services using Flask and MongoDB.
- Implemented state management using Redux in React applications.
- Participated in weekly Scrum and Agile methodology ceremonies.

EDUCATION
- B.S. in Software Engineering | University of Texas at Austin
""",

    "Charlie_Brown_Frontend_Engineer": """Charlie Brown
Email: charlie.b@frontend.io | Phone: 555-019-2834 | Portfolio: charliecodes.dev
San Francisco, CA | github.com/charlie-frontend | linkedin.com/in/charliebrown

PROFESSIONAL SUMMARY
Creative Frontend Engineer with 3+ years of experience specializing in highly interactive, clean user interfaces. Deep expertise in JavaScript, React, and modern CSS frameworks like TailwindCSS.

TECHNICAL SKILLS
- Core Frontend: JavaScript, TypeScript, HTML, CSS, TailwindCSS, Bootstrap
- Libraries & Frameworks: React, React.js, Vue.js, Vue, Next.js
- Tools: Git, GitHub, REST API, GraphQL, Webpack, Figma

PROFESSIONAL EXPERIENCE
Frontend Developer | PixelPerfect Design (2023 - Present)
- Developed and launched 12 modern web interfaces using React.js and TailwindCSS.
- Translated design mockups from Figma into pixel-perfect, mobile-responsive HTML/CSS code.
- Integrated REST APIs and GraphQL endpoints for dynamic data fetching.

UI Engineer | InnovateWeb (2021 - 2023)
- Refactored legacy CSS codebases to modular TailwindCSS utility classes, cutting stylesheet sizes by 60%.
- Conducted usability testing and optimized frontend rendering performance, increasing Lighthouse scores by 20 points.

EDUCATION
- B.F.A. in Web Design & Interactive Media | Academy of Art University
""",

    "David_Miller_DevOps_Engineer": """David Miller
Email: david.miller@opscloud.org | Phone: 444-555-6666
Denver, CO | github.com/dmiller-ops | linkedin.com/in/davidmillerops

PROFESSIONAL SUMMARY
Senior DevOps and Cloud Infrastructure Engineer with 7 years of experience automating server deployments, managing Kubernetes clusters, and building robust CI/CD pipelines. Strong advocate for Infrastructure as Code (IaC).

TECHNICAL SKILLS
- Cloud: AWS, Google Cloud, GCP
- Containerization: Docker, Kubernetes
- IaC & Automation: Terraform, Ansible, Jenkins, CI/CD
- Systems: Linux, Unix, Bash, Python, Shell

PROFESSIONAL EXPERIENCE
Lead DevOps Engineer | ScaleOps Global (2022 - Present)
- Architected a multi-region AWS cloud infrastructure using Terraform, achieving 99.99% system availability.
- Standardized containerization across 15 microservices using Docker and orchestrated deployments on Kubernetes.
- Built automated CI/CD pipelines using Jenkins, reducing deployment cycles from 4 hours to 10 minutes.

Systems Administrator | CloudBase Corp (2019 - 2022)
- Managed Linux server clusters, performed OS hardening, and automated backups using Bash shell scripts.
- Implemented centralized logging and monitoring dashboards using Elasticsearch.

EDUCATION
- B.S. in Computer Engineering | Colorado State University
""",

    "Eva_Green_HR_Specialist": """Eva Green
Email: eva.green@hrpro.net | Phone: 222-333-4444
New York, NY | linkedin.com/in/evagreen-hr

PROFESSIONAL SUMMARY
Resourceful HR Specialist with 5 years of experience in recruitment, employee relations, and talent acquisition. Exceptional communicator with a focus on building inclusive team environments and efficient operations.

TECHNICAL SKILLS
- HR Domain: Talent Acquisition, Candidate Screening, Onboarding, Employee Relations, Benefits Administration
- Methodologies: Agile, Scrum, Kanban, Project Management
- General: Communication, Teamwork, Leadership, Conflict Resolution, Public Speaking

PROFESSIONAL EXPERIENCE
HR Generalist | PeopleFirst Inc (2022 - Present)
- Managed full-cycle recruitment pipelines, screening over 500 candidates yearly for engineering and product roles.
- Facilitated interactive onboarding programs for 100+ new hires, improving retention by 15%.
- Implemented Agile methodologies in HR project management, increasing team workflow efficiency.

HR Coordinator | TalentHub Corp (2021 - 2022)
- Coordinated interview schedules and conducted initial phone screenings.
- Maintained employee databases and handled employee inquiries regarding benefits.

EDUCATION
- B.A. in Human Resources Management | Rutgers University
""",

    "Frank_White_Backend_Developer": """Frank White
Email: frank.w@codehouse.dev | Phone: 777-888-9999
Chicago, IL | github.com/frankwhite-backend | linkedin.com/in/frankwhite

PROFESSIONAL SUMMARY
Solid Backend Engineer with 3 years of experience writing clean, maintainable server-side logic in Python. Experienced in designing relational databases and high-performance caching layers.

TECHNICAL SKILLS
- Backend: Python, Flask, Django
- Databases: PostgreSQL, SQLite, Redis, MySQL
- Development Tools: Git, GitHub, Linux, REST API
- Core Skills: Problem Solving, Teamwork, Critical Thinking, Software Development Life Cycle (SDLC)

PROFESSIONAL EXPERIENCE
Backend Developer | CoreSystems (2023 - Present)
- Developed and maintained microservices using Flask and PostgreSQL.
- Implemented Redis caching layers, reducing API response times by 35%.
- Collaborated in a team of 5 engineers using Git/GitHub workflow.

Junior Developer | ByteCode Ltd (2021 - 2023)
- Wrote unit tests and API documentation for Django backend web applications.
- Assisted in SQL database schema design and migrations.

EDUCATION
- B.S. in Computer Science | DePaul University
""",

    "Grace_Hopper_ML_Engineer": """Grace Hopper
Email: grace.h@airesearch.org | Phone: 888-777-6666
Boston, MA | github.com/ghopper-ml | linkedin.com/in/gracehopper-ai

PROFESSIONAL SUMMARY
Dedicated Machine Learning Engineer specializing in Computer Vision and Deep Learning. Experienced in building, training, and deploying neural network architectures for real-time video and image processing.

TECHNICAL SKILLS
- Programming: Python, C++, SQL
- Machine Learning & Deep Learning: TensorFlow, PyTorch, Keras, Scikit-Learn, NumPy, OpenCV, Computer Vision, Neural Networks
- Platforms & Deployment: AWS, Docker, Git, REST API

PROFESSIONAL EXPERIENCE
Machine Learning Engineer | VisionAI Labs (2022 - Present)
- Built a real-time object detection model using PyTorch and OpenCV, deployed in Docker containers on AWS.
- Trained deep convolutional neural networks (CNNs) in TensorFlow, improving classification accuracy by 12%.
- Optimized inference latency of deep learning models, enabling execution on edge devices.

Research Assistant | MIT CSAIL (2021 - 2022)
- Researched NLP transformers and predictive modeling for academic publications.
- Cleaned and preprocessed massive image datasets using NumPy and OpenCV.

EDUCATION
- M.S. in Artificial Intelligence | Massachusetts Institute of Technology
- B.S. in Computer Science | Harvard University
""",

    "Henry_Cavill_Product_Manager": """Henry Cavill
Email: henry.c@producthq.com | Phone: 333-444-5555
Los Angeles, CA | linkedin.com/in/henrycavillpm

PROFESSIONAL SUMMARY
Experienced Product Manager with 5+ years of driving user-centered software products from ideation to launch. Expert in Agile development methodologies, stakeholder management, and cross-functional leadership.

TECHNICAL SKILLS
- Methodologies: Agile, Scrum, Kanban, Software Development Life Cycle (SDLC)
- Product Skills: Product Management, Project Management, Roadmap Planning, Stakeholder Communication, User Research, Teamwork, Leadership

PROFESSIONAL EXPERIENCE
Product Manager | DevLaunch Studios (2022 - Present)
- Led a cross-functional team of 8 engineers and designers to launch a mobile SaaS app, reaching 50k users in 6 months.
- Defined product roadmaps and authored detailed user stories using Agile/Scrum processes.
- Facilitated daily Stand-ups, Sprint Planning, and Retrospectives as a certified Scrum Master.

Associate Product Manager | TechGrowth Inc (2020 - 2022)
- Managed the product backlog, prioritizing feature tickets based on customer feedback and business value.
- Conducted user research and telemetry analysis to identify friction in user conversion funnels.

EDUCATION
- B.S. in Business Administration (Management Information Systems) | USC
"""
}

# Define Job Descriptions Content
JOB_DESCRIPTIONS = {
    "data_scientist.txt": """Job Title: Senior Data Scientist
Company: Future Analytics
Location: Seattle, WA (Hybrid)

About the Role:
We are seeking an experienced Senior Data Scientist to join our ML research team. You will lead the development of our predictive modeling pipelines and spearhead NLP initiatives.

Key Responsibilities:
- Build, train, and evaluate machine learning and deep learning models to solve complex business problems.
- Preprocess unstructured text datasets and engineer NLP text classification features.
- Design data pipelines using SQL, Python (Pandas, NumPy, Scikit-Learn) and deploy models on AWS.
- Collaborate with engineering teams to containerize ML models.

Required Skills:
- Python
- SQL
- Machine Learning
- Deep Learning
- PyTorch
- Scikit-Learn
- Pandas
- NumPy
- NLP
- AWS
- Git
""",

    "web_developer.txt": """Job Title: Full Stack Python Developer
Company: WebSolutions LLC
Location: Austin, TX

About the Role:
We are looking for a skilled Full Stack Engineer to build and maintain modern web applications. The ideal candidate has strong server-side expertise in Python frameworks and is comfortable building frontends.

Key Responsibilities:
- Design database schemas and write optimized SQL queries in PostgreSQL.
- Develop clean, RESTful APIs in Python using Django or Flask.
- Build responsive and interactive UI components in React.
- Containerize applications using Docker and collaborate with DevOps using Git.
- Participate in Agile ceremonies (Scrum/Kanban).

Required Skills:
- Python
- Django
- React
- JavaScript
- PostgreSQL
- REST API
- Git
- Docker
- Agile
""",

    "frontend_engineer.txt": """Job Title: Frontend Web Engineer
Company: CreativeWebs
Location: San Francisco, CA

About the Role:
Join our creative team to craft beautiful, lightning-fast web interfaces. You will translate visual designs into production-ready web experiences.

Key Responsibilities:
- Implement highly interactive web applications using React.js.
- Write modern TypeScript and modular CSS styled with TailwindCSS.
- Integrate backend REST APIs and consume data dynamically.
- Optimize frontend components for maximum performance and responsiveness.

Required Skills:
- JavaScript
- TypeScript
- React
- HTML
- CSS
- TailwindCSS
- Git
- REST API
"""
}

def create_pdf(text, filename):
    """Creates a simple multi-line PDF from text using PyMuPDF (fitz) page writing capabilities."""
    doc = fitz.open()
    page = doc.new_page()
    
    # Simple line layout logic
    lines = text.split('\n')
    y = 50
    font_size = 10
    
    for line in lines:
        if not line.strip():
            y += font_size * 0.8
            continue
            
        # Standard headers styling
        is_header = False
        if line.isupper() and len(line) < 50:
            is_header = True
            
        # Draw text string
        # fitz allows writing simple text directly
        page.insert_text(
            fitz.Point(50, y), 
            line, 
            fontsize=12 if is_header else font_size, 
            fontname="hebo" if (is_header or "Email:" in line) else "helv"
        )
        
        y += 15 if is_header else 12
        
        # Create a new page if page overflows
        if y > 750:
            page = doc.new_page()
            y = 50
            
    doc.save(filename)
    doc.close()

def main():
    # Create directories if they do not exist
    os.makedirs(RESUMES_DIR, exist_ok=True)
    os.makedirs(JDS_DIR, exist_ok=True)
    
    print("Generating synthetic datasets...")
    
    # 1. Generate Resumes
    for name, content in RESUMES.items():
        # Save as text file
        txt_path = os.path.join(RESUMES_DIR, f"{name}.txt")
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(content)
            
        # Save as PDF file
        pdf_path = os.path.join(RESUMES_DIR, f"{name}.pdf")
        create_pdf(content, pdf_path)
        
        print(f"  Created: {name} (.txt & .pdf)")
        
    # 2. Generate Job Descriptions
    for name, content in JOB_DESCRIPTIONS.items():
        jd_path = os.path.join(JDS_DIR, name)
        with open(jd_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"  Created Job Description: {name}")
        
    print("\nDataset generation completed successfully!")
    print(f"Resumes saved to: ./{RESUMES_DIR}/")
    print(f"Job Descriptions saved to: ./{JDS_DIR}/")

if __name__ == "__main__":
    main()
