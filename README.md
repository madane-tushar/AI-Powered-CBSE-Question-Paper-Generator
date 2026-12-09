# AI-Powered CBSE Question Paper Generator

An AI-powered CBSE Question Paper Generator for Classes 8, 9, and 10. It generates CBSE-style question papers with answer keys, supports Word and PDF exports, and answers questions directly from textbook PDFs.

The project uses a fully local Retrieval-Augmented Generation (RAG) pipeline:

**PDF → Text Extraction → Chunking → Multilingual Embeddings → Qdrant → Ollama LLM → Flask Web App**

## Features

- Generates CBSE-style question papers with answer keys.
- Supports Classes 8, 9, and 10.
- Exports question papers to Word and PDF.
- Answers questions from uploaded textbooks using local RAG.
- Supports multiple subjects and chapters.
- Supports configurable difficulty, language, duration, and question patterns.
- Runs locally using Ollama, Qdrant, and Flask.
- Supports OCR for scanned textbook pages using Tesseract.

## Tech Stack

| Component | Technology |
|---|---|
| Backend | Python |
| Web Framework | Flask |
| Vector Database | Qdrant |
| Large Language Model | Ollama |
| Default LLM | Qwen 2.5:7B |
| Embeddings | Multilingual Embedding Model |
| OCR | Tesseract |
| Document Export | Word (.docx), PDF |

## Project Architecture

```text
       Textbook PDF
            |
            v
      PDF Extraction
            |
            v
        Text Chunking
            |
            v
   Multilingual Embeddings
            |
            v
      Qdrant Database
            |
            v
       User Question
            |
            v
      RAG Retrieval
            |
            v
        Ollama LLM
            |
            v
       Flask Web App
            |
       +----+----+
       |         |
       v         v
  Ask Books   Generate Paper
                  |
                  v
             Answer Key
                  |
             +----+----+
             |         |
             v         v
          Word       PDF
```

## 1. Prerequisites

Install the following software:

- Python
- Ollama
- Git
- Tesseract OCR (optional, for scanned PDFs)

Download Ollama: https://ollama.com

## 2. Installation and Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/madane-tushar/AI-Powered-CBSE-Question-Paper-Generator.git

cd AI-Powered-CBSE-Question-Paper-Generator
```

### Step 2: Create a Virtual Environment

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**Linux / macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Install the Ollama Model

```bash
ollama pull qwen2.5:7b
```

For systems with less RAM:

```bash
ollama pull qwen2.5:3b
```

If you use a smaller model, update `LLM_MODEL` in `config.py`.

## 3. Add Textbook PDFs

Copy textbook PDFs into the following folders:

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

## 4. Index the Textbooks

Run the ingestion command from the project root:

```bash
python -m src.ingestion.ingest
```

To rebuild the index from scratch:

```bash
python -m src.ingestion.ingest --reset
```

Scanned PDF pages can use OCR if Tesseract and the required language data are installed.

## 5. Run the Application

Start Ollama if it is not already running:

```bash
ollama serve
```

Open another terminal, activate the virtual environment, and run:

```bash
python app.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

**Important:** Qdrant local mode allows only one process to access the local database at a time. Stop `python app.py` before running the ingestion process.

## 6. Generate a Question Paper

1. Open the **Generate Paper** tab.
2. Select the Class and Subject.
3. Enter the school name and exam title.
4. Set the exam duration, difficulty, and language.
5. Optionally select chapters or topics.
6. Configure the question pattern and marks.
7. Click **Generate Question Paper**.
8. Download the editable Word document or use Print / Save as PDF.

### Default Question Paper Pattern

| Question Type | Number of Questions | Marks Each | Total Marks |
|---|---:|---:|---:|
| MCQ | 10 | 1 | 10 |
| Very Short | 5 | 2 | 10 |
| Short | 5 | 3 | 15 |
| Long | 3 | 5 | 15 |
| **Total** | **23** | | **50** |

Generated papers are saved in `data/papers/` and displayed under Previous Papers.

## 7. Configuration (config.py)

| Setting | Description |
|---|---|
| `MIN_SCORE` | Controls the minimum retrieval score. |
| `EMBED_MODEL` | Selects the multilingual embedding model. |
| `EMBED_DIM` | Defines the embedding dimension. |
| `LLM_MODEL` | Selects the Ollama language model. |
| `PAPER_CONTEXT_CHUNKS` | Controls the number of context chunks for paper generation. |
| `LLM_NUM_CTX` | Controls the LLM context window. |

### Supported Model Options

**LLM Models:**
- `qwen2.5:7b`
- `llama3.1:8b`
- `gemma2:9b`
- `qwen2.5:3b` (lower RAM option)

**Embedding Models:**
- `multilingual-e5-base`
- `BAAI/bge-m3`

If you change the embedding model or embedding dimension, update the corresponding configuration and rebuild the index using `--reset`.

## 8. Debugging Retrieval

To inspect which textbook chunks are retrieved for a question, run:

```bash
python -m src.rag.debug_retrieval "Which locker numbers remain open?"
```

This script displays:
- Indexed textbooks.
- Rewritten search query.
- Retrieved text chunks.
- Retrieval scores.
- Final LLM-generated answer and sources.

## 9. Troubleshooting

**Qdrant Lock Error**

Stop the Flask application before running ingestion. Qdrant local mode allows one process at a time.

**Answers Say "Not Found" Too Often**

Lower `MIN_SCORE` in `config.py` and test retrieval again.

**Incorrect Answers**

Try increasing `MIN_SCORE` to filter out less relevant chunks.

**Out of Memory**

Use a smaller model:

```bash
ollama pull qwen2.5:3b
```

Then update `LLM_MODEL` in `config.py`.

## 10. Project Structure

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
│   └── papers/           # Generated question papers
│
├── app.py
├── config.py
├── requirements.txt
├── settings.json
└── README.md
```

## Author

**Tushar Madane**

GitHub: https://github.com/madane-tushar

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.
