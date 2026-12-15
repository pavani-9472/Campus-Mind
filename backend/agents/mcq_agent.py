from __future__ import annotations

import json
from typing import Any, Dict, List

from backend.models.llm import LLMClient


class MCQAgent:
    """
    AI agent that generates exam-oriented multiple-choice
    questions from academic chapters.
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
You are an academic examination assistant.

Create multiple-choice questions from the following
academic chapter.

Chapter title:
{title}

Chapter content:
{content[:12000]}

Generate exactly 5 MCQs.

Return ONLY valid JSON using exactly this structure:

{{
  "title": "Chapter title",
  "mcqs": [
    {{
      "question": "Question text",
      "options": [
        "Option A",
        "Option B",
        "Option C",
        "Option D"
      ],
      "answer": "Correct option text",
      "explanation": "Short explanation of the correct answer",
      "difficulty": "Easy"
    }}
  ]
}}

Rules:

1. Use ONLY information present in the provided chapter.
2. Do not invent facts.
3. Each question must have exactly 4 options.
4. Only one option must be correct.
5. The answer must exactly match one of the four options.
6. Questions should test understanding, not just random wording.
7. Include a mixture of Easy, Medium and Hard questions.
8. Keep explanations short and clear.
9. Avoid duplicate questions.
10. Make the questions useful for examination preparation.
11. Return valid JSON only.
"""

    # =========================================================
    # GENERATE MCQs FOR ONE CHAPTER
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
                "mcqs": [],
                "error": "Chapter has no content."
            }

        prompt = self._build_prompt(
            title,
            content
        )

        try:

            raw_response = self.client.generate(
                prompt,
                max_tokens=4000,
                temperature=0.3,
                json_mode=True
            )

            text = raw_response.strip()

            # -------------------------------------------------
            # Remove markdown code fences if returned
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

            mcqs = data.get(
                "mcqs",
                []
            )

            # -------------------------------------------------
            # Validate MCQs
            # -------------------------------------------------

            valid_mcqs: List[Dict[str, Any]] = []

            for mcq in mcqs:

                if not isinstance(mcq, dict):
                    continue

                question = mcq.get(
                    "question",
                    ""
                )

                options = mcq.get(
                    "options",
                    []
                )

                answer = mcq.get(
                    "answer",
                    ""
                )

                explanation = mcq.get(
                    "explanation",
                    ""
                )

                difficulty = mcq.get(
                    "difficulty",
                    "Medium"
                )

                if not question:
                    continue

                if not isinstance(
                    options,
                    list
                ):
                    continue

                if len(options) != 4:
                    continue

                if answer not in options:
                    continue

                valid_mcqs.append(
                    {
                        "question": question,
                        "options": options,
                        "answer": answer,
                        "explanation": explanation,
                        "difficulty": difficulty,
                    }
                )

            return {
                "title": data.get(
                    "title",
                    title
                ),
                "mcqs": valid_mcqs
            }

        except Exception as exc:

            print(
                f"MCQ generation failed "
                f"for chapter '{title}': {exc}"
            )

            return {
                "title": title,
                "mcqs": [],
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