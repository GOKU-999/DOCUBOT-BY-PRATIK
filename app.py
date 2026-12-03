from __future__ import annotations

import os
from io import BytesIO

import pdfplumber
import streamlit as st
from dotenv import load_dotenv

from htmlTemplates import CSS

load_dotenv()

MAX_PAGES = 100
MAX_PDF_SIZE_MB = 25
MAX_CONTEXT_CHARS = 24_000


@st.cache_data(show_spinner=False)
def extract_text_from_pdf(file_name: str, data: bytes) -> str:
    """Extract selectable text from a PDF and validate basic limits."""
    text_parts: list[str] = []

    try:
        with pdfplumber.open(BytesIO(data)) as pdf:
            if len(pdf.pages) > MAX_PAGES:
                raise ValueError(
                    f"{file_name} has {len(pdf.pages)} pages. Maximum is {MAX_PAGES}."
                )

            for page_number, page in enumerate(pdf.pages, start=1):
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(f"\n[Page {page_number}]\n{page_text.strip()}")
    except Exception as exc:
        raise RuntimeError(f"Could not read '{file_name}': {exc}") from exc

    text = "\n".join(text_parts).strip()
    if not text:
        raise RuntimeError(
            f"No selectable text was found in '{file_name}'. "
            "The PDF may be scanned or password-protected."
        )
    return text


def build_context(documents: dict[str, str]) -> str:
    """Combine documents while keeping the prompt within a safe character limit."""
    chunks: list[str] = []
    remaining = MAX_CONTEXT_CHARS

    for name, text in documents.items():
        header = f"\n=== DOCUMENT: {name} ===\n"
        available = remaining - len(header)
        if available <= 0:
            break
        chunk = header + text[:available]
        chunks.append(chunk)
        remaining -= len(chunk)

    return "".join(chunks).strip()


def answer_question(context: str, question: str) -> str:
    """Answer against document context using Gemini when configured."""
    api_key = os.getenv("GOOGLE_API_KEY", "").strip()

    if not api_key:
        fallback = [
            line for line in context.splitlines()
            if question.lower() in line.lower()
        ]
        if fallback:
            return "\n".join(f"• {line.strip()}" for line in fallback[:8])
        return (
            "I could not find an exact match in the processed documents. "
            "Configure GOOGLE_API_KEY for AI-generated answers."
        )

    try:
        import google.generativeai as genai

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(os.getenv("GEMINI_MODEL", "gemini-2.5-flash"))
        prompt = f"""You are a precise document assistant.
Answer only from the context below. If the answer is not supported by it,
say that the documents do not provide enough information. Be concise and cite
page numbers or document names when available.

CONTEXT:
{context}

QUESTION:
{question}
"""
        response = model.generate_content(
            prompt,
            generation_config={"temperature": 0.2, "max_output_tokens": 700},
        )
        return response.text.strip() if response.text else "No answer was generated."
    except Exception as exc:
        raise RuntimeError(f"Gemini request failed: {exc}") from exc


def initialize_state() -> None:
    defaults = {
        "documents": {},
        "messages": [],
        "processed": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_documents() -> None:
    st.session_state.documents = {}
    st.session_state.messages = []
    st.session_state.processed = False


def render_sidebar() -> list:
    with st.sidebar:
        st.markdown("## Documents")
        uploaded = st.file_uploader(
            "Upload PDF documents",
            type=["pdf"],
            accept_multiple_files=True,
            help=f"Each PDF must be {MAX_PDF_SIZE_MB} MB or smaller.",
        )

        if st.button("Clear documents", use_container_width=True):
            reset_documents()
            st.rerun()

        st.markdown("---")
        st.markdown("### Processing limits")
        st.caption(f"Maximum {MAX_PAGES} pages per PDF")
        st.caption(f"Maximum {MAX_PDF_SIZE_MB} MB per PDF")

    return uploaded or []


def process_documents(uploaded_files: list) -> None:
    if not uploaded_files:
        st.warning("Upload at least one PDF before processing.")
        return

    documents: dict[str, str] = {}
    errors: list[str] = []

    progress = st.progress(0, text="Extracting document text...")
    for index, uploaded in enumerate(uploaded_files, start=1):
        if uploaded.size > MAX_PDF_SIZE_MB * 1024 * 1024:
            errors.append(f"{uploaded.name}: file exceeds {MAX_PDF_SIZE_MB} MB")
        else:
            try:
                documents[uploaded.name] = extract_text_from_pdf(
                    uploaded.name,
                    uploaded.getvalue(),
                )
            except RuntimeError as exc:
                errors.append(str(exc))
        progress.progress(index / len(uploaded_files))

    progress.empty()

    if errors:
        st.error("Some documents could not be processed:")
        for error in errors:
            st.caption(f"• {error}")

    if documents:
        st.session_state.documents = documents
        st.session_state.messages = []
        st.session_state.processed = True
        st.success(f"Processed {len(documents)} PDF document(s).")


def main() -> None:
    st.set_page_config(
        page_title="DocuBot — PDF Question Assistant",
        page_icon="📄",
        layout="wide",
    )
    st.markdown(CSS, unsafe_allow_html=True)
    initialize_state()

    st.title("DocuBot")
    st.caption("Ask grounded questions about one or more PDF documents")

    uploaded_files = render_sidebar()

    if st.session_state.processed:
        st.success(
            f"Ready — {len(st.session_state.documents)} document(s) loaded"
        )
    else:
        st.info("Upload PDF documents, then select **Process documents**.")

    if st.button("Process documents", type="primary", use_container_width=True):
        process_documents(uploaded_files)

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input(
        "Ask a question about the documents",
        disabled=not st.session_state.processed,
    )

    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("Analyzing documents..."):
                try:
                    context = build_context(st.session_state.documents)
                    answer = answer_question(context, question)
                    st.markdown(answer)
                    st.session_state.messages.append(
                        {"role": "assistant", "content": answer}
                    )
                except RuntimeError as exc:
                    st.error(str(exc))


if __name__ == "__main__":
    main()
