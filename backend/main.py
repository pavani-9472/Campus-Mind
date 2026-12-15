from __future__ import annotations

import os
import shutil
import uuid
from pathlib import Path
from typing import Any, Dict

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from backend.agents.pdf_extractor import PDFExtractorAgent
from backend.agents.topic_agent import TopicAgent
from backend.agents.cross_document_agent import CrossDocumentAgent
from backend.agents.exam_priority_agent import ExamPriorityAgent

from backend.knowledge.academic_knowledge_base import academic_knowledge_base


# ============================================================
# APPLICATION
# ============================================================

app = FastAPI(
    title="Campus Mind API",
    description="AI-Powered Academic Document Analysis System",
    version="1.0.0",
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# DIRECTORIES
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

UPLOAD_DIR = BASE_DIR / "uploads"

UPLOAD_DIR.mkdir(
    exist_ok=True
)


# ============================================================
# SESSION STORAGE
# ============================================================

SESSIONS: Dict[str, Dict[str, Any]] = {}


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/")
async def root():

    return {
        "message": "Campus Mind backend is running.",
        "status": "success"
    }


# ============================================================
# UPLOAD PDF
# ============================================================

@app.post("/upload")
async def upload_pdf(
    file: UploadFile = File(...)
):

    if not file.filename:

        raise HTTPException(
            status_code=400,
            detail="No file selected."
        )

    if not file.filename.lower().endswith(".pdf"):

        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    session_id = str(
        uuid.uuid4()
    )

    safe_filename = Path(
        file.filename
    ).name

    file_path = (
        UPLOAD_DIR
        / f"{session_id}_{safe_filename}"
    )

    try:

        with file_path.open("wb") as buffer:

            shutil.copyfileobj(
                file.file,
                buffer
            )

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=f"Failed to save PDF: {exc}"
        )

    SESSIONS[session_id] = {

        "session_id":
            session_id,

        "filename":
            safe_filename,

        "file_path":
            str(file_path),

    }

    return {

        "message":
            "PDF uploaded successfully.",

        "session_id":
            session_id,

        "filename":
            safe_filename,

    }


# ============================================================
# PROCESS PDF
# ============================================================

@app.post("/process")
async def process_pdf(
    session_id: str
):

    """
    Process uploaded academic PDF.

    Pipeline:

        PDF
        ↓
        PDF Extraction
        ↓
        Topic Analysis
        ↓
        Knowledge Base
    """

    # --------------------------------------------------------
    # CHECK SESSION
    # --------------------------------------------------------

    session = SESSIONS.get(
        session_id
    )

    if not session:

        raise HTTPException(
            status_code=404,
            detail="Session not found."
        )

    file_path = session.get(
        "file_path"
    )

    if (
        not file_path
        or not os.path.exists(file_path)
    ):

        raise HTTPException(
            status_code=404,
            detail="Uploaded PDF not found."
        )

    # --------------------------------------------------------
    # STEP 1 — PDF EXTRACTION
    # --------------------------------------------------------

    try:

        print(
            "\n========================================"
        )

        print(
            "STEP 1: PDF EXTRACTION"
        )

        print(
            "========================================"
        )

        extractor = PDFExtractorAgent()

        extracted = extractor.extract(
            file_path
        )

        print(
            "PDF extraction completed successfully."
        )

    except Exception as exc:

        print(
            f"PDF extraction failed: {exc}"
        )

        raise HTTPException(
            status_code=500,
            detail=f"PDF extraction failed: {exc}"
        )

    # --------------------------------------------------------
    # CHECK EXTRACTION
    # --------------------------------------------------------

    if extracted.get("error"):

        raise HTTPException(
            status_code=422,
            detail=extracted["error"]
        )

    # --------------------------------------------------------
    # SAVE EXTRACTED DATA
    # --------------------------------------------------------

    session["extracted"] = extracted

    chapters = extracted.get(
        "chapters",
        []
    )

    # --------------------------------------------------------
    # STEP 2 — IMPORTANT TOPIC ANALYSIS
    # --------------------------------------------------------

    try:

        print(
            "\n========================================"
        )

        print(
            "STEP 2: IMPORTANT TOPIC ANALYSIS"
        )

        print(
            "========================================"
        )

        topic_agent = TopicAgent()

        topic_results = topic_agent.run(
            chapters
        )

        print(
            "Important topic analysis completed successfully."
        )

    except Exception as exc:

        print(
            f"Topic analysis failed: {exc}"
        )

        raise HTTPException(
            status_code=500,
            detail=
            f"Important topic analysis failed: {exc}"
        )

    # --------------------------------------------------------
    # SAVE TOPIC RESULTS
    # --------------------------------------------------------

    session["topic_results"] = topic_results

    # --------------------------------------------------------
    # STEP 10 — ACADEMIC KNOWLEDGE BASE
    # --------------------------------------------------------

    try:

        print(
            "\n========================================"
        )

        print(
            "STEP 10: ACADEMIC KNOWLEDGE BASE"
        )

        print(
            "========================================"
        )

        # ----------------------------------------------------
        # GET ACADEMIC INFORMATION
        # ----------------------------------------------------

        academic_information = (
            extracted.get(
                "academic_information",
                {}
            )
        )

        # ----------------------------------------------------
        # GET DOCUMENT TYPE
        # ----------------------------------------------------

        document_type = (
            extracted.get(
                "document_type",
                "Academic Document"
            )
        )

        # ----------------------------------------------------
        # GET QUESTION PAPER ANALYSIS
        # ----------------------------------------------------

        question_paper_analysis = (
            extracted.get(
                "question_paper_analysis",
                {}
            )
        )

        # ----------------------------------------------------
        # ADD DOCUMENT
        # ----------------------------------------------------

        academic_knowledge_base.add_document(

            session_id=session_id,

            filename=session.get(
                "filename",
                ""
            ),

            document_type=document_type,

            academic_information=
                academic_information,

            question_paper_analysis=
                question_paper_analysis,
                  
            extracted_content=
                extracted,


        )

        print(
            "Document added to Academic Knowledge Base successfully."
        )

    except Exception as exc:

        print(
            f"Knowledge Base update failed: {exc}"
        )

        raise HTTPException(
            status_code=500,
            detail=
            f"Knowledge Base update failed: {exc}"
        )

    # --------------------------------------------------------
    # RETURN RESULT
    # --------------------------------------------------------

    return {

        "message":
            "PDF processed successfully.",

        "session_id":
            session_id,

        "extracted":
            extracted,

        "topics":
            topic_results,

    }


# ============================================================
# KNOWLEDGE BASE
# ============================================================

@app.get("/knowledge")
async def get_knowledge():

    try:

        documents = (
            academic_knowledge_base.get_documents()
        )

        return {

            "message":
                "Academic Knowledge Base retrieved successfully.",

            "documents":
                documents,

            "total_documents":
                len(documents),

        }

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=
            f"Knowledge Base retrieval failed: {exc}"
        )
# ============================================================
# KNOWLEDGE BASE DEBUG
# ============================================================

@app.get("/knowledge/debug")
async def knowledge_debug():

    documents = (
        academic_knowledge_base.get_documents()
    )

    debug_documents = []

    for document in documents:

        extracted_content = document.get(
            "extracted_content",
            {}
        )

        if not isinstance(
            extracted_content,
            dict
        ):
            extracted_content = {}

        debug_documents.append({

            "filename":
                document.get(
                    "filename",
                    ""
                ),

            "document_type":
                document.get(
                    "document_type",
                    ""
                ),

            "has_extracted_content":
                bool(extracted_content),

            "extracted_keys":
                list(
                    extracted_content.keys()
                ),

        })

    return {

        "total_documents":
            len(documents),

        "documents":
            debug_documents,

    }

# ============================================================
# CROSS-DOCUMENT ANALYSIS
# ============================================================

@app.get("/cross-analysis")
async def cross_analysis():

    try:

        print(
            "\n========================================"
        )

        print(
            "STEP 23: CROSS-DOCUMENT ANALYSIS"
        )

        print(
            "========================================"
        )

        # ----------------------------------------------------
        # GET ALL DOCUMENTS
        # ----------------------------------------------------

        documents = (
            academic_knowledge_base.get_documents()
        )

        if not documents:

             return {
                "message":
                    "No documents available in the Academic Knowledge Base.",

                "documents_analyzed":
                    0,

                "analysis": {
                    "subjects": [],
                    "repeated_topics": [],
                    "repeated_questions": [],
                    "important_subjects": [],
                    "document_relationships": [],
                },
            }

        # ----------------------------------------------------
        # RUN CROSS-DOCUMENT AGENT
        # ----------------------------------------------------

        agent = CrossDocumentAgent()

        result = agent.run(
            documents
        )

        if not isinstance(
            result,
            dict
        ):

            raise RuntimeError(
                "Cross-document agent returned an invalid result."
            )

        if result.get("error"):

            raise HTTPException(
                status_code=422,
                detail=result["error"]
            )

        print(
            "Cross-document analysis completed successfully."
        )

        return {

            "message":
                "Cross-document analysis completed successfully.",

            "documents_analyzed":
                len(documents),

            "analysis":
                result,

        }

    except HTTPException:

        raise

    except Exception as exc:

        print(
            f"Cross-document analysis failed: {exc}"
        )

        raise HTTPException(
            status_code=500,
            detail=
            f"Cross-document analysis failed: {exc}"
        )


# ============================================================
# EXAM PRIORITY ANALYSIS
# ============================================================

@app.get("/exam-priority")
async def exam_priority():

    try:

        print(
            "\n========================================"
        )

        print(
            "STEP 25: EXAM PRIORITY ANALYSIS"
        )

        print(
            "========================================"
        )

        # ----------------------------------------------------
        # GET DOCUMENTS
        # ----------------------------------------------------

        documents = (
            academic_knowledge_base.get_documents()
        )

        if not documents:

            raise HTTPException(
                status_code=404,
                detail=
                "No documents available in the Academic Knowledge Base."
            )

        # ----------------------------------------------------
        # STEP 1 — CROSS-DOCUMENT ANALYSIS
        # ----------------------------------------------------

        print(
            "\nRunning cross-document analysis..."
        )

        cross_agent = CrossDocumentAgent()

        cross_analysis = cross_agent.run(
            documents
        )

        if not isinstance(
            cross_analysis,
            dict
        ):

            raise RuntimeError(
                "Cross-document analysis returned an invalid result."
            )

        if cross_analysis.get("error"):

            raise RuntimeError(
                cross_analysis["error"]
            )

        # ----------------------------------------------------
        # STEP 2 — EXAM PRIORITY ANALYSIS
        # ----------------------------------------------------

        print(
            "\nRunning exam priority analysis..."
        )

        priority_agent = ExamPriorityAgent()

        priority_result = priority_agent.run(
            cross_analysis
        )

        if not isinstance(
            priority_result,
            dict
        ):

            raise RuntimeError(
                "Exam priority agent returned an invalid result."
            )

        print(
            "Exam priority analysis completed successfully."
        )

        return {

            "message":
                "Exam priority analysis completed successfully.",

            "documents_analyzed":
                len(documents),

            "cross_document_analysis":
                cross_analysis,

            "exam_priority":
                priority_result,

        }

    except HTTPException:

        raise

    except Exception as exc:

        print(
            f"Exam priority analysis failed: {exc}"
        )

        raise HTTPException(
            status_code=500,
            detail=
            f"Exam priority analysis failed: {exc}"
        )


# ============================================================
# GET SESSION DATA
# ============================================================

@app.get("/session/{session_id}")
async def get_session(
    session_id: str
):

    session = SESSIONS.get(
        session_id
    )

    if not session:

        raise HTTPException(
            status_code=404,
            detail="Session not found."
        )

    return session

# ============================================================
# ACADEMIC SEARCH
# ============================================================

@app.get("/search")
async def search_academic_content(
    query: str,
):

    try:

        print(
            "\n========================================"
        )

        print(
            "ACADEMIC CONTENT SEARCH"
        )

        print(
            "========================================"
        )

        # ----------------------------------------------------
        # CHECK QUERY
        # ----------------------------------------------------

        query = query.strip()

        if not query:

            return {
                "message":
                    "Please enter a search query.",

                "query":
                    query,

                "results":
                    [],

                "total_results":
                    0,
            }

        # ----------------------------------------------------
        # SEARCH KNOWLEDGE BASE
        # ----------------------------------------------------

        results = (
            academic_knowledge_base.search(
                query
            )
        )

        print(
            f"Search query: {query}"
        )

        print(
            f"Search results: {len(results)}"
        )

        # ----------------------------------------------------
        # RETURN RESULTS
        # ----------------------------------------------------

        return {

            "message":
                "Academic search completed successfully.",

            "query":
                query,

            "results":
                results,

            "total_results":
                len(results),
        }

    except Exception as exc:

        print(
            f"Academic search failed: {exc}"
        )

        raise HTTPException(
            status_code=500,
            detail=
                f"Academic search failed: {exc}"
        )
# ============================================================
# ACADEMIC DOCUMENT FILTER
# ============================================================

@app.get("/filter")
async def filter_academic_documents(
    subject: str = "",
    regulation: str = "",
    semester: str = "",
    branch: str = "",
    academic_year: str = "",
    document_type: str = "",
):

    try:

        print(
            "\n========================================"
        )

        print(
            "ACADEMIC DOCUMENT FILTER"
        )

        print(
            "========================================"
        )

        # ----------------------------------------------------
        # FILTER KNOWLEDGE BASE
        # ----------------------------------------------------

        documents = (
            academic_knowledge_base.filter_documents(
                subject=subject,
                regulation=regulation,
                semester=semester,
                branch=branch,
                academic_year=academic_year,
                document_type=document_type,
            )
        )

        print(
            "Filters:"
        )

        print(
            f"Subject: {subject}"
        )

        print(
            f"Regulation: {regulation}"
        )

        print(
            f"Semester: {semester}"
        )

        print(
            f"Branch: {branch}"
        )

        print(
            f"Academic Year: {academic_year}"
        )

        print(
            f"Document Type: {document_type}"
        )

        print(
            f"Matching documents: {len(documents)}"
        )

        # ----------------------------------------------------
        # RETURN RESULTS
        # ----------------------------------------------------

        return {

            "message":
                "Academic document filtering completed successfully.",

            "filters": {

                "subject":
                    subject,

                "regulation":
                    regulation,

                "semester":
                    semester,

                "branch":
                    branch,

                "academic_year":
                    academic_year,

                "document_type":
                    document_type,
            },

            "documents":
                documents,

            "total_documents":
                len(documents),
        }

    except Exception as exc:

        print(
            f"Academic document filtering failed: {exc}"
        )

        raise HTTPException(
            status_code=500,
            detail=
                f"Academic document filtering failed: {exc}"
        )
# ============================================================
# RUN DIRECTLY
# ============================================================

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        "backend.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )