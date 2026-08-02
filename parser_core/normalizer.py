"""
Resume Normalizer module.
Normalizes job titles, skills, dates, degrees, company names, locations, and removes duplicates.
"""

import re
from typing import Dict, Any, List, Optional
from loguru import logger


class ResumeNormalizer:
    """
    Standardizes extracted candidate data into canonical values.
    """

    TITLE_MAPPINGS = {
        r'\bpython developer\b': "Software Engineer",
        r'\bjava developer\b': "Software Engineer",
        r'\bfrontend developer\b': "Frontend Engineer",
        r'\bbackend developer\b': "Backend Engineer",
        r'\bfull stack developer\b': "Full Stack Engineer",
        r'\bdevops engineer\b': "DevOps Engineer",
        r'\bdata scientist\b': "Data Scientist",
        r'\bml engineer\b': "Machine Learning Engineer",
        r'\bsr\.\s*': "Senior ",
        r'\bjr\.\s*': "Junior ",
    }

    DEGREE_MAPPINGS = {
        r'\bb\.?\s*s\.?\b': "Bachelor of Science",
        r'\bb\.?\s*a\.?\b': "Bachelor of Arts",
        r'\bm\.?\s*s\.?\b': "Master of Science",
        r'\bm\.?\s*a\.?\b': "Master of Arts",
        r'\bph\.?\s*d\.?\b': "Doctor of Philosophy",
        r'\bbachelor of technology\b': "Bachelor of Technology",
        r'\bb\.?\s*tech\.?\b': "Bachelor of Technology",
    }

    def normalize(self, raw_extracted: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalizes full candidate extraction dictionary.
        """
        logger.info("Normalizing candidate extracted fields.")
        normalized = dict(raw_extracted)

        # Personal
        if "personal" in normalized:
            personal = normalized["personal"]
            personal["name"] = personal.get("name", "").strip().title()
            personal["email"] = personal.get("email", "").strip().lower()
            personal["phone"] = personal.get("phone", "").strip()

        # Skills normalization & deduplication
        if "skills" in normalized and isinstance(normalized["skills"], list):
            normalized["skills"] = self.normalize_skills(normalized["skills"])

        # Experience normalization
        if "experience" in normalized and isinstance(normalized["experience"], list):
            normalized["experience"] = self.normalize_experience(normalized["experience"])

        # Education normalization
        if "education" in normalized and isinstance(normalized["education"], list):
            normalized["education"] = self.normalize_education(normalized["education"])

        # Projects normalization
        if "projects" in normalized and isinstance(normalized["projects"], list):
            normalized["projects"] = self.normalize_projects(normalized["projects"])

        return normalized

    def normalize_job_title(self, title: str) -> str:
        """Standardizes job titles to canonical formats."""
        if not title:
            return "Software Engineer"
        
        normalized_title = title.strip()
        for pattern, replacement in self.TITLE_MAPPINGS.items():
            normalized_title = re.sub(pattern, replacement, normalized_title, flags=re.IGNORECASE)
            
        return normalized_title.strip().title()

    def normalize_degree(self, degree: str) -> str:
        """Standardizes academic degree names and strips leading bullets/pipes."""
        if not degree:
            return "Bachelor's Degree"
        
        normalized = re.sub(r'^[•\-\*\s]+', '', degree).strip()
        if "|" in normalized:
            normalized = normalized.split("|")[0].strip()
        normalized = normalized.rstrip(".:,;").strip()

        for pattern, replacement in self.DEGREE_MAPPINGS.items():
            if re.search(pattern, normalized, re.IGNORECASE):
                return replacement
                
        return normalized.title()

    def normalize_date_string(self, date_str: Optional[str]) -> Optional[str]:
        """Normalizes date string into YYYY-MM or YYYY format."""
        if not date_str:
            return None
        
        date_str_clean = date_str.strip()
        if date_str_clean.lower() in ("present", "current", "now", "today"):
            return "Present"
        
        # Match YYYY
        match_year = re.search(r'\b(19|20)\d{2}\b', date_str_clean)
        if not match_year:
            return None
        year = match_year.group(0)

        # Match Month (Jan, Feb, 01, 12, etc.)
        match_month = re.search(r'\b(0[1-9]|1[0-2]|Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\b', date_str_clean, re.IGNORECASE)
        
        if match_month:
            month_str = match_month.group(0)
            month_num = self._convert_month_to_num(month_str)
            return f"{year}-{month_num:02d}"
        
        return year

    def _convert_month_to_num(self, month_str: str) -> int:
        months = {
            "jan": 1, "january": 1, "feb": 2, "february": 2, "mar": 3, "march": 3,
            "apr": 4, "april": 4, "may": 5, "jun": 6, "june": 6, "jul": 7, "july": 7,
            "aug": 8, "august": 8, "sep": 9, "september": 9, "oct": 10, "october": 10,
            "nov": 11, "november": 11, "dec": 12, "december": 12
        }
        if month_str.isdigit():
            return int(month_str)
        return months.get(month_str.lower()[:3], 1)

    def normalize_skills(self, skills: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Deduplicates, cleans, and standardizes extracted skills."""
        seen = set()
        deduped = []

        TECH_CAPITALIZATION = {
            "sql": "SQL",
            "power bi": "Power BI",
            "python": "Python",
            "excel": "MS Excel",
            "ms excel": "MS Excel",
            "tableau": "Tableau",
            "dax": "DAX",
            "eda": "EDA (Exploratory Data Analysis)",
            "pandas": "Pandas",
            "numpy": "NumPy",
            "matplotlib": "Matplotlib",
            "seaborn": "Seaborn",
            "scikit-learn": "Scikit-Learn",
            "html": "HTML",
            "css": "CSS",
            "js": "JavaScript",
            "javascript": "JavaScript",
            "typescript": "TypeScript",
            "react": "React",
            "react.js": "React",
            "node.js": "Node.js",
            "aws": "AWS",
            "gcp": "GCP",
            "azure": "Azure",
            "docker": "Docker",
            "kubernetes": "Kubernetes",
            "git": "Git",
            "github": "GitHub",
            "rest api": "REST API",
            "graphql": "GraphQL",
            "postgres": "PostgreSQL",
            "postgresql": "PostgreSQL",
            "mongodb": "MongoDB",
            "machine learning": "Machine Learning",
            "deep learning": "Deep Learning",
            "nlp": "NLP",
            "cv": "Computer Vision",
            "power query": "Power Query",
            "jupyter notebook": "Jupyter Notebook",
            "scipy": "SciPy",
            "spark": "Apache Spark",
            "hadoop": "Hadoop",
        }

        NOISE_PREFIXES = (
            "and ", "or ", "with ", "for ", "in ", "the ", "including ", "using ", "such as ", "assisted in ", "supported "
        )

        IGNORED_SKILL_PHRASES = {
            "certifications", "education", "experience", "projects", "summary", "profile",
            "g-tech educations", "ibm skillsbuild", "accenture", "mentorow technologies pvt. ltd.",
            "entri elevate", "gla university", "university of calicut", "dtdc express limited",
            "sutherland global services", "present", "pursuing", "data science certification",
            "software fundamentals", "instructional practices", "business reporting"
        }

        for skill in skills:
            name = skill.get("name", "").strip()
            if not name:
                continue

            name = re.sub(r'^[•\-\*\s:\.,;]+|[•\-\*\s:\.,;]+$', '', name).strip()
            
            if "@" in name or "http" in name or name.endswith(":"):
                continue

            name = name.rstrip(".:,;").strip()

            lower_name = name.lower()
            for prefix in NOISE_PREFIXES:
                if lower_name.startswith(prefix):
                    name = name[len(prefix):].strip()
                    lower_name = name.lower()
                    break

            if not name or len(name) < 2 or len(name) > 40:
                continue

            if lower_name in IGNORED_SKILL_PHRASES:
                continue

            canonical_name = TECH_CAPITALIZATION.get(lower_name, name.title() if len(name) > 3 else name.upper())

            if canonical_name.lower() in seen:
                continue

            seen.add(canonical_name.lower())
            deduped.append({
                "name": canonical_name,
                "category": skill.get("category") or "Technical",
                "proficiency": skill.get("proficiency"),
                "years_experience": skill.get("years_experience"),
            })

        return deduped

    def normalize_experience(self, experiences: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Normalizes experience items."""
        normalized = []
        for exp in experiences:
            comp = exp.get("company", "").strip().title()
            title = self.normalize_job_title(exp.get("title", ""))
            start_date = self.normalize_date_string(exp.get("start_date"))
            end_date = self.normalize_date_string(exp.get("end_date"))
            is_current = (end_date == "Present") or exp.get("is_current", False)

            normalized.append({
                "company": comp or "Company",
                "title": title,
                "location": exp.get("location"),
                "start_date": start_date,
                "end_date": end_date,
                "is_current": is_current,
                "description": exp.get("description", ""),
                "bullet_points": exp.get("bullet_points", []),
                "skills_used": [s.title() for s in exp.get("skills_used", []) if s],
                "duration_months": exp.get("duration_months")
            })

        return normalized

    def normalize_education(self, education_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Normalizes education items."""
        normalized = []
        for edu in education_list:
            inst = edu.get("institution", "").strip().title()
            degree = self.normalize_degree(edu.get("degree", ""))
            start_date = self.normalize_date_string(edu.get("start_date"))
            end_date = self.normalize_date_string(edu.get("end_date"))

            normalized.append({
                "institution": inst or "University",
                "degree": degree,
                "field_of_study": edu.get("field_of_study", "").title() if edu.get("field_of_study") else None,
                "start_date": start_date,
                "end_date": end_date,
                "gpa": edu.get("gpa"),
                "location": edu.get("location"),
                "honors": edu.get("honors"),
            })

        return normalized

    def normalize_projects(self, projects: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Normalizes project items."""
        normalized = []
        for proj in projects:
            name = proj.get("name", "").strip().title()
            if not name:
                continue
            normalized.append({
                "name": name,
                "description": proj.get("description", ""),
                "technologies": [t.title() for t in proj.get("technologies", []) if t],
                "link": proj.get("link"),
                "start_date": self.normalize_date_string(proj.get("start_date")),
                "end_date": self.normalize_date_string(proj.get("end_date")),
                "highlights": proj.get("highlights", [])
            })
        return normalized
