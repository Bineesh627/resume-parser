"""
Resume Validator module.
Validates email, phone, URLs, checks empty fields, invalid experience ranges, and calculates experience statistics.
"""

import re
from datetime import datetime
from typing import Dict, Any, Tuple, List, Optional
from loguru import logger


class ResumeValidator:
    """
    Validates extracted fields and calculates metadata such as Total Experience.
    """

    EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    URL_REGEX = re.compile(r'^https?://[^\s/$.?#].[^\s]*$', re.IGNORECASE)

    def validate_candidate_data(self, data: Dict[str, Any]) -> Tuple[Dict[str, Any], List[str]]:
        """
        Validates candidate fields and returns (validated_data, list_of_validation_warnings).
        """
        logger.info("Performing field validation and total experience calculation.")
        warnings: List[str] = []
        validated = dict(data)

        # Personal field checks (supports both nested 'personal' dict and flat candidate dict)
        personal = validated.get("personal", {})
        if not isinstance(personal, dict):
            personal = {}
            
        name = personal.get("name") or validated.get("name", "")
        email = personal.get("email") or validated.get("email", "")
        phone = personal.get("phone") or validated.get("phone", "")

        if email and not self.is_valid_email(email):
            warnings.append(f"Invalid email format: '{email}'")

        if phone and len(re.sub(r'\D', '', phone)) < 7:
            warnings.append(f"Phone number seems invalid or too short: '{phone}'")

        for url_field in ["linkedin", "github", "portfolio", "website"]:
            val = personal.get(url_field) or validated.get(url_field, "")
            if val and not self.is_valid_url(val):
                warnings.append(f"Invalid URL format for {url_field}: '{val}'")

        # Empty mandatory checks
        if not name:
            warnings.append("Candidate name is missing.")
        if not email:
            warnings.append("Candidate email address is missing.")

        # Experience calculation and date ordering checks
        exp_list = validated.get("experience", [])
        total_months, exp_warnings = self.calculate_total_experience_months(exp_list)
        warnings.extend(exp_warnings)

        total_years = round(total_months / 12.0, 1)
        validated["total_experience"] = total_years
        validated["years_of_experience"] = total_years

        return validated, warnings

    def is_valid_email(self, email: str) -> bool:
        """Checks if email format is valid."""
        return bool(self.EMAIL_REGEX.match(email.strip()))

    def is_valid_url(self, url: str) -> bool:
        """Checks if URL format is valid."""
        if not url:
            return True
        if not (url.startswith("http://") or url.startswith("https://")):
            url = "https://" + url
        return bool(self.URL_REGEX.match(url.strip()))

    def calculate_total_experience_months(self, experiences: List[Dict[str, Any]]) -> Tuple[int, List[str]]:
        """
        Calculates non-overlapping total experience duration in months across experience records.
        """
        warnings = []
        date_intervals = []
        now = datetime.now()

        for exp in experiences:
            company = exp.get("company", "Unknown")
            start_str = exp.get("start_date")
            end_str = exp.get("end_date")

            start_dt = self._parse_date_to_datetime(start_str)
            
            if not start_dt:
                exp["duration_months"] = 0
                continue

            if exp.get("is_current") or (end_str and str(end_str).strip().lower() in ("present", "current", "now", "today")):
                end_dt = now
            else:
                end_dt = self._parse_date_to_datetime(end_str) or start_dt

            if start_dt > end_dt:
                warnings.append(f"Experience at '{company}' has start date after end date ({start_str} > {end_str}).")
                # Swap dates to prevent negative duration
                start_dt, end_dt = end_dt, start_dt

            months = (end_dt.year - start_dt.year) * 12 + (end_dt.month - start_dt.month) + 1
            months = max(1, months)
            exp["duration_months"] = months

            date_intervals.append((start_dt, end_dt))

        if not date_intervals:
            return 0, warnings

        # Merge overlapping date intervals for accurate total experience calculation
        date_intervals.sort(key=lambda x: x[0])
        merged = []
        current_start, current_end = date_intervals[0]

        for next_start, next_end in date_intervals[1:]:
            if next_start <= current_end:
                current_end = max(current_end, next_end)
            else:
                merged.append((current_start, current_end))
                current_start, current_end = next_start, next_end
        merged.append((current_start, current_end))

        total_months = 0
        for s, e in merged:
            m = (e.year - s.year) * 12 + (e.month - s.month) + 1
            total_months += max(1, m)

        return total_months, warnings

    def _parse_date_to_datetime(self, date_str: Optional[str]) -> Optional[datetime]:
        """Parses YYYY-MM or YYYY string into datetime object."""
        if not date_str or str(date_str).strip().lower() in ("present", "current", "now", "today"):
            return None
        
        clean_str = str(date_str).strip()
        try:
            if clean_str.isdigit() and len(clean_str) == 4:
                return datetime(int(clean_str), 1, 1)
            elif "-" in clean_str:
                parts = clean_str.split("-")
                year = int(parts[0])
                month = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 1
                return datetime(year, max(1, min(12, month)), 1)
            elif "/" in clean_str:
                parts = clean_str.split("/")
                year = int(parts[0]) if len(parts[0]) == 4 else int(parts[-1])
                month = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 1
                return datetime(year, max(1, min(12, month)), 1)
        except Exception:
            pass
        return None
