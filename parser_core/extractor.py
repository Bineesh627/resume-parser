"""
Resume Extractor module.
Extracts personal info, experience, education, skills, projects, certifications, languages, and publications.
"""

import re
from typing import Dict, Any, List, Optional, Tuple
from loguru import logger


class ResumeExtractor:
    """
    Extracts core structured entities from resume text and markdown content using regex and section segmenters.
    """

    # Regex patterns for contact information
    EMAIL_PATTERN = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', re.IGNORECASE)
    PHONE_PATTERN = re.compile(r'(\+?\d{1,3}[-.\s]?)?(\(?\d{3}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}', re.IGNORECASE)
    LINKEDIN_PATTERN = re.compile(r'(?:https?://)?(?:www\.)?linkedin\.com/in/([a-zA-Z0-9_-]+)', re.IGNORECASE)
    GITHUB_PATTERN = re.compile(r'(?:https?://)?(?:www\.)?github\.com/([a-zA-Z0-9_-]+)', re.IGNORECASE)
    URL_PATTERN = re.compile(r'https?://[^\s<>"]+|www\.[^\s<>"]+', re.IGNORECASE)

    # Keywords for section segmentation
    SECTION_HEADERS = {
        "summary": ["summary", "profile", "about me", "objective", "executive summary", "overview", "professional summary"],
        "experience": ["experience", "work experience", "employment history", "work history", "career history", "professional experience", "employment", "work background"],
        "education": ["education", "academic background", "qualification", "qualifications", "academic history", "academic training", "education & training"],
        "skills": ["skills", "technical skills", "technologies", "core competencies", "tools", "expertise", "technical proficiencies", "areas of expertise"],
        "projects": ["projects", "personal projects", "academic projects", "key projects", "featured projects", "portfolio"],
        "certifications": ["certifications", "certificates", "credentials", "licenses", "courses", "certifications & licenses"],
        "languages": ["languages", "language proficiency", "spoken languages"],
        "publications": ["publications", "research papers", "patents", "talks", "presentations"],
    }

    def extract(self, text_or_markdown: str) -> Dict[str, Any]:
        """
        Extracts structured raw dictionary from text content.
        """
        logger.info("Extracting candidate information from parsed resume content.")
        lines = [line.strip() for line in text_or_markdown.splitlines() if line.strip()]
        full_text = "\n".join(lines)

        # Personal information extraction
        emails = self.EMAIL_PATTERN.findall(full_text)
        phone_matches = list(self.PHONE_PATTERN.finditer(full_text))
        linkedin_matches = self.LINKEDIN_PATTERN.findall(full_text)
        github_matches = self.GITHUB_PATTERN.findall(full_text)
        
        email = emails[0] if emails else ""
        phone = phone_matches[0].group(0).strip() if phone_matches else ""
        linkedin = f"https://linkedin.com/in/{linkedin_matches[0]}" if linkedin_matches else ""
        github = f"https://github.com/{github_matches[0]}" if github_matches else ""
        
        # Name heuristic extraction (first non-header line, social handles, or email prefix baseline)
        name = self._extract_candidate_name(lines, email, linkedin=linkedin, github=github)

        # Section segmentation
        sections = self._segment_sections(lines)

        # Content extraction by section (with full_text fallback if section empty)
        summary = self._extract_summary(sections.get("summary", []))
        skills_raw = self._extract_skills(sections.get("skills", []), full_text)
        education_raw = self._extract_education(sections.get("education", []))
        experience_raw = self._extract_experience(sections.get("experience", []) or lines)
        projects_raw = self._extract_projects(sections.get("projects", []))
        certifications_raw = self._extract_certifications(sections.get("certifications", []))
        languages_raw = self._extract_languages(sections.get("languages", []))
        publications_raw = self._extract_publications(sections.get("publications", []))

        return {
            "personal": {
                "name": name,
                "email": email,
                "phone": phone,
                "linkedin": linkedin,
                "github": github,
                "portfolio": "",
                "website": "",
            },
            "summary": summary,
            "skills": skills_raw,
            "education": education_raw,
            "experience": experience_raw,
            "projects": projects_raw,
            "certifications": certifications_raw,
            "languages": languages_raw,
            "publications": publications_raw,
        }

    def _clean_phone(self, phone_matches: List[Any]) -> str:
        """Standardize regex match tuples/strings to clean phone string."""
        if not phone_matches:
            return ""
        first = phone_matches[0]
        if isinstance(first, tuple):
            return "".join(first).strip()
        return str(first).strip()

    def _extract_candidate_name(self, lines: List[str], email: str, linkedin: str = "", github: str = "") -> str:
        """Extract candidate name using line heuristics and profile handles."""
        skip_keywords = ["resume", "curriculum", "page", "summary", "skills", "experience", "education", "projects", "certifications", "profile", "contact", "overview", "full-stack", "project", "phone", "email"]
        for line in lines[:15]:
            # Clean image tags like <!-- image --> or HTML comments
            clean_l = re.sub(r'<!--.*?-->', '', line).strip()
            if not clean_l:
                continue
            # Skip emails, URLs, section titles
            if "@" in clean_l or "http" in clean_l or any(k in clean_l.lower() for k in skip_keywords):
                continue
            clean_l = clean_l.strip("#*: ")
            if 1 <= len(clean_l.split()) <= 4 and re.match(r'^[A-Za-z\s.\'-]+$', clean_l):
                return clean_l.title()

        # Fallback to LinkedIn or GitHub profile handle if available
        for link in [linkedin, github]:
            if link:
                match = re.search(r'/(?:in/)?([a-zA-Z0-9_-]+)/?$', link)
                if match:
                    handle = match.group(1)
                    clean_handle = re.sub(r'[-_]', ' ', handle)
                    clean_handle = re.sub(r'([a-z])([A-Z])', r'\1 \2', clean_handle)
                    clean_handle = re.sub(r'\b(ai|dev|fullstack|profile)\b', '', clean_handle, flags=re.IGNORECASE).strip()
                    if len(clean_handle) >= 3 and re.match(r'^[A-Za-z\s.\'-]+$', clean_handle):
                        return clean_handle.title()

        if email:
            prefix = email.split("@")[0]
            prefix_no_digits = re.sub(r'\d+$', '', prefix)
            clean_name = re.sub(r'[^a-zA-Z]', ' ', prefix_no_digits).title().strip()
            if clean_name:
                return clean_name

        return "Candidate Name"

    def _segment_sections(self, lines: List[str]) -> Dict[str, List[str]]:
        """Segments lines into section buckets based on header keywords."""
        sections: Dict[str, List[str]] = {}
        current_section = "summary"
        sections[current_section] = []

        for line in lines:
            clean_l = re.sub(r'<!--.*?-->', '', line).strip()
            if not clean_l:
                continue

            normalized_line = re.sub(r'^[\s#*_:-]+', '', clean_l).lower().strip()
            matched_section = None
            
            for section_key, keywords in self.SECTION_HEADERS.items():
                if any(normalized_line == kw or normalized_line == f"{kw}s" or normalized_line.startswith(kw + ":") for kw in keywords):
                    matched_section = section_key
                    break

            if matched_section:
                current_section = matched_section
                if current_section not in sections:
                    sections[current_section] = []
            else:
                if current_section not in sections:
                    sections[current_section] = []
                sections[current_section].append(clean_l)

        return sections

    def _extract_summary(self, lines: List[str]) -> str:
        clean_lines = []
        skip_words = ["phone number", "email address", "linkedin:", "github:", "@", "http://", "https://"]
        for line in lines:
            line_str = line.strip()
            clean_l = re.sub(r'<!--.*?-->', '', line_str).strip()
            if not clean_l:
                continue
            if any(w in clean_l.lower() for w in skip_words) or clean_l.lower() in ("profile", "summary", "overview"):
                continue
            clean_lines.append(clean_l)

        return " ".join(clean_lines[:6]).strip()

    def _extract_skills(self, lines: List[str], full_text: str) -> List[Dict[str, Any]]:
        skills = []
        raw_text = " ".join(lines) if lines else full_text
        
        # Skill keyword match baseline list
        common_tech = [
            "Python", "Java", "C++", "JavaScript", "TypeScript", "React", "Node.js",
            "Flask", "Django", "FastAPI", "PostgreSQL", "MongoDB", "Docker", "Kubernetes",
            "AWS", "GCP", "Azure", "Git", "REST API", "GraphQL", "Machine Learning", "PyTorch", "TensorFlow"
        ]
        
        for tech in common_tech:
            if re.search(r'\b' + re.escape(tech) + r'\b', raw_text, re.IGNORECASE):
                skills.append({"name": tech, "category": "Technical", "proficiency": "Proficient", "years_experience": None})
                
        # Also include custom items from skill lines
        for line in lines:
            items = re.split(r'[,|•\n;]', line)
            for item in items:
                clean_item = item.strip()
                if clean_item and len(clean_item) < 30 and not any(s["name"].lower() == clean_item.lower() for s in skills):
                    skills.append({"name": clean_item, "category": "General", "proficiency": None, "years_experience": None})

        return skills

    def _extract_education(self, lines: List[str]) -> List[Dict[str, Any]]:
        education_list = []
        if not lines:
            return education_list

        for line in lines:
            clean_line = re.sub(r'^[•\-\*\s]+', '', line).strip()
            if not clean_line or clean_line.lower().startswith("education"):
                continue

            # Check for pipe-separated education formatting (Degree | Institution | Dates)
            parts = [p.strip() for p in clean_line.split("|") if p.strip()]
            if len(parts) >= 2:
                degree_part = parts[0]
                inst_part = parts[1]
                date_part = parts[2] if len(parts) > 2 else ""

                date_match = self.DATE_RANGE_PATTERN.search(date_part or clean_line)
                start_date_val = date_match.group(1) if date_match else None
                end_date_val = date_match.group(2) if date_match else (date_part if date_part else None)
                if end_date_val:
                    end_date_val = end_date_val.rstrip(".:,;").strip()

                education_list.append({
                    "institution": inst_part,
                    "degree": degree_part,
                    "field_of_study": "",
                    "start_date": start_date_val,
                    "end_date": end_date_val,
                    "gpa": None,
                    "location": None
                })
            elif any(deg in clean_line.lower() for deg in ["bachelor", "master", "degree", "bs", "ms", "phd", "b.s", "m.s", "bca", "mca", "b.tech", "m.tech"]):
                date_match = self.DATE_RANGE_PATTERN.search(clean_line)
                start_date = date_match.group(1) if date_match else None
                end_date = date_match.group(2) if date_match else None

                education_list.append({
                    "institution": "",
                    "degree": clean_line,
                    "field_of_study": "",
                    "start_date": start_date,
                    "end_date": end_date,
                    "gpa": None,
                    "location": None
                })

        return education_list

    DATE_RANGE_PATTERN = re.compile(
        r'((?:19|20)\d{2}(?:-[01]\d)?|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+(?:19|20)\d{2})\s*(?:-|to|–|—)\s*((?:19|20)\d{2}(?:-[01]\d)?|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+(?:19|20)\d{2}|Present|Current|Now)',
        re.IGNORECASE
    )

    def _extract_experience(self, lines: List[str]) -> List[Dict[str, Any]]:
        experience_list = []
        if not lines:
            return experience_list

        current_exp = None

        for line in lines:
            clean_line = line.strip()
            if not clean_line:
                continue

            date_match = self.DATE_RANGE_PATTERN.search(clean_line)
            
            if clean_line.startswith("-") or clean_line.startswith("•") or clean_line.startswith("*"):
                if current_exp is None:
                    current_exp = {
                        "company": "Company",
                        "title": "Software Engineer",
                        "location": None,
                        "start_date": None,
                        "end_date": None,
                        "is_current": False,
                        "description": None,
                        "bullet_points": [],
                        "skills_used": []
                    }
                current_exp["bullet_points"].append(clean_line.lstrip("-•* "))
            elif date_match:
                start_d, end_d = date_match.group(1), date_match.group(2)
                is_curr = end_d.lower() in ("present", "current", "now")
                
                header_text = self.DATE_RANGE_PATTERN.sub("", clean_line).strip(" -|•,")
                
                if current_exp and (current_exp["bullet_points"] or current_exp.get("start_date")):
                    experience_list.append(current_exp)
                    current_exp = None
                
                if current_exp is None:
                    title, company, loc = self._parse_role_company(header_text)
                    current_exp = {
                        "company": company,
                        "title": title,
                        "location": loc,
                        "start_date": start_d,
                        "end_date": end_d,
                        "is_current": is_curr,
                        "description": None,
                        "bullet_points": [],
                        "skills_used": []
                    }
                else:
                    current_exp["start_date"] = start_d
                    current_exp["end_date"] = end_d
                    current_exp["is_current"] = is_curr
                    if header_text and current_exp["company"] == "Company":
                        title, company, loc = self._parse_role_company(header_text)
                        current_exp["title"] = title
                        current_exp["company"] = company
                        if loc:
                            current_exp["location"] = loc
            else:
                clean_header = re.sub(r'^[\s#*_:-]+', '', clean_line).strip()
                if current_exp and current_exp["bullet_points"]:
                    experience_list.append(current_exp)
                    current_exp = None

                if current_exp is None:
                    title, company, loc = self._parse_role_company(clean_header)
                    current_exp = {
                        "company": company,
                        "title": title,
                        "location": loc,
                        "start_date": None,
                        "end_date": None,
                        "is_current": False,
                        "description": None,
                        "bullet_points": [],
                        "skills_used": []
                    }
                else:
                    if current_exp["company"] == "Company" or current_exp["title"] == "Role":
                        title, company, loc = self._parse_role_company(clean_header)
                        if company != "Company":
                            current_exp["company"] = company
                        if title != "Role":
                            current_exp["title"] = title
                        if loc:
                            current_exp["location"] = loc
                    else:
                        if not current_exp["description"]:
                            current_exp["description"] = clean_header
                        else:
                            current_exp["description"] += f" {clean_header}"

        if current_exp:
            experience_list.append(current_exp)

        return experience_list

    ROLE_KEYWORDS = {"developer", "engineer", "designer", "trainee", "architect", "lead", "manager", "consultant", "intern", "analyst", "administrator", "specialist", "programmer", "officer", "director", "head", "associate"}

    def _parse_role_company(self, text: str) -> Tuple[str, str, Optional[str]]:
        """Parses role title, company name, and location from header line."""
        if not text:
            return "Software Engineer", "Company", None
        
        parts = re.split(r'\||@|\s+-\s+|\s+–\s+|\s+—\s+|,', text)
        parts = [p.strip() for p in parts if p.strip()]
        
        if not parts:
            return "Software Engineer", "Company", None
            
        p1 = parts[0]
        p2 = parts[1] if len(parts) > 1 else "Company"
        location = parts[2] if len(parts) > 2 else None
        
        p1_is_role = any(kw in p1.lower() for kw in self.ROLE_KEYWORDS)
        p2_is_role = any(kw in p2.lower() for kw in self.ROLE_KEYWORDS)
        
        if p2_is_role and not p1_is_role:
            title = p2
            company = p1
        elif p1_is_role and not p2_is_role:
            title = p1
            company = p2
        else:
            title = p1
            company = p2
            
        loc_match = re.search(r'\(([^)]+)\)', text)
        if loc_match and not location:
            location = loc_match.group(1).strip()
            
        return title, company, location

    def _extract_projects(self, lines: List[str]) -> List[Dict[str, Any]]:
        projects = []
        current_project = None

        for line in lines:
            clean = line.strip()
            if not clean or clean.lower() == "projects":
                continue

            link_match = re.search(r'https?://[^\s<>"\)]+', clean)
            link_url = link_match.group(0) if link_match else None

            if clean.startswith("#") or (not clean.startswith("-") and not clean.startswith("•") and not clean.startswith("*") and len(clean.split()) <= 12):
                if current_project:
                    projects.append(current_project)
                
                title = re.sub(r'^[\s#*_:-]+', '', clean).strip()
                title_parts = [p.strip() for p in title.split("|") if p.strip()]
                proj_name = title_parts[0] if title_parts else title
                
                current_project = {
                    "name": proj_name,
                    "description": "",
                    "technologies": [],
                    "link": link_url,
                    "start_date": None,
                    "end_date": None,
                    "highlights": []
                }
            else:
                desc_text = re.sub(r'^[•\-\*\s]+', '', clean).strip()
                if current_project:
                    if link_url and not current_project["link"]:
                        current_project["link"] = link_url
                    current_project["highlights"].append(desc_text)
                    current_project["description"] = " ".join(current_project["highlights"])

        if current_project:
            projects.append(current_project)

        return projects

    def _extract_certifications(self, lines: List[str]) -> List[Dict[str, Any]]:
        certs = []
        current_cert = None

        for line in lines:
            raw_line = line.strip()
            clean = re.sub(r'^[•\-\*\s]+', '', raw_line).strip()
            if not clean or clean.lower() == "certifications":
                continue

            is_bullet = raw_line.startswith("-") or raw_line.startswith("•") or raw_line.startswith("*")

            if is_bullet and current_cert:
                current_cert["bullet_points"].append(clean)
                current_cert["description"] = " ".join(current_cert["bullet_points"])
            else:
                if current_cert:
                    certs.append(current_cert)

                clean_title = re.sub(r'^[\s#*_:-]+', '', clean).strip()
                parts = [p.strip() for p in clean_title.split("|") if p.strip()]
                cert_name = parts[0] if parts else clean_title
                issuer = parts[1] if len(parts) > 1 else None
                issue_date = parts[2] if len(parts) > 2 else None

                current_cert = {
                    "name": cert_name,
                    "issuer": issuer,
                    "issue_date": issue_date,
                    "expiration_date": None,
                    "credential_id": None,
                    "credential_url": None,
                    "description": "",
                    "bullet_points": []
                }

        if current_cert:
            certs.append(current_cert)

        return certs

    def _extract_languages(self, lines: List[str]) -> List[Dict[str, Any]]:
        langs = []
        for line in lines:
            items = re.split(r'[,|•\n;]', line)
            for item in items:
                clean = item.strip()
                if clean:
                    langs.append({"language": clean, "proficiency": None})
        return langs

    def _extract_publications(self, lines: List[str]) -> List[str]:
        return [line for line in lines if line]
