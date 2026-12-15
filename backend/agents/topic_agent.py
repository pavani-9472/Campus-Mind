from __future__ import annotations

import json
from typing import Any, Dict, List

from backend.models.llm import LLMClient


class TopicAgent:
    """
    AI agent that identifies important academic topics
    from extracted academic document content.

    Final output is a FLAT list of topics so that the
    Campus Mind frontend can directly display:

    - Topic
    - Priority
    - Reason
    """

    def __init__(self) -> None:
        self.client = LLMClient()

    # =========================================================
    # BUILD PROMPT
    # =========================================================

    def _build_prompt(
        self,
        title: str,
        content: str,
    ) -> str:

        return f"""
You are the Important Topic Analysis Agent of Campus Mind.

Your task is to analyze academic document content and identify
the most important topics for examination preparation.

DOCUMENT / CHAPTER TITLE:
{title}

ACADEMIC CONTENT:
{content[:15000]}

IMPORTANT RULES:

1. Use ONLY information present in the supplied academic content.

2. Do NOT invent topics.

3. Identify the actual concepts, units, subjects, algorithms,
   definitions, techniques, architectures, formulas, or questions
   that are important for academic examination preparation.

4. Prefer meaningful academic topics instead of generic labels
   such as:
   - Introduction
   - Chapter
   - Document
   - Content
   - Topic 1
   - Topic 2

5. Identify 5 to 10 important topics when enough information
   is available.

6. If the document contains fewer meaningful topics, return
   only the topics that are actually supported by the content.

7. Priority must be exactly one of:
   - High
   - Medium
   - Low

8. High priority means the topic is strongly relevant for
   examination preparation based on the supplied content.

9. Medium priority means the topic has useful academic relevance.

10. Low priority means the topic has limited examination relevance.

11. The reason must be short, specific, and based on the
    supplied academic content.

12. Do not return empty topic names.

13. Do not return "Topic 1", "Topic 2", etc.

14. Return ONLY valid JSON.

USE EXACTLY THIS JSON STRUCTURE:

{{
    "topics": [
        {{
            "topic": "Actual academic topic",
            "priority": "High",
            "reason": "Short exam-focused reason"
        }}
    ]
}}
"""

    # =========================================================
    # CLEAN JSON RESPONSE
    # =========================================================

    def _parse_response(
        self,
        raw_response: str,
    ) -> List[Dict[str, Any]]:

        if not raw_response:
            return []

        text = str(
            raw_response
        ).strip()

        # -----------------------------------------------------
        # Remove markdown code fences
        # -----------------------------------------------------

        if text.startswith("```"):

            lines = text.splitlines()

            if (
                lines
                and lines[0].strip().startswith("```")
            ):
                lines = lines[1:]

            if (
                lines
                and lines[-1].strip() == "```"
            ):
                lines = lines[:-1]

            text = "\n".join(
                lines
            ).strip()

        # -----------------------------------------------------
        # Parse JSON
        # -----------------------------------------------------

        try:

            data = json.loads(
                text
            )

        except json.JSONDecodeError:

            start = text.find("{")
            end = text.rfind("}")

            if (
                start == -1
                or end == -1
                or end <= start
            ):

                raise ValueError(
                    "Topic agent returned invalid JSON."
                )

            try:

                data = json.loads(
                    text[
                        start:end + 1
                    ]
                )

            except json.JSONDecodeError as exc:

                raise ValueError(
                    "Could not parse topic agent response: "
                    f"{exc}"
                ) from exc

        # -----------------------------------------------------
        # Validate root object
        # -----------------------------------------------------

        if not isinstance(
            data,
            dict,
        ):

            return []

        topics = data.get(
            "topics",
            [],
        )

        if not isinstance(
            topics,
            list,
        ):

            return []

        cleaned_topics: List[
            Dict[str, Any]
        ] = []

        # -----------------------------------------------------
        # Clean every topic
        # -----------------------------------------------------

        for item in topics:

            if not isinstance(
                item,
                dict,
            ):

                continue

            topic = str(
                item.get(
                    "topic",
                    "",
                )
            ).strip()

            priority = str(
                item.get(
                    "priority",
                    "Medium",
                )
            ).strip()

            reason = str(
                item.get(
                    "reason",
                    "",
                )
            ).strip()

            # -------------------------------------------------
            # Skip invalid topic names
            # -------------------------------------------------

            if not topic:
                continue

            invalid_names = {
                "topic",
                "topic 1",
                "topic 2",
                "topic 3",
                "topic 4",
                "topic 5",
                "topic 6",
                "topic 7",
                "topic 8",
                "topic 9",
                "topic 10",
                "chapter",
                "document",
                "content",
            }

            if topic.lower() in invalid_names:
                continue

            # -------------------------------------------------
            # Validate priority
            # -------------------------------------------------

            if priority not in {
                "High",
                "Medium",
                "Low",
            }:

                priority = "Medium"

            # -------------------------------------------------
            # Add cleaned topic
            # -------------------------------------------------

            cleaned_topics.append(
                {
                    "topic": topic,
                    "priority": priority,
                    "reason": reason,
                }
            )

        # -----------------------------------------------------
        # Remove duplicate topics
        # -----------------------------------------------------

        unique_topics: List[
            Dict[str, Any]
        ] = []

        seen = set()

        for topic in cleaned_topics:

            key = topic[
                "topic"
            ].strip().lower()

            if key in seen:
                continue

            seen.add(key)

            unique_topics.append(
                topic
            )

        return unique_topics

    # =========================================================
    # NORMALIZE CHAPTER
    # =========================================================

    def _normalize_chapter(
        self,
        chapter: Any,
        index: int,
    ) -> Dict[str, str]:

        # -----------------------------------------------------
        # If chapter is a dictionary
        # -----------------------------------------------------

        if isinstance(
            chapter,
            dict,
        ):

            title = str(
                chapter.get(
                    "title",
                    chapter.get(
                        "name",
                        chapter.get(
                            "heading",
                            f"Section {index}",
                        ),
                    ),
                )
            ).strip()

            content = chapter.get(
                "content",
                "",
            )

            # -------------------------------------------------
            # Try other common content keys
            # -------------------------------------------------

            if not content:

                content = chapter.get(
                    "text",
                    "",
                )

            if not content:

                content = chapter.get(
                    "description",
                    "",
                )

            # -------------------------------------------------
            # If content is a list
            # -------------------------------------------------

            if isinstance(
                content,
                list,
            ):

                content = "\n".join(
                    str(item)
                    for item in content
                )

            # -------------------------------------------------
            # If content is a dictionary
            # -------------------------------------------------

            elif isinstance(
                content,
                dict,
            ):

                content = json.dumps(
                    content,
                    ensure_ascii=False,
                )

            else:

                content = str(
                    content
                )

            return {
                "title": title,
                "content": content.strip(),
            }

        # -----------------------------------------------------
        # If chapter is a string
        # -----------------------------------------------------

        if isinstance(
            chapter,
            str,
        ):

            content = chapter.strip()

            return {
                "title": f"Section {index}",
                "content": content,
            }

        # -----------------------------------------------------
        # Unknown chapter format
        # -----------------------------------------------------

        return {
            "title": f"Section {index}",
            "content": str(
                chapter
            ).strip(),
        }

    # =========================================================
    # GENERATE TOPICS FOR ONE CHAPTER
    # =========================================================

    def generate_for_chapter(
        self,
        chapter: Any,
        index: int = 1,
    ) -> List[Dict[str, Any]]:

        normalized = self._normalize_chapter(
            chapter,
            index,
        )

        title = normalized[
            "title"
        ]

        content = normalized[
            "content"
        ]

        # -----------------------------------------------------
        # No content
        # -----------------------------------------------------

        if not content:

            return []

        # -----------------------------------------------------
        # Build prompt
        # -----------------------------------------------------

        prompt = self._build_prompt(
            title,
            content,
        )

        # -----------------------------------------------------
        # Call LLM
        # -----------------------------------------------------

        try:

            raw_response = self.client.generate(
                prompt,
                max_tokens=2500,
                temperature=0.1,
                json_mode=True,
            )

            topics = self._parse_response(
                raw_response
            )

            return topics

        except Exception as exc:

            print(
                "Topic generation failed for "
                f"chapter '{title}': {exc}"
            )

            return []

    # =========================================================
    # RUN FOR ALL CHAPTERS
    # =========================================================

    def run(
        self,
        chapters: List[Any],
    ) -> List[Dict[str, Any]]:

        all_topics: List[
            Dict[str, Any]
        ] = []

        # -----------------------------------------------------
        # Validate chapters
        # -----------------------------------------------------

        if not chapters:

            return []

        # -----------------------------------------------------
        # Process every chapter
        # -----------------------------------------------------

        for index, chapter in enumerate(
            chapters,
            start=1,
        ):

            topics = self.generate_for_chapter(
                chapter,
                index,
            )

            all_topics.extend(
                topics
            )

        # -----------------------------------------------------
        # Remove duplicate topics across chapters
        # -----------------------------------------------------

        unique_topics: List[
            Dict[str, Any]
        ] = []

        seen_topics = set()

        for topic in all_topics:

            topic_name = str(
                topic.get(
                    "topic",
                    "",
                )
            ).strip()

            if not topic_name:
                continue

            normalized_name = (
                topic_name.lower()
            )

            if normalized_name in seen_topics:
                continue

            seen_topics.add(
                normalized_name
            )

            unique_topics.append(
                topic
            )

        # -----------------------------------------------------
        # Return FLAT topic list
        #
        # This is important because frontend/app.py expects:
        #
        # [
        #   {
        #       "topic": "...",
        #       "priority": "...",
        #       "reason": "..."
        #   }
        # ]
        # -----------------------------------------------------

        return unique_topics