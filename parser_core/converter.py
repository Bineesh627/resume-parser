"""
Docling Converter module.
Converts raw Docling parsing results into Markdown, Plain Text, and JSON output representations.
"""

from typing import Dict, Any, Optional
from loguru import logger


class DoclingConverter:
    """
    Converts parsed Docling outputs into clean structured data formats:
    - Markdown
    - Plain Text
    - JSON dictionary
    """

    SECTION_HEADER_KEYWORDS = [
        "profile", "summary", "objective", "executive summary", "professional summary", "about me",
        "experience", "work experience", "professional experience", "employment history", "work history",
        "education", "academic background", "qualification", "academic history",
        "skills", "technical skills", "core competencies", "tools", "expertise",
        "projects", "personal projects", "academic projects", "key projects", "featured projects",
        "certifications", "certificates", "credentials", "licenses",
        "languages", "publications"
    ]

    @staticmethod
    def _format_markdown_headers(md_str: str) -> str:
        """Ensures standalone section titles are properly prefixed with ## headers."""
        if not md_str:
            return ""

        lines = md_str.splitlines()
        formatted_lines = []

        for line in lines:
            stripped = line.strip()
            clean_text = stripped.lstrip("#*: ").lower()
            
            # If line is a standalone section title (e.g. "Profile", "Certifications", "Projects") without ##
            if stripped and not stripped.startswith("#") and not stripped.startswith("<!--") and len(stripped.split()) <= 5:
                if any(clean_text == kw or clean_text.startswith(kw + ":") for kw in DoclingConverter.SECTION_HEADER_KEYWORDS):
                    formatted_lines.append(f"## {stripped.title()}")
                    continue

            formatted_lines.append(line)

        return "\n".join(formatted_lines).strip()

    @staticmethod
    def to_markdown(parsed_output: Dict[str, Any], candidate_name: Optional[str] = None) -> str:
        """
        Converts parsed output to clean Markdown string with proper ## headers and candidate # Name heading.
        """
        md = ""
        if "markdown" in parsed_output and parsed_output["markdown"]:
            md = parsed_output["markdown"].strip()
        else:
            raw_text = parsed_output.get("text", "")
            lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
            md = "\n\n".join(lines)

        formatted_md = DoclingConverter._format_markdown_headers(md)

        if candidate_name and candidate_name != "Candidate Name":
            lines = [l for l in formatted_md.splitlines() if not l.strip().startswith("<!--")]
            top_line = lines[0] if lines else ""
            if not top_line.startswith("# ") and not candidate_name.lower() in top_line.lower():
                formatted_md = f"# {candidate_name}\n\n{formatted_md}"

        return formatted_md

    @staticmethod
    def to_plain_text(parsed_output: Dict[str, Any]) -> str:
        """
        Converts parsed output to clean plain text format.
        """
        raw_text = parsed_output.get("text", "")
        lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
        return "\n".join(lines)

    @staticmethod
    def to_json(parsed_output: Dict[str, Any]) -> Dict[str, Any]:
        """
        Converts parsed output to standardized JSON structure.
        """
        return {
            "metadata": {
                "file_name": parsed_output.get("file_name", ""),
                "file_extension": parsed_output.get("file_extension", ""),
                "pages_count": parsed_output.get("pages_count", 1),
                "parser_used": parsed_output.get("parser_used", "docling"),
            },
            "content": {
                "plain_text": DoclingConverter.to_plain_text(parsed_output),
                "markdown": DoclingConverter.to_markdown(parsed_output),
                "tables": parsed_output.get("tables", [])
            }
        }
