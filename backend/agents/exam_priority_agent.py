from __future__ import annotations

from typing import Any, Dict, List

from backend.models.llm import LLMClient


class ExamPriorityAgent:
    """
    Final exam-priority analysis agent.

    Combines cross-document evidence such as:

    - repeated topics
    - repeated questions
    - important subjects
    - document relationships

    and produces a final study-priority list.
    """

    def __init__(self) -> None:

        self.llm = LLMClient()

    # ========================================================
    # MAIN METHOD
    # ========================================================

    def run(
        self,
        cross_document_analysis: Dict[str, Any],
    ) -> Dict[str, Any]:

        if not cross_document_analysis:

            raise ValueError(
                "Cross-document analysis cannot be empty."
            )

        repeated_topics = (
            cross_document_analysis.get(
                "repeated_topics",
                []
            )
        )

        repeated_questions = (
            cross_document_analysis.get(
                "repeated_questions",
                []
            )
        )

        important_subjects = (
            cross_document_analysis.get(
                "important_subjects",
                []
            )
        )

        document_relationships = (
            cross_document_analysis.get(
                "document_relationships",
                []
            )
        )

        prompt = f"""
You are the final Exam Priority Engine of an
AI-powered academic analysis system called Campus Mind.

Your task is to determine which topics and questions
students should prioritize for examination preparation.

Use ONLY the evidence provided below.

Do not invent questions.
Do not introduce topics that are not present.
Do not use outside knowledge.

CROSS-DOCUMENT ANALYSIS:

Repeated Topics:
{repeated_topics}

Repeated Questions:
{repeated_questions}

Important Subjects:
{important_subjects}

Document Relationships:
{document_relationships}

Analyze the evidence and return valid JSON with exactly
this structure:

{{
    "high_priority_topics": [
        {{
            "topic": "...",
            "frequency": 0,
            "reason": "..."
        }}
    ],

    "medium_priority_topics": [
        {{
            "topic": "...",
            "frequency": 0,
            "reason": "..."
        }}
    ],

    "high_priority_questions": [
        {{
            "question": "...",
            "frequency": 0,
            "reason": "..."
        }}
    ],

    "medium_priority_questions": [
        {{
            "question": "...",
            "frequency": 0,
            "reason": "..."
        }}
    ],

    "study_recommendation": [
        "..."
    ]
}}

Priority rules:

HIGH:
- Strong repeated evidence across the available analysis.
- High priority already assigned by the source analysis.
- Frequently repeated questions or topics.

MEDIUM:
- Moderate repetition.
- Medium priority in the source analysis.
- Important but less frequently repeated content.

Do not create a LOW category unless there is evidence
for it.

The reason must be based directly on the supplied evidence.

Return JSON only.
"""

        result = self.llm.generate(
            prompt=prompt,
            temperature=0.2,
            max_tokens=3000,
            json_mode=True,
        )

        return self._parse_result(result)

    # ========================================================
    # PARSE RESULT
    # ========================================================

    def _parse_result(
        self,
        result: str,
    ) -> Dict[str, Any]:

        import json

        try:

            parsed = json.loads(result)

        except json.JSONDecodeError as exc:

            raise RuntimeError(
                f"Exam Priority Agent returned invalid JSON: {exc}"
            ) from exc

        if not isinstance(parsed, dict):

            raise RuntimeError(
                "Exam Priority Agent returned an invalid response."
            )

        return parsed