# Industrial Knowledge Copilot

A RAG (Retrieval-Augmented Generation) chatbot that answers questions over industrial
documents — safety procedures, maintenance logs, inspection reports, OEM manuals, and
incident reports — with every answer citing its exact source document and page.

Built for **ET AI Hackathon 2026 — Problem Statement 8: AI for Industrial Knowledge
Intelligence: Unified Asset & Operations Brain**.

This implementation focuses on the **"Expert Knowledge Copilot"** sub-feature from the
problem statement: a conversational layer over fragmented industrial documents that
answers queries with source citations.

---

## 100% Free Stack

| Component | Tool | Cost |
|---|---|---|
| Embeddings | `sentence-transformers` (`all-MiniLM-L6-v2`) | Free, runs locally, no API key |
| Vector store | ChromaDB | Free, open-source, runs locally |
| PDF text extraction | `pdfplumber` | Free, open-source |
| LLM (answer generation) | Groq API (`llama-3.1-8b-instant`) | Free tier — no credit card required |
| UI | Streamlit | Free, open-source |

No paid API keys are required anywhere in this stack.

---

## Setup (step by step)

### 1. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 2. (Optional but recommended) Get a free Groq API key
Groq gives natural-language generated answers instead of raw retrieved text.
1. Go to https://console.groq.com
2. Sign up (free, no card needed)
3. Create an API key under "API Keys"
4. Either:
   - Set it as an environment variable: `export GROQ_API_KEY=your_key_here` (Mac/Linux)
     or `set GROQ_API_KEY=your_key_here` (Windows), **or**
   - Just paste it into the sidebar text box when the app is running

> **Don't want to sign up for anything?** Skip this step. The app still works without
> any key — it shows you the most relevant retrieved passages directly instead of a
> generated answer. Good enough for a first test run.

### 3. Generate sample documents (already included, but you can regenerate or replace)
```bash
python generate_sample_docs.py
```
This creates 5 sample PDFs in `./data/`: a safety SOP, a maintenance log, an inspection
report, an OEM manual excerpt, and a near-miss report — all referencing the same piece
of equipment so you can ask cross-document questions in the demo (see example questions
below).

**Want to use real documents instead?** Just drop any PDFs into the `data/` folder —
publicly available sources work well:
- OISD safety standards (oisd.gov.in) — public PDFs
- Factory Act / labour ministry circulars (labour.gov.in)
- OEM equipment manuals from manufacturer websites
- Your own sample/mock documents

### 4. Build the knowledge base
```bash
python ingest.py
```
This reads every PDF in `data/`, splits it into chunks, embeds them, and stores them in
a local ChromaDB database (`chroma_db/`). Re-run this any time you add or change documents.

### 5. Run the app
```bash
streamlit run app.py
```
Opens in your browser at `http://localhost:8501`.

---

## Example questions to ask in your demo

These are designed to require pulling information from **more than one document** —
showing the "unified knowledge layer" value the problem statement asks for:

- "What is the recommended sensor response time, and has anything in the maintenance
  history exceeded it?"
- "Is there a connection between the near-miss report and the inspection findings?"
- "What does the SOP require if maintenance work and gas testing happen at the same time?"
- "Summarize everything known about gas pressure relief valve issues in Battery 3."

---

## Project Structure
```
.
├── data/                          # Source PDFs (sample docs included)
├── chroma_db/                     # Vector database (auto-created by ingest.py)
├── generate_sample_docs.py        # Creates the 5 sample mock PDFs
├── ingest.py                      # Builds the knowledge base from PDFs
├── app.py                         # Streamlit chat application
├── requirements.txt
├── architecture_diagram.png/.svg
└── README.md
```

---

## How This Maps to the Problem Statement

| Problem statement ask | What this implements |
|---|---|
| Ingest heterogeneous documents | PDF ingestion pipeline (`ingest.py`), extensible to other formats |
| Make knowledge queryable | Semantic search via embeddings + vector store |
| Source citations & confidence | Every answer shows source document name + page number |
| Mobile-friendly for field use | Streamlit UI is responsive and works on mobile browsers |
| Continuously updated | Re-running `ingest.py` rebuilds the knowledge base from current documents |

## Future Scope (Phase 2, not built in this prototype)
- Knowledge graph linking equipment tags, personnel, and regulatory references across documents
- OCR support for scanned/handwritten documents
- Automated compliance gap detection against OISD/Factory Act clauses
- Root-cause analysis agent correlating failure history with maintenance records
