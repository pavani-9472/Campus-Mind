from __future__ import annotations

from typing import Any, Dict, List

from backend.models.llm import LLMClient


class SummaryAgent:
    """
    AI agent that generates short and detailed summaries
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
You are an academic study assistant.

Create useful exam-oriented summaries from the following
academic chapter.

Chapter title:
{title}

Chapter content:
{content[:12000]}

Return ONLY valid JSON using exactly this structure:

{{
  "short_summary": "A concise summary in 4 to 6 sentences.",
  "detailed_summary": "A clear and detailed summary covering the major concepts, definitions, processes, and important points from the chapter."
}}

Rules:

1. Use only information present in the provided content.
2. Do not invent facts.
3. Keep the short summary concise and easy to revise.
4. The detailed summary should explain the important concepts clearly.
5. Use simple academic language.
6. Focus on information useful for examination preparation.
7. Return valid JSON only.
"""

    # =========================================================
    # GENERATE SUMMARY FOR ONE CHAPTER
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

        # If content is missing, use the title.
        if not content:
            content = title

        if not content:
            return {
                "title": title,
                "short_summary": "",
                "detailed_summary": "",
                "error": "Chapter has no content."
            }

        prompt = self._build_prompt(
            title,
            content
        )

        try:

            raw_response = self.client.generate(
                prompt,
                max_tokens=3000,
                temperature=0.2,
                json_mode=True
            )

            # The Gemini JSON response is parsed by the
            # standard library.
            import json

            text = raw_response.strip()

            # Remove markdown code fences if returned.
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

            short_summary = str(
                data.get(
                    "short_summary",
                    ""
                )
            ).strip()

            detailed_summary = str(
                data.get(
                    "detailed_summary",
                    ""
                )
            ).strip()

            return {
                "title": title,
                "short_summary": short_summary,
                "detailed_summary": detailed_summary
            }

        except Exception as exc:

            print(
                f"Summary generation failed for "
                f"chapter '{title}': {exc}"
            )

            return {
                "title": title,
                "short_summary": "",
                "detailed_summary": "",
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