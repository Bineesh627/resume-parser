"""
Resume Markdown Generator module.
Generates clean, beautifully formatted Markdown representation of a candidate profile.
"""

from typing import Dict, Any
from loguru import logger


class ResumeMarkdownGenerator:
    """
    Generates structured Markdown document from parsed and extracted candidate data.
    """

    @staticmethod
    def generate(candidate_data: Dict[str, Any]) -> str:
        """
        Generates clean Markdown representation of the candidate resume.
        """
        logger.info("Generating Markdown resume format.")
        candidate = candidate_data.get("candidate", candidate_data)
        personal = candidate_data.get("personal", {})
        
        name = candidate.get("name") or personal.get("name") or "Candidate Resume"
        email = candidate.get("email") or personal.get("email") or ""
        phone = candidate.get("phone") or personal.get("phone") or ""
        location = candidate.get("location") or personal.get("location") or ""
        linkedin = candidate.get("linkedin") or personal.get("linkedin") or ""
        github = candidate.get("github") or personal.get("github") or ""
        portfolio = candidate.get("portfolio") or personal.get("portfolio") or ""

        md_lines = []
        md_lines.append(f"# {name}")
        
        # Contact Line
        contacts = []
        if email:
            contacts.append(f"**Email:** [{email}](mailto:{email})")
        if phone:
            contacts.append(f"**Phone:** {phone}")
        if location:
            contacts.append(f"**Location:** {location}")
        if linkedin:
            contacts.append(f"**LinkedIn:** [{linkedin}]({linkedin})")
        if github:
            contacts.append(f"**GitHub:** [{github}]({github})")
        if portfolio:
            contacts.append(f"**Portfolio:** [{portfolio}]({portfolio})")

        if contacts:
            md_lines.append(" | ".join(contacts))
        md_lines.append("\n---")

        # Summary
        summary = candidate.get("summary") or candidate_data.get("summary")
        if summary:
            md_lines.append("\n## Professional Summary")
            md_lines.append(summary)

        # Experience
        experiences = candidate.get("experience") or candidate_data.get("experience") or []
        if experiences:
            md_lines.append("\n## Work Experience")
            for exp in experiences:
                title = exp.get("title", "Role")
                company = exp.get("company", "Company")
                start = exp.get("start_date") or ""
                end = exp.get("end_date") or "Present"
                loc = exp.get("location")
                
                heading = f"### {title} - {company}"
                if loc:
                    heading += f" ({loc})"
                md_lines.append(heading)
                
                date_str = f"*{start} - {end}*" if start else f"*{end}*"
                md_lines.append(date_str)
                
                if exp.get("description"):
                    md_lines.append(exp["description"])
                
                for bp in exp.get("bullet_points", []):
                    md_lines.append(f"- {bp}")
                
                if exp.get("skills_used"):
                    md_lines.append(f"**Technologies:** {', '.join(exp['skills_used'])}")
                md_lines.append("")

        # Skills
        skills = candidate.get("skills") or candidate_data.get("skills") or []
        if skills:
            md_lines.append("\n## Skills")
            skill_names = [s.get("name") if isinstance(s, dict) else str(s) for s in skills if s]
            md_lines.append(", ".join(skill_names))

        # Education
        education_list = candidate.get("education") or candidate_data.get("education") or []
        if education_list:
            md_lines.append("\n## Education")
            for edu in education_list:
                degree = edu.get("degree", "Degree")
                inst = edu.get("institution", "Institution")
                start = edu.get("start_date") or ""
                end = edu.get("end_date") or ""
                dates = f" ({start} - {end})" if start or end else ""
                md_lines.append(f"- **{degree}** - {inst}{dates}")

        # Projects
        projects = candidate.get("projects") or candidate_data.get("projects") or []
        if projects:
            md_lines.append("\n## Projects")
            for proj in projects:
                pname = proj.get("name", "Project")
                pdesc = proj.get("description", "")
                techs = proj.get("technologies", [])
                link = proj.get("link", "")
                
                title_line = f"### [{pname}]({link})" if link else f"### {pname}"
                md_lines.append(title_line)
                if pdesc:
                    md_lines.append(pdesc)
                if techs:
                    md_lines.append(f"**Technologies:** {', '.join(techs)}")
                md_lines.append("")

        # Certifications
        certs = candidate.get("certifications") or candidate_data.get("certifications") or []
        if certs:
            md_lines.append("\n## Certifications")
            for c in certs:
                cname = c.get("name") if isinstance(c, dict) else str(c)
                md_lines.append(f"- {cname}")

        # Languages
        langs = candidate.get("languages") or candidate_data.get("languages") or []
        if langs:
            md_lines.append("\n## Languages")
            lang_strs = [l.get("language") if isinstance(l, dict) else str(l) for l in langs if l]
            md_lines.append(", ".join(lang_strs))

        return "\n".join(md_lines).strip()
