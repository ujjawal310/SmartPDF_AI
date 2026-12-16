# SmartPDF AI — Intelligent Multi-Document Research Assistant

SmartPDF AI is a modular research workspace for collecting PDFs and, in later phases, asking evidence-grounded questions across them. This repository currently implements **Phase 1**: a responsive Streamlit dashboard, multi-PDF upload, safe local storage, SQLite metadata, page-preserving text extraction, document preview, and deletion.

## Architecture

The application keeps UI, document processing, and persistence in separate modules. The upload path validates a file, extracts each page using PyMuPDF, hashes the original bytes for duplicate detection, stores the PDF under an application-generated name, and saves the extracted page text and metadata in SQLite. Empty-text pages remain visible and are marked as needing OCR; OCR is not part of Phase 1.

```mermaid
flowchart LR
    U[Researcher] --> UI[Streamlit UI]
    UI --> DM[Document manager]
    DM --> PDF[PyMuPDF page extractor]
    DM --> FS[(Local PDF storage)]
    DM --> DB[(SQLite documents and pages)]
    UI --> DB
    DB -. Phase 2 .-> CH[Chunking and embeddings]
    CH -. Phase 3 .-> RET[BM25 + vector + RRF + reranking]
    RET -. Phase 4 .-> LG[LangGraph task orchestration]
    LG -. Phase 5 .-> VER[Evidence verification]
    LG -. Phase 6-7 .-> TOOLS[Compare, graph, quiz, notes, reports]
```

### Agent workflow target (later phases)

```mermaid
flowchart TD
    Q[User request] --> R[Task router]
    R -->|question| H[Hybrid retrieval]
    R -->|summary / compare / quiz / notes| E[Task evidence selection]
    H --> F[RRF fusion]
    F --> X[Contextual reranker]
    X --> A[Specialist agent]
    E --> A
    A --> V[Claim and citation verification]
    V --> O[Answer with document and page citations]
    O --> D[Export or continue conversation]
```

Phase 1 deliberately has no LLM dependency or API key requirement. Planned modules for later phases are represented by their folder structure, but are not yet functional features.

## Project structure

```text
SmartPDF-AI/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── frontend/
│   ├── dashboard.py
│   └── documents.py
├── backend/
│   ├── pdf_processor.py
│   └── document_manager.py
├── database/
│   └── db.py
├── retrieval/          # Phase 2-3
├── agents/             # Phase 4-7
├── workflows/          # Phase 4
├── knowledge_graph/    # Phase 6
├── generation/         # Phase 6-7
├── utils/
├── assets/
└── data/
    ├── uploaded_pdfs/  # local originals; ignored by Git
    ├── processed/
    └── exports/
```

## Phase 1 features

- Dashboard with document and page counts, upload area, recent activity, and tool roadmap.
- Multiple PDF upload with extension, PDF signature, empty-file, and 50 MB size checks.
- Page-level text extraction with one-based page numbers and PDF metadata title where present.
- SQLite persistence for document metadata and extracted page text.
- SHA-256 duplicate detection and generated storage filenames to avoid path traversal.
- Document library with extracted-text preview and deletion.
- Password-protected, malformed, and corrupted PDF errors surfaced in the UI.
- PDFs with no selectable text are retained and marked `needs_ocr`.

## Windows and VS Code setup

1. Install Python 3.11 or 3.12 and Visual Studio Code. In VS Code, install the Microsoft Python extension.
2. Open this project folder in VS Code. The repository structure is already created.
3. In the VS Code terminal (PowerShell), create and activate a virtual environment:

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use `venv\Scripts\activate.bat` from Command Prompt, or configure the terminal execution policy for your user.

4. Install Phase 1 dependencies:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

5. Copy `.env.example` to `.env` if you want a local configuration file. Phase 1 does not use Gemini and does not need an API key. When Gemini support is added, create a Google AI Studio API key and set `GOOGLE_API_KEY` in `.env`; never commit `.env`.
6. Initialize the SQLite database:

   ```powershell
   python -c "from database.db import initialize_database; initialize_database()"
   ```

7. Start the app:

   ```powershell
   streamlit run app.py
   ```

8. Upload one or more PDFs from the Dashboard. Open **My Documents** to inspect extracted pages, or delete a document. Empty-text pages show an OCR-needed message. Phase 1 does not yet provide chat, summaries, comparisons, quizzes, notes, reports, or graphing.

## Troubleshooting

- **Missing package:** activate `venv` and run `pip install -r requirements.txt` again.
- **Streamlit port in use:** run `streamlit run app.py --server.port 8502`.
- **PDF rejected:** confirm the file is a readable, unencrypted PDF and is under 50 MB.
- **No text extracted:** the PDF may be scanned or image-only. Phase 1 detects this; OCR is planned for a later phase.
- **PyMuPDF install issue:** use Python 3.11 or 3.12 and upgrade pip before installing requirements.
- **Database locked:** close other app instances using the same `data/smartpdf.db`, then restart Streamlit.
- **Gemini authentication:** not applicable in Phase 1. Later AI features will require `GOOGLE_API_KEY` in `.env`.

## Development phases

1. **Phase 1 (implemented):** setup, dashboard, PDF upload, extraction, document library.
2. **Phase 2:** structure-aware chunking, embeddings, vector storage, grounded RAG questions.
3. **Phase 3:** BM25, vector hybrid retrieval, reciprocal-rank fusion, contextual reranking.
4. **Phase 4:** LangGraph router and specialist agents.
5. **Phase 5:** evidence-based claim verification and citation checks.
6. **Phase 6:** paper comparison, knowledge graph, and quiz generation.
7. **Phase 7:** notes and PDF/DOCX report exports.
8. **Phase 8:** evaluation, broader reliability work, and UI refinement.

Each phase should be integrated and reviewed before proceeding. No evaluation scores or retrieval results are claimed by this Phase 1 implementation.

## Data and privacy

Uploaded originals and the SQLite database are kept under `data/` and excluded from Git. This single-user local prototype does not provide authentication or multi-user isolation. Do not expose it as a shared service until access control, tenant isolation, deployment storage, and operational safeguards are added.
