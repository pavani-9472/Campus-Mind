from __future__ import annotations

import json
from typing import Any, Dict, List

from backend.models.llm import LLMClient


class PriorityAgent:
    """
    AI agent that identifies and prioritizes important
    exam-oriented questions/topics from academic content.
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
You are an academic exam-question prioritization assistant.

Analyze the following academic chapter and identify the
most important questions/topics that students should
prioritize for examination preparation.

Chapter title:
{title}

Chapter content:
{content[:12000]}

Generate exactly 5 important exam questions/topics.

Return ONLY valid JSON using exactly this structure:

{{
  "title": "Chapter title",
  "prioritized_questions": [
    {{
      "question": "Important exam question",
      "priority": "High",
      "reason": "Why this question/topic is important",
      "topic": "Related topic",
      "question_type": "Descriptive"
    }}
  ]
}}

Priority levels:

High:
Very important concepts or questions that should receive
strong preparation priority.

Medium:
Important concepts that should be prepared after
high-priority topics.

Low:
Useful concepts that can be reviewed after higher-priority
topics.

Rules:

1. Use ONLY information present in the provided chapter.
2. Do not invent facts or topics.
3. Generate exactly 5 items.
4. Each item must contain:
   - question
   - priority
   - reason
   - topic
   - question_type
5. Use only these priority values:
   High, Medium, Low
6. Give a clear reason for the priority.
7. Questions should be suitable for university examinations.
8. Include important concepts, definitions, functions,
   comparisons or explanations when supported by the chapter.
9. Avoid duplicate questions.
10. Do not claim that a question appeared in a previous
    examination unless the provided content explicitly says so.
11. Return valid JSON only.
"""

    # =========================================================
    # GENERATE PRIORITIES FOR ONE CHAPTER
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
                "prioritized_questions": [],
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
                temperature=0.2,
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

            items = data.get(
                "prioritized_questions",
                []
            )

            # -------------------------------------------------
            # Validate generated items
            # -------------------------------------------------

            valid_items: List[Dict[str, Any]] = []

            for item in items:

                if not isinstance(
                    item,
                    dict
                ):
                    continue

                question = item.get(
                    "question",
                    ""
                )

                priority = item.get(
                    "priority",
                    ""
                )

                reason = item.get(
                    "reason",
                    ""
                )

                topic = item.get(
                    "topic",
                    ""
                )

                question_type = item.get(
                    "question_type",
                    ""
                )

                if not question:
                    continue

                if priority not in {
                    "High",
                    "Medium",
                    "Low"
                }:
                    continue

                if not reason:
                    continue

                if not topic:
                    continue

                if not question_type:
                    continue

                valid_items.append(
                    {
                        "question": question,
                        "priority": priority,
                        "reason": reason,
                        "topic": topic,
                        "question_type": question_type,
                    }
                )

            return {
                "title": data.get(
                    "title",
                    title
                ),
                "prioritized_questions": valid_items
            }

        except Exception as exc:

            print(
                "Question prioritization failed "
                f"for chapter '{title}': {exc}"
            )

            return {
                "title": title,
                "prioritized_questions": [],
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