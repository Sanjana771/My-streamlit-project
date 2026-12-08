"""
Skill Taxonomy Module
Standardizes and normalizes technical skills based on ESCO and O*NET taxonomies.
Supports multi-branch engineering tracks (CSE AI&ML, CSE, ISE, ECE).
"""

from typing import Dict, List

# Canonical skill mapping: variant tokens/synonyms -> standard canonical name
SKILL_SYNONYMS: Dict[str, str] = {
    # Programming Languages
    "python": "Python",
    "python3": "Python",
    "py": "Python",
    "python programming": "Python",
    "java": "Java",
    "core java": "Java",
    "java 8": "Java",
    "advanced java": "Java",
    "c++": "C++",
    "cpp": "C++",
    "c": "C",
    "c programming": "C",
    "c#": "C#",
    "c sharp": "C#",
    "javascript": "JavaScript",
    "js": "JavaScript",
    "es6": "JavaScript",
    "typescript": "TypeScript",
    "ts": "TypeScript",
    "r": "R",
    "r programming": "R",
    "go": "Go",
    "golang": "Go",
    "rust": "Rust",
    "kotlin": "Kotlin",
    "scala": "Scala",
    "php": "PHP",
    "ruby": "Ruby",
    "dart": "Dart",
    "swift": "Swift",

    # AI, ML & Data Science
    "machine learning": "Machine Learning",
    "ml": "Machine Learning",
    "deep learning": "Deep Learning",
    "dl": "Deep Learning",
    "nlp": "Natural Language Processing",
    "natural language processing": "Natural Language Processing",
    "computer vision": "Computer Vision",
    "artificial intelligence": "Artificial Intelligence",
    "ai": "Artificial Intelligence",
    "scikit-learn": "Scikit-learn",
    "sklearn": "Scikit-learn",
    "tensorflow": "TensorFlow",
    "tf": "TensorFlow",
    "pytorch": "PyTorch",
    "torch": "PyTorch",
    "keras": "Keras",
    "pandas": "Pandas",
    "numpy": "NumPy",
    "scipy": "SciPy",
    "matplotlib": "Matplotlib",
    "seaborn": "Seaborn",
    "plotly": "Plotly",
    "opencv": "OpenCV",
    "cv2": "OpenCV",
    "xgboost": "XGBoost",
    "lightgbm": "LightGBM",
    "catboost": "CatBoost",
    "huggingface": "Hugging Face",
    "hugging face": "Hugging Face",
    "transformers": "Transformers",
    "llm": "Large Language Models",
    "llms": "Large Language Models",
    "large language models": "Large Language Models",
    "generative ai": "Generative AI",
    "genai": "Generative AI",
    "langchain": "LangChain",
    "spacy": "spaCy",
    "nltk": "NLTK",
    "vector databases": "Vector Databases",
    "rag": "Generative AI",

    # Data Engineering & Analytics
    "sql": "SQL",
    "mysql": "MySQL",
    "postgresql": "PostgreSQL",
    "postgres": "PostgreSQL",
    "plsql": "PL/SQL",
    "pl/sql": "PL/SQL",
    "sqlite": "SQLite",
    "mongodb": "MongoDB",
    "mongo": "MongoDB",
    "redis": "Redis",
    "cassandra": "Cassandra",
    "data analysis": "Data Analysis",
    "data analytics": "Data Analysis",
    "exploratory data analysis": "Data Analysis",
    "eda": "Data Analysis",
    "data visualization": "Data Visualization",
    "power bi": "Power BI",
    "powerbi": "Power BI",
    "tableau": "Tableau",
    "excel": "Microsoft Excel",
    "advanced excel": "Microsoft Excel",
    "ms excel": "Microsoft Excel",
    "spark": "Apache Spark",
    "apache spark": "Apache Spark",
    "pyspark": "PySpark",
    "hadoop": "Apache Hadoop",
    "apache hadoop": "Apache Hadoop",
    "kafka": "Apache Kafka",
    "apache kafka": "Apache Kafka",
    "etl": "ETL",
    "big data": "Big Data",
    "statistics": "Statistics",
    "statistical modeling": "Statistics",

    # Web & Full Stack Development
    "html": "HTML",
    "html5": "HTML",
    "css": "CSS",
    "css3": "CSS",
    "bootstrap": "Bootstrap",
    "tailwind": "Tailwind CSS",
    "tailwind css": "Tailwind CSS",
    "react": "React.js",
    "react.js": "React.js",
    "reactjs": "React.js",
    "redux": "Redux",
    "angular": "Angular",
    "angularjs": "Angular",
    "vue": "Vue.js",
    "vue.js": "Vue.js",
    "vuejs": "Vue.js",
    "node": "Node.js",
    "node.js": "Node.js",
    "nodejs": "Node.js",
    "express": "Express.js",
    "express.js": "Express.js",
    "django": "Django",
    "flask": "Flask",
    "fastapi": "FastAPI",
    "spring": "Spring Boot",
    "spring boot": "Spring Boot",
    "microservices": "Microservices",
    "rest api": "RESTful APIs",
    "rest apis": "RESTful APIs",
    "restful api": "RESTful APIs",
    "restful apis": "RESTful APIs",
    "graphql": "GraphQL",
    "streamlit": "Streamlit",

    # Cloud, DevOps & Cybersecurity
    "aws": "AWS",
    "amazon web services": "AWS",
    "azure": "Microsoft Azure",
    "microsoft azure": "Microsoft Azure",
    "gcp": "Google Cloud Platform",
    "google cloud": "Google Cloud Platform",
    "google cloud platform": "Google Cloud Platform",
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "k8s": "Kubernetes",
    "ci/cd": "CI/CD",
    "cicd": "CI/CD",
    "jenkins": "Jenkins",
    "git": "Git",
    "github": "GitHub",
    "gitlab": "GitLab",
    "linux": "Linux",
    "unix": "Linux",
    "bash": "Bash/Shell Scripting",
    "shell scripting": "Bash/Shell Scripting",
    "terraform": "Terraform",
    "ansible": "Ansible",
    "cybersecurity": "Cybersecurity",
    "network security": "Network Security",
    "penetration testing": "Penetration Testing",
    "ethical hacking": "Penetration Testing",
    "cryptography": "Cryptography",
    "owasp": "OWASP",

    # Core Computer Science
    "data structures": "Data Structures & Algorithms",
    "algorithms": "Data Structures & Algorithms",
    "dsa": "Data Structures & Algorithms",
    "data structures and algorithms": "Data Structures & Algorithms",
    "data structures & algorithms": "Data Structures & Algorithms",
    "oop": "Object-Oriented Programming",
    "oops": "Object-Oriented Programming",
    "object oriented programming": "Object-Oriented Programming",
    "object-oriented programming": "Object-Oriented Programming",
    "dbms": "DBMS",
    "database management": "DBMS",
    "database management systems": "DBMS",
    "operating systems": "Operating Systems",
    "computer networks": "Computer Networks",
    "networking": "Computer Networks",
    "system design": "System Design",
    "software engineering": "Software Engineering",
    "pytest": "Testing & QA",
    "unit testing": "Testing & QA",

    # ECE / Embedded / IoT (Multi-Branch Support)
    "embedded systems": "Embedded Systems",
    "embedded c": "Embedded Systems",
    "iot": "IoT",
    "internet of things": "IoT",
    "verilog": "Verilog",
    "vhdl": "VHDL",
    "vlsi": "VLSI",
    "matlab": "MATLAB",
    "simulink": "MATLAB",
    "arduino": "Arduino / Microcontrollers",
    "microcontrollers": "Arduino / Microcontrollers",
    "raspberry pi": "Raspberry Pi",
    "rtos": "RTOS",
    "signal processing": "Signal Processing",
    "pcb design": "PCB Design",
}

# Single-letter aliases that must match uppercase only to avoid false positives (e.g., "Grade C", "R&D")
CASE_SENSITIVE_ALIASES = {"c", "r"}

# Categorization of skills for visual radar charts and gap breakdown
SKILL_CATEGORIES: Dict[str, List[str]] = {
    "Programming Languages": [
        "Python", "Java", "C++", "C", "C#", "JavaScript", "TypeScript",
        "R", "Go", "Rust", "Kotlin", "Scala", "PHP", "Ruby", "Dart", "Swift"
    ],
    "AI & Machine Learning": [
        "Machine Learning", "Deep Learning", "Natural Language Processing",
        "Computer Vision", "Artificial Intelligence", "Scikit-learn",
        "TensorFlow", "PyTorch", "Keras", "Pandas", "NumPy", "SciPy",
        "OpenCV", "XGBoost", "LightGBM", "CatBoost", "Hugging Face",
        "Transformers", "Large Language Models", "Generative AI",
        "LangChain", "spaCy", "NLTK", "Vector Databases"
    ],
    "Data & Analytics": [
        "SQL", "MySQL", "PostgreSQL", "PL/SQL", "SQLite", "MongoDB", "Redis",
        "Cassandra", "Data Analysis", "Data Visualization", "Power BI",
        "Tableau", "Microsoft Excel", "Apache Spark", "PySpark",
        "Apache Hadoop", "Apache Kafka", "ETL", "Big Data", "Statistics",
        "Matplotlib", "Seaborn", "Plotly"
    ],
    "Web & Full Stack": [
        "HTML", "CSS", "Bootstrap", "Tailwind CSS", "React.js", "Redux", "Angular",
        "Vue.js", "Node.js", "Express.js", "Django", "Flask", "FastAPI",
        "Spring Boot", "Microservices", "RESTful APIs", "GraphQL", "Streamlit"
    ],
    "Cloud, DevOps & Security": [
        "AWS", "Microsoft Azure", "Google Cloud Platform", "Docker",
        "Kubernetes", "CI/CD", "Jenkins", "Git", "GitHub", "GitLab",
        "Linux", "Bash/Shell Scripting", "Terraform", "Ansible",
        "Cybersecurity", "Network Security", "Penetration Testing",
        "Cryptography", "OWASP"
    ],
    "Core CS & Embedded": [
        "Data Structures & Algorithms", "Object-Oriented Programming",
        "DBMS", "Operating Systems", "Computer Networks", "System Design",
        "Software Engineering", "Testing & QA",
        "Embedded Systems", "IoT", "Verilog", "VHDL", "VLSI", "MATLAB",
        "Arduino / Microcontrollers", "Raspberry Pi", "RTOS", "Signal Processing", "PCB Design"
    ]
}

# Branch options and role category mapping for multi-branch support
BRANCH_OPTIONS = [
    "All Branches",
    "CSE (AI & ML)",
    "CSE",
    "ISE",
    "ECE",
]

BRANCH_ROLE_CATEGORIES: Dict[str, List[str]] = {
    "All Branches": [
        "Machine Learning", "Data Science", "Data Analytics",
        "Software Engineering", "Web Development", "Cloud & DevOps",
        "Cybersecurity", "Embedded & IoT"
    ],
    "CSE (AI & ML)": ["Machine Learning", "Data Science", "Data Analytics", "Software Engineering"],
    "CSE": ["Software Engineering", "Web Development", "Cloud & DevOps", "Machine Learning", "Data Science"],
    "ISE": ["Software Engineering", "Web Development", "Cloud & DevOps", "Cybersecurity", "Data Analytics"],
    "ECE": ["Embedded & IoT", "Software Engineering", "Machine Learning"],
}


def standardize_skill(skill_raw: str) -> str:
    """Normalize a raw skill string to its canonical taxonomy name."""
    cleaned = skill_raw.strip().lower()
    return SKILL_SYNONYMS.get(cleaned, skill_raw.strip().title())


def get_skill_category(skill_canonical: str) -> str:
    """Return the primary category for a canonical skill."""
    for category, skills in SKILL_CATEGORIES.items():
        if skill_canonical in skills:
            return category
    return "Other Technical Skills"
