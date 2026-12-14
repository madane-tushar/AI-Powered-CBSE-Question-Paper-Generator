# AI-Powered CBSE Question Paper Generator

**Generate CBSE-style question papers with answer keys and ask questions directly from textbooks, using a fully local RAG pipeline.**

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Web%20App-000000?logo=flask&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-Local%20LLM-111111)
![Qdrant](https://img.shields.io/badge/Qdrant-Vector%20DB-DC244C)
![License](https://img.shields.io/badge/License-MIT-green)

</div>

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [Getting Started](#getting-started)
- [Usage](#usage)
- [Configuration](#configuration)
- [Testing Retrieval](#testing-retrieval)
- [Troubleshooting](#troubleshooting)
- [Project Structure](#project-structure)
- [Roadmap](#roadmap)
- [Author](#author)
- [License](#license)

---

## Overview

This project helps teachers and students work with CBSE textbooks for **Classes 8, 9 and 10**. It reads textbook PDFs, indexes them in a local vector database, and uses a local LLM to:

1. **Generate complete question papers** with answer keys, exportable to Word and PDF.
2. **Answer questions grounded in the textbook** and show the sources used.

Everything runs on your own machine. No cloud API or API key is required, and textbook data never leaves your system.

**Pipeline:**

`PDF → Text Extraction → Chunking → Multilingual Embeddings → Qdrant → Ollama LLM → Flask Web App`

---

## Features

- CBSE-style question papers with **answer keys**.
- Supports **Classes 8, 9 and 10** across multiple subjects and chapters.
- Configurable **difficulty, language, duration and question pattern**.
- Export to **Word (.docx)** and **PDF**.
- **Ask Books:** Textbook-grounded Q&A with source references.
- **OCR support** for scanned textbook pages using Tesseract.
- **Fully local:** Ollama + Qdrant + Flask, no external services.
- Previous papers saved and listed in the application.

---

## Tech Stack

| Component | Technology |
|---|---|
| Backend | Python |
| Web Framework | Flask |
| Vector Database | Qdrant (Local Mode) |
| LLM Runtime | Ollama |
| Default LLM | Qwen 2.5 7B |
| Embeddings | Multilingual embedding model (e5 / BGE-M3) |
| OCR | Tesseract |
| Export | Word (.docx), PDF |

---

## Architecture

```mermaid
flowchart TD
    A[Textbook PDF] --> B[PDF Extraction / OCR]
    B --> C[Text Chunking]
    C --> D[Multilingual Embeddings]
    D --> E[(Qdrant Vector DB)]

    F[User Question or Paper Request] --> G[RAG Retrieval]
    E --> G

    G --> H[Ollama LLM]
    H --> I[Flask Web App]

    I --> J[Ask Books]
    I --> K[Generate Paper]

    K --> L[Answer Key]
    L --> M[Word .docx]
    L --> N[PDF]
```

---

## Getting Started

### Prerequisites

| Software | Purpose | Required |
|---|---|---|
| [Python 3.10+](https://www.python.org/downloads/) | Runtime | Yes |
| [Git](https://git-scm.com/) | Clone the repository | Yes |
| [Ollama](https://ollama.com/) | Run the local LLM | Yes |
| [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) | Scanned PDFs | Optional |

### 1. Clone the Repository

```bash
git clone https://github.com/madane-tushar/AI-Powered-CBSE-Question-Paper-Generator.git

cd AI-Powered-CBSE-Question-Paper-Generator
```

### 2. Create a Virtual Environment

**Windows**

```powershell
python -m venv venv
venv\Scripts\activate
```

**Linux / macOS**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Download the LLM

Install Ollama and download the default model:

```bash
ollama pull qwen2.5:7b
```

On systems with less RAM, use the smaller model:

```bash
ollama pull qwen2.5:3b
```

If you use a different model, update `LLM_MODEL` in `config.py`.

### 5. Add Textbook PDFs

Place the PDFs in the following folder structure:

```text
data/
└── books/
    ├── 8th Book/
    │   └── 8th Science/
    │       └── textbook.pdf
    ├── 9th Book/
    │   └── 9th Math/
    │       └── textbook.pdf
    └── 10th Book/
        └── 10th Mathematics/
            └── textbook.pdf
```

### 6. Index the Textbooks

Run from the project root:

```bash
python -m src.ingestion.ingest
```

To rebuild the index from scratch:

```bash
python -m src.ingestion.ingest --reset
```

> Scanned pages use OCR automatically when Tesseract and the required language data are installed.

### 7. Run the Application

Start Ollama if it is not already running:

```bash
ollama serve
```

In a second terminal, activate the virtual environment and start the application:

```bash
python app.py
```

Open the application in your browser:

**http://127.0.0.1:5000**

> **Important:** Qdrant local mode allows only one process to access the database at a time. Stop `python app.py` before running ingestion.

---

## Usage

### Generate a Question Paper

1. Open the **Generate Paper** tab.
2. Select the **Class** and **Subject**.
3. Enter the **school name** and **exam title**.
4. Set the **duration**, **difficulty** and **language**.
5. Optionally select specific **chapters or topics**.
6. Configure the **question pattern and marks**.
7. Click **Generate Question Paper**.
8. Download the editable **Word** file or use **Print / Save as PDF**.

Generated papers are saved in `data/papers/` and shown under **Previous Papers**.

### Default Question Paper Pattern

| Question Type | Questions | Marks Each | Total Marks |
|---|---:|---:|---:|
| MCQ | 10 | 1 | 10 |
| Very Short | 5 | 2 | 10 |
| Short | 5 | 3 | 15 |
| Long | 3 | 5 | 15 |
| **Total** | **23** | | **50** |

### Ask Books

Use the **Ask Books** tab to ask questions from the indexed textbooks.

Each answer is generated from retrieved textbook passages, and the sources are shown with the answer.

---

## Configuration

All settings are in `config.py`.

| Setting | Description |
|---|---|
| `MIN_SCORE` | Minimum retrieval score for a chunk to be used |
| `EMBED_MODEL` | Multilingual embedding model |
| `EMBED_DIM` | Embedding dimension (must match the model) |
| `LLM_MODEL` | Ollama language model |
| `PAPER_CONTEXT_CHUNKS` | Number of context chunks used for paper generation |
| `LLM_NUM_CTX` | LLM context window size |

### Supported Models

| Type | Options |
|---|---|
| LLM | `qwen2.5:7b` (default), `llama3.1:8b`, `gemma2:9b`, `qwen2.5:3b` (low RAM) |
| Embeddings | `multilingual-e5-base`, `BAAI/bge-m3` |

> If you change the embedding model or `EMBED_DIM`, update `config.py` and rebuild the index:

```bash
python -m src.ingestion.ingest --reset
```

---

## Testing Retrieval

Use the retrieval test script to check how well the system finds the right textbook content before generating papers:

```bash
python -m src.rag.test_retrieval
```

It displays:

- Indexed textbooks.
- Rewritten search query.
- Retrieved text chunks and their scores.
- Final LLM-generated answer and sources.

---

## Troubleshooting

| Problem | Solution |
|---|---|
| **Qdrant lock error** | Stop the Flask app before running ingestion. Local mode allows one process at a time. |
| **Answers say "Not found" too often** | Lower `MIN_SCORE` in `config.py`, then test retrieval again. |
| **Incorrect or off-topic answers** | Increase `MIN_SCORE` to filter out weakly related chunks. |
| **Out of memory** | Use a smaller model (`ollama pull qwen2.5:3b`) and update `LLM_MODEL`. |
| **Slow first response** | The first request loads the model into memory. Later requests are faster. |

---

## Project Structure

```text
AI-Powered-CBSE-Question-Paper-Generator/
│
├── src/
│   ├── ingestion/       # PDF loading, chunking, indexing
│   ├── rag/             # Retrieval and LLM pipeline
│   ├── paper/           # Question paper generation
│   └── utils/           # Text processing utilities
│
├── static/              # CSS, JavaScript, static assets
├── templates/           # Flask HTML templates
├── data/
│   ├── books/           # Textbook PDFs
│   └── papers/          # Generated question papers
│
├── app.py               # Flask application entry point
├── config.py            # Models and retrieval settings
├── requirements.txt     # Python dependencies
├── settings.json        # App settings
└── README.md
```

---

## Roadmap

- [ ] Faster response times through model and retrieval tuning.
- [ ] Improved answer accuracy and source selection.
- [ ] Answer validation step for generated questions.
- [ ] Support for more subjects and additional classes.
- [ ] Docker setup for one-command deployment.

---

## Author

**Tushar Madane**

- GitHub: [@madane-tushar](https://github.com/madane-tushar)
- LinkedIn: [Tushar Madane](https://www.linkedin.com/in/tushar-madane-a307a429a)

---

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
