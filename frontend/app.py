from __future__ import annotations

from typing import Any, Dict, List

import requests
import streamlit as st


# ============================================================
# CAMPUS MIND
# AI-Powered Academic Document Analysis System
# ============================================================

BACKEND_URL = "https://campus-mind-nc0t.onrender.com"


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Campus Mind",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# PROFESSIONAL CSS
# ============================================================

st.markdown(
    """
    <style>
    :root {
        --cm-ink: #172033;
        --cm-muted: #344054;
        --cm-border: #e4e9f2;
        --cm-surface: #ffffff;
        --cm-primary: #4f46e5;
        --cm-primary-soft: #eef2ff;
        --cm-bg: #f5f7fb;
    }

    .stApp { background: var(--cm-bg); color: var(--cm-ink); }
    .block-container { padding-top: 6rem !important; padding-bottom: 3rem; max-width: 1460px; }
    h1, h2, h3, h4 { color: var(--cm-ink); letter-spacing: -0.025em; }
    p, [data-testid="stCaptionContainer"] { color: var(--cm-muted); }

    /* Improve contrast for secondary text across Streamlit widgets */
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stCaptionContainer"],
    [data-testid="stWidgetLabel"] label,
    [data-testid="stWidgetLabel"] p,
    [data-testid="stSelectbox"] label,
    [data-testid="stMultiSelect"] label,
    [data-testid="stTextInput"] label,
    [data-testid="stTextArea"] label,
    [data-testid="stNumberInput"] label,
    [data-testid="stDateInput"] label,
    [data-testid="stFileUploader"] label,
    [data-testid="stRadio"] label,
    [data-testid="stCheckbox"] label,
    [data-testid="stExpander"] summary,
    [data-testid="stTabs"] button,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #344054 !important;
    }

    input, textarea,
    [data-baseweb="select"] *,
    [data-testid="stFileUploader"] section,
    [data-testid="stFileUploader"] small,
    [data-testid="stMetricLabel"] {
        color: #344054 !important;
    }

    input::placeholder, textarea::placeholder {
        color: #475467 !important;
        opacity: 1 !important;
    }

    /* Keep headings and important values darker than supporting text */
    h1, h2, h3, h4, [data-testid="stMetricValue"] {
        color: var(--cm-ink) !important;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: #fff;
        border-right: 1px solid var(--cm-border);
    }
    [data-testid="stSidebar"] > div:first-child { padding-top: 1.4rem; }
    [data-testid="stSidebar"] h2 { color: var(--cm-ink); letter-spacing: -0.03em; }
    [data-testid="stSidebar"] .stButton > button {
        width: 100%; min-height: 43px; border-radius: 11px;
        border: 1px solid transparent; background: transparent;
        color: #344054; font-weight: 600; text-align: left;
        transition: background .18s ease, border-color .18s ease, color .18s ease;
    }
    [data-testid="stSidebar"] .stButton > button:hover {
        background: var(--cm-primary-soft); border-color: #d9ddff; color: #3730a3;
    }

    /* Buttons and controls */
    .stButton > button, .stDownloadButton > button {
        border-radius: 10px; font-weight: 650; min-height: 42px;
        transition: transform .15s ease, box-shadow .15s ease;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        box-shadow: 0 4px 12px rgba(31, 41, 55, .08);
    }
    input, textarea, [data-baseweb="select"] > div { border-radius: 10px !important; }

    /* Metric cards */
    [data-testid="stMetric"] {
        background: var(--cm-surface); border: 1px solid var(--cm-border);
        border-radius: 15px; padding: 17px 19px;
        box-shadow: 0 3px 12px rgba(16, 24, 40, .035);
        min-height: 112px;
    }
    [data-testid="stMetricLabel"] { color: var(--cm-muted); font-weight: 650; }
    [data-testid="stMetricValue"] { color: var(--cm-ink); font-weight: 800; letter-spacing: -0.035em; }
    [data-testid="stMetricDelta"] { font-weight: 600; }

    /* Containers, tabs, uploaders, alerts */
    [data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 15px; border-color: var(--cm-border); background: #fff;
    }
    [data-testid="stFileUploader"] { background: #fff; border: 1px dashed #cbd5e1; border-radius: 14px; padding: 8px; }
    [data-testid="stExpander"] { border: 1px solid var(--cm-border); border-radius: 12px; background: #fff; }
    [data-testid="stAlert"] { border-radius: 11px; }
    button[data-baseweb="tab"] { font-weight: 650; }
    hr { border-color: var(--cm-border); }

    /* Dashboard header and hero */
    .dashboard-title {
        font-size: clamp(2rem, 3vw, 2.65rem); line-height: 1.12;
        font-weight: 850; color: var(--cm-ink); letter-spacing: -0.045em;
        margin: .25rem 0 .45rem 0;
        display: block;
    }
    .dashboard-subtitle { color: var(--cm-muted); font-size: 1rem; margin-bottom: 1.35rem; }
    .cm-hero {
        position: relative; overflow: hidden; padding: 28px 30px;
        border-radius: 20px; border: 1px solid #dfe5ff;
        background: linear-gradient(120deg, #ffffff 0%, #f4f6ff 62%, #eef2ff 100%);
        box-shadow: 0 8px 24px rgba(46, 55, 110, .055); margin-bottom: 1.25rem;
    }
    .cm-eyebrow {
        display: inline-block; color: #4338ca; background: #e6eaff;
        border: 1px solid #d8deff; border-radius: 999px; padding: 5px 10px;
        font-size: .76rem; font-weight: 750; letter-spacing: .06em; text-transform: uppercase;
        margin-bottom: 12px;
    }
    .cm-hero h2 { margin: 0 0 9px 0; font-size: clamp(1.45rem, 2.2vw, 2rem); color: #18213b; letter-spacing: -.035em; }
    .cm-hero p { max-width: 850px; margin: 0; color: #344054; font-size: 1rem; line-height: 1.7; }
    .cm-feature-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin: 18px 0 8px; }
    .cm-feature {
        background: rgba(255,255,255,.88); border: 1px solid var(--cm-border);
        border-radius: 14px; padding: 17px 18px; min-height: 130px;
    }
    .cm-feature-icon { font-size: 1.35rem; margin-bottom: 9px; }
    .cm-feature h3 { margin: 0 0 6px; font-size: 1rem; color: #202a43; letter-spacing: -.015em; }
    .cm-feature p { margin: 0; color: #344054; font-size: .88rem; line-height: 1.55; }
    .cm-section-kicker { color: #344054; font-size: .78rem; font-weight: 750; text-transform: uppercase; letter-spacing: .09em; }
    .muted { color: var(--cm-muted); }

    @media (max-width: 850px) {
        .cm-hero { padding: 22px 20px; }
        .cm-feature-grid { grid-template-columns: 1fr; }
        .block-container { padding-left: 1rem; padding-right: 1rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# SESSION STATE
# ============================================================

DEFAULT_STATE = {
    "page": "Dashboard",
    "last_result": None,
    "processed_documents": [],
    "cross_analysis": None,
    "exam_priority": None,
    "search_result": None,
}

for key, value in DEFAULT_STATE.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_value(
    data: Any,
    key: str,
    default: Any = None,
) -> Any:

    if isinstance(data, dict):
        return data.get(key, default)

    return default


def normalize_list(value: Any) -> List[Any]:

    if isinstance(value, list):
        return value

    if value is None:
        return []

    return [value]


def get_academic_information(
    document: Dict[str, Any],
) -> Dict[str, Any]:

    value = document.get(
        "academic_information",
        {},
    )

    if isinstance(value, dict):
        return value

    return {}


def get_metadata_value(
    document: Dict[str, Any],
    key: str,
) -> str:

    academic_information = get_academic_information(
        document
    )

    value = academic_information.get(
        key,
        document.get(key, ""),
    )

    if isinstance(value, list):
        return ", ".join(
            str(item)
            for item in value
        )

    if isinstance(value, dict):
        return ", ".join(
            f"{k}: {v}"
            for k, v in value.items()
        )

    return str(value).strip()


def matches_filter(
    document: Dict[str, Any],
    key: str,
    selected_value: str,
) -> bool:

    if selected_value == "All":
        return True

    document_value = get_metadata_value(
        document,
        key,
    )

    return selected_value.lower() in document_value.lower()


def filter_documents_locally(
    documents: List[Dict[str, Any]],
    subject: str = "All",
    regulation: str = "All",
    semester: str = "All",
    branch: str = "All",
    academic_year: str = "All",
    document_type: str = "All",
) -> List[Dict[str, Any]]:

    filtered = []

    for document in documents:

        if not isinstance(document, dict):
            continue

        if not matches_filter(
            document,
            "subjects",
            subject,
        ):
            continue

        if not matches_filter(
            document,
            "regulation",
            regulation,
        ):
            continue

        if not matches_filter(
            document,
            "semester",
            semester,
        ):
            continue

        if not matches_filter(
            document,
            "branch",
            branch,
        ):
            continue

        if not matches_filter(
            document,
            "academic_year",
            academic_year,
        ):
            continue

        current_type = str(
            document.get(
                "document_type",
                "",
            )
        )

        if document_type != "All":

            if document_type.lower() not in current_type.lower():
                continue

        filtered.append(document)

    return filtered


def unique_filter_values(
    documents: List[Dict[str, Any]],
    key: str,
) -> List[str]:

    values = []

    for document in documents:

        if not isinstance(document, dict):
            continue

        value = get_metadata_value(
            document,
            key,
        )

        if not value:
            continue

        parts = [
            item.strip()
            for item in value.split(",")
            if item.strip()
        ]

        for part in parts:

            if part not in values:
                values.append(part)

    return sorted(
        values,
        key=lambda x: x.lower(),
    )


# ============================================================
# BACKEND FUNCTIONS
# ============================================================

def backend_available() -> bool:

    try:

        response = requests.get(
            f"{BACKEND_URL}/",
            timeout=5,
        )

        return response.status_code == 200

    except requests.RequestException:

        return False


def get_knowledge() -> Dict[str, Any] | None:

    try:

        response = requests.get(
            f"{BACKEND_URL}/knowledge",
            timeout=30,
        )

        if response.status_code != 200:
            return None

        return response.json()

    except requests.RequestException:

        return None


def upload_pdf(
    uploaded_file,
) -> Dict[str, Any] | None:

    try:

        files = {
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                "application/pdf",
            )
        }

        response = requests.post(
            f"{BACKEND_URL}/upload",
            files=files,
            timeout=120,
        )

        if response.status_code != 200:

            st.error(
                f"Upload failed: {response.text}"
            )

            return None

        return response.json()

    except requests.RequestException as exc:

        st.error(
            f"Backend connection error: {exc}"
        )

        return None


def process_pdf(
    session_id: str,
) -> Dict[str, Any] | None:

    try:

        response = requests.post(
            f"{BACKEND_URL}/process",
            params={
                "session_id": session_id
            },
            timeout=300,
        )

        if response.status_code != 200:

            st.error(
                f"Processing failed: {response.text}"
            )

            return None

        return response.json()

    except requests.RequestException as exc:

        st.error(
            f"Processing connection error: {exc}"
        )

        return None


def run_cross_analysis() -> Dict[str, Any] | None:

    try:

        response = requests.get(
            f"{BACKEND_URL}/cross-analysis",
            timeout=300,
        )

        if response.status_code != 200:

            try:
                error = response.json().get(
                    "detail",
                    response.text,
                )
            except Exception:
                error = response.text

            st.error(
                f"Cross-document analysis failed: {error}"
            )

            return None

        return response.json()

    except requests.RequestException as exc:

        st.error(
            f"Connection error: {exc}"
        )

        return None


def run_exam_priority() -> Dict[str, Any] | None:

    try:

        response = requests.get(
            f"{BACKEND_URL}/exam-priority",
            timeout=300,
        )

        if response.status_code != 200:

            try:
                error = response.json().get(
                    "detail",
                    response.text,
                )
            except Exception:
                error = response.text

            st.error(
                f"Exam priority analysis failed: {error}"
            )

            return None

        return response.json()

    except requests.RequestException as exc:

        st.error(
            f"Connection error: {exc}"
        )

        return None


def search_academic_content(
    query: str,
) -> Dict[str, Any] | None:

    try:

        response = requests.get(
            f"{BACKEND_URL}/search",
            params={
                "query": query
            },
            timeout=120,
        )

        if response.status_code != 200:

            try:
                error = response.json().get(
                    "detail",
                    response.text,
                )
            except Exception:
                error = response.text

            st.error(
                f"Search failed: {error}"
            )

            return None

        return response.json()

    except requests.RequestException as exc:

        st.error(
            f"Search connection error: {exc}"
        )

        return None


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown("## 🎓 Campus Mind")

    st.caption(
        "Intelligent Academic Analysis Platform"
    )

    st.divider()

    st.markdown("### MAIN MENU")

    if st.button(
        "🏠  Dashboard",
        use_container_width=True,
    ):
        st.session_state.page = "Dashboard"
        st.rerun()

    if st.button(
        "📤  Upload & Analyze",
        use_container_width=True,
    ):
        st.session_state.page = "Upload"
        st.rerun()

    if st.button(
        "🧠  Knowledge Base",
        use_container_width=True,
    ):
        st.session_state.page = "Knowledge Base"
        st.rerun()

    st.markdown("### AI INTELLIGENCE")

    if st.button(
        "🔗  Cross-Document Analysis",
        use_container_width=True,
    ):
        st.session_state.page = "Cross Analysis"
        st.rerun()

    if st.button(
        "🎯  Exam Priority",
        use_container_width=True,
    ):
        st.session_state.page = "Exam Priority"
        st.rerun()

    if st.button(
        "🔎  Academic Search",
        use_container_width=True,
    ):
        st.session_state.page = "Search"
        st.rerun()

    st.divider()

    st.markdown("### SYSTEM STATUS")

    if backend_available():

        st.success("● Backend Online")

    else:

        st.error("● Backend Offline")

        st.caption(
            "Start the backend using:"
        )

        st.code(
            "uvicorn backend.main:app --reload",
            language="bash",
        )

    st.divider()

    st.caption(
        "Campus Mind v1.0"
    )


# ============================================================
# DASHBOARD
# ============================================================

if st.session_state.page == "Dashboard":

    st.markdown(
        '<div class="dashboard-title">Campus Mind</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="dashboard-subtitle">'
        'Intelligent Academic Analysis Platform'
        '</div>',
        unsafe_allow_html=True,
    )

    # --------------------------------------------------------
    # HERO
    # --------------------------------------------------------

    st.markdown(
        """
        <section class="cm-hero">
            <div class="cm-eyebrow">Academic intelligence workspace</div>
            <h2>Study smarter with Campus Mind</h2>
            <p>
                Turn academic documents into organized knowledge. Explore important topics,
                compare question papers, discover recurring patterns, and plan exam preparation
                from one clear workspace.
            </p>
            <div class="cm-feature-grid">
                <article class="cm-feature">
                    <div class="cm-feature-icon">📄</div>
                    <h3>Document Analysis</h3>
                    <p>Upload syllabi, academic calendars, model papers, and previous question papers.</p>
                </article>
                <article class="cm-feature">
                    <div class="cm-feature-icon">🔗</div>
                    <h3>Cross-Document Insights</h3>
                    <p>Review recurring topics, repeated questions, and relationships across documents.</p>
                </article>
                <article class="cm-feature">
                    <div class="cm-feature-icon">🎯</div>
                    <h3>Exam Prioritization</h3>
                    <p>Focus revision with the priority topics, questions, and study guidance available.</p>
                </article>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    # --------------------------------------------------------
    # GET KNOWLEDGE BASE
    # --------------------------------------------------------
    # --------------------------------------------------------

    knowledge = get_knowledge()

    documents = []

    if knowledge:

        documents = get_value(
            knowledge,
            "documents",
            [],
        )

        if not isinstance(
            documents,
            list,
        ):
            documents = []

    total_documents = len(documents)

    # --------------------------------------------------------
    # CROSS ANALYSIS COUNTS
    # --------------------------------------------------------

    repeated_topics_count = 0
    repeated_questions_count = 0

    if st.session_state.cross_analysis:

        analysis = get_value(
            st.session_state.cross_analysis,
            "analysis",
            {},
        )

        if isinstance(
            analysis,
            dict,
        ):

            repeated_topics = get_value(
                analysis,
                "repeated_topics",
                [],
            )

            repeated_questions = get_value(
                analysis,
                "repeated_questions",
                [],
            )

            if isinstance(
                repeated_topics,
                list,
            ):
                repeated_topics_count = len(
                    repeated_topics
                )

            if isinstance(
                repeated_questions,
                list,
            ):
                repeated_questions_count = len(
                    repeated_questions
                )

    # --------------------------------------------------------
    # STATISTICS
    # --------------------------------------------------------

    st.markdown("### 📊 Academic Intelligence Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "📄 Documents",
            total_documents,
        )

    with col2:

        st.metric(
            "🧠 Knowledge Base",
            "Active",
        )

    with col3:

        st.metric(
            "🔁 Repeated Topics",
            repeated_topics_count,
        )

    with col4:

        st.metric(
            "❓ Repeated Questions",
            repeated_questions_count,
        )

    st.write("")

    # --------------------------------------------------------
    # QUICK ACTIONS
    # --------------------------------------------------------

    st.markdown("### ⚡ Quick Actions")

    q1, q2, q3 = st.columns(3)

    with q1:

        with st.container(border=True):

            st.markdown("#### 📤 Upload Documents")

            st.write(
                "Add academic PDFs and analyze their "
                "contents using the AI pipeline."
            )

            if st.button(
                "Open Upload",
                key="quick_upload",
                use_container_width=True,
            ):
                st.session_state.page = "Upload"
                st.rerun()

    with q2:

        with st.container(border=True):

            st.markdown("#### 🔗 Analyze Documents")

            st.write(
                "Compare available documents and detect "
                "repeated academic patterns."
            )

            if st.button(
                "Open Analysis",
                key="quick_analysis",
                use_container_width=True,
            ):
                st.session_state.page = "Cross Analysis"
                st.rerun()

    with q3:

        with st.container(border=True):

            st.markdown("#### 🎯 Exam Priority")

            st.write(
                "Generate high-priority topics and "
                "questions for exam preparation."
            )

            if st.button(
                "Open Exam Priority",
                key="quick_exam",
                use_container_width=True,
            ):
                st.session_state.page = "Exam Priority"
                st.rerun()

    st.write("")

    # --------------------------------------------------------
    # DOCUMENTS
    # --------------------------------------------------------

    st.markdown("### 📚 Academic Documents")

    if documents:

        for index, document in enumerate(
            documents,
            start=1,
        ):

            if not isinstance(
                document,
                dict,
            ):
                continue

            filename = get_value(
                document,
                "filename",
                f"Document {index}",
            )

            document_type = get_value(
                document,
                "document_type",
                "Academic Document",
            )

            with st.container(border=True):

                col1, col2 = st.columns(
                    [4, 1]
                )

                with col1:

                    st.markdown(
                        f"**📄 {filename}**"
                    )

                    st.caption(
                        str(document_type)
                    )

                with col2:

                    st.caption(
                        f"Document {index}"
                    )

    else:

        st.info(
            "No academic documents are currently available. "
            "Use **Upload & Analyze** to add documents."
        )


# ============================================================
# UPLOAD & ANALYZE
# ============================================================

elif st.session_state.page == "Upload":

    st.title("📤 Upload & Analyze")

    st.caption(
        "Upload academic PDF documents and process them "
        "through the Campus Mind AI pipeline."
    )

    with st.container(border=True):

        uploaded_files = st.file_uploader(
            "Choose PDF documents",
            type=["pdf"],
            accept_multiple_files=True,
            help="You can select one or multiple academic PDF files.",
        )

    if uploaded_files:

        st.success(
            f"{len(uploaded_files)} document(s) selected."
        )

        for file in uploaded_files:

            st.write(
                f"📄 **{file.name}**"
            )

    if st.button(
        "🚀 Upload & Analyze",
        type="primary",
        use_container_width=True,
    ):

        if not uploaded_files:

            st.warning(
                "Please select at least one PDF document."
            )

        elif not backend_available():

            st.error(
                "Backend is not running. "
                "Please start the FastAPI backend first."
            )

        else:

            progress = st.progress(0)

            status = st.empty()

            successful = 0

            total = len(uploaded_files)

            for index, uploaded_file in enumerate(
                uploaded_files
            ):

                status.info(
                    f"Uploading {uploaded_file.name}..."
                )

                upload_result = upload_pdf(
                    uploaded_file
                )

                if not upload_result:
                    continue

                session_id = get_value(
                    upload_result,
                    "session_id",
                )

                if not session_id:

                    st.error(
                        f"No session ID returned for "
                        f"{uploaded_file.name}."
                    )

                    continue

                status.info(
                    f"Analyzing {uploaded_file.name}..."
                )

                result = process_pdf(
                    session_id
                )

                if result:

                    successful += 1

                    st.session_state.last_result = result

                    st.session_state.processed_documents.append(
                        result
                    )

                progress.progress(
                    int(
                        ((index + 1) / total) * 100
                    )
                )

            if successful == total:

                status.success(
                    f"Successfully processed {successful} "
                    f"document(s)."
                )

            else:

                status.warning(
                    f"{successful} of {total} document(s) "
                    f"processed successfully."
                )

    # --------------------------------------------------------
    # LATEST RESULT
    # --------------------------------------------------------

    if st.session_state.last_result:

        st.divider()

        st.subheader(
            "📊 Latest Document Analysis"
        )

        result = st.session_state.last_result

        tab1, tab2, tab3 = st.tabs(
            [
                "📄 Extracted Information",
                "⭐ Important Topics",
                "🔍 Raw Result",
            ]
        )

        # ----------------------------------------------------
        # EXTRACTED INFORMATION
        # ----------------------------------------------------

        with tab1:

            extracted = get_value(
                result,
                "extracted",
                {},
            )

            if not isinstance(
                extracted,
                dict,
            ):

                st.info(
                    "No extracted information available."
                )

            else:

                academic_information = get_value(
                    extracted,
                    "academic_information",
                    {},
                )

                if academic_information:

                    st.markdown(
                        "### 📚 Academic Information"
                    )

                    if isinstance(
                        academic_information,
                        dict,
                    ):

                        for key, value in academic_information.items():

                            st.write(
                                f"**{str(key).replace('_', ' ').title()}:** "
                                f"{value}"
                            )

                chapters = get_value(
                    extracted,
                    "chapters",
                    [],
                )

                if chapters:

                    st.markdown(
                        "### 📖 Chapters / Sections"
                    )

                    for index, chapter in enumerate(
                        chapters,
                        start=1,
                    ):

                        with st.expander(
                            f"Section {index}"
                        ):

                            if isinstance(
                                chapter,
                                dict,
                            ):

                                for key, value in chapter.items():

                                    st.write(
                                        f"**{key}:**"
                                    )

                                    st.write(value)

                            else:

                                st.write(chapter)

        # ----------------------------------------------------
        # IMPORTANT TOPICS
        # ----------------------------------------------------

        with tab2:

            topics = get_value(
                result,
                "topics",
                [],
            )

            if isinstance(
                topics,
                dict,
            ):

                topics = topics.get(
                    "topics",
                    topics.get(
                        "important_topics",
                        [],
                    ),
                )

            if not topics:

                st.info(
                    "No important topics found."
                )

            else:

                for index, topic in enumerate(
                    topics,
                    start=1,
                ):

                    if isinstance(
                        topic,
                        dict,
                    ):

                        topic_name = topic.get(
                            "topic",
                            topic.get(
                                "name",
                                f"Topic {index}",
                            ),
                        )

                        st.markdown(
                            f"### {index}. {topic_name}"
                        )

                        if topic.get("priority"):

                            st.write(
                                f"**Priority:** "
                                f"{topic['priority']}"
                            )

                        if topic.get("reason"):

                            st.caption(
                                topic["reason"]
                            )

                    else:

                        st.write(
                            f"• {topic}"
                        )

        # ----------------------------------------------------
        # RAW RESULT
        # ----------------------------------------------------

        with tab3:

            st.json(result)


# ============================================================
# KNOWLEDGE BASE
# ============================================================

elif st.session_state.page == "Knowledge Base":

    st.title("🧠 Academic Knowledge Base")

    st.caption(
        "Explore and filter the academic documents stored "
        "in the Campus Mind knowledge base."
    )

    knowledge = get_knowledge()

    if not knowledge:

        st.error(
            "Unable to retrieve the Academic Knowledge Base."
        )

    else:

        documents = get_value(
            knowledge,
            "documents",
            [],
        )

        if not isinstance(
            documents,
            list,
        ):
            documents = []

        if not documents:

            st.info(
                "No documents are currently available."
            )

        else:

            # ------------------------------------------------
            # SUMMARY
            # ------------------------------------------------

            subjects = unique_filter_values(
                documents,
                "subjects",
            )

            document_types = sorted(
                list(
                    {
                        str(
                            document.get(
                                "document_type",
                                "Academic Document",
                            )
                        )
                        for document in documents
                        if isinstance(
                            document,
                            dict,
                        )
                    }
                )
            )

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "📄 Total Documents",
                    len(documents),
                )

            with col2:
                st.metric(
                    "📚 Subjects",
                    len(subjects),
                )

            with col3:
                st.metric(
                    "🗂️ Document Types",
                    len(document_types),
                )

            st.divider()

            # ------------------------------------------------
            # FILTERS
            # ------------------------------------------------

            st.subheader(
                "🔎 Filter Documents"
            )

            filter_col1, filter_col2, filter_col3 = (
                st.columns(3)
            )

            with filter_col1:

                selected_subject = st.selectbox(
                    "📚 Subject",
                    ["All"] + subjects,
                    key="kb_subject_filter",
                )

            with filter_col2:

                selected_regulation = st.selectbox(
                    "📘 Regulation",
                    ["All"]
                    + unique_filter_values(
                        documents,
                        "regulation",
                    ),
                    key="kb_regulation_filter",
                )

            with filter_col3:

                selected_semester = st.selectbox(
                    "🎓 Semester",
                    ["All"]
                    + unique_filter_values(
                        documents,
                        "semester",
                    ),
                    key="kb_semester_filter",
                )

            filter_col4, filter_col5, filter_col6 = (
                st.columns(3)
            )

            with filter_col4:

                selected_branch = st.selectbox(
                    "🌳 Branch",
                    ["All"]
                    + unique_filter_values(
                        documents,
                        "branch",
                    ),
                    key="kb_branch_filter",
                )

            with filter_col5:

                selected_academic_year = st.selectbox(
                    "📅 Academic Year",
                    ["All"]
                    + unique_filter_values(
                        documents,
                        "academic_year",
                    ),
                    key="kb_year_filter",
                )

            with filter_col6:

                selected_document_type = st.selectbox(
                    "📄 Document Type",
                    ["All"] + document_types,
                    key="kb_type_filter",
                )

            if st.button(
                "🔄 Clear Filters",
                use_container_width=True,
            ):

                st.session_state.kb_subject_filter = "All"
                st.session_state.kb_regulation_filter = "All"
                st.session_state.kb_semester_filter = "All"
                st.session_state.kb_branch_filter = "All"
                st.session_state.kb_year_filter = "All"
                st.session_state.kb_type_filter = "All"

                st.rerun()

            filtered_documents = filter_documents_locally(
                documents=documents,
                subject=selected_subject,
                regulation=selected_regulation,
                semester=selected_semester,
                branch=selected_branch,
                academic_year=selected_academic_year,
                document_type=selected_document_type,
            )

            st.divider()

            st.info(
                f"Showing **{len(filtered_documents)}** "
                f"of **{len(documents)}** documents."
            )

            # ------------------------------------------------
            # DOCUMENTS
            # ------------------------------------------------

            if not filtered_documents:

                st.warning(
                    "No documents match the selected filters."
                )

            else:

                for index, document in enumerate(
                    filtered_documents,
                    start=1,
                ):

                    if not isinstance(
                        document,
                        dict,
                    ):
                        continue

                    filename = get_value(
                        document,
                        "filename",
                        f"Document {index}",
                    )

                    document_type = get_value(
                        document,
                        "document_type",
                        "Academic Document",
                    )

                    with st.expander(
                        f"📄 {filename}",
                        expanded=False,
                    ):

                        st.write(
                            f"**Document Type:** {document_type}"
                        )

                        academic_information = get_value(
                            document,
                            "academic_information",
                            {},
                        )

                        if academic_information:

                            st.markdown(
                                "### 📚 Academic Information"
                            )

                            if isinstance(
                                academic_information,
                                dict,
                            ):

                                for key, value in academic_information.items():

                                    st.write(
                                        f"**"
                                        f"{str(key).replace('_', ' ').title()}"
                                        f":**"
                                    )

                                    if isinstance(
                                        value,
                                        list,
                                    ):

                                        for item in value:
                                            st.write(
                                                f"• {item}"
                                            )

                                    else:

                                        st.write(value)

                        question_analysis = get_value(
                            document,
                            "question_paper_analysis",
                            {},
                        )

                        if question_analysis:

                            st.markdown(
                                "### ❓ Question Paper Analysis"
                            )

                            if isinstance(
                                question_analysis,
                                dict,
                            ):

                                for key, value in question_analysis.items():

                                    st.write(
                                        f"**"
                                        f"{str(key).replace('_', ' ').title()}"
                                        f":**"
                                    )

                                    if isinstance(
                                        value,
                                        list,
                                    ):

                                        for item in value:

                                            if isinstance(
                                                item,
                                                dict,
                                            ):

                                                topic_name = item.get(
                                                    "topic",
                                                    item.get(
                                                        "question",
                                                        item.get(
                                                            "name",
                                                            "",
                                                        ),
                                                    ),
                                                )

                                                if topic_name:
                                                    st.write(
                                                        f"• {topic_name}"
                                                    )

                                                if item.get(
                                                    "priority"
                                                ):

                                                    st.caption(
                                                        f"Priority: "
                                                        f"{item['priority']}"
                                                    )

                                            else:

                                                st.write(
                                                    f"• {item}"
                                                )

                                    else:

                                        st.write(value)

                        extracted_content = get_value(
                            document,
                            "extracted_content",
                            {},
                        )

                        if extracted_content:

                            st.markdown(
                                "### 📄 Extracted Content"
                            )

                            text = get_value(
                                extracted_content,
                                "text",
                                "",
                            )

                            if text:

                                if len(text) > 3000:

                                    st.write(
                                        text[:3000]
                                    )

                                    st.caption(
                                        "Showing first 3,000 characters."
                                    )

                                else:

                                    st.write(text)

                            chapters = get_value(
                                extracted_content,
                                "chapters",
                                [],
                            )

                            if chapters:

                                st.markdown(
                                    "### 📖 Chapters / Sections"
                                )

                                for chapter_index, chapter in enumerate(
                                    chapters,
                                    start=1,
                                ):

                                    with st.expander(
                                        f"Section {chapter_index}"
                                    ):

                                        if isinstance(
                                            chapter,
                                            dict,
                                        ):

                                            for key, value in chapter.items():

                                                st.write(
                                                    f"**{key}:**"
                                                )

                                                st.write(value)

                                        else:

                                            st.write(chapter)


# ============================================================
# CROSS-DOCUMENT ANALYSIS
# ============================================================

elif st.session_state.page == "Cross Analysis":

    st.title("🔗 Cross-Document Analysis")

    st.caption(
        "Compare academic documents to discover repeated "
        "topics, questions, important subjects and relationships."
    )

    if st.button(
        "🔎 Run Cross-Document Analysis",
        type="primary",
        use_container_width=True,
    ):

        with st.spinner(
            "Analyzing academic documents..."
        ):

            result = run_cross_analysis()

        if result:

            st.session_state.cross_analysis = result

            st.success(
                "Cross-document analysis completed."
            )

            st.rerun()

    if st.session_state.cross_analysis:

        result = st.session_state.cross_analysis

        analysis = get_value(
            result,
            "analysis",
            {},
        )

        if isinstance(
            analysis,
            dict,
        ):

            documents_analyzed = get_value(
                result,
                "documents_analyzed",
                0,
            )

            st.metric(
                "📄 Documents Analyzed",
                documents_analyzed,
            )

            st.divider()

            # ------------------------------------------------
            # SUBJECTS
            # ------------------------------------------------

            st.subheader("📚 Subjects")

            subjects = get_value(
                analysis,
                "subjects",
                [],
            )

            if subjects:

                for subject in subjects:

                    if isinstance(
                        subject,
                        dict,
                    ):

                        st.write(
                            f"• {subject.get('subject', '')}"
                        )

                    else:

                        st.write(
                            f"• {subject}"
                        )

            else:

                st.info(
                    "No subjects found."
                )

            # ------------------------------------------------
            # REPEATED TOPICS
            # ------------------------------------------------

            st.subheader(
                "🔁 Repeated Topics"
            )

            repeated_topics = get_value(
                analysis,
                "repeated_topics",
                [],
            )

            if not repeated_topics:

                st.info(
                    "No repeated topics found."
                )

            else:

                for index, topic in enumerate(
                    repeated_topics,
                    start=1,
                ):

                    if isinstance(
                        topic,
                        dict,
                    ):

                        topic_name = topic.get(
                            "topic",
                            f"Topic {index}",
                        )

                        with st.container(border=True):

                            st.markdown(
                                f"### {index}. {topic_name}"
                            )

                            col1, col2 = st.columns(2)

                            with col1:

                                st.write(
                                    f"**Frequency:** "
                                    f"{topic.get('frequency', 0)} "
                                    f"documents"
                                )

                            with col2:

                                st.write(
                                    f"**Priority:** "
                                    f"{topic.get('priority', 'Not specified')}"
                                )

                            if topic.get("reason"):

                                st.caption(
                                    topic["reason"]
                                )

                    else:

                        st.write(
                            f"• {topic}"
                        )

            # ------------------------------------------------
            # REPEATED QUESTIONS
            # ------------------------------------------------

            st.subheader(
                "❓ Repeated Questions"
            )

            repeated_questions = get_value(
                analysis,
                "repeated_questions",
                [],
            )

            if not repeated_questions:

                st.info(
                    "No repeated questions found."
                )

            else:

                for index, question in enumerate(
                    repeated_questions,
                    start=1,
                ):

                    if isinstance(
                        question,
                        dict,
                    ):

                        with st.container(border=True):

                            st.markdown(
                                f"**{index}. "
                                f"{question.get('question', '')}**"
                            )

                            st.write(
                                f"Frequency: "
                                f"**{question.get('frequency', 0)} "
                                f"documents**"
                            )

                            if question.get("priority"):

                                st.write(
                                    f"Priority: "
                                    f"**{question['priority']}**"
                                )

                            if question.get("reason"):

                                st.caption(
                                    question["reason"]
                                )

                    else:

                        st.write(
                            f"• {question}"
                        )

            # ------------------------------------------------
            # IMPORTANT SUBJECTS
            # ------------------------------------------------

            st.subheader(
                "⭐ Important Subjects"
            )

            important_subjects = get_value(
                analysis,
                "important_subjects",
                [],
            )

            if not important_subjects:

                st.info(
                    "No important subjects found."
                )

            else:

                for subject in important_subjects:

                    if isinstance(
                        subject,
                        dict,
                    ):

                        with st.container(border=True):

                            st.markdown(
                                f"**"
                                f"{subject.get('subject', '')}"
                                f"**"
                            )

                            if subject.get("frequency") is not None:

                                st.write(
                                    f"Frequency: "
                                    f"{subject['frequency']}"
                                )

                            if subject.get("reason"):

                                st.caption(
                                    subject["reason"]
                                )

                    else:

                        st.write(
                            f"• {subject}"
                        )

            # ------------------------------------------------
            # RELATIONSHIPS
            # ------------------------------------------------

            st.subheader(
                "🔗 Document Relationships"
            )

            relationships = get_value(
                analysis,
                "document_relationships",
                [],
            )

            if not relationships:

                st.info(
                    "No relationships found."
                )

            else:

                for relationship in relationships:

                    if not isinstance(
                        relationship,
                        dict,
                    ):
                        continue

                    document_1 = relationship.get(
                        "document_1",
                        relationship.get(
                            "source_document",
                            "Document 1",
                        ),
                    )

                    document_2 = relationship.get(
                        "document_2",
                        relationship.get(
                            "target_document",
                            "Document 2",
                        ),
                    )

                    relationship_text = relationship.get(
                        "relationship",
                        relationship.get(
                            "description",
                            "",
                        ),
                    )

                    relationship_type = relationship.get(
                        "relationship_type",
                        "",
                    )

                    with st.container(border=True):

                        st.markdown(
                            f"### {document_1} ↔ {document_2}"
                        )

                        if relationship_type:

                            st.write(
                                f"**Relationship Type:** "
                                f"{relationship_type}"
                            )

                        st.write(
                            relationship_text
                        )


# ============================================================
# EXAM PRIORITY
# ============================================================

elif st.session_state.page == "Exam Priority":

    st.title("🎯 Exam Priority Analysis")

    st.caption(
        "Identify high-priority topics and questions from "
        "the available academic documents."
    )

    if st.button(
        "🎯 Run Exam Priority Analysis",
        type="primary",
        use_container_width=True,
    ):

        with st.spinner(
            "Generating exam priority analysis..."
        ):

            result = run_exam_priority()

        if result:

            st.session_state.exam_priority = result

            cross_result = get_value(
                result,
                "cross_document_analysis",
                None,
            )

            if cross_result:

                st.session_state.cross_analysis = {
                    "analysis": cross_result,
                    "documents_analyzed": get_value(
                        result,
                        "documents_analyzed",
                        0,
                    ),
                }

            st.success(
                "Exam priority analysis completed."
            )

            st.rerun()

    if st.session_state.exam_priority:

        result = st.session_state.exam_priority

        priority = get_value(
            result,
            "exam_priority",
            {},
        )

        if isinstance(
            priority,
            dict,
        ):

            # ------------------------------------------------
            # HIGH PRIORITY TOPICS
            # ------------------------------------------------

            st.subheader(
                "🔥 High Priority Topics"
            )

            high_topics = priority.get(
                "high_priority_topics",
                [],
            )

            if not high_topics:

                st.info(
                    "No high-priority topics found."
                )

            else:

                for index, topic in enumerate(
                    high_topics,
                    start=1,
                ):

                    if isinstance(
                        topic,
                        dict,
                    ):

                        name = topic.get(
                            "topic",
                            topic.get(
                                "name",
                                f"Topic {index}",
                            ),
                        )

                        with st.container(border=True):

                            st.markdown(
                                f"### {index}. {name}"
                            )

                            if topic.get("frequency") is not None:

                                st.write(
                                    f"Frequency: "
                                    f"**{topic['frequency']}**"
                                )

                            if topic.get("reason"):

                                st.caption(
                                    topic["reason"]
                                )

                    else:

                        st.write(
                            f"• {topic}"
                        )

            # ------------------------------------------------
            # MEDIUM PRIORITY TOPICS
            # ------------------------------------------------

            st.subheader(
                "🟡 Medium Priority Topics"
            )

            medium_topics = priority.get(
                "medium_priority_topics",
                [],
            )

            if not medium_topics:

                st.info(
                    "No medium-priority topics found."
                )

            else:

                for topic in medium_topics:

                    if isinstance(
                        topic,
                        dict,
                    ):

                        st.write(
                            f"• {topic.get('topic', topic.get('name', ''))}"
                        )

                    else:

                        st.write(
                            f"• {topic}"
                        )

            # ------------------------------------------------
            # HIGH PRIORITY QUESTIONS
            # ------------------------------------------------

            st.subheader(
                "🔥 High Priority Questions"
            )

            high_questions = priority.get(
                "high_priority_questions",
                [],
            )

            if not high_questions:

                st.info(
                    "No high-priority questions found."
                )

            else:

                for index, question in enumerate(
                    high_questions,
                    start=1,
                ):

                    if isinstance(
                        question,
                        dict,
                    ):

                        with st.container(border=True):

                            st.markdown(
                                f"**{index}. "
                                f"{question.get('question', '')}**"
                            )

                            if question.get("frequency") is not None:

                                st.write(
                                    f"Frequency: "
                                    f"{question['frequency']}"
                                )

                            if question.get("reason"):

                                st.caption(
                                    question["reason"]
                                )

                    else:

                        st.write(
                            f"• {question}"
                        )

            # ------------------------------------------------
            # MEDIUM PRIORITY QUESTIONS
            # ------------------------------------------------

            st.subheader(
                "🟡 Medium Priority Questions"
            )

            medium_questions = priority.get(
                "medium_priority_questions",
                [],
            )

            if not medium_questions:

                st.info(
                    "No medium-priority questions found."
                )

            else:

                for question in medium_questions:

                    if isinstance(
                        question,
                        dict,
                    ):

                        st.write(
                            f"• {question.get('question', '')}"
                        )

                    else:

                        st.write(
                            f"• {question}"
                        )

            # ------------------------------------------------
            # STUDY RECOMMENDATION
            # ------------------------------------------------

            st.subheader(
                "📖 Study Recommendation"
            )

            recommendations = priority.get(
                "study_recommendation",
                priority.get(
                    "study_recommendations",
                    [],
                ),
            )

            if not recommendations:

                st.info(
                    "No study recommendations available."
                )

            elif isinstance(
                recommendations,
                list,
            ):

                for recommendation in recommendations:

                    st.write(
                        f"• {recommendation}"
                    )

            else:

                st.write(
                    recommendations
                )


# ============================================================
# ACADEMIC SEARCH
# ============================================================

elif st.session_state.page == "Search":

    st.title("🔎 Academic Search")

    st.caption(
        "Search topics, questions, concepts and academic "
        "information stored in the Campus Mind Knowledge Base."
    )

    with st.container(border=True):

        query = st.text_input(
            "Search academic content",
            placeholder="Example: neural networks",
        )

        search_clicked = st.button(
            "🔎 Search Academic Knowledge",
            type="primary",
            use_container_width=True,
        )

    if search_clicked:

        if not query.strip():

            st.warning(
                "Please enter a search query."
            )

        elif not backend_available():

            st.error(
                "Backend is offline."
            )

        else:

            with st.spinner(
                "Searching academic documents..."
            ):

                result = search_academic_content(
                    query.strip()
                )

            if result:

                st.session_state.search_result = result

    if st.session_state.search_result:

        result = st.session_state.search_result

        total_results = get_value(
            result,
            "total_results",
            0,
        )

        searched_query = get_value(
            result,
            "query",
            query,
        )

        st.divider()

        st.subheader(
            "📊 Search Results"
        )

        st.info(
            f'Search: "{searched_query}" | '
            f'Documents found: {total_results}'
        )

        results = get_value(
            result,
            "results",
            [],
        )

        if not results:

            st.warning(
                "No matching academic information was found."
            )

        else:

            for index, document in enumerate(
                results,
                start=1,
            ):

                if not isinstance(
                    document,
                    dict,
                ):
                    continue

                filename = get_value(
                    document,
                    "filename",
                    f"Document {index}",
                )

                document_type = get_value(
                    document,
                    "document_type",
                    "Academic Document",
                )

                with st.expander(
                    f"📄 {filename}",
                    expanded=True,
                ):

                    st.write(
                        f"**Document Type:** {document_type}"
                    )

                    academic_information = get_value(
                        document,
                        "academic_information",
                        {},
                    )

                    if academic_information:

                        st.markdown(
                            "### 📚 Academic Information"
                        )

                        if isinstance(
                            academic_information,
                            dict,
                        ):

                            for key, value in academic_information.items():

                                st.write(
                                    f"**"
                                    f"{str(key).replace('_', ' ').title()}"
                                    f":**"
                                )

                                if isinstance(
                                    value,
                                    list,
                                ):

                                    for item in value:
                                        st.write(
                                            f"• {item}"
                                        )

                                else:

                                    st.write(value)

                    question_analysis = get_value(
                        document,
                        "question_paper_analysis",
                        {},
                    )

                    if question_analysis:

                        st.markdown(
                            "### ❓ Question Paper Information"
                        )

                        if isinstance(
                            question_analysis,
                            dict,
                        ):

                            for key, value in question_analysis.items():

                                st.write(
                                    f"**"
                                    f"{str(key).replace('_', ' ').title()}"
                                    f":**"
                                )

                                if isinstance(
                                    value,
                                    list,
                                ):

                                    for item in value:

                                        if isinstance(
                                            item,
                                            dict,
                                        ):

                                            display_text = item.get(
                                                "topic",
                                                item.get(
                                                    "question",
                                                    str(item),
                                                ),
                                            )

                                            st.write(
                                                f"• {display_text}"
                                            )

                                        else:

                                            st.write(
                                                f"• {item}"
                                            )

                                else:

                                    st.write(value)

                    extracted_content = get_value(
                        document,
                        "extracted_content",
                        {},
                    )

                    if extracted_content:

                        st.markdown(
                            "### 📄 Extracted Academic Content"
                        )

                        text = get_value(
                            extracted_content,
                            "text",
                            "",
                        )

                        if text:

                            if len(text) > 5000:

                                st.write(
                                    text[:5000]
                                )

                                st.caption(
                                    "Showing first 5,000 characters."
                                )

                            else:

                                st.write(text)

                        chapters = get_value(
                            extracted_content,
                            "chapters",
                            [],
                        )

                        if chapters:

                            st.markdown(
                                "### 📖 Chapters / Sections"
                            )

                            for chapter_index, chapter in enumerate(
                                chapters,
                                start=1,
                            ):

                                with st.expander(
                                    f"Section {chapter_index}"
                                ):

                                    if isinstance(
                                        chapter,
                                        dict,
                                    ):

                                        for key, value in chapter.items():

                                            st.write(
                                                f"**{key}:**"
                                            )

                                            st.write(value)

                                    else:

                                        st.write(chapter)


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "🎓 Campus Mind | AI-Powered Academic Information and Intelligent Study Assistance System"
)
