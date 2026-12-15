from __future__ import annotations

import json
from typing import Any, Dict, List

from backend.models.llm import LLMClient


class NotesAgent:
    """
    AI agent that generates exam-oriented revision notes
    from academic chapters.
    """

    def __init__(self) -> None:
        self.client = LLMClient()

    # =========================================================
    # BUILD PROMPT
    # =========================================================

    def _build_prompt(
        self,
        title: str,
        content: str
    ) -> str:

        return f"""
You are an academic revision assistant.

Create clear, structured, exam-oriented revision notes
from the following academic chapter.

Chapter title:
{title}

Chapter content:
{content[:12000]}

Return ONLY valid JSON using exactly this structure:

{{
  "title": "Chapter title",
  "key_points": [
    "Important point 1",
    "Important point 2",
    "Important point 3"
  ],
  "definitions": [
    {{
      "term": "Important term",
      "definition": "Clear definition"
    }}
  ],
  "important_concepts": [
    "Important concept 1",
    "Important concept 2"
  ],
  "exam_points": [
    "Exam-focused point 1",
    "Exam-focused point 2"
  ]
}}

Rules:

1. Use only information present in the provided chapter.
2. Do not invent facts or concepts.
3. Keep the notes concise and useful for revision.
4. Include the most important concepts from the chapter.
5. Extract important definitions when definitions are present.
6. Highlight points that are useful for examination preparation.
7. Use simple academic language.
8. Do not write long paragraphs.
9. Use bullet-style information inside the JSON arrays.
10. Return valid JSON only.
"""

    # =========================================================
    # GENERATE NOTES FOR ONE CHAPTER
    # =========================================================

    def generate_for_chapter(
        self,
        chapter: Dict[str, Any]
    ) -> Dict[str, Any]:

        title = chapter.get(
            "title",
            "Untitled Chapter"
        )

        content = chapter.get(
            "content",
            ""
        ).strip()

        if not content:
            return {
                "title": title,
                "key_points": [],
                "definitions": [],
                "important_concepts": [],
                "exam_points": [],
                "error": "Chapter has no content."
            }

        prompt = self._build_prompt(
            title,
            content
        )

        try:

            raw_response = self.client.generate(
                prompt,
                max_tokens=3500,
                temperature=0.2,
                json_mode=True
            )

            text = raw_response.strip()

            # -------------------------------------------------
            # Remove markdown code fences if Gemini returns them
            # -------------------------------------------------

            if text.startswith("```"):

                lines = text.splitlines()

                if lines:
                    lines = lines[1:]

                if lines and lines[-1].strip() == "```":
                    lines = lines[:-1]

                text = "\n".join(
                    lines
                ).strip()

            data = json.loads(
                text
            )

            return {
                "title": data.get(
                    "title",
                    title
                ),
                "key_points": data.get(
                    "key_points",
                    []
                ),
                "definitions": data.get(
                    "definitions",
                    []
                ),
                "important_concepts": data.get(
                    "important_concepts",
                    []
                ),
                "exam_points": data.get(
                    "exam_points",
                    []
                )
            }

        except Exception as exc:

            print(
                f"Revision notes generation failed "
                f"for chapter '{title}': {exc}"
            )

            return {
                "title": title,
                "key_points": [],
                "definitions": [],
                "important_concepts": [],
                "exam_points": [],
                "error": str(exc)
            }

    # =========================================================
    # RUN FOR ALL CHAPTERS
    # =========================================================

    def run(
        self,
        chapters: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:

        results: List[Dict[str, Any]] = []

        for chapter in chapters:

            result = self.generate_for_chapter(
                chapter
            )

            results.append(
                result
            )

        return results