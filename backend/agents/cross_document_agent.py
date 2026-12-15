from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Set

from backend.models.llm import LLMClient


class CrossDocumentAgent:
    """
    Cross-document academic analysis agent for Campus Mind.

    Compares multiple processed academic documents and identifies:

    - subjects
    - repeated topics
    - repeated questions
    - important subjects
    - relationships between documents

    The output uses a consistent structured format so that
    the Exam Priority Agent can consume it safely.
    """

    def __init__(self) -> None:
        self.llm = LLMClient()

    # ========================================================
    # MAIN METHOD
    # ========================================================

    def run(
        self,
        documents: List[Dict[str, Any]],
    ) -> Dict[str, Any]:

        if not documents:
            return self.empty_result()

        prepared_documents = self.prepare_documents(
            documents
        )

        # ----------------------------------------------------
        # First try deterministic comparison.
        # ----------------------------------------------------

        deterministic_result = (
            self.build_deterministic_analysis(
                prepared_documents
            )
        )

        # ----------------------------------------------------
        # Use Gemini for deeper academic comparison.
        # ----------------------------------------------------

        try:

            llm_result = self.run_llm_analysis(
                prepared_documents
            )

            normalized_result = (
                self.normalize_result(
                    llm_result
                )
            )

            # ------------------------------------------------
            # Merge deterministic evidence with LLM analysis.
            # ------------------------------------------------

            final_result = (
                self.merge_results(
                    deterministic_result,
                    normalized_result,
                )
            )

            return final_result

        except Exception as exc:

            print(
                "Cross-document Gemini analysis failed."
            )

            print(
                f"Reason: {exc}"
            )

            print(
                "Returning deterministic cross-document analysis."
            )

            return deterministic_result

    # ========================================================
    # EMPTY RESULT
    # ========================================================

    @staticmethod
    def empty_result() -> Dict[str, Any]:

        return {
            "subjects": [],
            "repeated_topics": [],
            "repeated_questions": [],
            "important_subjects": [],
            "document_relationships": [],
        }

    # ========================================================
    # PREPARE DOCUMENTS
    # ========================================================

    def prepare_documents(
        self,
        documents: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:

        prepared: List[Dict[str, Any]] = []

        for document in documents:

            extracted_content = document.get(
                "extracted_content",
                {},
            )

            if not isinstance(
                extracted_content,
                dict,
            ):
                extracted_content = {}

            text = extracted_content.get(
                "text",
                "",
            )

            if not isinstance(
                text,
                str,
            ):
                text = str(text)

            chapters = extracted_content.get(
                "chapters",
                [],
            )

            if not isinstance(
                chapters,
                list,
            ):
                chapters = []

            chapter_text = self.chapter_text(
                chapters
            )

            complete_text = (
                f"{text}\n{chapter_text}"
            ).strip()

            academic_information = document.get(
                "academic_information",
                {},
            )

            if not isinstance(
                academic_information,
                dict,
            ):
                academic_information = {}

            question_paper_analysis = document.get(
                "question_paper_analysis",
                {},
            )

            if not isinstance(
                question_paper_analysis,
                dict,
            ):
                question_paper_analysis = {}

            prepared.append(
                {
                    "filename":
                        str(
                            document.get(
                                "filename",
                                "",
                            )
                        ),

                    "document_type":
                        str(
                            document.get(
                                "document_type",
                                "",
                            )
                        ),

                    "academic_information":
                        academic_information,

                    "question_paper_analysis":
                        question_paper_analysis,

                    "extracted_content":
                        extracted_content,

                    "complete_text":
                        complete_text,
                }
            )

        return prepared

    # ========================================================
    # CHAPTER TEXT
    # ========================================================

    @staticmethod
    def chapter_text(
        chapters: List[Any],
    ) -> str:

        parts: List[str] = []

        for chapter in chapters:

            if isinstance(
                chapter,
                str,
            ):

                parts.append(
                    chapter
                )

            elif isinstance(
                chapter,
                dict,
            ):

                for value in chapter.values():

                    if isinstance(
                        value,
                        str,
                    ):

                        parts.append(
                            value
                        )

        return "\n".join(
            parts
        )

    # ========================================================
    # DETERMINISTIC ANALYSIS
    # ========================================================

    def build_deterministic_analysis(
        self,
        documents: List[Dict[str, Any]],
    ) -> Dict[str, Any]:

        subjects: List[str] = []

        topic_documents: Dict[
            str,
            Set[int]
        ] = {}

        question_documents: Dict[
            str,
            Set[int]
        ] = {}

        question_display: Dict[
            str,
            str
        ] = {}

        # ----------------------------------------------------
        # Collect subjects, topics and questions.
        # ----------------------------------------------------

        for index, document in enumerate(
            documents
        ):

            academic_information = document.get(
                "academic_information",
                {},
            )

            if isinstance(
                academic_information,
                dict,
            ):

                document_subjects = (
                    academic_information.get(
                        "subjects",
                        [],
                    )
                )

                if isinstance(
                    document_subjects,
                    list,
                ):

                    for subject in document_subjects:

                        subject_text = self.clean_text(
                            subject
                        )

                        if (
                            subject_text
                            and subject_text
                            not in subjects
                        ):

                            subjects.append(
                                subject_text
                            )

            analysis = document.get(
                "question_paper_analysis",
                {},
            )

            if isinstance(
                analysis,
                dict,
            ):

                self.collect_topics(
                    analysis,
                    index,
                    topic_documents,
                )

                self.collect_questions(
                    analysis,
                    index,
                    question_documents,
                    question_display,
                )

            # ------------------------------------------------
            # Also extract obvious topics/questions from text.
            # ------------------------------------------------

            text = document.get(
                "complete_text",
                "",
            )

            if text:

                self.collect_text_topics(
                    text,
                    index,
                    topic_documents,
                )

                self.collect_text_questions(
                    text,
                    index,
                    question_documents,
                    question_display,
                )

        # ----------------------------------------------------
        # Repeated topics.
        # ----------------------------------------------------

        repeated_topics: List[
            Dict[str, Any]
        ] = []

        for topic, indexes in topic_documents.items():

            frequency = len(
                indexes
            )

            if frequency < 2:
                continue

            repeated_topics.append(
                {
                    "topic":
                        topic,

                    "frequency":
                        frequency,

                    "priority":
                        "High",

                    "reason":
                        "The topic appears in multiple supplied academic documents.",
                }
            )

        # ----------------------------------------------------
        # Repeated questions.
        # ----------------------------------------------------

        repeated_questions: List[
            Dict[str, Any]
        ] = []

        for normalized, indexes in (
            question_documents.items()
        ):

            frequency = len(
                indexes
            )

            if frequency < 2:
                continue

            question = question_display.get(
                normalized,
                normalized,
            )

            repeated_questions.append(
                {
                    "question":
                        question,

                    "frequency":
                        frequency,

                    "priority":
                        "High",

                    "reason":
                        "The same or a clearly equivalent question appears in multiple supplied documents.",
                }
            )

        # ----------------------------------------------------
        # Important subjects.
        # ----------------------------------------------------

        important_subjects: List[
            Dict[str, Any]
        ] = []

        subject_counts: Dict[
            str,
            int
        ] = {}

        for document in documents:

            academic_information = document.get(
                "academic_information",
                {},
            )

            if not isinstance(
                academic_information,
                dict,
            ):
                continue

            document_subjects = (
                academic_information.get(
                    "subjects",
                    [],
                )
            )

            if not isinstance(
                document_subjects,
                list,
            ):
                continue

            for subject in document_subjects:

                subject_text = self.clean_text(
                    subject
                )

                if subject_text:

                    subject_counts[
                        subject_text
                    ] = (
                        subject_counts.get(
                            subject_text,
                            0,
                        )
                        + 1
                    )

        for subject, frequency in (
            subject_counts.items()
        ):

            important_subjects.append(
                {
                    "subject":
                        subject,

                    "frequency":
                        frequency,

                    "reason":
                        "The subject is explicitly represented in the supplied academic documents.",
                }
            )

        # ----------------------------------------------------
        # Document relationships.
        # ----------------------------------------------------

        relationships: List[
            Dict[str, Any]
        ] = []

        if len(documents) >= 2:

            for first_index in range(
                len(documents)
            ):

                for second_index in range(
                    first_index + 1,
                    len(documents),
                ):

                    first = documents[
                        first_index
                    ]

                    second = documents[
                        second_index
                    ]

                    first_text = self.normalize_for_matching(
                        first.get(
                            "complete_text",
                            "",
                        )
                    )

                    second_text = self.normalize_for_matching(
                        second.get(
                            "complete_text",
                            "",
                        )
                    )

                    overlap = (
                        self.find_keyword_overlap(
                            first_text,
                            second_text,
                        )
                    )

                    if overlap:

                        relationships.append(
                            {
                                "document_1":
                                    first.get(
                                        "filename",
                                        "",
                                    ),

                                "document_2":
                                    second.get(
                                        "filename",
                                        "",
                                    ),

                                "relationship":
                                    (
                                        "Content overlap detected. "
                                        "Both documents contain related academic "
                                        "topics such as: "
                                        + ", ".join(
                                            overlap[:8]
                                        )
                                        + "."
                                    ),
                            }
                        )

        return {
            "subjects":
                subjects,

            "repeated_topics":
                sorted(
                    repeated_topics,
                    key=lambda item:
                        item.get(
                            "frequency",
                            0,
                        ),
                    reverse=True,
                ),

            "repeated_questions":
                sorted(
                    repeated_questions,
                    key=lambda item:
                        item.get(
                            "frequency",
                            0,
                        ),
                    reverse=True,
                ),

            "important_subjects":
                important_subjects,

            "document_relationships":
                relationships,
        }

    # ========================================================
    # COLLECT TOPICS
    # ========================================================

    def collect_topics(
        self,
        analysis: Dict[str, Any],
        document_index: int,
        topic_documents: Dict[
            str,
            Set[int]
        ],
    ) -> None:

        possible_fields = [
            "important_topics",
            "repeated_topics",
            "topics",
        ]

        for field in possible_fields:

            values = analysis.get(
                field,
                [],
            )

            if not isinstance(
                values,
                list,
            ):
                continue

            for value in values:

                if isinstance(
                    value,
                    dict,
                ):

                    topic = (
                        value.get(
                            "topic",
                            "",
                        )
                    )

                else:

                    topic = value

                topic_text = self.clean_text(
                    topic
                )

                if not topic_text:
                    continue

                normalized = self.normalize_for_matching(
                    topic_text
                )

                topic_documents.setdefault(
                    normalized,
                    set(),
                ).add(
                    document_index
                )

    # ========================================================
    # COLLECT QUESTIONS
    # ========================================================

    def collect_questions(
        self,
        analysis: Dict[str, Any],
        document_index: int,
        question_documents: Dict[
            str,
            Set[int]
        ],
        question_display: Dict[
            str,
            str
        ],
    ) -> None:

        possible_fields = [
            "important_questions",
            "repeated_questions",
            "questions",
        ]

        for field in possible_fields:

            values = analysis.get(
                field,
                [],
            )

            if not isinstance(
                values,
                list,
            ):
                continue

            for value in values:

                if isinstance(
                    value,
                    dict,
                ):

                    question = (
                        value.get(
                            "question",
                            "",
                        )
                    )

                else:

                    question = value

                question_text = self.clean_text(
                    question
                )

                if not question_text:
                    continue

                normalized = self.normalize_question(
                    question_text
                )

                question_documents.setdefault(
                    normalized,
                    set(),
                ).add(
                    document_index
                )

                question_display.setdefault(
                    normalized,
                    question_text,
                )

    # ========================================================
    # TEXT TOPICS
    # ========================================================

    def collect_text_topics(
        self,
        text: str,
        document_index: int,
        topic_documents: Dict[
            str,
            Set[int]
        ],
    ) -> None:

        known_topics = [
            "artificial intelligence",
            "machine learning",
            "supervised learning",
            "unsupervised learning",
            "classification",
            "regression",
            "neural networks",
            "deep learning",
            "natural language processing",
            "nlp",
            "tf-idf",
            "text analysis",
            "data quality",
            "model evaluation",
            "computer system",
            "operating system",
            "central processing unit",
            "cpu",
            "computer memory",
            "database",
            "computer networks",
        ]

        normalized_text = self.normalize_for_matching(
            text
        )

        for topic in known_topics:

            if topic in normalized_text:

                topic_documents.setdefault(
                    topic,
                    set(),
                ).add(
                    document_index
                )

    # ========================================================
    # TEXT QUESTIONS
    # ========================================================

    def collect_text_questions(
        self,
        text: str,
        document_index: int,
        question_documents: Dict[
            str,
            Set[int]
        ],
        question_display: Dict[
            str,
            str
        ],
    ) -> None:

        lines = text.splitlines()

        for line in lines:

            cleaned = self.clean_text(
                line
            )

            if not cleaned:
                continue

            # Ignore extremely long paragraphs.
            if len(cleaned) > 300:
                continue

            question_like = (
                "?" in cleaned
                or cleaned.lower().startswith(
                    (
                        "explain ",
                        "define ",
                        "describe ",
                        "differentiate ",
                        "discuss ",
                        "what is ",
                        "what are ",
                        "how does ",
                    )
                )
            )

            if not question_like:
                continue

            normalized = self.normalize_question(
                cleaned
            )

            if len(normalized) < 15:
                continue

            question_documents.setdefault(
                normalized,
                set(),
            ).add(
                document_index
            )

            question_display.setdefault(
                normalized,
                cleaned,
            )

    # ========================================================
    # LLM ANALYSIS
    # ========================================================

    def run_llm_analysis(
        self,
        documents: List[Dict[str, Any]],
    ) -> Dict[str, Any]:

        llm_documents = []

        for document in documents:

            # Limit text to avoid excessively large prompts.
            text = document.get(
                "complete_text",
                "",
            )

            if len(text) > 12000:

                text = text[:12000]

            llm_documents.append(
                {
                    "filename":
                        document.get(
                            "filename",
                            "",
                        ),

                    "document_type":
                        document.get(
                            "document_type",
                            "",
                        ),

                    "academic_information":
                        document.get(
                            "academic_information",
                            {},
                        ),

                    "question_paper_analysis":
                        document.get(
                            "question_paper_analysis",
                            {},
                        ),

                    "text":
                        text,
                }
            )

        documents_json = json.dumps(
            llm_documents,
            indent=2,
            ensure_ascii=False,
        )

        prompt = f"""
You are the Cross-Document Analysis Agent of Campus Mind.

Compare ALL supplied academic documents.

Identify genuine overlap between documents.

A topic is repeated only when the same or clearly
equivalent topic occurs in at least TWO documents.

A question is repeated only when the same or clearly
equivalent question occurs in at least TWO documents.

Do not invent information.

Return ONLY valid JSON.

Use exactly this structure:

{{
  "subjects": [],

  "repeated_topics": [
    {{
      "topic": "",
      "frequency": 0,
      "priority": "High",
      "reason": ""
    }}
  ],

  "repeated_questions": [
    {{
      "question": "",
      "frequency": 0,
      "priority": "High",
      "reason": ""
    }}
  ],

  "important_subjects": [
    {{
      "subject": "",
      "frequency": 0,
      "reason": ""
    }}
  ],

  "document_relationships": [
    {{
      "document_1": "",
      "document_2": "",
      "relationship": ""
    }}
  ]
}}

Frequency means the number of supplied documents
containing the topic/question.

Do not use string values where an object is required.

ACADEMIC DOCUMENTS:

{documents_json}
"""

        response = self.llm.generate(
            prompt=prompt,
            max_tokens=4000,
            temperature=0.1,
            json_mode=True,
        )

        return json.loads(
            response
        )

    # ========================================================
    # NORMALIZE LLM RESULT
    # ========================================================

    def normalize_result(
        self,
        result: Any,
    ) -> Dict[str, Any]:

        if not isinstance(
            result,
            dict,
        ):
            return self.empty_result()

        normalized = self.empty_result()

        # ----------------------------------------------------
        # Subjects
        # ----------------------------------------------------

        subjects = result.get(
            "subjects",
            [],
        )

        if isinstance(
            subjects,
            list,
        ):

            for subject in subjects:

                if isinstance(
                    subject,
                    str,
                ):

                    value = self.clean_text(
                        subject
                    )

                    if value:
                        normalized[
                            "subjects"
                        ].append(
                            value
                        )

                elif isinstance(
                    subject,
                    dict,
                ):

                    value = self.clean_text(
                        subject.get(
                            "subject",
                            "",
                        )
                    )

                    if value:
                        normalized[
                            "subjects"
                        ].append(
                            value
                        )

        # ----------------------------------------------------
        # Topics
        # ----------------------------------------------------

        normalized[
            "repeated_topics"
        ] = self.normalize_topics(
            result.get(
                "repeated_topics",
                [],
            )
        )

        # ----------------------------------------------------
        # Questions
        # ----------------------------------------------------

        normalized[
            "repeated_questions"
        ] = self.normalize_questions(
            result.get(
                "repeated_questions",
                [],
            )
        )

        # ----------------------------------------------------
        # Important subjects
        # ----------------------------------------------------

        normalized[
            "important_subjects"
        ] = self.normalize_subject_objects(
            result.get(
                "important_subjects",
                [],
            )
        )

        # ----------------------------------------------------
        # Relationships
        # ----------------------------------------------------

        normalized[
            "document_relationships"
        ] = self.normalize_relationships(
            result.get(
                "document_relationships",
                [],
            )
        )

        return normalized

    # ========================================================
    # NORMALIZE TOPICS
    # ========================================================

    def normalize_topics(
        self,
        values: Any,
    ) -> List[Dict[str, Any]]:

        output: List[
            Dict[str, Any]
        ] = []

        if not isinstance(
            values,
            list,
        ):
            return output

        for value in values:

            if isinstance(
                value,
                str,
            ):

                topic = self.clean_text(
                    value
                )

                if topic:

                    output.append(
                        {
                            "topic":
                                topic,

                            "frequency":
                                2,

                            "priority":
                                "High",

                            "reason":
                                "The topic appears across the supplied documents.",
                        }
                    )

            elif isinstance(
                value,
                dict,
            ):

                topic = self.clean_text(
                    value.get(
                        "topic",
                        "",
                    )
                )

                if not topic:
                    continue

                try:

                    frequency = int(
                        value.get(
                            "frequency",
                            2,
                        )
                    )

                except (
                    TypeError,
                    ValueError,
                ):

                    frequency = 2

                output.append(
                    {
                        "topic":
                            topic,

                        "frequency":
                            max(
                                frequency,
                                2,
                            ),

                        "priority":
                            self.priority(
                                value.get(
                                    "priority",
                                    "High",
                                )
                            ),

                        "reason":
                            self.clean_text(
                                value.get(
                                    "reason",
                                    "The topic appears across the supplied documents.",
                                )
                            ),
                    }
                )

        return output

    # ========================================================
    # NORMALIZE QUESTIONS
    # ========================================================

    def normalize_questions(
        self,
        values: Any,
    ) -> List[Dict[str, Any]]:

        output: List[
            Dict[str, Any]
        ] = []

        if not isinstance(
            values,
            list,
        ):
            return output

        for value in values:

            if isinstance(
                value,
                str,
            ):

                question = self.clean_text(
                    value
                )

                if question:

                    output.append(
                        {
                            "question":
                                question,

                            "frequency":
                                2,

                            "priority":
                                "High",

                            "reason":
                                "The question appears across the supplied documents.",
                        }
                    )

            elif isinstance(
                value,
                dict,
            ):

                question = self.clean_text(
                    value.get(
                        "question",
                        "",
                    )
                )

                if not question:
                    continue

                try:

                    frequency = int(
                        value.get(
                            "frequency",
                            2,
                        )
                    )

                except (
                    TypeError,
                    ValueError,
                ):

                    frequency = 2

                output.append(
                    {
                        "question":
                            question,

                        "frequency":
                            max(
                                frequency,
                                2,
                            ),

                        "priority":
                            self.priority(
                                value.get(
                                    "priority",
                                    "High",
                                )
                            ),

                        "reason":
                            self.clean_text(
                                value.get(
                                    "reason",
                                    "The question appears across the supplied documents.",
                                )
                            ),
                    }
                )

        return output

    # ========================================================
    # NORMALIZE SUBJECT OBJECTS
    # ========================================================

    def normalize_subject_objects(
        self,
        values: Any,
    ) -> List[Dict[str, Any]]:

        output: List[
            Dict[str, Any]
        ] = []

        if not isinstance(
            values,
            list,
        ):
            return output

        for value in values:

            if isinstance(
                value,
                str,
            ):

                subject = self.clean_text(
                    value
                )

                if subject:

                    output.append(
                        {
                            "subject":
                                subject,

                            "frequency":
                                1,

                            "reason":
                                "The subject is represented in the supplied documents.",
                        }
                    )

            elif isinstance(
                value,
                dict,
            ):

                subject = self.clean_text(
                    value.get(
                        "subject",
                        "",
                    )
                )

                if not subject:
                    continue

                try:

                    frequency = int(
                        value.get(
                            "frequency",
                            1,
                        )
                    )

                except (
                    TypeError,
                    ValueError,
                ):

                    frequency = 1

                output.append(
                    {
                        "subject":
                            subject,

                        "frequency":
                            max(
                                frequency,
                                1,
                            ),

                        "reason":
                            self.clean_text(
                                value.get(
                                    "reason",
                                    "The subject is represented in the supplied documents.",
                                )
                            ),
                    }
                )

        return output

    # ========================================================
    # NORMALIZE RELATIONSHIPS
    # ========================================================

    def normalize_relationships(
        self,
        values: Any,
    ) -> List[Dict[str, Any]]:

        output: List[
            Dict[str, Any]
        ] = []

        if not isinstance(
            values,
            list,
        ):
            return output

        for value in values:

            if not isinstance(
                value,
                dict,
            ):
                continue

            document_1 = self.clean_text(
                value.get(
                    "document_1",
                    value.get(
                        "source_document",
                        "",
                    ),
                )
            )

            document_2 = self.clean_text(
                value.get(
                    "document_2",
                    value.get(
                        "target_document",
                        "",
                    ),
                )
            )

            relationship = self.clean_text(
                value.get(
                    "relationship",
                    value.get(
                        "description",
                        "",
                    ),
                )
            )

            if (
                document_1
                and document_2
                and relationship
            ):

                output.append(
                    {
                        "document_1":
                            document_1,

                        "document_2":
                            document_2,

                        "relationship":
                            relationship,
                    }
                )

        return output

    # ========================================================
    # MERGE RESULTS
    # ========================================================

    def merge_results(
        self,
        deterministic: Dict[str, Any],
        llm_result: Dict[str, Any],
    ) -> Dict[str, Any]:

        result = self.empty_result()

        # ----------------------------------------------------
        # Subjects
        # ----------------------------------------------------

        result[
            "subjects"
        ] = self.unique_strings(
            deterministic.get(
                "subjects",
                [],
            )
            + llm_result.get(
                "subjects",
                [],
            )
        )

        # ----------------------------------------------------
        # Repeated topics
        # ----------------------------------------------------

        result[
            "repeated_topics"
        ] = self.merge_topic_lists(
            deterministic.get(
                "repeated_topics",
                [],
            ),
            llm_result.get(
                "repeated_topics",
                [],
            ),
        )

        # ----------------------------------------------------
        # Repeated questions
        # ----------------------------------------------------

        result[
            "repeated_questions"
        ] = self.merge_question_lists(
            deterministic.get(
                "repeated_questions",
                [],
            ),
            llm_result.get(
                "repeated_questions",
                [],
            ),
        )

        # ----------------------------------------------------
        # Important subjects
        # ----------------------------------------------------

        result[
            "important_subjects"
        ] = self.merge_subject_lists(
            deterministic.get(
                "important_subjects",
                [],
            ),
            llm_result.get(
                "important_subjects",
                [],
            ),
        )

        # ----------------------------------------------------
        # Relationships
        # ----------------------------------------------------

        result[
            "document_relationships"
        ] = self.merge_relationship_lists(
            deterministic.get(
                "document_relationships",
                [],
            ),
            llm_result.get(
                "document_relationships",
                [],
            ),
        )

        return result

    # ========================================================
    # MERGE TOPICS
    # ========================================================

    def merge_topic_lists(
        self,
        first: List[Dict[str, Any]],
        second: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:

        merged: Dict[
            str,
            Dict[str, Any]
        ] = {}

        for item in (
            first + second
        ):

            if not isinstance(
                item,
                dict,
            ):
                continue

            topic = self.clean_text(
                item.get(
                    "topic",
                    "",
                )
            )

            if not topic:
                continue

            key = self.normalize_for_matching(
                topic
            )

            if key not in merged:

                merged[key] = {
                    "topic":
                        topic,

                    "frequency":
                        int(
                            item.get(
                                "frequency",
                                2,
                            )
                        ),

                    "priority":
                        self.priority(
                            item.get(
                                "priority",
                                "High",
                            )
                        ),

                    "reason":
                        self.clean_text(
                            item.get(
                                "reason",
                                "",
                            )
                        ),
                }

            else:

                merged[key][
                    "frequency"
                ] = max(
                    merged[key][
                        "frequency"
                    ],
                    int(
                        item.get(
                            "frequency",
                            2,
                        )
                    ),
                )

        return sorted(
            merged.values(),
            key=lambda item:
                item.get(
                    "frequency",
                    0,
                ),
            reverse=True,
        )

    # ========================================================
    # MERGE QUESTIONS
    # ========================================================

    def merge_question_lists(
        self,
        first: List[Dict[str, Any]],
        second: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:

        merged: Dict[
            str,
            Dict[str, Any]
        ] = {}

        for item in (
            first + second
        ):

            if not isinstance(
                item,
                dict,
            ):
                continue

            question = self.clean_text(
                item.get(
                    "question",
                    "",
                )
            )

            if not question:
                continue

            key = self.normalize_question(
                question
            )

            if key not in merged:

                merged[key] = {
                    "question":
                        question,

                    "frequency":
                        int(
                            item.get(
                                "frequency",
                                2,
                            )
                        ),

                    "priority":
                        self.priority(
                            item.get(
                                "priority",
                                "High",
                            )
                        ),

                    "reason":
                        self.clean_text(
                            item.get(
                                "reason",
                                "",
                            )
                        ),
                }

            else:

                merged[key][
                    "frequency"
                ] = max(
                    merged[key][
                        "frequency"
                    ],
                    int(
                        item.get(
                            "frequency",
                            2,
                        )
                    ),
                )

        return sorted(
            merged.values(),
            key=lambda item:
                item.get(
                    "frequency",
                    0,
                ),
            reverse=True,
        )

    # ========================================================
    # MERGE SUBJECTS
    # ========================================================

    def merge_subject_lists(
        self,
        first: List[Dict[str, Any]],
        second: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:

        merged: Dict[
            str,
            Dict[str, Any]
        ] = {}

        for item in (
            first + second
        ):

            if not isinstance(
                item,
                dict,
            ):
                continue

            subject = self.clean_text(
                item.get(
                    "subject",
                    "",
                )
            )

            if not subject:
                continue

            key = self.normalize_for_matching(
                subject
            )

            if key not in merged:

                merged[key] = {
                    "subject":
                        subject,

                    "frequency":
                        int(
                            item.get(
                                "frequency",
                                1,
                            )
                        ),

                    "reason":
                        self.clean_text(
                            item.get(
                                "reason",
                                "",
                            )
                        ),
                }

            else:

                merged[key][
                    "frequency"
                ] = max(
                    merged[key][
                        "frequency"
                    ],
                    int(
                        item.get(
                            "frequency",
                            1,
                        )
                    ),
                )

        return list(
            merged.values()
        )

    # ========================================================
    # MERGE RELATIONSHIPS
    # ========================================================

    def merge_relationship_lists(
        self,
        first: List[Dict[str, Any]],
        second: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:

        merged: List[
            Dict[str, Any]
        ] = []

        seen = set()

        for item in (
            first + second
        ):

            if not isinstance(
                item,
                dict,
            ):
                continue

            document_1 = self.clean_text(
                item.get(
                    "document_1",
                    "",
                )
            )

            document_2 = self.clean_text(
                item.get(
                    "document_2",
                    "",
                )
            )

            relationship = self.clean_text(
                item.get(
                    "relationship",
                    "",
                )
            )

            if not (
                document_1
                and document_2
                and relationship
            ):
                continue

            key = (
                document_1.lower(),
                document_2.lower(),
            )

            if key in seen:
                continue

            seen.add(
                key
            )

            merged.append(
                {
                    "document_1":
                        document_1,

                    "document_2":
                        document_2,

                    "relationship":
                        relationship,
                }
            )

        return merged

    # ========================================================
    # TEXT MATCHING
    # ========================================================

    @staticmethod
    def normalize_for_matching(
        value: Any,
    ) -> str:

        text = str(
            value or ""
        ).lower()

        text = re.sub(
            r"[^a-z0-9\s-]",
            " ",
            text,
        )

        text = re.sub(
            r"\s+",
            " ",
            text,
        )

        return text.strip()

    @staticmethod
    def normalize_question(
        value: Any,
    ) -> str:

        text = (
            CrossDocumentAgent
            .normalize_for_matching(
                value
            )
        )

        prefixes = [
            "explain ",
            "define ",
            "describe ",
            "discuss ",
            "what is ",
            "what are ",
            "how does ",
            "how do ",
        ]

        for prefix in prefixes:

            if text.startswith(
                prefix
            ):

                text = text[
                    len(prefix):
                ]

                break

        return text.strip()

    # ========================================================
    # KEYWORD OVERLAP
    # ========================================================

    @staticmethod
    def find_keyword_overlap(
        first_text: str,
        second_text: str,
    ) -> List[str]:

        important_terms = [
            "artificial intelligence",
            "machine learning",
            "supervised learning",
            "unsupervised learning",
            "classification",
            "regression",
            "neural networks",
            "deep learning",
            "natural language processing",
            "nlp",
            "tf-idf",
            "text analysis",
            "data quality",
            "model evaluation",
            "computer system",
            "operating system",
            "central processing unit",
            "computer memory",
        ]

        overlap = []

        for term in important_terms:

            if (
                term in first_text
                and term in second_text
            ):

                overlap.append(
                    term.title()
                )

        return overlap

    # ========================================================
    # HELPERS
    # ========================================================

    @staticmethod
    def clean_text(
        value: Any,
    ) -> str:

        if value is None:
            return ""

        return str(
            value
        ).strip()

    @staticmethod
    def priority(
        value: Any,
    ) -> str:

        text = str(
            value or "High"
        ).strip().lower()

        if text == "medium":
            return "Medium"

        if text == "low":
            return "Low"

        return "High"

    @staticmethod
    def unique_strings(
        values: List[Any],
    ) -> List[str]:

        result: List[str] = []

        seen = set()

        for value in values:

            text = str(
                value
            ).strip()

            if not text:
                continue

            key = text.lower()

            if key in seen:
                continue

            seen.add(
                key
            )

            result.append(
                text
            )

        return result
        