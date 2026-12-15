from __future__ import annotations

import re
from typing import Any, Dict, List

from pypdf import PdfReader


class PDFExtractorAgent:
    """
    Extracts text from an academic PDF and organizes it
    into basic chapters/sections.
    """

    def extract(self, pdf_path: str) -> Dict[str, Any]:
        """
        Extract text from a PDF file.

        Returns:
            {
                "text": "...",
                "chapters": [
                    {
                        "title": "...",
                        "content": "..."
                    }
                ]
            }
        """

        reader = PdfReader(pdf_path)

        pages: List[str] = []

        for page in reader.pages:
            text = page.extract_text() or ""

            if text.strip():
                pages.append(text.strip())

        full_text = "\n\n".join(pages).strip()

        if not full_text:
            return {
                "text": "",
                "chapters": [],
                "error": "No readable text found in PDF."
            }

        chapters = self._split_into_chapters(full_text)

        return {
            "text": full_text,
            "chapters": chapters
        }

    # ---------------------------------------------------------
    # CHAPTER DETECTION
    # ---------------------------------------------------------

    def _split_into_chapters(
        self,
        text: str
    ) -> List[Dict[str, str]]:

        lines = [
            line.strip()
            for line in text.splitlines()
            if line.strip()
        ]

        if not lines:
            return []

        chapters: List[Dict[str, str]] = []

        current_title = "Document Content"
        current_content: List[str] = []

        for line in lines:

            if self._looks_like_heading(line):

                if current_content:

                    chapters.append(
                        {
                            "title": current_title,
                            "content": "\n".join(current_content).strip()
                        }
                    )

                current_title = line
                current_content = []

            else:

                current_content.append(line)

        # Add remaining content
        if current_content:

            chapters.append(
                {
                    "title": current_title,
                    "content": "\n".join(current_content).strip()
                }
            )

        # Safety fallback
        if not chapters:

            chapters.append(
                {
                    "title": "Document Content",
                    "content": text
                }
            )

        return chapters

    # ---------------------------------------------------------
    # HEADING DETECTION
    # ---------------------------------------------------------

    def _looks_like_heading(self, line: str) -> bool:

        if len(line) > 120:
            return False

        # Chapter 1 / CHAPTER 1
        if re.match(
            r"^(chapter|unit|module|section)\s+[\w\d]+",
            line,
            re.IGNORECASE
        ):
            return True

        # Numbered headings such as:
        # 1. Introduction
        # 2. Machine Learning
        if re.match(
            r"^\d+[\.\)]\s+[A-Za-z]",
            line
        ):
            return True

        # Roman numeral headings
        if re.match(
            r"^[IVXLC]+[\.\)]\s+[A-Za-z]",
            line,
            re.IGNORECASE
        ):
            return True

        return False