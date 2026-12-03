# DocuBot

DocuBot is a Streamlit application for asking grounded questions about one or more PDF documents.

## Features

- Multiple PDF uploads
- Page-number-aware text extraction
- Configurable Gemini 2.5 Flash responses
- Exact-text fallback mode when no API key is configured
- Context and file-size limits
- Streamlit chat interface
- Clear separation between configuration and source code

## Requirements

- Python 3.11 or newer
- A Google Gemini API key for AI answers

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and add a newly generated key:

```dotenv
GOOGLE_API_KEY=your_new_key
GEMINI_MODEL=gemini-2.5-flash
```

## Run

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit.

## Security

A Google API key was previously committed to this repository. It must be revoked and replaced immediately in Google Cloud before this project is deployed.

Never commit `.env` or real credentials. The `.env.example` file contains placeholders only.

## Limits

- 25 MB per PDF
- 100 pages per PDF
- 24,000 characters of combined context
- Selectable text is required; scanned PDFs need OCR first

## Project structure

- `app.py` — application, PDF processing, and response logic
- `htmlTemplates.py` — application CSS
- `requirements.txt` — Python dependencies
- `.env.example` — safe environment variable template
