# AI Resume Parser Microservice (`resume-parser`)

Production-ready AI microservice for the **TalentGrade AI platform** that parses resumes in PDF, DOCX, TXT, and Image formats, converts them using **Docling**, normalizes and validates fields, generates embeddings, and outputs structured candidate JSON.

## Demo

No public deployment is available yet. This is an API-only microservice, so there is no web UI screenshot; see the API documentation flow under [API Endpoints](#api-endpoints). Run it locally:

```bash
git clone https://github.com/Bineesh627/resume-parser.git
cd resume-parser
pip install -r requirements.txt
cp .env.example .env
python service.py
```

The API server runs at `http://localhost:5001`. Check `http://localhost:5001/health`, then send requests to endpoints such as `POST /api/v1/extract`.

---

## Features

- **Document Ingestion**: Multi-format support (PDF, DOCX, TXT, PNG, JPG, TIFF, BMP).
- **Docling Conversion**: Native Docling parser integration with fallback strategy.
- **Entity Extraction**: Robust personal and professional field extraction (name, email, phone, links, summary, skills, experience, education, projects, certifications, languages, publications).
- **Data Normalization**: Job title standardization, skill deduplication, date ISO formatting, and degree canonicalization.
- **Validation**: Email, phone, and URL validation, date range verification, and non-overlapping total experience calculation in years and months.
- **OpenAI Enhancement**: Executive summary generation, skill taxonomy categorization, and recruiter evaluation insights.
- **Dual API Design**: Reusable as a Python SDK module or a standalone Flask REST API.

---

## Project Structure

```text
ai-services/
└── resume-parser/
    ├── parser_core/        # Docling parser, converter, extractor, normalizer, validator, markdown
    ├── prompts/           # LLM prompt templates
    ├── schemas/           # Pydantic data models (Candidate, Experience, Skill, etc.)
    ├── services/          # Orchestration, OpenAI, Embedding, and Storage services
    ├── tests/             # Pytest test suite
    ├── service.py         # Module functions & Flask API entry point
    ├── requirements.txt
    ├── Dockerfile
    ├── .env.example
    └── README.md
```

---

## Quickstart

### 1. Installation

```bash
cd ai-services/resume-parser
pip install -r requirements.txt
```

### 2. Environment Configuration

Copy `.env.example` to `.env` and configure environment variables:

```bash
cp .env.example .env
```

### 3. Usage as Python Module

```python
from service import extract_resume, parse_resume, generate_summary, validate_resume

# Extract candidate from PDF/DOCX
result = extract_resume("sample_resume.pdf")
print(result["data"]["candidate"])
```

### 4. Running the Flask REST API Server

```bash
python service.py
```

API Server runs at `http://localhost:5001`.

---

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Health check endpoint |
| `POST` | `/api/v1/parse` | Parse document into Markdown & raw JSON |
| `POST` | `/api/v1/extract` | Process resume file into normalized candidate JSON |
| `POST` | `/api/v1/validate` | Validate candidate JSON fields and compute total experience |
| `POST` | `/api/v1/summary` | Generate executive candidate summary |
| `POST` | `/api/v1/embedding` | Generate vector embedding for text |

### API Documentation

![Resume Parser API request and response flow](docs/api-docs.svg)

Full request, response and error reference for the verified endpoints
(`GET /health`, `POST /api/v1/parse`, `POST /api/v1/extract`,
`POST /api/v1/validate`, `POST /api/v1/summary`): [docs/api.md](docs/api.md).

---

## Docker Deployment

Build and run container:

```bash
docker build -t talentgrade-resume-parser .
docker run -p 5001:5001 --env-file .env talentgrade-resume-parser
```

## Architecture

```mermaid
flowchart LR
    D[Resume PDF / DOCX / TXT / image] --> P[Docling conversion]
    P --> X[Entity extraction]
    X --> N[Normalization + validation]
    N --> S[Pydantic schemas]
    S --> J[Structured candidate JSON]
    J --> E[Embeddings]
    J --> A[Flask REST API / Python SDK]
```

## Highlights

- Multi-format ingestion: PDF, DOCX, TXT and image resumes converted with Docling.
- Structured candidate JSON with normalization and validation of fields, dates and experience.
- Embedding generation for downstream matching and search.
- Dual use as a Python module or a standalone Flask REST API, with Docker deployment.
- Pytest test suite included in `tests/`.

<!-- TODO screenshots: API request/response example, parsed candidate JSON output, health endpoint. Add live demo or video link when deployed. -->
