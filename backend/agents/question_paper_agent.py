from __future__ import annotations

import json
from typing import Any, Dict

from backend.models.llm import LLMClient


class QuestionPaperAgent:
    """
    AI agent for analyzing previous/model question papers.

    It identifies:
    - repeated questions
    - important topics
    - question frequency
    - question type
    - priority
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
You are an academic question paper analysis assistant
for the Campus Mind system.

Analyze the following previous/model examination paper.

Question paper content:

{text[:15000]}

Your task is to identify the important questions and
topics present in the question paper.

Return ONLY valid JSON using exactly this structure:

{{
    "paper_type": "Previous Question Paper",
    "questions": [
        {{
            "question": "Question text",
            "topic": "Related academic topic",
            "question_type": "Descriptive",
            "frequency": 1,
            "priority": "High",
            "reason": "Reason for the priority"
        }}
    ],
    "important_topics": [
        {{
            "topic": "Topic name",
            "frequency": 2,
            "priority": "High",
            "reason": "Reason why this topic is important"
        }}
    ]
}}

Rules:

1. Use ONLY information present in the provided question
   paper.

2. Do not invent questions.

3. Preserve the meaning of the original questions.

4. If the same or nearly identical question appears
   multiple times, combine it into one question and
   increase its frequency.

5. Frequency must represent the number of times the same
   or nearly identical question appears in the provided
   content.

6. If a question appears only once, its frequency should
   be 1.

7. Priority MUST be one of:
   - High
   - Medium
   - Low

8. Question type should describe the question, such as:
   - Descriptive
   - Short Answer
   - Long Answer
   - Definition
   - Comparison
   - Problem Solving
   - Multiple Choice

9. Identify important topics based on the questions
   actually present in the paper.

10. Topic frequency should reflect how often questions
    related to that topic occur in the provided paper.

11. Do not claim that a question is repeated across
    different examination years unless those papers are
    actually included in the provided content.

12. Return valid JSON only.
"""

    # ========================================================
    # ANALYZE QUESTION PAPER
    # ========================================================

    def analyze(
        self,
        text: str
    ) -> Dict[str, Any]:

        if not text or not text.strip():

            return {
                "paper_type": "Unknown",
                "questions": [],
                "important_topics": [],
                "error": "No question paper text was provided."
            }

        prompt = self._build_prompt(
            text
        )

        try:

            raw_response = self.client.generate(
                prompt,
                max_tokens=5000,
                temperature=0.2,
                json_mode=True
            )

            response_text = raw_response.strip()

            # ------------------------------------------------
            # Remove markdown code fences if necessary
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
            # Validate questions
            # ------------------------------------------------

            questions = result.get(
                "questions",
                []
            )

            valid_questions = []

            if isinstance(
                questions,
                list
            ):

                for item in questions:

                    if not isinstance(
                        item,
                        dict
                    ):
                        continue

                    question = item.get(
                        "question",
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

                    frequency = item.get(
                        "frequency",
                        1
                    )

                    priority = item.get(
                        "priority",
                        ""
                    )

                    reason = item.get(
                        "reason",
                        ""
                    )

                    if not question:
                        continue

                    if not topic:
                        continue

                    if not question_type:
                        continue

                    if priority not in {
                        "High",
                        "Medium",
                        "Low"
                    }:
                        continue

                    try:
                        frequency = int(
                            frequency
                        )
                    except (
                        TypeError,
                        ValueError
                    ):
                        frequency = 1

                    if frequency < 1:
                        frequency = 1

                    valid_questions.append(
                        {
                            "question": question,
                            "topic": topic,
                            "question_type":
                                question_type,
                            "frequency":
                                frequency,
                            "priority":
                                priority,
                            "reason":
                                reason or
                                "Priority based on "
                                "question paper content."
                        }
                    )

            # ------------------------------------------------
            # Validate important topics
            # ------------------------------------------------

            topics = result.get(
                "important_topics",
                []
            )

            valid_topics = []

            if isinstance(
                topics,
                list
            ):

                for item in topics:

                    if not isinstance(
                        item,
                        dict
                    ):
                        continue

                    topic = item.get(
                        "topic",
                        ""
                    )

                    frequency = item.get(
                        "frequency",
                        1
                    )

                    priority = item.get(
                        "priority",
                        ""
                    )

                    reason = item.get(
                        "reason",
                        ""
                    )

                    if not topic:
                        continue

                    if priority not in {
                        "High",
                        "Medium",
                        "Low"
                    }:
                        continue

                    try:
                        frequency = int(
                            frequency
                        )
                    except (
                        TypeError,
                        ValueError
                    ):
                        frequency = 1

                    if frequency < 1:
                        frequency = 1

                    valid_topics.append(
                        {
                            "topic": topic,
                            "frequency":
                                frequency,
                            "priority":
                                priority,
                            "reason":
                                reason or
                                "Topic identified "
                                "from the question paper."
                        }
                    )

            # ------------------------------------------------
            # Return result
            # ------------------------------------------------

            return {
                "paper_type": result.get(
                    "paper_type",
                    "Previous Question Paper"
                ),
                "questions":
                    valid_questions,
                "important_topics":
                    valid_topics
            }

        except Exception as exc:

            print(
                "Question paper analysis failed:",
                exc
            )

            return {
                "paper_type":
                    "Unknown",
                "questions": [],
                "important_topics": [],
                "error": str(exc)
            }