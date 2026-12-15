from __future__ import annotations

import json
from typing import Any, Dict

from backend.models.llm import LLMClient


class DocumentClassifierAgent:
    """
    AI agent that identifies the type of academic document
    uploaded to Campus Mind.
    """

    ALLOWED_TYPES = {
        "Syllabus",
        "Academic Calendar",
        "Previous Question Paper",
        "Model Question Paper",
        "Study Material",
        "Other Academic Document",
    }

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
You are an academic document classification assistant
for a college examination preparation system.

Analyze the following academic document content and
identify what type of document it is.

Document content:

{text[:12000]}

Classify the document into EXACTLY ONE of these categories:

1. Syllabus
2. Academic Calendar
3. Previous Question Paper
4. Model Question Paper
5. Study Material
6. Other Academic Document

Return ONLY valid JSON using exactly this structure:

{{
    "document_type": "Syllabus",
    "confidence": "High",
    "reason": "The document contains subject units, topics and syllabus information."
}}

Rules:

1. document_type MUST be exactly one of the six categories.
2. confidence MUST be one of:
   - High
   - Medium
   - Low
3. Give a short reason based ONLY on the provided document.
4. Do not invent information.
5. Do not classify based only on the filename.
6. Return valid JSON only.
"""

    # ========================================================
    # CLASSIFY DOCUMENT
    # ========================================================

    def classify(
        self,
        text: str
    ) -> Dict[str, Any]:

        if not text or not text.strip():

            return {
                "document_type": "Other Academic Document",
                "confidence": "Low",
                "reason": "No document text was provided.",
            }

        prompt = self._build_prompt(
            text
        )

        try:

            raw_response = self.client.generate(
                prompt,
                max_tokens=1000,
                temperature=0.1,
                json_mode=True,
            )

            response_text = raw_response.strip()

            # ------------------------------------------------
            # Remove markdown code fences if Gemini returns
            # them unexpectedly.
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

            document_type = result.get(
                "document_type",
                ""
            )

            confidence = result.get(
                "confidence",
                ""
            )

            reason = result.get(
                "reason",
                ""
            )

            # ------------------------------------------------
            # Validate document type
            # ------------------------------------------------

            if document_type not in self.ALLOWED_TYPES:

                return {
                    "document_type":
                        "Other Academic Document",
                    "confidence": "Low",
                    "reason":
                        "The document type could not be reliably classified.",
                }

            # ------------------------------------------------
            # Validate confidence
            # ------------------------------------------------

            if confidence not in {
                "High",
                "Medium",
                "Low",
            }:

                confidence = "Low"

            # ------------------------------------------------
            # Validate reason
            # ------------------------------------------------

            if not reason:

                reason = (
                    "Classification was based on "
                    "the available document content."
                )

            return {
                "document_type": document_type,
                "confidence": confidence,
                "reason": reason,
            }

        except Exception as exc:

            print(
                "Document classification failed:",
                exc
            )

            return {
                "document_type":
                    "Other Academic Document",
                "confidence": "Low",
                "reason":
                    f"Classification failed: {exc}",
                "error": str(exc),
            }