from __future__ import annotations

import json
from typing import Any, Dict

from backend.models.llm import LLMClient


class AcademicInfoAgent:
    """
    AI agent for extracting structured academic information
    from college academic documents.
    """

    def __init__(self) -> None:

        self.client = LLMClient()

    # ========================================================
    # BUILD PROMPT
    # ========================================================

    def _build_prompt(
        self,
        text: str
    ) -> str:

        return f"""
You are an academic information extraction assistant
for the Campus Mind system.

Extract structured academic information from the
following college document.

Document content:

{text[:15000]}

Extract ONLY information that is explicitly present
in the document.

Return ONLY valid JSON using exactly this structure:

{{
    "regulation": "",
    "academic_year": "",
    "semester": "",
    "branch": "",
    "department": "",
    "course_name": "",
    "subjects": [],
    "academic_dates": [
        {{
            "event": "",
            "date": ""
        }}
    ],
    "examination_information": [
        {{
            "type": "",
            "date": "",
            "details": ""
        }}
    ],
    "other_academic_information": []
}}

Rules:

1. Do not invent information.

2. If a field is not present in the document,
   return an empty string.

3. If no subjects are explicitly identified,
   return an empty list.

4. If no academic dates are present,
   return an empty list.

5. If no examination information is present,
   return an empty list.

6. Preserve regulation names and academic terminology
   exactly when possible.

7. Subjects should contain only subjects explicitly
   mentioned in the document.

8. Academic dates should contain events such as:
   - semester start
   - semester end
   - mid examinations
   - internal examinations
   - end semester examinations
   - holidays
   - registration dates

9. Examination information should contain only
   examination details explicitly present.

10. other_academic_information should contain useful
    academic facts that do not fit the other fields.

11. Do not use information from your general knowledge.

12. Return valid JSON only.
"""

    # ========================================================
    # EXTRACT ACADEMIC INFORMATION
    # ========================================================

    def extract(
        self,
        text: str
    ) -> Dict[str, Any]:

        if not text or not text.strip():

            return {
                "regulation": "",
                "academic_year": "",
                "semester": "",
                "branch": "",
                "department": "",
                "course_name": "",
                "subjects": [],
                "academic_dates": [],
                "examination_information": [],
                "other_academic_information": [],
                "error": "No academic document text was provided."
            }

        prompt = self._build_prompt(
            text
        )

        try:

            raw_response = self.client.generate(
                prompt,
                max_tokens=4000,
                temperature=0.1,
                json_mode=True
            )

            response_text = raw_response.strip()

            # ------------------------------------------------
            # Remove markdown code fences if returned
            # ------------------------------------------------

            if response_text.startswith("```"):

                lines = response_text.splitlines()

                if lines:
                    lines = lines[1:]

                if (
                    lines
                    and lines[-1].strip() == "```"
                ):
                    lines = lines[:-1]

                response_text = "\n".join(
                    lines
                ).strip()

            # ------------------------------------------------
            # Parse JSON
            # ------------------------------------------------

            result = json.loads(
                response_text
            )

            # ------------------------------------------------
            # Safely extract fields
            # ------------------------------------------------

            regulation = result.get(
                "regulation",
                ""
            )

            academic_year = result.get(
                "academic_year",
                ""
            )

            semester = result.get(
                "semester",
                ""
            )

            branch = result.get(
                "branch",
                ""
            )

            department = result.get(
                "department",
                ""
            )

            course_name = result.get(
                "course_name",
                ""
            )

            subjects = result.get(
                "subjects",
                []
            )

            academic_dates = result.get(
                "academic_dates",
                []
            )

            examination_information = result.get(
                "examination_information",
                []
            )

            other_academic_information = result.get(
                "other_academic_information",
                []
            )

            # ------------------------------------------------
            # Validate lists
            # ------------------------------------------------

            if not isinstance(
                subjects,
                list
            ):
                subjects = []

            if not isinstance(
                academic_dates,
                list
            ):
                academic_dates = []

            if not isinstance(
                examination_information,
                list
            ):
                examination_information = []

            if not isinstance(
                other_academic_information,
                list
            ):
                other_academic_information = []

            # ------------------------------------------------
            # Clean subject values
            # ------------------------------------------------

            subjects = [
                str(subject).strip()
                for subject in subjects
                if str(subject).strip()
            ]

            # ------------------------------------------------
            # Validate academic dates
            # ------------------------------------------------

            valid_dates = []

            for item in academic_dates:

                if not isinstance(
                    item,
                    dict
                ):
                    continue

                event = str(
                    item.get(
                        "event",
                        ""
                    )
                ).strip()

                date = str(
                    item.get(
                        "date",
                        ""
                    )
                ).strip()

                if event:

                    valid_dates.append(
                        {
                            "event": event,
                            "date": date
                        }
                    )

            # ------------------------------------------------
            # Validate examination information
            # ------------------------------------------------

            valid_examinations = []

            for item in examination_information:

                if not isinstance(
                    item,
                    dict
                ):
                    continue

                exam_type = str(
                    item.get(
                        "type",
                        ""
                    )
                ).strip()

                date = str(
                    item.get(
                        "date",
                        ""
                    )
                ).strip()

                details = str(
                    item.get(
                        "details",
                        ""
                    )
                ).strip()

                if exam_type:

                    valid_examinations.append(
                        {
                            "type": exam_type,
                            "date": date,
                            "details": details
                        }
                    )

            # ------------------------------------------------
            # Clean other information
            # ------------------------------------------------

            other_academic_information = [
                str(item).strip()
                for item in other_academic_information
                if str(item).strip()
            ]

            # ------------------------------------------------
            # Return structured result
            # ------------------------------------------------

            return {
                "regulation": str(
                    regulation
                ).strip(),

                "academic_year": str(
                    academic_year
                ).strip(),

                "semester": str(
                    semester
                ).strip(),

                "branch": str(
                    branch
                ).strip(),

                "department": str(
                    department
                ).strip(),

                "course_name": str(
                    course_name
                ).strip(),

                "subjects": subjects,

                "academic_dates": valid_dates,

                "examination_information":
                    valid_examinations,

                "other_academic_information":
                    other_academic_information
            }

        except Exception as exc:

            print(
                "Academic information extraction failed:",
                exc
            )

            return {
                "regulation": "",
                "academic_year": "",
                "semester": "",
                "branch": "",
                "department": "",
                "course_name": "",
                "subjects": [],
                "academic_dates": [],
                "examination_information": [],
                "other_academic_information": [],
                "error": str(exc)
            }