from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional


# ============================================================
# PERSISTENT STORAGE
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

KNOWLEDGE_BASE_FILE = (
    BASE_DIR / "academic_knowledge_base.json"
)


class AcademicKnowledgeBase:
    """
    Persistent Academic Knowledge Base for Campus Mind.

    Stores:
    - Academic information
    - Question paper analysis
    - Complete extracted PDF content
    - Document metadata

    Features:
    - Persistent JSON storage
    - Survives backend restart
    - Duplicate protection by filename
    - Update existing document when same PDF is uploaded
    - Search across stored academic content
    - Filtering support
    - Dashboard statistics
    """

    # ========================================================
    # INITIALIZATION
    # ========================================================

    def __init__(self) -> None:

        self.documents: List[Dict[str, Any]] = []

        self._load()

    # ========================================================
    # LOAD JSON DATABASE
    # ========================================================

    def _load(self) -> None:

        if not KNOWLEDGE_BASE_FILE.exists():

            self.documents = []

            return

        try:

            with open(
                KNOWLEDGE_BASE_FILE,
                "r",
                encoding="utf-8",
            ) as file:

                data = json.load(file)

            if isinstance(data, list):

                self.documents = data

            else:

                self.documents = []

        except (
            json.JSONDecodeError,
            OSError,
            TypeError,
        ):

            self.documents = []

    # ========================================================
    # SAVE JSON DATABASE
    # ========================================================

    def _save(self) -> None:

        try:

            KNOWLEDGE_BASE_FILE.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            temporary_file = (
                KNOWLEDGE_BASE_FILE.with_suffix(
                    ".tmp"
                )
            )

            with open(
                temporary_file,
                "w",
                encoding="utf-8",
            ) as file:

                json.dump(
                    self.documents,
                    file,
                    indent=2,
                    ensure_ascii=False,
                )

            temporary_file.replace(
                KNOWLEDGE_BASE_FILE
            )

        except OSError as exc:

            raise RuntimeError(
                "Unable to save Academic Knowledge Base: "
                f"{exc}"
            ) from exc

    # ========================================================
    # ADD / UPDATE DOCUMENT
    # ========================================================

    def add_document(
        self,
        session_id: str,
        filename: str,
        document_type: str,
        academic_information: Optional[
            Dict[str, Any]
        ] = None,
        question_paper_analysis: Optional[
            Dict[str, Any]
        ] = None,
        extracted_content: Optional[
            Dict[str, Any]
        ] = None,
    ) -> Dict[str, Any]:

        clean_filename = str(
            filename or ""
        ).strip()

        clean_document_type = str(
            document_type or "Academic Document"
        ).strip()

        # ----------------------------------------------------
        # Build document
        # ----------------------------------------------------

        document: Dict[str, Any] = {

            "session_id":
                str(session_id or ""),

            "filename":
                clean_filename,

            "document_type":
                clean_document_type,

            "academic_information":
                academic_information
                if isinstance(
                    academic_information,
                    dict,
                )
                else {},

            "question_paper_analysis":
                question_paper_analysis
                if isinstance(
                    question_paper_analysis,
                    dict,
                )
                else {},

            "extracted_content":
                extracted_content
                if isinstance(
                    extracted_content,
                    dict,
                )
                else {},
        }

        # ====================================================
        # DUPLICATE CHECK
        # ====================================================

        existing_index: Optional[int] = None

        for index, existing_document in enumerate(
            self.documents
        ):

            if not isinstance(
                existing_document,
                dict,
            ):
                continue

            existing_filename = str(
                existing_document.get(
                    "filename",
                    "",
                )
            ).strip()

            existing_session_id = str(
                existing_document.get(
                    "session_id",
                    "",
                )
            ).strip()

            # ------------------------------------------------
            # Primary duplicate check:
            # SAME FILENAME
            # ------------------------------------------------

            same_filename = (

                bool(clean_filename)

                and bool(existing_filename)

                and
                existing_filename.lower()
                ==
                clean_filename.lower()
            )

            # ------------------------------------------------
            # Secondary duplicate check:
            # SAME SESSION ID
            # ------------------------------------------------

            same_session = (

                bool(session_id)

                and bool(existing_session_id)

                and
                existing_session_id
                ==
                str(session_id)
            )

            if same_filename or same_session:

                existing_index = index

                break

        # ====================================================
        # UPDATE EXISTING DOCUMENT
        # ====================================================

        if existing_index is not None:

            self.documents[
                existing_index
            ] = document

        # ====================================================
        # ADD NEW DOCUMENT
        # ====================================================

        else:

            self.documents.append(
                document
            )

        # ====================================================
        # SAVE IMMEDIATELY
        # ====================================================

        self._save()

        return document

    # ========================================================
    # GET ALL DOCUMENTS
    # ========================================================

    def get_documents(
        self,
    ) -> List[Dict[str, Any]]:

        return self.documents

    # ========================================================
    # GET DOCUMENT BY SESSION ID
    # ========================================================

    def get_document(
        self,
        session_id: str,
    ) -> Optional[Dict[str, Any]]:

        target_session = str(
            session_id or ""
        )

        for document in self.documents:

            if not isinstance(
                document,
                dict,
            ):
                continue

            if (
                str(
                    document.get(
                        "session_id",
                        "",
                    )
                )
                == target_session
            ):

                return document

        return None

    # ========================================================
    # GET DOCUMENT BY FILENAME
    # ========================================================

    def get_document_by_filename(
        self,
        filename: str,
    ) -> Optional[Dict[str, Any]]:

        target_filename = str(
            filename or ""
        ).strip().lower()

        if not target_filename:

            return None

        for document in self.documents:

            if not isinstance(
                document,
                dict,
            ):
                continue

            current_filename = str(
                document.get(
                    "filename",
                    "",
                )
            ).strip().lower()

            if (
                current_filename
                == target_filename
            ):

                return document

        return None

    # ========================================================
    # GET DOCUMENTS BY TYPE
    # ========================================================

    def get_documents_by_type(
        self,
        document_type: str,
    ) -> List[Dict[str, Any]]:

        target_type = str(
            document_type or ""
        ).strip().lower()

        return [

            document

            for document in self.documents

            if isinstance(
                document,
                dict,
            )

            and str(
                document.get(
                    "document_type",
                    "",
                )
            ).strip().lower()
            == target_type
        ]

    # ========================================================
    # GET ALL SUBJECTS
    # ========================================================

    def get_all_subjects(
        self,
    ) -> List[str]:

        subjects: List[str] = []

        for document in self.documents:

            if not isinstance(
                document,
                dict,
            ):
                continue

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

                subject_text = str(
                    subject
                ).strip()

                if (
                    subject_text
                    and subject_text
                    not in subjects
                ):

                    subjects.append(
                        subject_text
                    )

        return subjects

    # ========================================================
    # GET REGULATIONS
    # ========================================================

    def get_regulations(
        self,
    ) -> List[str]:

        regulations: List[str] = []

        for document in self.documents:

            if not isinstance(
                document,
                dict,
            ):
                continue

            academic_information = document.get(
                "academic_information",
                {},
            )

            if not isinstance(
                academic_information,
                dict,
            ):
                continue

            regulation = str(
                academic_information.get(
                    "regulation",
                    "",
                )
            ).strip()

            if (
                regulation
                and regulation not in regulations
            ):

                regulations.append(
                    regulation
                )

        return regulations

    # ========================================================
    # GET ACADEMIC YEARS
    # ========================================================

    def get_academic_years(
        self,
    ) -> List[str]:

        academic_years: List[str] = []

        for document in self.documents:

            if not isinstance(
                document,
                dict,
            ):
                continue

            academic_information = document.get(
                "academic_information",
                {},
            )

            if not isinstance(
                academic_information,
                dict,
            ):
                continue

            academic_year = str(
                academic_information.get(
                    "academic_year",
                    "",
                )
            ).strip()

            if (
                academic_year
                and academic_year
                not in academic_years
            ):

                academic_years.append(
                    academic_year
                )

        return academic_years

    # ========================================================
    # GET IMPORTANT TOPICS
    # ========================================================

    def get_question_paper_topics(
        self,
    ) -> List[Dict[str, Any]]:

        topics: List[Dict[str, Any]] = []

        for document in self.documents:

            if not isinstance(
                document,
                dict,
            ):
                continue

            analysis = document.get(
                "question_paper_analysis",
                {},
            )

            if not isinstance(
                analysis,
                dict,
            ):
                continue

            important_topics = analysis.get(
                "important_topics",
                [],
            )

            if not isinstance(
                important_topics,
                list,
            ):
                continue

            for topic in important_topics:

                if isinstance(
                    topic,
                    dict,
                ):

                    topics.append(
                        topic
                    )

        return topics

    # ========================================================
    # SEARCH
    # ========================================================

    def search(
        self,
        query: str,
    ) -> List[Dict[str, Any]]:

        search_query = str(
            query or ""
        ).strip().lower()

        if not search_query:

            return []

        results: List[Dict[str, Any]] = []

        for document in self.documents:

            if not isinstance(
                document,
                dict,
            ):
                continue

            searchable_parts: List[str] = []

            # ------------------------------------------------
            # Filename
            # ------------------------------------------------

            searchable_parts.append(
                str(
                    document.get(
                        "filename",
                        "",
                    )
                )
            )

            # ------------------------------------------------
            # Document type
            # ------------------------------------------------

            searchable_parts.append(
                str(
                    document.get(
                        "document_type",
                        "",
                    )
                )
            )

            # ------------------------------------------------
            # Academic information
            # ------------------------------------------------

            academic_information = document.get(
                "academic_information",
                {},
            )

            if isinstance(
                academic_information,
                dict,
            ):

                searchable_parts.append(
                    json.dumps(
                        academic_information,
                        ensure_ascii=False,
                    )
                )

            # ------------------------------------------------
            # Question paper analysis
            # ------------------------------------------------

            question_analysis = document.get(
                "question_paper_analysis",
                {},
            )

            if isinstance(
                question_analysis,
                dict,
            ):

                searchable_parts.append(
                    json.dumps(
                        question_analysis,
                        ensure_ascii=False,
                    )
                )

            # ------------------------------------------------
            # Extracted content
            # ------------------------------------------------

            extracted_content = document.get(
                "extracted_content",
                {},
            )

            if isinstance(
                extracted_content,
                dict,
            ):

                searchable_parts.append(
                    json.dumps(
                        extracted_content,
                        ensure_ascii=False,
                    )
                )

            searchable_text = " ".join(
                searchable_parts
            ).lower()

            if search_query in searchable_text:

                results.append(
                    document
                )

        return results

    # ========================================================
    # FILTER DOCUMENTS
    # ========================================================

    def filter_documents(
        self,
        subject: str = "",
        regulation: str = "",
        semester: str = "",
        branch: str = "",
        academic_year: str = "",
        document_type: str = "",
    ) -> List[Dict[str, Any]]:

        filtered_documents: List[
            Dict[str, Any]
        ] = []

        subject = str(
            subject or ""
        ).strip().lower()

        regulation = str(
            regulation or ""
        ).strip().lower()

        semester = str(
            semester or ""
        ).strip().lower()

        branch = str(
            branch or ""
        ).strip().lower()

        academic_year = str(
            academic_year or ""
        ).strip().lower()

        document_type = str(
            document_type or ""
        ).strip().lower()

        for document in self.documents:

            if not isinstance(
                document,
                dict,
            ):
                continue

            academic_information = document.get(
                "academic_information",
                {},
            )

            if not isinstance(
                academic_information,
                dict,
            ):

                academic_information = {}

            # ------------------------------------------------
            # SUBJECT
            # ------------------------------------------------

            if subject:

                subjects = academic_information.get(
                    "subjects",
                    [],
                )

                if isinstance(
                    subjects,
                    list,
                ):

                    subject_text = " ".join(
                        str(item)
                        for item in subjects
                    ).lower()

                else:

                    subject_text = str(
                        subjects
                    ).lower()

                if subject not in subject_text:

                    continue

            # ------------------------------------------------
            # REGULATION
            # ------------------------------------------------

            if regulation:

                value = str(
                    academic_information.get(
                        "regulation",
                        "",
                    )
                ).lower()

                if regulation not in value:

                    continue

            # ------------------------------------------------
            # SEMESTER
            # ------------------------------------------------

            if semester:

                value = str(
                    academic_information.get(
                        "semester",
                        "",
                    )
                ).lower()

                if semester not in value:

                    continue

            # ------------------------------------------------
            # BRANCH
            # ------------------------------------------------

            if branch:

                value = str(
                    academic_information.get(
                        "branch",
                        "",
                    )
                ).lower()

                if branch not in value:

                    continue

            # ------------------------------------------------
            # ACADEMIC YEAR
            # ------------------------------------------------

            if academic_year:

                value = str(
                    academic_information.get(
                        "academic_year",
                        "",
                    )
                ).lower()

                if academic_year not in value:

                    continue

            # ------------------------------------------------
            # DOCUMENT TYPE
            # ------------------------------------------------

            if document_type:

                value = str(
                    document.get(
                        "document_type",
                        "",
                    )
                ).lower()

                if document_type not in value:

                    continue

            filtered_documents.append(
                document
            )

        return filtered_documents

    # ========================================================
    # SUMMARY
    # ========================================================

    def get_summary(
        self,
    ) -> Dict[str, Any]:

        document_types: List[str] = []

        for document in self.documents:

            if not isinstance(
                document,
                dict,
            ):
                continue

            document_type = str(
                document.get(
                    "document_type",
                    "",
                )
            ).strip()

            if (
                document_type
                and document_type
                not in document_types
            ):

                document_types.append(
                    document_type
                )

        return {

            "total_documents":
                len(self.documents),

            "document_types":
                document_types,

            "subjects":
                self.get_all_subjects(),

            "regulations":
                self.get_regulations(),

            "academic_years":
                self.get_academic_years(),

            "question_paper_topics":
                self.get_question_paper_topics(),
        }

    # ========================================================
    # REMOVE DOCUMENT
    # ========================================================

    def remove_document(
        self,
        filename: str,
    ) -> bool:

        target_filename = str(
            filename or ""
        ).strip().lower()

        if not target_filename:

            return False

        original_count = len(
            self.documents
        )

        self.documents = [

            document

            for document in self.documents

            if not (
                isinstance(
                    document,
                    dict,
                )

                and str(
                    document.get(
                        "filename",
                        "",
                    )
                ).strip().lower()
                == target_filename
            )
        ]

        removed = (
            len(self.documents)
            < original_count
        )

        if removed:

            self._save()

        return removed

    # ========================================================
    # CLEAR KNOWLEDGE BASE
    # ========================================================

    def clear(self) -> None:

        self.documents.clear()

        self._save()


# ============================================================
# GLOBAL KNOWLEDGE BASE INSTANCE
# ============================================================

academic_knowledge_base = (
    AcademicKnowledgeBase()
)
